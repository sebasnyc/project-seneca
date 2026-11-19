"""Shared Qt styles for every native Seneca surface."""
import re
from pathlib import Path

from . import tokens

STYLE = '''
QWidget {font-family:"$BODY_FONT";}
QDialog, QWidget#settingsContent {background:$IVORY;color:$INK;}
QLabel,QCheckBox,QGroupBox {color:$INK;font-size:$BODYpx;font-weight:400;}
QLabel[role="muted"] {color:$MUTED;font-size:$SECONDARYpx;}
QLabel[role="status"] {background:#e7e2d5;color:#38382e;border-left:3px solid #9b7130;padding:8px 11px;font-size:$SECONDARYpx;}
QLabel[role="section"] {color:#755319;font-size:$SECTIONpx;font-weight:600;}
QLabel[role="clock"] {color:#6f501a;font-size:23px;font-weight:600;}
QPushButton {background:$PAPER;color:$INK;border:1px solid $BORDER;border-radius:5px;padding:7px 12px;min-height:20px;}
QPushButton:hover {background:#e8e0ce;border-color:#8b6c39;}
QPushButton:pressed {background:#d9ccb3;}
QPushButton:disabled {background:#ebe7dd;color:#716b60;border-color:#d4cdbf;}
QPushButton[role="primary"] {background:$GOLD;color:$INK;border:1px solid $GOLD;font-weight:600;}
QPushButton[role="primary"]:hover {background:#CA9C46;border-color:#9A6D17;color:$INK;}
QPushButton[role="primary"]:disabled {background:#ddd7ca;color:#656056;border-color:#c5bbab;}
QPushButton[role="danger"] {color:$RED;}
QPushButton[role="navigation"] {text-align:left;padding-left:14px;font-weight:600;}
QPushButton#menuToday {text-align:left;padding-left:14px;}
QPushButton:focus,QComboBox:focus,QSpinBox:focus,QToolButton:focus {border:2px solid $TEAL;}
QLineEdit,QPlainTextEdit,QTextBrowser,QComboBox,QSpinBox {background:$PAPER;color:#272922;border:1px solid $BORDER;border-radius:5px;padding:7px;font-size:$BODYpx;selection-background-color:#c5e2db;selection-color:#132821;}
QLineEdit,QPlainTextEdit,QTextBrowser {placeholder-text-color:#6f6a5e;}
QPlainTextEdit:focus,QTextBrowser:focus,QLineEdit:focus,QListWidget:focus,QTreeWidget:focus,QTableWidget:focus,QTimeEdit:focus {border:2px solid $TEAL;}
QTextBrowser#conversation {background:#252a27;color:#f5ebd7;border:1px solid #4b4b3b;border-radius:7px;padding:14px;selection-background-color:#46665c;selection-color:#ffffff;placeholder-text-color:#cbc3b1;}
QGroupBox {background:#f9f6ee;border:1px solid #c7bda8;border-radius:6px;margin-top:13px;padding:16px 12px 12px;}
QGroupBox::title {subcontrol-origin:margin;left:10px;padding:0 6px;color:#634a22;font-weight:600;}
QCheckBox {spacing:9px;padding:5px 0;}
QCheckBox::indicator {width:17px;height:17px;border:1px solid #81745b;border-radius:3px;background:$PAPER;}
QCheckBox::indicator:checked {background:#846228;image:url("$ASSET_DIR/check.svg");border:1px solid #846228;}
QCheckBox::indicator:disabled {background:#e0dbcf;border-color:#bfb6a4;}
QCheckBox:focus {color:#206a64;}
QComboBox::drop-down {border:none;width:25px;}
QComboBox::down-arrow {image:url("$ASSET_DIR/down.svg");width:16px;height:16px;}
QSpinBox::up-button,QSpinBox::down-button {width:20px;border:none;background:#e9e2d3;}
QSpinBox::up-arrow {image:url("$ASSET_DIR/up.svg");width:13px;height:13px;}
QSpinBox::down-arrow {image:url("$ASSET_DIR/down.svg");width:13px;height:13px;}
QScrollArea {border:none;background:transparent;}
QScrollBar:vertical {background:#e9e4d8;width:9px;margin:2px;}
QScrollBar::handle:vertical {background:#968972;min-height:30px;border-radius:3px;}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {height:0;}
QScrollBar::add-page:vertical,QScrollBar::sub-page:vertical {background:none;}
QTabWidget::pane {border:1px solid #c4bba8;background:$PAPER;border-radius:5px;}
QTabBar::tab {background:#e7e1d3;color:#4f4b3f;padding:9px 14px;border-bottom:2px solid transparent;}
QTabBar::tab:hover {background:#dfd7c5;}
QTabBar::tab:selected {background:$PAPER;color:#322918;border-bottom:2px solid #936821;font-weight:600;}
QTreeView,QListView {background:$PAPER;color:$INK;border:1px solid #c5bcaa;border-radius:5px;outline:0;}
QTreeView::item,QListView::item {padding:6px;}
QTreeView::item:hover,QListView::item:hover {background:#efeadc;}
QTreeView::item:selected,QListView::item:selected {background:#ddd3b8;color:#2b2417;}
QHeaderView::section {background:#e8e1d3;color:#373327;padding:7px;border:0;border-bottom:1px solid #b5a582;}
QTableWidget {background:$PAPER;alternate-background-color:#efecdf;color:$INK;gridline-color:#d8d0be;border:1px solid #c5bcaa;selection-background-color:#d1e4dd;selection-color:#203c34;}
QProgressBar {background:$PAPER;color:#302a20;border:1px solid #beb59f;border-radius:4px;text-align:center;min-height:19px;}
QProgressBar::chunk {background:#c9ad68;border-radius:3px;}
QMenu,QComboBox QAbstractItemView {background:#fdfaf2;color:$INK;selection-background-color:#e4d8bb;selection-color:#302b20;border:1px solid #b0a48c;}
QMenu::item {padding:7px 21px 7px 13px;}
QMenu::item:selected {background:#e4d8bb;}
QToolButton {background:$PAPER;color:$INK;border:1px solid $BORDER;border-radius:5px;padding:7px 12px;}
QToolButton:hover {background:#e8e0ce;}
QToolTip {background:#2a2d26;color:#fff1cf;border:1px solid #b69857;padding:6px;}
'''
STYLE = STYLE.replace('$ASSET_DIR', (Path(__file__).resolve().parents[1] / 'assets' / 'interface').as_posix())

STYLE +=  """
QFrame[role="card"] {background:$PAPER;border:1px solid $BORDER;border-radius:$CARD_RADIUSpx;}
QFrame[role="resume"] {background:$INK;border:1px solid $GOLD;border-radius:$CARD_RADIUSpx;}
QFrame[role="resume"] QLabel {color:$IVORY;}
QLabel[role="cardTitle"] {color:$INK;font-size:$SECTIONpx;font-weight:600;}
QLabel[role="date"] {color:#4d3c20;font-size:$PAGEpx;font-weight:600;}
QToolButton[role="expander"] {text-align:left;padding:8px 12px;font-weight:600;}
QLabel[role="reading"] {font-size:14px;}
QListWidget[role="flat"] {background:transparent;border:0;border-radius:4px;}
QPlainTextEdit#teachExplanation, QPlainTextEdit#sourcePassage {font-size:15px;}
"""




STYLE += """
QLabel[role="title"] {font-family:"$DISPLAY_FONT";font-size:$PAGEpx;font-weight:600;color:$INK;}
QLabel[role="hero"] {font-family:"$DISPLAY_FONT";font-size:$HEROpx;font-weight:600;color:$INK;}
QLabel[role="chip"] {background:$WASH;color:$INK;padding:4px 8px;border-radius:8px;}
QLabel[role="empty"] {color:$MUTED;font-size:$BODYpx;}
QLabel[role="error"], QLabel[role="recording"] {color:$RED;font-weight:600;}
QPlainTextEdit[role="terminal"] {background:$INK;color:$PAPER;border:1px solid $GOLD;padding:16px;}
QWidget[role="sidebar"] {background:$WASH;border-radius:$CARD_RADIUSpx;}
QWidget[role="sidebar"][surface="home"] {background:$INK;}
QLabel[role="homeWordmark"] {color:$IVORY;font-family:"$DISPLAY_FONT";font-size:$PAGEpx;padding:8px;}
QPushButton[role="homeNavigation"] {background:transparent;border:1px solid transparent;color:$IVORY;text-align:left;padding:8px;}
QPushButton[role="homeNavigation"]:hover {border-color:$GOLD;}
QPushButton[role="homeNavigation"]:checked {background:$GOLD;color:$INK;}
QPushButton[role="homeNavigation"]:focus {border-color:$TEAL;}
QWebEngineView[role="avatarRenderer"] {background:transparent;}
QPushButton,QToolButton {font-size:$BODYpx;font-weight:600;}
"""
for _name in ('IVORY','PAPER','GOLD','INK','TEAL','RED','MUTED','BORDER','WASH','GOLD_WASH',
              'CARD_RADIUS','BODY_FONT','BODY','SECONDARY','SECTION','PAGE','HERO','DISPLAY_FONT'):
    STYLE = STYLE.replace('$'+_name, str(getattr(tokens, _name)))


def stylesheet(scale=1):
    return re.sub(r'font-size:(\d+)px', lambda match: f'font-size:{round(int(match[1])*scale)}px', STYLE)


def chat_styles(dark):
    if dark:
        ink, accent, code, quiet = tokens.CHAT_INK, tokens.CHAT_ACCENT, tokens.CHAT_CODE, tokens.CHAT_MUTED
    else:
        ink, accent, code, quiet = tokens.INK, tokens.CHAT_LIGHT_ACCENT, tokens.CHAT_LIGHT_CODE, tokens.CHAT_LIGHT_MUTED
    return f"""
        p {{margin-top:8px;margin-bottom:8px;}}
        h1,h2,h3,h4 {{color:{accent};}}
        pre {{background-color:{code};color:{ink};padding:8px;white-space:pre-wrap;}}
        code {{font-family:'{tokens.BODY_FONT}';background-color:{code};color:{ink};}}
        th,td {{padding:8px;border:1px solid {tokens.BORDER};}}
        blockquote {{color:{quiet};margin-left:16px;}}
    """
