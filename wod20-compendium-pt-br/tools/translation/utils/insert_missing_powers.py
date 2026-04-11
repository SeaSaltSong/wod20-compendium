import json
import os
import difflib
import random
import string
import re

DB_PATH = r"wod20-compendium-pt-br\packs\V20-Compendium.db"
JSON_BGS = r"wod20-compendium-pt-br\tools\translation\data\v20_powers_detailed.json"

def gen_id():
    return "".join(random.choices(string.ascii_letters + string.digits, k=16))

def get_folder_for_power(db_items):
    for i in db_items:
        if i.get('system', {}).get('type') == 'wod.types.disciplinepower' and i.get('folder'):
            return i['folder']
    return ""

def insert_and_update():
    with open(JSON_BGS, 'r', encoding='utf-8') as f:
        book_powers = json.load(f)

    with open(DB_PATH, 'r', encoding='utf-8') as f:
        db_items = [json.loads(line) for line in f if line.strip()]

    default_folder = get_folder_for_power(db_items)
    print(f"Folder raiz detectado: {default_folder}")

    # Lista de poderes do DB
    db_power_dict = {}
    for idx, item in enumerate(db_items):
        t = item.get('system', {}).get('type')
        if t in ['wod.types.disciplinepower', 'wod.types.disciplinepathpower']:
            clean_name = re.sub(r'^[○●\s]+', '', item['name']).strip().lower()
            # As vezes tem parentese
            clean_name = re.sub(r'\(.*?\)', '', clean_name).strip()
            db_power_dict[clean_name] = idx

    updated_count = 0
    inserted_count = 0

    known_db_names = list(db_power_dict.keys())

    for p_name, p_data in book_powers.items():
        desc = f"<p>{p_data.get('description', '')}</p>"
        syst = f"<p>{p_data.get('system', '')}</p>"
        ref = f"V20 {p_data.get('page', '')}"
        level = p_data.get('level', '')
        parent = p_data.get('parentid', '').title()
        
        # Limpar o p_name tambem pra busca
        clean_p_name = re.sub(r'\(.*?\)', '', p_name).strip().lower()
        
        matched_idx = None
        
        # Match direto
        if clean_p_name in db_power_dict:
            matched_idx = db_power_dict[clean_p_name]
        else:
            # Fuzzy match
            matches = difflib.get_close_matches(clean_p_name, known_db_names, n=1, cutoff=0.75)
            if matches:
                matched_idx = db_power_dict[matches[0]]

        if matched_idx is not None:
            # UPDATE
            # Se for nulo ou invalido, ignoramos (já foi tratado no if acima com None)
            it = db_items[matched_idx]
            it['system']['description'] = desc
            it['system']['details'] = syst
            it['system']['reference'] = ref
            
            # Formatar o nome mantendo as bolinhas do foundry se ja tinha, 
            # ou colocando as nativas, mas não vamos ferir o name completo pra nao quebrar referencial.
            # Apenas garantimos a tag
            
            updated_count += 1
        else:
            # INSERT
            bullet_prefix = "●" * int(level) + " " if level and level.isdigit() else ""
            visual_name = f"{bullet_prefix}{p_name}"
            if parent:
                visual_name += f" ({parent})"
            
            new_item = {
                "folder": default_folder,
                "name": visual_name,
                "type": "Power",
                "img": "systems/worldofdarkness/assets/img/items/power_vampire.svg",
                "system": {
                    "iscreated": True,
                    "isactive": False,
                    "isvisible": True,
                    "version": "1.5.0",
                    "parentid": parent,
                    "reference": ref,
                    "description": desc,
                    "details": syst,
                    "type": "wod.types.disciplinepower",
                    "level": str(level),
                    "value": 0,
                    "max": 5,
                    "category": "",
                    "isrollable": True,
                    "game": "vampire"
                },
                "effects": [],
                "flags": {},
                "_stats": {
                    "systemId": "worldofdarkness",
                    "systemVersion": "3.3.4"
                },
                "_id": gen_id(),
                "sort": 160000,
                "ownership": {"default": 0}
            }
            db_items.append(new_item)
            inserted_count += 1

    # Salva
    with open(DB_PATH, 'w', encoding='utf-8') as f:
        for it in db_items:
            f.write(json.dumps(it, ensure_ascii=False) + '\n')
            
    print(f"Sucesso. Poderes: {updated_count} atualizados / {inserted_count} novos registros nativos criados.")

if __name__ == '__main__':
    insert_and_update()
