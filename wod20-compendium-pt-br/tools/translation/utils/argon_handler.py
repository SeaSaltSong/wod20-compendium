import re

_translator = None

def init_argos():
    """Initializes Argos Translate only when needed."""
    global _translator
    if _translator is not None:
        return _translator is not False
    try:
        import argostranslate.package
        import argostranslate.translate
        
        FROM, TO = "en", "pt"
        installed = argostranslate.translate.get_installed_languages()
        src_lang = next((l for l in installed if hasattr(l, 'code') and l.code == FROM), None)
        
        if src_lang:
            tgt_lang = next((l for l in src_lang.translations_to if hasattr(l, 'code') and l.code == TO), None)
            if tgt_lang:
                _translator = argostranslate.translate.translate
                return True
        
        # If not installed, try to download/install (requires internet)
        print(f"Instalando pacotes de tradução Argos ({FROM} -> {TO})...")
        argostranslate.package.update_package_index()
        available = argostranslate.package.get_available_packages()
        pkg = next((p for p in available if p.from_code == FROM and p.to_code == TO), None)
        if not pkg:
            _translator = False
            return False
        
        argostranslate.package.install_from_path(pkg.download())
        _translator = argostranslate.translate.translate
        return True
    except Exception as e:
        print(f"Erro ao inicializar Argos: {e}")
        _translator = False
        return False

def translate_text(text: str) -> str:
    """Translates text from English to Portuguese using Argos."""
    if not text or not isinstance(text, str) or not text.strip():
        return text
    
    if _translator is None:
        if not init_argos():
            return text
            
    if not _translator:
        return text

    try:
        import argostranslate.translate
        # Clean HTML slightly or handle blocks? Argos usually handles basic HTML
        return argostranslate.translate.translate(text, "en", "pt")
    except Exception as e:
        print(f"Erro na tradução: {e}")
        return text

def apply_terminology(text: str, terminology: dict) -> str:
    """Applies terminology replacements using regex."""
    if not text or not isinstance(text, str):
        return text
    
    # Flatten the nested dictionary for faster lookup
    flat_terms = {}
    for category in terminology.values():
        if isinstance(category, dict):
            flat_terms.update(category)
            
    # Sort by length descending to match longer phrases first
    sorted_terms = sorted(flat_terms.items(), key=lambda x: -len(x[0]))
    
    for eng, pt in sorted_terms:
        # Match whole word only, case insensitive
        pattern = r'\b' + re.escape(eng) + r'\b'
        text = re.sub(pattern, pt, text, flags=re.IGNORECASE)
    
    return text
