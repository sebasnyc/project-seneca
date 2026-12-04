"""Shared Qt styles for every native Seneca surface, built from the active theme."""
import re
import tempfile
from pathlib import Path

from . import themes, tokens

STYLE = '''
QWidget {font-family:"$BODY_FONT";}
QDialog, QWidget#settingsContent {background:$IVORY;color:$INK;}
QLabel,QCheckBox,QGroupBox,QRadioButton {color:$INK;font-size:$BODYpx;font-weight:400;}
QLabel[role="muted"] {color:$MUTED;font-size:$SECONDARYpx;}
QLabel[role="status"] {background:$SUNKEN;color:$INK;border-left:3px solid $GOLD_LINE;padding:8px 11px;font-size:$SECONDARYpx;}
QLabel[role="section"] {color:$GOLD_DEEP;font-size:$SECTIONpx;font-weight:600;}
QLabel[role="clock"] {font-family:"$MONO_FONT";color:$GOLD_DEEP;font-size:22px;font-weight:600;}
QLabel[role="hudLabel"] {font-family:"$MONO_FONT";color:$MUTED;font-size:$LABELpx;font-weight:600;}
QLabel[role="readout"] {font-family:"$MONO_FONT";color:$INK;font-size:$BODYpx;}
QPushButton {background:$PAPER;color:$INK;border:1px solid $BORDER;border-radius:$CONTROL_RADIUSpx;padding:7px 12px;min-height:20px;}
QPushButton:hover {background:$HOVER;border-color:$GOLD_LINE;}
QPushButton:pressed {background:$PRESSED;}
QPushButton:disabled {background:$DISABLED_BG;color:$DISABLED_INK;border-color:$BORDER;}
QPushButton[role="primary"] {background:$GOLD;color:$ON_ACCENT;border:1px solid $GOLD;font-weight:600;}
QPushButton[role="primary"]:hover {background:$GOLD_HOVER;border-color:$GOLD_LINE;color:$ON_ACCENT;}
QPushButton[role="primary"]:disabled {background:$DISABLED_BG;color:$DISABLED_INK;border-color:$BORDER;}
QPushButton[role="danger"] {color:$RED;}
QPushButton[role="danger"]:hover {border-color:$RED;}
QPushButton[role="navigation"] {text-align:left;padding-left:14px;font-weight:600;}
QPushButton#menuToday {text-align:left;padding-left:14px;}
QPushButton:focus,QComboBox:focus,QSpinBox:focus,QToolButton:focus {border:2px solid $TEAL;}
QLineEdit,QPlainTextEdit,QTextEdit,QTextBrowser,QComboBox,QSpinBox,QTimeEdit,QDateEdit,QDateTimeEdit {background:$PAPER;color:$INK;border:1px solid $BORDER;border-radius:$CONTROL_RADIUSpx;padding:7px;font-size:$BODYpx;selection-background-color:$TEAL_WASH;selection-color:$INK;}
QLineEdit,QPlainTextEdit,QTextBrowser {placeholder-text-color:$MUTED;}
QPlainTextEdit:focus,QTextEdit:focus,QTextBrowser:focus,QLineEdit:focus,QListWidget:focus,QTreeWidget:focus,QTableWidget:focus,QTimeEdit:focus {border:2px solid $TEAL;}
QTextBrowser#conversation {background:$NIGHT;color:$NIGHT_INK;border:1px solid $NIGHT_LINE;border-radius:$CARD_RADIUSpx;padding:14px;selection-background-color:$NIGHT_SELECT;selection-color:$NIGHT_INK;placeholder-text-color:$MUTED;}
QGroupBox {background:$PAPER;border:1px solid $BORDER;border-radius:$CARD_RADIUSpx;margin-top:14px;padding:16px 12px 12px;}
QGroupBox::title {subcontrol-origin:margin;left:10px;padding:0 6px;color:$GOLD_DEEP;font-family:"$MONO_FONT";font-size:$LABELpx;font-weight:600;}
QCheckBox,QRadioButton {spacing:9px;padding:5px 0;}
QCheckBox::indicator {width:16px;height:16px;border:1px solid $BORDER_STRONG;border-radius:2px;background:$PAPER;}
QCheckBox::indicator:hover {border-color:$GOLD_LINE;}
QCheckBox::indicator:checked {background:$GOLD;image:url("$ICONS/check.svg");border:1px solid $GOLD;}
QCheckBox::indicator:disabled {background:$DISABLED_BG;border-color:$BORDER;}
QCheckBox:focus,QRadioButton:focus {color:$TEAL_DEEP;}
QComboBox::drop-down {border:none;width:25px;}
QComboBox::down-arrow {image:url("$ICONS/down.svg");width:16px;height:16px;}
QSpinBox::up-button,QSpinBox::down-button {width:20px;border:none;background:$SUNKEN;}
QSpinBox::up-arrow {image:url("$ICONS/up.svg");width:13px;height:13px;}
QSpinBox::down-arrow {image:url("$ICONS/down.svg");width:13px;height:13px;}
QScrollArea {border:none;background:transparent;}
QScrollBar:vertical {background:transparent;width:8px;margin:2px;}
QScrollBar:horizontal {background:transparent;height:8px;margin:2px;}
QScrollBar::handle:vertical {background:$BORDER_STRONG;min-height:30px;border-radius:1px;}
QScrollBar::handle:horizontal {background:$BORDER_STRONG;min-width:30px;border-radius:1px;}
QScrollBar::handle:hover {background:$GOLD_LINE;}
QScrollBar::add-line,QScrollBar::sub-line {height:0;width:0;}
QScrollBar::add-page,QScrollBar::sub-page {background:none;}
QTabWidget::pane {border:1px solid $BORDER;background:$PAPER;border-radius:$CARD_RADIUSpx;top:-1px;}
QTabBar::tab {background:transparent;color:$MUTED;padding:9px 14px;border:0;border-bottom:2px solid transparent;}
QTabBar::tab:hover {color:$INK;border-bottom:2px solid $BORDER_STRONG;}
QTabBar::tab:selected {color:$INK;border-bottom:2px solid $GOLD;font-weight:600;}
QTreeView,QListView {background:$PAPER;color:$INK;border:1px solid $BORDER;border-radius:$CONTROL_RADIUSpx;outline:0;}
QTreeView::item,QListView::item {padding:6px;}
QTreeView::item:hover,QListView::item:hover {background:$WASH;}
QTreeView::item:selected,QListView::item:selected {background:$SELECTED;color:$INK;}
QListView::item:selected {border-left:2px solid $GOLD;}
QHeaderView::section {background:$SUNKEN;color:$MUTED;padding:7px;border:0;border-bottom:1px solid $GOLD_LINE;font-family:"$MONO_FONT";font-size:$LABELpx;font-weight:600;}
QTableView,QTableWidget {background:$PAPER;alternate-background-color:$WASH;color:$INK;gridline-color:$BORDER;border:1px solid $BORDER;selection-background-color:$TEAL_WASH;selection-color:$INK;}
QTableCornerButton::section {background:$SUNKEN;border:0;}
QCalendarWidget QWidget {alternate-background-color:$WASH;}
QCalendarWidget QAbstractItemView {background:$PAPER;color:$INK;selection-background-color:$SELECTED;selection-color:$INK;}
QCalendarWidget QToolButton {background:transparent;border:0;color:$INK;}
QProgressBar {background:$SUNKEN;color:$INK;border:1px solid $BORDER;border-radius:2px;text-align:center;min-height:18px;font-family:"$MONO_FONT";font-size:$SECONDARYpx;}
QProgressBar::chunk {background:$GOLD;width:6px;margin:2px 1px;}
QMenu,QComboBox QAbstractItemView {background:$PAPER;color:$INK;selection-background-color:$SELECTED;selection-color:$INK;border:1px solid $BORDER_STRONG;}
QMenu::item {padding:7px 21px 7px 13px;}
QMenu::item:selected {background:$SELECTED;border-left:2px solid $GOLD;}
QMenu::separator {height:1px;background:$BORDER;margin:4px 8px;}
QToolButton {background:$PAPER;color:$INK;border:1px solid $BORDER;border-radius:$CONTROL_RADIUSpx;padding:7px 12px;}
QToolButton:hover {background:$HOVER;border-color:$GOLD_LINE;}
QToolTip {background:$NIGHT;color:$NIGHT_INK;border:1px solid $GOLD_LINE;padding:6px;}
QSplitter::handle {background:$BORDER;}
QFrame[role="card"] {background:$PAPER;border:1px solid $BORDER;border-radius:$CARD_RADIUSpx;}
QFrame[role="resume"] {background:$NIGHT;border:1px solid $GOLD_LINE;border-radius:$CARD_RADIUSpx;}
QFrame[role="resume"] QLabel {color:$NIGHT_INK;}
QFrame[role="resume"] QLabel[role="cardTitle"] {color:$GOLD;}
QLabel[role="cardTitle"] {font-family:"$MONO_FONT";color:$GOLD_DEEP;font-size:$LABELpx;font-weight:600;}
QLabel[role="date"] {font-family:"$DISPLAY_FONT";color:$INK;font-size:$PAGEpx;font-weight:600;}
QToolButton[role="expander"] {text-align:left;padding:8px 12px;font-weight:600;}
QLabel[role="reading"] {font-size:14px;}
QListWidget[role="flat"] {background:transparent;border:0;border-radius:2px;}
QPlainTextEdit#teachExplanation, QPlainTextEdit#sourcePassage {font-size:15px;}
QLabel[role="title"] {font-family:"$DISPLAY_FONT";font-size:$PAGEpx;font-weight:600;color:$INK;}
QLabel[role="hero"] {font-family:"$DISPLAY_FONT";font-size:$HEROpx;font-weight:600;color:$INK;}
QLabel[role="chip"] {background:$WASH;color:$INK;padding:3px 8px;border:1px solid $BORDER;border-radius:2px;font-family:"$MONO_FONT";font-size:$LABELpx;}
QLabel[role="empty"] {color:$MUTED;font-size:$BODYpx;}
QLabel[role="error"], QLabel[role="recording"] {color:$RED;font-weight:600;}
QPlainTextEdit[role="terminal"] {background:$NIGHT;color:$NIGHT_INK;border:1px solid $GOLD_LINE;padding:16px;font-family:"$MONO_FONT";}
QWidget[role="sidebar"] {background:$WASH;border-radius:$CARD_RADIUSpx;}
QWidget[role="sidebar"][surface="home"] {background:$NIGHT;border:1px solid $NIGHT_LINE;}
QLabel[role="homeWordmark"] {color:$NIGHT_INK;font-family:"$DISPLAY_FONT";font-size:$PAGEpx;padding:8px;}
QPushButton[role="homeNavigation"] {background:transparent;border:0;border-left:2px solid transparent;border-radius:0;color:$NIGHT_INK;text-align:left;padding:8px 8px 8px 12px;}
QPushButton[role="homeNavigation"]:hover {border-left:2px solid $GOLD_LINE;background:$NIGHT_LINE;}
QPushButton[role="homeNavigation"]:checked {background:$NIGHT_LINE;color:$GOLD;border-left:3px solid $GOLD;}
QPushButton[role="homeNavigation"]:focus {border-left:3px solid $TEAL;}
QWebEngineView[role="avatarRenderer"] {background:transparent;}
QPushButton,QToolButton {font-size:$BODYpx;font-weight:600;}
'''

ICONS = {
    'check': ('<path d="m4 9 3 3 7-8" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="square"/>', 'ON_ACCENT'),
    'down': ('<path d="m4 6 4 4 4-4" fill="none" stroke="{c}" stroke-width="1.7"/>', 'GOLD_DEEP'),
    'up': ('<path d="m4 10 4-4 4 4" fill="none" stroke="{c}" stroke-width="1.7"/>', 'GOLD_DEEP'),
}


def icon_dir():
    folder = Path(tempfile.gettempdir()) / 'seneca-theme' / re.sub(r'\W+', '-', themes.current).lower()
    folder.mkdir(parents=True, exist_ok=True)
    for name, (path, key) in ICONS.items():
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 18 18">'
               + path.format(c=getattr(tokens, key)) + '</svg>')
        target = folder / f'{name}.svg'
        if not target.exists() or target.read_text() != svg:
            target.write_text(svg)
    return folder.as_posix()


def render():
    text = STYLE.replace('$ICONS', icon_dir())
    return re.sub(r'\$([A-Z_]+)', lambda m: str(getattr(tokens, m[1])), text)


def stylesheet(scale=1):
    return re.sub(r'font-size:(\d+)px', lambda m: f'font-size:{round(int(m[1])*scale)}px', render())


def chat_styles(dark):
    if dark:
        ink, accent, code, quiet = tokens.CHAT_INK, tokens.CHAT_ACCENT, tokens.CHAT_CODE, tokens.CHAT_MUTED
    else:
        ink, accent, code, quiet = tokens.INK, tokens.CHAT_LIGHT_ACCENT, tokens.CHAT_LIGHT_CODE, tokens.CHAT_LIGHT_MUTED
    return f"""
        p {{margin-top:8px;margin-bottom:8px;}}
        h1,h2,h3,h4 {{color:{accent};}}
        pre {{font-family:'{tokens.MONO_FONT}';background-color:{code};color:{ink};padding:8px;white-space:pre-wrap;}}
        code {{font-family:'{tokens.MONO_FONT}';background-color:{code};color:{ink};}}
        th,td {{padding:8px;border:1px solid {tokens.BORDER};}}
        blockquote {{color:{quiet};margin-left:16px;}}
    """
