import json
import os
import difflib
import random
import string

DB_PATH = r"wod20-compendium-pt-br\packs\V20-Compendium.db"
JSON_BGS = r"wod20-compendium-pt-br\tools\translation\data\v20_backgrounds.json"

def gen_id():
    return "".join(random.choices(string.ascii_letters + string.digits, k=16))

def insert_and_update():
    with open(JSON_BGS, 'r', encoding='utf-8') as f:
        book_bgs = json.load(f)

    db_items = []
    with open(DB_PATH, 'r', encoding='utf-8') as f:
        db_items = [json.loads(line) for line in f if line.strip()]

    # Filtra os antecedentes já existentes no DB
    db_bg_names = [i['name'] for i in db_items if i.get('system', {}).get('type') == 'wod.types.background']

    # Busca a pasta padrão para injetarmos novos
    default_folder = ""
    for i in db_items:
        if i.get('system', {}).get('type') == 'wod.types.background' and i.get('folder'):
            default_folder = i['folder']
            break

    updated_count = 0
    inserted_count = 0

    for bg_name, bg_data in book_bgs.items():
        desc = f"<p>{bg_data.get('description', '')}</p>"
        
        # Matcher aproximado para prevenir criar "Lacaio" se "Lacaios" / "Retainers" existe
        # (O Foundry de V20 tem "Retainers" ou "Lacaio" ou o nome original modificado pelo Argos)
        matched_db_name = None
        
        # Dicionario manual pra evitar problema de translation do Argos
        hard_mappings = {
            "Aliados": "Allies",
            "Identidade Alternativa": "Alternate Identity",
            "Contatos": "Contacts",
            "Domínio": "Domain",
            "Fama": "Fame",
            "Geração": "Generation",
            "Rebanho": "Herd",
            "Influência": "Influence",
            "Mentor": "Mentor",
            "Recursos": "Resources",
            "Lacaios": "Retainers",
            "Rituais": "Rituals",
            "Status": "Status"
        }
        
        # Procura nome exato ou hard_mapping
        for idx, item in enumerate(db_items):
            if item.get('system', {}).get('type') == 'wod.types.background':
                n = item['name'].lower()
                argos_name = hard_mappings.get(bg_name, "xxx").lower()
                
                if bg_name.lower() in n or argos_name in n or n in bg_name.lower():
                    matched_db_name = item['name']
                    # UPDATE!
                    db_items[idx]['system']['description'] = desc
                    db_items[idx]['name'] = bg_name # Forca o nome oficial pt-br
                    updated_count += 1
                    break
        
        if not matched_db_name:
            # INSERT: Cria um novo registro totalmente apto para o Foundry
            new_item = {
                "folder": default_folder,
                "name": bg_name,
                "type": "Feature",
                "img": "systems/worldofdarkness/assets/img/items/feature.svg",
                "system": {
                    "iscreated": True,
                    "isactive": False,
                    "isvisible": True,
                    "version": "1.5.0",
                    "parentid": "",
                    "description": desc,
                    "details": "",
                    "type": "wod.types.background",
                    "level": "",
                    "value": 0,
                    "max": 5
                },
                "effects": [],
                "flags": {},
                "_stats": {
                    "systemId": "worldofdarkness",
                    "systemVersion": "3.3.4"
                },
                "_id": gen_id(),
                "sort": 150000,
                "ownership": {"default": 0}
            }
            db_items.append(new_item)
            inserted_count += 1

    # Save
    with open(DB_PATH, 'w', encoding='utf-8') as f:
        for it in db_items:
            f.write(json.dumps(it, ensure_ascii=False) + '\n')
            
    print(f"✅ Antecedentes: {updated_count} atualizados / {inserted_count} novos registros nativos criados.")

if __name__ == '__main__':
    insert_and_update()
