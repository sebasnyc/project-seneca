"""Bundled display lettering with a readable font for long text."""
from pathlib import Path
from PySide6.QtGui import QColor, QFont, QFontDatabase, QPalette


def apply_typography(app):
    app.setStyle('Fusion')
    palette=QPalette()
    for role,value in {
        'Window':'#f1eee5','Base':'#fffdf6','AlternateBase':'#eee9db','Text':'#282923',
        'WindowText':'#282923','Button':'#fcfaf4','ButtonText':'#282923',
        'BrightText':'#ffffff','Highlight':'#d7c89f','HighlightedText':'#26281f',
        'ToolTipBase':'#fcfaf4','ToolTipText':'#282923','PlaceholderText':'#6f6a5e',
        'Link':'#215c57','LinkVisited':'#695684','Mid':'#b5ab96','Shadow':'#463f31',
    }.items():
        palette.setColor(getattr(QPalette.ColorRole,role),QColor(value))
    for role in (QPalette.ColorRole.Text,QPalette.ColorRole.ButtonText,QPalette.ColorRole.WindowText):
        palette.setColor(QPalette.ColorGroup.Disabled,role,QColor('#706b5e'))
    app.setPalette(palette)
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
