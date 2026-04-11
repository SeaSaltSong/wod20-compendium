import json
import re

db_files = [
    'packs/V20-Compendium.db',
    'packs/C20-Compendium.db', 
    'packs/W20-Compendium.db',
    'packs/WoD20-Actors.db'
]

names = set()

for db in db_files:
    try:
        with open(db, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    data = json.loads(line)
                    if 'name' in data:
                        names.add(data['name'])
                except json.JSONDecodeError:
                    pass
    except Exception as e:
        print(f'Error reading {db}: {e}')

print(f'Total unique names extracted: {len(names)}')

# Let\'s pick a sample of names that appear to be in English (don\'t have diacritics generally)
# Also consider words like "of", "the", "and", "Shadows", "Blood"
english_indicators = [' of ', ' the ', ' and ', 'to ', 'Blood', 'Shadow', 'Death', 'Mind', 'Form', 'Bite', 'Sense', 'Claw', 'Night']
english_names = []
for n in names:
    if not re.search(r'[ãõáéíóúçêâ]', n, re.IGNORECASE):
        if any(word.lower() in n.lower() for word in [' of ', ' the ', ' and ', 'to ', 'blood', 'shadow', 'death', 'mind', 'form', 'bite', 'sense', 'claw', 'night']):
            english_names.append(n)
        elif 'pt.' in n.lower() or 'flaw)' in n.lower() or 'merit)' in n.lower():
            english_names.append(n)
            
print(f'Potential English string count: {len(english_names)}')
with open('english_names_found.json', 'w', encoding='utf-8') as f:
    json.dump(list(english_names), f, indent=4, ensure_ascii=False)
