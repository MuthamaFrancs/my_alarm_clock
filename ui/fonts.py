import os
from PyQt6.QtGui import QFontDatabase
from config import FONT_FILE

def get_app_font_family() -> str:
    if os.path.exists(FONT_FILE):
        font_id = QFontDatabase.addApplicationFont(FONT_FILE)
        loaded_families = QFontDatabase.applicationFontFamilies(font_id)
        if loaded_families:
            return loaded_families[0]
    return "Comic Sans MS"
