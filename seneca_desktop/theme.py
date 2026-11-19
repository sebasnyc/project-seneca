"""Seneca's ivory/gold native interface. No renderer or service dependencies."""
from pathlib import Path
from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QGuiApplication
from .geometry import Rect,clamp_position
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QLabel, QApplication

STYLE = '''
QDialog, QWidget#settingsContent {background:#f1eee5;color:#282923;}
QLabel,QCheckBox,QGroupBox {color:#282923;font-size:13px;font-weight:400;}
QLabel[role="muted"] {color:#5d5b50;font-size:12px;}
QLabel[role="status"] {background:#e7e2d5;color:#38382e;border-left:3px solid #9b7130;padding:8px 11px;font-size:12px;}
QLabel[role="section"] {color:#755319;font-size:12px;font-weight:600;}
QLabel[role="clock"] {color:#6f501a;font-size:23px;font-weight:600;}
QPushButton {background:#fcfaf4;color:#282923;border:1px solid #bdb5a4;border-radius:5px;padding:7px 12px;min-height:20px;}
QPushButton:hover {background:#e8e0ce;border-color:#8b6c39;}
QPushButton:pressed {background:#d9ccb3;}
QPushButton:disabled {background:#ebe7dd;color:#716b60;border-color:#d4cdbf;}
QPushButton[role="primary"] {background:#292d29;color:#fff1c9;border:1px solid #292d29;font-weight:600;}
QPushButton[role="primary"]:hover {background:#3d443b;border-color:#3d443b;color:#fff5d8;}
QPushButton[role="primary"]:disabled {background:#ddd7ca;color:#656056;border-color:#c5bbab;}
QPushButton[role="danger"] {color:#8b3028;}
QPushButton[role="navigation"] {text-align:left;padding-left:14px;font-weight:600;}
QPushButton#menuToday {text-align:left;padding-left:14px;}
QPushButton:focus,QComboBox:focus,QSpinBox:focus,QToolButton:focus {border:2px solid #267c76;}
QLineEdit,QPlainTextEdit,QTextBrowser,QComboBox,QSpinBox {background:#fffdf6;color:#272922;border:1px solid #bdb5a4;border-radius:5px;padding:7px;font-size:13px;selection-background-color:#c5e2db;selection-color:#132821;}
QLineEdit,QPlainTextEdit,QTextBrowser {placeholder-text-color:#6f6a5e;}
QPlainTextEdit:focus,QTextBrowser:focus,QLineEdit:focus {border:2px solid #267c76;}
QTextBrowser#conversation {background:#252a27;color:#f5ebd7;border:1px solid #4b4b3b;border-radius:7px;padding:14px;selection-background-color:#46665c;selection-color:#ffffff;placeholder-text-color:#cbc3b1;}
QGroupBox {background:#f9f6ee;border:1px solid #c7bda8;border-radius:6px;margin-top:13px;padding:16px 12px 12px;}
QGroupBox::title {subcontrol-origin:margin;left:10px;padding:0 6px;color:#634a22;font-weight:600;}
QCheckBox {spacing:9px;padding:5px 0;}
QCheckBox::indicator {width:17px;height:17px;border:1px solid #81745b;border-radius:3px;background:#fffdf6;}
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
QTabWidget::pane {border:1px solid #c4bba8;background:#faf7ef;border-radius:5px;}
QTabBar::tab {background:#e7e1d3;color:#4f4b3f;padding:9px 14px;border-bottom:2px solid transparent;}
QTabBar::tab:hover {background:#dfd7c5;}
QTabBar::tab:selected {background:#faf7ef;color:#322918;border-bottom:2px solid #936821;font-weight:600;}
QTreeView,QListView {background:#fffdf6;color:#282923;border:1px solid #c5bcaa;border-radius:5px;outline:0;}
QTreeView::item,QListView::item {padding:6px;}
QTreeView::item:hover,QListView::item:hover {background:#efeadc;}
QTreeView::item:selected,QListView::item:selected {background:#ddd3b8;color:#2b2417;}
QHeaderView::section {background:#e8e1d3;color:#373327;padding:7px;border:0;border-bottom:1px solid #b5a582;}
QTableWidget {background:#fffdf6;alternate-background-color:#efecdf;color:#282923;gridline-color:#d8d0be;border:1px solid #c5bcaa;selection-background-color:#d1e4dd;selection-color:#203c34;}
QProgressBar {background:#fffdf6;color:#302a20;border:1px solid #beb59f;border-radius:4px;text-align:center;min-height:19px;}
QProgressBar::chunk {background:#c9ad68;border-radius:3px;}
QMenu,QComboBox QAbstractItemView {background:#fdfaf2;color:#282923;selection-background-color:#e4d8bb;selection-color:#302b20;border:1px solid #b0a48c;}
QMenu::item {padding:7px 21px 7px 13px;}
QMenu::item:selected {background:#e4d8bb;}
QToolButton {background:#fcfaf4;color:#282923;border:1px solid #bdb5a4;border-radius:5px;padding:7px 12px;}
QToolButton:hover {background:#e8e0ce;}
QToolTip {background:#2a2d26;color:#fff1cf;border:1px solid #b69857;padding:6px;}
'''
STYLE = STYLE.replace('$ASSET_DIR', (Path(__file__).resolve().parent / 'assets' / 'interface').as_posix())

WORK_WINDOW = Qt.WindowType.Window | Qt.WindowType.WindowMinimizeButtonHint | Qt.WindowType.WindowCloseButtonHint

WORKSPACE_STYLE = STYLE + """
QFrame[role="card"] {background:#faf7ef;border:1px solid #ccc3ae;border-radius:8px;}
QFrame[role="resume"] {background:#eae0cb;border:1px solid #c2a574;border-radius:8px;}
QLabel[role="cardTitle"] {color:#282923;font-size:17px;font-weight:600;}
QLabel[role="date"] {color:#4d3c20;font-size:18px;font-weight:600;}
QToolButton[role="expander"] {text-align:left;padding:8px 12px;font-weight:600;}
QLabel[role="reading"] {font-size:14px;}
QListWidget[role="flat"] {background:transparent;border:0;border-radius:4px;}
QPlainTextEdit#teachExplanation, QPlainTextEdit#sourcePassage {font-family:"Segoe UI","Helvetica Neue","DejaVu Sans";font-size:15px;}
"""



def workspace_card(title, kind='card'):
    frame = role(QFrame(), kind)
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(14, 12, 14, 12)
    layout.setSpacing(8)
    heading = role(QLabel(title), 'cardTitle')
    heading.setTextFormat(Qt.TextFormat.PlainText)
    heading.setWordWrap(True)
    layout.addWidget(heading)
    return frame, layout


def restore_window(window):
    if not window.isVisible() and not window.isMinimized():
        parent=window.parentWidget()
        screen=parent.screen() if parent else QGuiApplication.primaryScreen()
        if screen:
            area=screen.availableGeometry()
            work=Rect(area.x(),area.y(),area.width(),area.height())
            window.resize(min(window.width(),work.width),min(window.height(),work.height-28))
            if getattr(window,'_opened_from_seneca',False):
                x,y=window.x(),window.y()
            else:
                x=work.x+(work.width-window.width())//2
                y=work.y+(work.height-window.height())//2
            window.move(*clamp_position(x,y,window.width(),window.height()+28,work))
            window._opened_from_seneca=True
    if window.isMinimized():
        window.setWindowState(window.windowState() & ~Qt.WindowState.WindowMinimized)
    window.show()
    window.raise_()
    window.activateWindow()


def role(widget, name):
    widget.setProperty('role', name)
    return widget


class Sigil(QFrame):
    """Small native solar seal, echoing the character's existing sun emblem."""
    def __init__(self):
        super().__init__()
        self.setFixedSize(40,44)

    def paintEvent(self, event):
        import math
        p=QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(QPen(QColor('#886223'),1.5))
        p.drawEllipse(QRectF(11,13,18,18))
        p.drawEllipse(QRectF(16,18,8,8))
        for i in range(12):
            a=math.tau*i/12
            p.drawLine(round(20+12*math.cos(a)),round(22+12*math.sin(a)),
                       round(20+16*math.cos(a)),round(22+16*math.sin(a)))
        p.end()


class PanelHeader(QFrame):
    def __init__(self, section, title, subtitle):
        super().__init__()
        self.setAccessibleName(section)
        row=QHBoxLayout(self)
        row.setContentsMargins(0,6,0,12)
        row.setSpacing(10)
        row.addWidget(Sigil(),0,Qt.AlignmentFlag.AlignVCenter)
        text=QVBoxLayout()
        text.setSpacing(4)
        heading=QLabel(title)
        heading.setWordWrap(True)
        family=QApplication.instance().property('senecaDisplayFont') or 'Oxanium'
        heading.setStyleSheet('font-family:"'+family+'";font-size:27px;color:#292c25;')
        text.addWidget(heading)
        if subtitle:
            description=role(QLabel(subtitle),'muted')
            description.setWordWrap(True)
            text.addWidget(description)
        row.addLayout(text,1)

    def paintEvent(self,event):
        super().paintEvent(event)
        p=QPainter(self)
        p.setPen(QPen(QColor('#b7ab90'),1))
        p.drawLine(0,self.height()-1,self.width(),self.height()-1)
        p.setPen(QPen(QColor('#886223'),2))
        p.drawLine(0,self.height()-1,40,self.height()-1)
        p.end()
