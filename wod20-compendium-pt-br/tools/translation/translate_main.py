import os
import sys
import json
import re

# Add script directory to path for local utility imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import our utilities
from utils.db_handler import load_db, save_db, get_db_files
from utils.argon_handler import translate_text, apply_terminology, init_argos
from utils.pdf_extractor import PDFExtractor
from utils.backup_handler import create_backup

# Configuration Paths (Relative to this script)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE_DIR, "translation_config.json")
TERMINOLOGY_PATH = os.path.join(BASE_DIR, "data", "terminology.json")
SYSTEM_TRANS_PATH = os.path.join(BASE_DIR, "data", "system_translations.json")
PENDING_TRANS_PATH = os.path.join(BASE_DIR, "data", "pending_translations.json")
# BASE_DIR is .../wod20-compendium-pt-br/tools/translation
MODULE_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "..")) # .../wod20-compendium-pt-br
PROJECT_DIR = os.path.abspath(os.path.join(MODULE_DIR, "..")) # .../wod20-compendium

SRC_DIR = os.path.join(PROJECT_DIR, "packs")
OUT_DIR = os.path.join(MODULE_DIR, "packs")
BACKUP_DIR = os.path.join(MODULE_DIR, "backups")


class TranslationPipeline:
    def __init__(self):
        self.config = self._load_json(CONFIG_PATH)
        self.terminology = self._load_terminology()
        
        self.pdf_cache = {}
        
        # Mapping for categories
        self.cat_map = self.config.get("sections", {})
        
    def _load_json(self, path):
        if not os.path.exists(path):
            # Try absolute path relative to project root
            root_path = os.path.join(os.getcwd(), path)
            if not os.path.exists(root_path):
                print(f"Aviso: Arquivo não encontrado - {path}")
                return {}
            path = root_path
            
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _load_terminology(self):
        term_map = {}
        # Load order: terminology.json -> system_translations.json -> pending_translations.json
        # Later files overwrite earlier ones
        paths = [
            TERMINOLOGY_PATH, 
            SYSTEM_TRANS_PATH,
            PENDING_TRANS_PATH
        ]
        
        for path in paths:
            if os.path.exists(path):
                with open(path, 'r', encoding='utf-8') as f:
                    try:
                        data = json.load(f)
                    except json.JSONDecodeError:
                        print(f"Erro: Falha ao ler JSON em {path}")
                        continue
                        
                    # Handle both categorized and flat dictionaries
                    # If it's the large terminology.json, it's categorized (name, description, etc.)
                    # If it's a manual simple translation file, it might just be a flat dict of names
                    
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

    def prepare_pdf(self):
        pdf_path = self.config.get("pdf_settings", {}).get("default_pdf_path")
        
        # Resolve the relative path "wod20-.../data/file.pdf" into an absolute path correctly
        if pdf_path and not os.path.isabs(pdf_path):
            basename = os.path.basename(pdf_path)
            # Try to build absolute path from BASE_DIR/data
            possible_path = os.path.join(BASE_DIR, "data", basename)
            if os.path.exists(possible_path):
                pdf_path = possible_path
            else:
                pdf_path = os.path.join(PROJECT_DIR, pdf_path)
            
        if not pdf_path or not os.path.exists(pdf_path):
            print(f"Aviso: PDF não encontrado em {pdf_path}. Usando apenas tradução automática.")
            return
        
        print(f"--- Indexando PDF Oficial: {os.path.basename(pdf_path)} ---", flush=True)
        extractor = PDFExtractor(pdf_path)
        self.pdf_cache = extractor.extract_sections(self.cat_map)
        print(f"--- Indexação concluída: {len(self.pdf_cache)} itens encontrados ---", flush=True)

    def translate_name(self, name: str) -> str:
        if not name or not isinstance(name, str):
            return name
        
        # 1. Separate prefix (bullets, symbols)
        prefix_match = re.match(r'^([○●•·\s\d○]+|[\u25cb\u25cf\u2022\u00b7\u25cb]+)', name)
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
        # (This handles names that are part of a larger string)
        return apply_terminology(name, self.terminology)

    def _regex_merits_flaws(self, name: str) -> str:
        # Pattern: (3pt. Merit) -> (Qualidade de 3 pts.)
        pattern_merit = re.compile(r'\((.*?)(pt\.\s*Merit)\)', re.IGNORECASE)
        def repl_merit(m):
            pts = m.group(1).strip()
            sufixo = "pt." if pts == "1" else "pts."
            return f"(Qualidade de {pts} {sufixo})"
            
        pattern_flaw = re.compile(r'\((.*?)(pt\.\s*Flaw)\)', re.IGNORECASE)
        def repl_flaw(m):
            pts = m.group(1).strip()
            sufixo = "pt." if pts == "1" else "pts."
            return f"(Defeito de {pts} {sufixo})"
        
        new_name = pattern_merit.sub(repl_merit, name)
        new_name = pattern_flaw.sub(repl_flaw, new_name)
        return new_name

    def process_all_packs(self):
        # 1. Get files from source directory
        all_db_files = get_db_files(SRC_DIR)
        
        # 2. Filter if configuration specifies target databases
        target_list = self.config.get("global_settings", {}).get("target_databases", [])
        if target_list:
            # Match files that are in the target_list (check basename)
            db_files = [f for f in all_db_files if os.path.basename(f) in target_list]
        else:
            db_files = all_db_files

        print(f"Arquivos para processar: {len(db_files)} (de {len(all_db_files)} total).", flush=True)
        if target_list:
            print(f"Filtrando apenas por: {', '.join(target_list)}", flush=True)
        
        init_argos()
        
        for rel_path in db_files:
            src_path = os.path.join(SRC_DIR, rel_path)
            dst_path = os.path.join(OUT_DIR, rel_path)
            
            print(f"\n>> Processando: {rel_path}", flush=True)
            entries = load_db(src_path)
            
            existing_dst = {}
            if os.path.exists(dst_path):
                existing_dst = load_db(dst_path)
                print(f"   [CACHE] Arquivo de destino encontrado com {len(existing_dst)} itens. Verificando traduções existentes...", flush=True)
            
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
                        # Force update the name even if we skip the description
                        dst_entry["name"] = translated_name
                        translated_entries[_id] = dst_entry
                        can_skip = True
                        skipped += 1
                
                if not can_skip:
                    # Full translation
                    new_entry = self.translate_entry(entry)
                    # Use the name we already translated
                    new_entry["name"] = translated_name
                    translated_entries[_id] = new_entry
                    translated_count += 1
                    
                if i % 10 == 0 or i == total:
                    print(f"   - Progresso: {i}/{total} ({int(i/total*100)}%) - {skipped} ignorados, {translated_count} traduzidos", flush=True)
                
            save_db(dst_path, translated_entries, list(entries.keys()))
            print(f"   [OK] Salvo em: {dst_path} (Novos Traduzidos: {translated_count})", flush=True)

    def _is_already_pt(self, text: str) -> bool:
        if not text or len(text.strip()) < 10:
            return True # Ignorar textos vazios ou minúsculos
            
        # Remover HTML básico para análise
        clean = re.sub(r'<[^>]+>', ' ', text)
        clean = re.sub(r'\s+', ' ', clean).strip()
        if len(clean) < 10: return True
        
        try:
            from langdetect import detect
            return detect(clean) == 'pt'
        except Exception:
            # Fallback se langdetect falhar (ex: só números ou caracteres especiais)
            # Verifica palavras comuns do português
            pt_keywords = [' o ', ' a ', ' os ', ' as ', ' um ', ' uma ', ' de ', ' do ', ' da ', ' com ', ' em ']
            return any(k in f" {clean.lower()} " for k in pt_keywords)

    def translate_entry(self, entry: dict) -> dict:
        new_entry = dict(entry)
        original_name = entry.get("name", "")
        translated_name = self.translate_name(original_name)
        
        new_entry["name"] = translated_name
        
        # Try to find in PDF cache
        clean_name = translated_name.lower().strip()
        # Remove dots/circles for lookup
        clean_name = re.sub(r'^[○●•·\s]+', '', clean_name)
        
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
            
            # Safe print for console
            # safe_orig = original_name.replace('●', '').replace('○', '').strip()
            # safe_trans = translated_name.replace('●', '').replace('○', '').strip()
            # print(f"      [PDF MATCH] {safe_orig} -> {safe_trans}", flush=True)
        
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
            safe_orig = original_name.replace('●', '').replace('○', '').strip()
            safe_trans = translated_name.replace('●', '').replace('○', '').strip()
            print(f"      [ARGOS FALLBACK] {safe_orig} -> {safe_trans}        ", end='\r')
            
        return new_entry

def main():
    # Workaround for imports when running from tools/translation
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    
    # 1. Create backup of current Portuguese packs before starting
    create_backup(OUT_DIR, BACKUP_DIR)
    
    pipeline = TranslationPipeline()
    pipeline.prepare_pdf()
    pipeline.process_all_packs()
    print("\n\n[OK] Processo de tradução concluído com sucesso!")

if __name__ == "__main__":
    main()
