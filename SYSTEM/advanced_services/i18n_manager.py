import json
from pathlib import Path
from AUDIT.logger import log

class I18nManager:
    """
    Internationalization (i18n) System
    - Load translation files
    - Translate strings
    """
    _translations = {}
    _current_lang = "en_US"
    
    @classmethod
    def load_language(cls, lang_code):
        """Load translation file"""
        # Path: I18N/vi_VN.json
        root = Path(__file__).parent.parent.parent.parent / "I18N"
        filepath = root / f"{lang_code}.json"
        
        if filepath.exists():
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    cls._translations = json.load(f)
                cls._current_lang = lang_code
                log(f"Loaded language: {lang_code}", 'INFO', 'I18N')
            except Exception as e:
                log(f"Failed to load language {lang_code}: {e}", 'ERROR', 'I18N')
        else:
            log(f"Language file not found: {lang_code}", 'WARNING', 'I18N')

    @classmethod
    def translate(cls, text):
        """Translate text"""
        return cls._translations.get(text, text)

# Global helper
def _(text):
    return I18nManager.translate(text)
