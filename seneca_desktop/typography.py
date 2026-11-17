"""Bundled display lettering with a readable font for long text."""
from pathlib import Path
from PySide6.QtGui import QFont, QFontDatabase


def apply_typography(app):
    app.setStyle('Fusion')
    root = Path(__file__).resolve().parent / 'assets' / 'fonts'
    def register(name, fallback):
        font_id = QFontDatabase.addApplicationFont(str(root / name))
        families = QFontDatabase.applicationFontFamilies(font_id) if font_id >= 0 else []
        return families[0] if families else fallback
    buttons=register('Oxanium.ttf', 'Segoe UI')
    app.setProperty('senecaButtonFont',buttons)
    for name in ['Minecraft-Bold.otf', 'Minecraft-Italic.otf', 'Minecraft-BoldItalic.otf']:
        register(name, 'Segoe UI')
    body = register('Minecraft-Regular.otf', 'Oxanium')
    display = register('Roguepunk.ttf', body)
    app.setProperty('senecaDisplayFont', display)
    app.setProperty('senecaBodyFont', body)
    font = QFont(body, 10)
    font.setWeight(QFont.Weight.Normal)
    app.setFont(font)
    # Only headings, buttons and section names use display lettering; user text,
    # URLs and permission explanations retain the full readable body character set.
    app.setStyleSheet('QPushButton,QToolButton {font-family:"'+buttons+'";font-size:14px;font-weight:500;} QGroupBox::title {font-family:"'+buttons+'";font-weight:600;}')
