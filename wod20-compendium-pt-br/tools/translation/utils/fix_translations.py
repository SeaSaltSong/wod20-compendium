"""
fix_translations.py

Rotina para auditar os arquivos na pasta pt-br.
Se detectar que o conteúdo ainda está em inglês (usando `langdetect`),
ele força a tradução pelo Argos + Glossário para corrigir os arquivos.
"""

import json
import re
import sys
import os
from langdetect import detect, DetectorFactory

# Garantir consistência nas detecções curtas
DetectorFactory.seed = 0

# ─── Paths ───────────────────────────────────────────────────────────────────
TARGET_DIR = "wod20-compendium-pt-br/packs"

# ─── Glossário ───────────────────────────────────────────────────────────────
TERMINOLOGY = {
    "Strength": "Força", "Dexterity": "Destreza", "Stamina": "Vigor",
    "Charisma": "Carisma", "Manipulation": "Manipulação", "Appearance": "Aparência",
    "Perception": "Percepção", "Intelligence": "Inteligência", "Wits": "Raciocínio",
    "Athletics": "Atletismo", "Awareness": "Prontidão", "Brawl": "Briga",
    "Empathy": "Empatia", "Expression": "Expressão", "Intimidation": "Intimidação",
    "Leadership": "Liderança", "Streetwise": "Manha", "Subterfuge": "Subterfúgio",
    "Alertness": "Prontidão",
    "Animal Ken": "Empatia com Animais", "Crafts": "Ofícios", "Drive": "Condução",
    "Etiquette": "Etiqueta", "Firearms": "Armas de Fogo", "Melee": "Armas Brancas",
    "Larceny": "Ladinagem", "Performance": "Performance", "Stealth": "Furtividade",
    "Survival": "Sobrevivência",
    "Academics": "Acadêmicos", "Computer": "Computação", "Finance": "Finanças",
    "Investigation": "Investigação", "Law": "Direito", "Medicine": "Medicina",
    "Occult": "Ocultismo", "Politics": "Política", "Science": "Ciências",
    "Technology": "Tecnologia",
    "Animalism": "Animalismo", "Auspex": "Auspex", "Celerity": "Celeridade",
    "Dominate": "Dominação", "Fortitude": "Fortitude", "Necromancy": "Necromancia",
    "Obfuscate": "Ofuscação", "Obtenebration": "Obtenebração", "Potence": "Potência",
    "Presence": "Presença", "Protean": "Proteirismo", "Quietus": "Quietus",
    "Serpentis": "Serpentis", "Thaumaturgy": "Taumaturgia", "Vicissitude": "Vicissitude",
    "Dementation": "Demência", "Chimerstry": "Quimerismo", "Mytherceria": "Mistécia",
    "Obeah": "Obeah", "Temporis": "Temporis", "Thanatosis": "Tanatose",
    "Valeren": "Valeren", "Visceratika": "Visceratika", "Melpominee": "Melpominee",
    "Bardo": "Bardo", "Sanguinus": "Sanguinus", "Spiritus": "Spiritus",
    "Daimoinon": "Daimoinon",
    "Willpower": "Força de Vontade", "Humanity": "Humanidade",
    "Conscience": "Consciência", "Self-Control": "Autocontrole", "Courage": "Coragem",
    "Conviction": "Convicção", "Instinct": "Instinto", "Merit": "Qualidade",
    "Flaw": "Defeito", "Background": "Antecedente", "Road": "Trilha",
    "Path": "Trilha", "Discipline": "Disciplina", "Ritual": "Ritual",
    "Power": "Poder", "Blood Pool": "Reserva de Sangue",
    "Blood Point": "Ponto de Sangue", "Aggravated": "Agravado", "Lethal": "Letal",
    "Bashing": "Contusão", "Health": "Vitalidade", "Experience": "Experiência",
    "Soak": "Absorção", "Difficulty": "Dificuldade", "Successes": "Sucessos",
    "Failure": "Falha", "Botch": "Falha Crítica", "Frenzy": "Frenesi",
    "Torpor": "Torpor", "Final Death": "Morte Final", "Sire": "Senhor",
    "Childe": "Cria", "Kindred": "Kindred", "Cainite": "Cainita",
    "Masquerade": "Máscara", "Camarilla": "Camarilla", "Sabbat": "Sabá",
    "Anarch": "Anarquista", "Elysium": "Elysium", "Prince": "Príncipe",
    "Sheriff": "Xerife", "Primogen": "Primogênito"
}

# ─── Inicialização Argos ─────────────────────────────────────────────────────
_translator = None

def init_argos():
    global _translator
    if _translator is not None:
        return _translator is not False
    try:
        import argostranslate.translate
        _translator = argostranslate.translate.translate
        return True
    except:
        _translator = False
        return False

def argos_translate(text: str) -> str:
    if not text or not str(text).strip(): return text
    if not init_argos(): return text
    try:
        import argostranslate.translate
        return argostranslate.translate.translate(text, "en", "pt")
    except:
        return text

def apply_terminology(text: str) -> str:
    if not text: return text
    for eng, pt in sorted(TERMINOLOGY.items(), key=lambda x: -len(x[0])):
        text = re.sub(r'\b' + re.escape(eng) + r'\b', pt, text, flags=re.IGNORECASE)
    return text

def translate_text(text: str) -> str:
    return apply_terminology(argos_translate(text))

def translate_name(name: str) -> str:
    return apply_terminology(name)


# ─── Detecção de Idioma ──────────────────────────────────────────────────────
# Strip tags html rápidas para o langdetect não achar que é "en" por causa de "class/div/p"
def strip_html(html: str) -> str:
    return re.sub(r'<[^>]+>', ' ', html).strip()

def needs_translation(entry: dict) -> bool:
    """Retorna True se o item aparenta estar em inglês."""
    sys_data = entry.get("system", {})
    desc = strip_html(sys_data.get("description", ""))
    
    # Se a descrição tiver um tamanho considerável
    if len(desc) > 30:
        try:
            lang = detect(desc)
            if lang in ['en', 'de', 'fr', 'it']: # frequentemente en
                return True
            return False
        except:
            return False
            
    # Fallback se for curtinho: tentar chegar o 'details'
    det = strip_html(sys_data.get("details", ""))
    if len(det) > 30:
        try:
            if detect(det) == 'en': return True
        except:
            pass
            
    return False

# ─── Main ────────────────────────────────────────────────────────────────────
def main():
    print("=" * 60)
    print("  Auditoria de Tradução: Identificando falso-positivos")
    print("=" * 60)

    db_files = []
    for root, dirs, files in os.walk(TARGET_DIR):
        for f in files:
            if f.endswith(".db"):
                db_files.append(os.path.join(root, f))
                
    init_argos()

    global_translated = 0

    for path in db_files:
        print(f"\n→ Analisando: {os.path.relpath(path, TARGET_DIR)}")
        
        lines = []
        translated_in_file = 0
        needs_write = False
        
        with open(path, "r", encoding="utf-8") as f:
            for i, line in enumerate(f):
                line = line.strip()
                if not line: continue
                
                try:
                    obj = json.loads(line)
                    # Verifica se o texto longo ainda é inglês
                    if needs_translation(obj):
                        # Force translation
                        if "name" in obj:
                            obj["name"] = translate_name(obj["name"])
                        
                        sys_data = obj.get("system", {})
                        for field in ("description", "details", "summary", "biography", "notes"):
                            if sys_data.get(field):
                                sys_data[field] = translate_text(sys_data[field])
                                
                        if "parentid" in sys_data:
                            sys_data["parentid"] = translate_name(sys_data["parentid"])
                            
                        lines.append(json.dumps(obj, ensure_ascii=False) + "\n")
                        translated_in_file += 1
                        needs_write = True
                        
                        # Mostra o status dinâmico
                        print(f"      [{translated_in_file}] Detectado Inglês. Traduzindo: {obj.get('name')}...", end='\r')
                    else:
                        lines.append(line + "\n")
                except json.JSONDecodeError:
                    lines.append(line + "\n")
                    
        # Só reescreve se modificou de fato algo
        if needs_write:
            print(f"      ✓ {translated_in_file} itens em inglês foram traduzidos! Salvando...")
            out_tmp = path + ".tmp"
            with open(out_tmp, "w", encoding="utf-8") as f_out:
                for out_line in lines:
                    f_out.write(out_line)
            os.replace(out_tmp, path)
            global_translated += translated_in_file
        else:
            print("      ✓ Arquivo 100% em português. Nenhuma alteração necessária.")

    print(f"\n✅ Concluído! {global_translated} itens que estavam escondidos em inglês foram corrigidos.")


if __name__ == "__main__":
    main()
