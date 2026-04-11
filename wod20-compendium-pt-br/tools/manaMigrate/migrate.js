const fs = require('fs');
const path = require('path');

/**
 * Migration Config
 */
const CONFIG = {
    folders: {
        'Disciplines': 'Disciplinas',
        'Merits': 'Qualidades',
        'Flaws': 'Defeitos',
        'Powers': 'Poderes',
        'Rituals': 'Rituais',
        'Backgrounds': 'Antecedentes',
        'Virtues': 'Virtudes',
        'Secondary Paths': 'Trilhas Secundárias',
        'Necromancy': 'Necromancia',
        'Thaumaturgy': 'Taumaturgia',
        'Features': 'Características',
        'Item': 'Item',
        'Actors': 'Atores',
        'Attributes': 'Atributos',
        'Abilities': 'Habilidades',
        'Talents': 'Talentos',
        'Skills': 'Perícias',
        'Knowledges': 'Conhecimentos'
    }
};

/**
 * Reads an NEDB (.db) file into a Map by _id
 */
function readDbFile(filePath) {
    if (!fs.existsSync(filePath)) return new Map();
    const content = fs.readFileSync(filePath, 'utf-8');
    const items = new Map();
    content.split('\n').forEach(line => {
        if (!line.trim()) return;
        try {
            const item = JSON.parse(line);
            if (item._id) {
                items.set(item._id, item);
            }
        } catch (e) {
            console.error(`Error parsing line in ${filePath}:`, e.message);
        }
    });
    return items;
}

/**
 * Migrates a specific pack
 */
function migratePack(jsonPath, dbPath, outputPath) {
    console.log(`\n Migrating: ${path.basename(jsonPath)}`);
    console.log(` Using DB: ${path.basename(dbPath)}`);

    if (!fs.existsSync(jsonPath)) {
        console.error(`Error: JSON template not found at ${jsonPath}`);
        return;
    }

    const template = JSON.parse(fs.readFileSync(jsonPath, 'utf-8'));
    const translations = readDbFile(dbPath);

    console.log(` - Template items: ${template.items.length}`);
    console.log(` - DB items: ${translations.size}`);

    let translatedCount = 0;
    let fallbackCount = 0;

    // 1. Merge Items
    const mergedItems = template.items.map(item => {
        const translation = translations.get(item._id);
        if (translation) {
            translatedCount++;
            // Preserve the folder from the template if it exists, otherwise keep DB folder
            const finalFolder = item.folder || translation.folder;
            return { ...translation, folder: finalFolder };
        } else {
            fallbackCount++;
            return item; // Keep English version from Hotfix
        }
    });

    // 2. Translate Folder Names (optional but helpful)
    if (template.folders) {
        template.folders.forEach(folder => {
            if (CONFIG.folders[folder.name]) {
                folder.name = CONFIG.folders[folder.name];
            }
        });
    }

    // 3. Update template
    template.items = mergedItems;

    // 4. Save
    fs.writeFileSync(outputPath, JSON.stringify(template, null, 2), 'utf-8');
    
    console.log(` Done!`);
    console.log(` - Translated: ${translatedCount}`);
    console.log(` - Kept English: ${fallbackCount}`);
    console.log(` - Output: ${outputPath}`);
}

// Main execution
const BASE_PATH = 'c:/Users/mukas/.gemini/antigravity/scratch/wod20-compendium';
const HOTFIX_PATH = path.join(BASE_PATH, 'wod20-compendium-pt-br/Hotfix');
const PT_BR_PACKS = path.join(BASE_PATH, 'wod20-compendium-pt-br/packs');
const ROOT_PACKS = path.join(BASE_PATH, 'packs');
const OUTPUT_PATH = path.join(__dirname, 'output');

const TASKS = [
    {
        name: 'V20-Compendium',
        json: 'V20-Compendium.json',
        db: path.join(PT_BR_PACKS, 'V20-Compendium.db')
    },
    {
        name: 'C20-Compendium',
        json: 'C20-Compendium.json',
        db: path.join(ROOT_PACKS, 'C20-Compendium.db') // Falls back to English if no PT found
    },
    {
        name: 'WoD20-Actors',
        json: 'WoD20-Actors.json',
        db: path.join(ROOT_PACKS, 'WoD20-Actors.db')
    }
];

TASKS.forEach(task => {
    const jsonFile = path.join(HOTFIX_PATH, task.json);
    const dbFile = task.db;
    const outputFile = path.join(OUTPUT_PATH, task.json);
    
    migratePack(jsonFile, dbFile, outputFile);
});
