import fitz
import re
import os
import json

class PDFExtractor:
    def __init__(self, pdf_path):
        self.pdf_path = pdf_path
        self.doc = None
        if os.path.exists(pdf_path):
            self.doc = fitz.open(pdf_path)
            
    def extract_sections(self, sections_config):
        """
        Extracts content based on the translation_config sections.
        Returns a dictionary mapping (translated) names to their content.
        """
        if not self.doc:
            return {}

        extracted_data = {}
        
        for section_key, config in sections_config.items():
            start = config.get("start_page", 1) - 1 # PDF index starts at 0
            end = config.get("end_page", start + 1)
            
            # Ensure boundaries
            start = max(0, start)
            end = min(len(self.doc), end)
            
            print(f"  - Lendo seção '{section_key}' (Páginas {start+1} a {end})...")
            
            section_content = self._parse_range(start, end)
            extracted_data.update(section_content)
            
        return extracted_data

    def _parse_range(self, start_idx, end_idx):
        """Internal logic to extract named blocks, descriptions and systems."""
        results = {}
        current_item = None
        buffer_desc = []
        buffer_sys = []
        in_system = False
        
        # Possible markers for power names
        markers = r'[•○·\uf0b7\u2022]'
        
        for pg_num in range(start_idx, end_idx):
            page = self.doc[pg_num]
            blocks = page.get_text("blocks")
            
            for b in blocks:
                text = b[4].strip()
                if not text: continue
                
                # Cleanup headers/footers
                if "VAMPIRO: A MÁSCARA" in text or "EDIÇÃO DE 20º ANIVERSÁRIO" in text:
                    continue
                
                # Detect Title (Power, Background, etc.)
                # 1. Powers usually have bullets
                power_match = re.search(f'^({markers}+)\\s*([A-Za-zÀ-Ÿà-ÿ\\s\\-\\(\\)]+)', text)
                
                # 2. Backgrounds or other headers might be plain uppercase or distinct
                bg_match = False
                if not power_match:
                    # Generic header: short ( < 40 chars), mostly letters, might be uppercase
                    if 3 < len(text) < 45 and not any(c in text for c in "0123456789"):
                        # If it looks like a header (first line is the header)
                        lines = text.split('\n')
                        header_candidate = lines[0].strip()
                        if len(header_candidate) < 40:
                            bg_match = True
                            text_body = "\n".join(lines[1:])
                
                if power_match or bg_match:
                    # Save previous item
                    self._save_item(results, current_item, buffer_desc, buffer_sys)
                    
                    if power_match:
                        current_item = power_match.group(2).strip()
                        text_body = text.split('\n', 1)[1] if '\n' in text else ""
                    else:
                        current_item = lines[0].strip()
                        
                    buffer_desc = []
                    buffer_sys = []
                    in_system = False
                    
                    if text_body:
                        self._process_text_body(text_body, buffer_desc, buffer_sys, in_system)
                    continue

                if current_item:
                    # Check for "Sistema" marker
                    sys_match = re.search(r'^(?:Sistema|System):\s*(.*)', text, re.IGNORECASE | re.DOTALL)
                    if sys_match:
                        in_system = True
                        t = sys_match.group(1).strip()
                        if t: buffer_sys.append(t)
                        continue
                        
                    if in_system:
                        buffer_sys.append(text)
                    else:
                        buffer_desc.append(text)

        # Save last
        self._save_item(results, current_item, buffer_desc, buffer_sys)
        return results

    def _process_text_body(self, text, buffer_desc, buffer_sys, in_system):
        sys_match = re.search(r'(?:Sistema|System):\s*(.*)', text, re.IGNORECASE | re.DOTALL)
        if sys_match:
            # Split before system
            parts = re.split(r'(?:Sistema|System):', text, flags=re.IGNORECASE)
            if parts[0].strip():
                buffer_desc.append(parts[0].strip())
            if sys_match.group(1).strip():
                buffer_sys.append(sys_match.group(1).strip())
        else:
            buffer_desc.append(text)

    def _save_item(self, results, name, buffer_desc, buffer_sys):
        if name and (buffer_desc or buffer_sys):
            desc = " ".join([b.replace('\n', ' ').strip() for b in buffer_desc if b.strip()])
            sys_text = " ".join([b.replace('\n', ' ').strip() for b in buffer_sys if b.strip()])
            
            # Final cleanup
            desc = re.sub(r'\s+', ' ', desc)
            sys_text = re.sub(r'\s+', ' ', sys_text)
            
            # Format as HTML? Let's stick to clean text with simple breaks for now
            # as requested in the plan discussion
            results[name.lower()] = {
                "description": desc,
                "system": sys_text
            }
