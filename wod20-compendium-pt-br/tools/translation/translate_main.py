import argparse
import json
import logging
import re
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any, Final, Optional

# Import our utilities
# We keep these as they are, but ensure they are discoverable
sys.path.append(str(Path(__file__).parent))

try:
    from utils.argon_handler import apply_terminology, init_argos, translate_text
    from utils.backup_handler import create_backup
    from utils.db_handler import get_db_files, load_db, save_db
    from utils.pdf_extractor import PDFExtractor
except ImportError as e:
    print(f"Error: Failed to import utilities. Ensure you are running from the tool directory. {e}")
    sys.exit(1)

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger("wod20_trans")

class TranslationConfig:
    """Centralized configuration and path management."""
    def __init__(self, base_dir: Path):
        self.base_dir: Final[Path] = base_dir
        self.config_path: Final[Path] = base_dir / "translation_config.json"
        self.data_dir: Final[Path] = base_dir / "data"
        
        # Project structure paths
        self.module_dir: Final[Path] = (base_dir / ".." / "..").resolve()
        self.project_dir: Final[Path] = (self.module_dir / "..").resolve()
        
        # Data paths
        self.src_dir: Final[Path] = self.project_dir / "packs"
        self.out_dir: Final[Path] = self.module_dir / "packs"
        self.backup_dir: Final[Path] = self.module_dir / "backups"
        self.hotfix_dir: Final[Path] = self.module_dir / "Hotfix"
        
        # Terminology paths
        self.terminology_path: Final[Path] = self.data_dir / "terminology.json"
        self.system_trans_path: Final[Path] = self.data_dir / "system_translations.json"
        self.pending_trans_path: Final[Path] = self.data_dir / "pending_translations.json"
        
        self.settings: dict[str, Any] = self._load_settings()

    def _load_settings(self) -> dict[str, Any]:
        if not self.config_path.exists():
            logger.warning(f"Configuration file not found: {self.config_path}")
            return {}
        try:
            with self.config_path.open("r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse config JSON: {e}")
            return {}

class TranslationPipeline:
    def __init__(self, config: TranslationConfig):
        self.config = config
        self.terminology: dict[str, dict[str, str]] = self._load_terminology()
        self.pdf_cache: dict[str, Any] = {}
        self.cat_map: Mapping[str, str] = config.settings.get("sections", {})

    def _load_json(self, path: Path) -> dict[str, Any]:
        if not path.exists():
            logger.debug(f"File not found for reading: {path}")
            return {}
            
        try:
            with path.open("r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error reading JSON at {path}: {e}")
            return {}

    def _load_terminology(self) -> dict[str, dict[str, str]]:
        term_map: dict[str, dict[str, str]] = {}
        paths = [
            self.config.terminology_path, 
            self.config.system_trans_path,
            self.config.pending_trans_path
        ]
        
        for path in paths:
            if data := self._load_json(path):
                # Heuristic: if any value is a dict, it's probably categorized
                is_categorized = any(isinstance(v, dict) for v in data.values())
                
                if is_categorized:
                    for category, mapping in data.items():
                        if category not in term_map:
                            term_map[category] = {}
                        for k, v in mapping.items():
                            if v and str(v).strip():
                                term_map[category][k] = v
                else:
                    # Flat dictionary - assume "name" category
                    if "name" not in term_map:
                        term_map["name"] = {}
                    for k, v in data.items():
                        if v and str(v).strip():
                            term_map["name"][k] = v
                                
        return term_map

    def prepare_pdf(self) -> None:
        pdf_settings = self.config.settings.get("pdf_settings", {})
        pdf_path_str = pdf_settings.get("default_pdf_path")
        
        if not pdf_path_str:
            logger.warning("No PDF path configured. Skipping PDF extraction.")
            return

        pdf_path = Path(pdf_path_str)
        # Resolve path
        if not pdf_path.is_absolute():
            # Try BASE_DIR/data or PROJECT_ROOT
            possible_path = self.config.data_dir / pdf_path.name
            if possible_path.exists():
                pdf_path = possible_path
            else:
                pdf_path = (self.config.project_dir / pdf_path).resolve()
            
        if not pdf_path.exists():
            logger.warning(f"PDF not found at {pdf_path}. Automatic translation only.")
            return
        
        logger.info(f"--- Indexing Official PDF: {pdf_path.name} ---")
        try:
            extractor = PDFExtractor(str(pdf_path))
            self.pdf_cache = extractor.extract_sections(self.cat_map)
            logger.info(f"--- Indexing complete: {len(self.pdf_cache)} items found ---")
        except Exception as e:
            logger.error(f"Failed to process PDF: {e}")

    def translate_name(self, name: str) -> str:
        if not name or not isinstance(name, str):
            return name
        
        # 1. Separate prefix (bullets, symbols)
        prefix_match = re.match(r"^([○●•·\s\d○]+|[\u25cb\u25cf\u2022\u00b7\u25cb]+)", name)
        prefix = prefix_match.group(1) if prefix_match else ""
        base_name = name[len(prefix):].strip()
        
        # 2. Handle Merits/Flaws pattern in the base name
        base_name = self._regex_merits_flaws(base_name)
        
        # 3. Try exact lookup in terminology (case-insensitive)
        name_terms = self.terminology.get("name", {})
        
        # Search for exact or cleaned match
        if base_name in name_terms:
            return prefix + name_terms[base_name]
        
        # Case insensitive search
        base_lower = base_name.lower()
        for k, v in name_terms.items():
            if k.lower() == base_lower:
                return prefix + v

        # 4. Fallback: Terminology replacement using regex on the full name
        return apply_terminology(name, self.terminology)

    def _regex_merits_flaws(self, name: str) -> str:
        # Pattern: (3pt. Merit) -> (Qualidade de 3 pts.)
        # Optimized with simplified logic
        def repl(m: re.Match) -> str:
            pts = m.group(1).strip()
            label = "Qualidade" if "Merit" in m.group(0) else "Defeito"
            suffix = "pt." if pts == "1" else "pts."
            return f"({label} de {pts} {suffix})"
            
        pattern = re.compile(r"\((.*?)(pt\.\s*(?:Merit|Flaw))\)", re.IGNORECASE)
        return pattern.sub(repl, name)

    def process_all_packs(self) -> None:
        # 1. Get files from source directory
        all_db_files = get_db_files(str(self.config.src_dir))
        
        # 2. Filter if configuration specifies target databases
        target_list = self.config.settings.get("global_settings", {}).get("target_databases", [])
        if target_list:
            db_files = [f for f in all_db_files if Path(f).name in target_list]
        else:
            db_files = all_db_files

        logger.info(f"Files to process: {len(db_files)} (from {len(all_db_files)} total).")
        if target_list:
            logger.info(f"Filtering only by: {', '.join(target_list)}")
        
        init_argos()
        
        for rel_path in db_files:
            src_path = self.config.src_dir / rel_path
            dst_path = self.config.out_dir / rel_path
            
            logger.info(f"\n>> Processing: {rel_path}")
            entries = load_db(str(src_path))
            
            existing_dst = {}
            if dst_path.exists():
                existing_dst = load_db(str(dst_path))
                logger.debug(f"[CACHE] Target file found with {len(existing_dst)} items.")
            
            translated_entries = {}
            skipped = 0
            translated_count = 0
            
            total = len(entries)
            for i, (_id, entry) in enumerate(entries.items(), 1):
                can_skip = False
                original_name = entry.get("name", "")
                translated_name = self.translate_name(original_name)
                
                if _id in existing_dst:
                    dst_entry = existing_dst[_id]
                    desc = dst_entry.get("system", {}).get("description", "")
                    
                    if self._is_already_pt(desc):
                        dst_entry["name"] = translated_name
                        translated_entries[_id] = dst_entry
                        can_skip = True
                        skipped += 1
                
                if not can_skip:
                    new_entry = self.translate_entry(entry)
                    new_entry["name"] = translated_name
                    translated_entries[_id] = new_entry
                    translated_count += 1
                    
                if i % 10 == 0 or i == total:
                    pct = int(i/total*100)
                    logger.info(f"   - Progress: {i}/{total} ({pct}%) - {skipped} skipped, {translated_count} translated")
                
            save_db(str(dst_path), translated_entries, list(entries.keys()))
            logger.info(f"   [OK] Saved to: {dst_path} (New Translated: {translated_count})")

    def _is_already_pt(self, text: str) -> bool:
        if not text or len(text.strip()) < 10:
            return True # Ignore empty or trivial text
            
        # Remove basic HTML for analysis
        clean = re.sub(r"<[^>]+>", " ", text)
        clean = re.sub(r"\s+", " ", clean).strip()
        if len(clean) < 10:
            return True
        
        try:
            from langdetect import detect
            return detect(clean) == "pt"
        except Exception:
            # Fallback if langdetect fails
            pt_keywords = [" o ", " a ", " os ", " as ", " um ", " uma ", " de ", " do ", " da ", " com ", " em "]
            return any(k in f" {clean.lower()} " for k in pt_keywords)

    def translate_entry(self, entry: dict[str, Any]) -> dict[str, Any]:
        new_entry = dict(entry)
        original_name = entry.get("name", "")
        translated_name = self.translate_name(original_name)
        
        new_entry["name"] = translated_name
        
        # Try to find in PDF cache
        clean_name = translated_name.lower().strip()
        clean_name = re.sub(r"^[○●•·\s]+", "", clean_name)
        
        found_in_pdf = False
        if clean_name in self.pdf_cache:
            pdf_data = self.pdf_cache[clean_name]
            found_in_pdf = True
            
            # Update system data with official text
            sys_data = new_entry.get("system", {})
            if pdf_data.get("description"):
                sys_data["description"] = f"<p>{pdf_data['description']}</p>"
            if pdf_data.get("system"):
                # Add a bold "Sistema" prefix to match Foundry style
                sys_data["description"] += f"<p><b>Sistema:</b> {pdf_data['system']}</p>"
            
            new_entry["system"] = sys_data
        
        if not found_in_pdf:
            # Fallback to Argos
            sys_data = new_entry.get("system", {})
            for field in ("description", "details", "summary", "biography", "notes"):
                if sys_data.get(field):
                    translated_val = translate_text(sys_data[field])
                    sys_data[field] = apply_terminology(translated_val, self.terminology)
            
            if sys_data.get("parentid"):
                sys_data["parentid"] = self.translate_name(sys_data["parentid"])
            
            new_entry["system"] = sys_data
            
            # Print status cleaning bullets for safe console output
            safe_orig = original_name.replace("●", "").replace("○", "").strip()
            safe_trans = translated_name.replace("●", "").replace("○", "").strip()
            logger.debug(f"      [ARGOS FALLBACK] {safe_orig} -> {safe_trans}")
            
        return new_entry

    def translate_folders(self, json_path: Path, out_path: Optional[Path] = None) -> None:
        """Translates only the 'name' field in the 'folders' array of a JSON file."""
        if not json_path.exists():
            logger.error(f"JSON file not found at {json_path}")
            return

        logger.info(f"\n>> Translating folders in: {json_path.name}")
        data = self._load_json(json_path)
        
        if "folders" not in data or not isinstance(data["folders"], list):
            logger.warning(f"No 'folders' array found in {json_path}")
            return

        init_argos()
        translated_count = 0
        
        for folder in data["folders"]:
            original_name = folder.get("name", "")
            if original_name:
                translated_name = self.translate_name(original_name)
                if translated_name != original_name:
                    folder["name"] = translated_name
                    translated_count += 1
        
        # Determine output path
        final_out = out_path if out_path else json_path
            
        try:
            with final_out.open("w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logger.info(f"   [OK] {translated_count} folders translated and saved to: {final_out}")
        except Exception as e:
            logger.error(f"Failed to save translated JSON: {e}")

    def process_all_jsons(self, hotfix_dir: Path) -> None:
        """Processes all JSON files in the specified directory for folder translation."""
        if not hotfix_dir.exists():
            logger.error(f"Hotfix directory not found at {hotfix_dir}")
            return

        json_files = list(hotfix_dir.glob("*.json"))
        logger.info(f"Found {len(json_files)} JSON files in {hotfix_dir}")
        
        for json_file in json_files:
            self.translate_folders(json_file)

def main() -> None:
    parser = argparse.ArgumentParser(description="WoD20 Compendium Translation Pipeline")
    parser.add_argument("--folders", help="Translate folder names in a specific JSON file")
    parser.add_argument("--all-folders", action="store_true", help="Translate folder names in ALL JSONs in Hotfix folder")
    parser.add_argument("--db", action="store_true", help="Translate .db packs (default behavior)")
    parser.add_argument("--debug", action="store_true", help="Enable debug logging")
    
    args = parser.parse_args()

    if args.debug:
        logger.setLevel(logging.DEBUG)

    base_dir = Path(__file__).parent.resolve()
    config = TranslationConfig(base_dir)
    pipeline = TranslationPipeline(config)
    
    if args.folders:
        pipeline.translate_folders(Path(args.folders))
    elif args.all_folders:
        pipeline.process_all_jsons(config.hotfix_dir)
    else:
        # Default behavior: Process DB packs
        create_backup(str(config.out_dir), str(config.backup_dir))
        pipeline.prepare_pdf()
        pipeline.process_all_packs()
        logger.info("\n\n[OK] Translation process completed successfully!")

if __name__ == "__main__":
    main()
