import os
import json
import re
from utils.db_handler import load_db

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODULE_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", ".."))
PROJECT_DIR = os.path.abspath(os.path.join(MODULE_DIR, ".."))

SRC_DIR = os.path.join(PROJECT_DIR, "packs")
OUT_DIR = os.path.join(MODULE_DIR, "packs")
TERMINOLOGY_PATH = os.path.join(BASE_DIR, "data", "terminology.json")
SYSTEM_TRANS_PATH = os.path.join(BASE_DIR, "data", "system_translations.json")
OUTPUT_PATH = os.path.join(BASE_DIR, "data", "pending_translations.json")

def load_terminologies():
    known_keys = set()
    for path in [TERMINOLOGY_PATH, SYSTEM_TRANS_PATH]:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if "name" in data:
                    known_keys.update(data["name"].keys())
                # also get generic exact matches if any
                for v in data.values():
                    if isinstance(v, dict):
                        known_keys.update(v.keys())
    return known_keys

def get_base_name(name: str) -> str:
    original = name
    name = name.replace("●", "").strip()
    
    # Strip common merit/flaw strings for cleaner matching just to check
    name = re.sub(r'\s*\([0-9-]+\s*pt\.?\s*(Merit|Flaw)\)', '', name, flags=re.IGNORECASE)
    name = name.strip()
    return name

def main():
    if not os.path.exists(SRC_DIR):
        print(f"Erro: Pasta fonte não encontrada em {SRC_DIR}")
        return

    known_keys = load_terminologies()
    pending = {}

    # Read from original English packs
    for file in os.listdir(SRC_DIR):
        if not file.endswith('.db'): continue
        
        src_path = os.path.join(SRC_DIR, file)
        entries = load_db(src_path)
        
        for entry in entries.values():
            name = entry.get("name", "")
            base_name = get_base_name(name)
            
            # Se o base_name for válido e não estiver nas nossas chaves conhecidas
            # E também se o próprio "name" com pontinhos não estiver (só pra garantir)
            if len(base_name) > 2 and base_name not in known_keys and name not in known_keys:
                # Opcional: tentar checar se não é só caracteres especiais
                if not pending.get(base_name):
                     pending[base_name] = ""

    # Sort alphabetically
    sorted_pending = {k: v for k, v in sorted(pending.items())}

    # Generate JSON
    with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
        json.dump({"name": sorted_pending}, f, indent=4, ensure_ascii=False)

    print(f"[OK] Sucesso! Arquivo 'pending_translations.json' gerado na pasta data/.")
    print(f"Total de termos não mapeados encontrados: {len(sorted_pending)}")

if __name__ == "__main__":
    main()
