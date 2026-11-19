"""Install the two bundled Seneca typefaces and the shared application theme."""

from pathlib import Path

from PySide6.QtGui import QColor, QFont, QFontDatabase, QPalette

from . import tokens
from .style import stylesheet


def apply_typography(app):
    root = Path(__file__).resolve().parents[1] / 'assets' / 'fonts'
    for filename in ('AtkinsonHyperlegibleNext.ttf', 'Oxanium.ttf'):
        QFontDatabase.addApplicationFont(str(root / filename))
    app.setProperty('senecaBodyFont', tokens.BODY_FONT)
    app.setProperty('senecaButtonFont', tokens.BODY_FONT)
    app.setProperty('senecaDisplayFont', tokens.DISPLAY_FONT)
    app.setStyle('Fusion')
    palette = QPalette()
    colors = {
        'Window': tokens.IVORY, 'Base': tokens.PAPER, 'AlternateBase': tokens.WASH,
        'Text': tokens.INK, 'WindowText': tokens.INK, 'ButtonText': tokens.INK,
        'Button': tokens.PAPER, 'Highlight': tokens.TEAL_WASH,
        'HighlightedText': tokens.INK, 'ToolTipBase': tokens.PAPER,
        'ToolTipText': tokens.INK, 'PlaceholderText': tokens.MUTED,
        'Link': tokens.TEAL, 'LinkVisited': '#695684',
    }
    for name, color in colors.items():
        palette.setColor(getattr(QPalette.ColorRole, name), QColor(color))
    for role in (QPalette.ColorRole.Text, QPalette.ColorRole.ButtonText, QPalette.ColorRole.WindowText):
        palette.setColor(QPalette.ColorGroup.Disabled, role, QColor(tokens.MUTED))
    app.setPalette(palette)
    apply_scale(app, 100)


def apply_scale(app, percent):
    percent = max(100, min(150, int(percent)))
    ratio = percent / 100
    app.setProperty('senecaScale', percent)
    font = QFont(tokens.BODY_FONT)
    font.setPixelSize(round(tokens.BODY * ratio))
    app.setFont(font)
    app.setStyleSheet(stylesheet(ratio))


def diagram_font(size, *, bold=False):
    font = QFont(tokens.BODY_FONT)
    font.setPixelSize(size)
    font.setBold(bold)
    return font
