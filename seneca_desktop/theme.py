"""Seneca's ivory/gold native interface. No renderer or service dependencies."""
from pathlib import Path
from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QLabel, QApplication

STYLE = '''
QTreeView,QListView {background:#fffdf6;color:#39372f;border:1px solid #cbb88e;selection-background-color:#dfd0aa;selection-color:#302e29;outline:0;}
QTreeView::item,QListView::item {padding:5px;}
QTreeView::item:selected,QListView::item:selected {background:#dfd0aa;color:#302e29;}
QHeaderView::section {background:#ece5d5;color:#6a5126;border:0;border-bottom:1px solid #c5ae7b;padding:6px;}
QProgressBar {background:#fffdf6;color:#5b4825;border:1px solid #cbb88e;border-radius:4px;text-align:center;min-height:20px;}
QProgressBar::chunk {background:#d3b975;border-radius:3px;}

QDialog {background:#f5f2e9;color:#302e29;}
QLabel,QCheckBox,QGroupBox {color:#39372f;font-size:13px;font-weight:400;}
QWidget#settingsContent {background:#f5f2e9;}
QLabel[role="muted"] {color:#6b6659;font-size:12px;}
QLabel[role="status"] {background:#ece8dc;color:#54462b;border:1px solid #cfc1a0;border-left:3px solid #a47b32;border-radius:4px;padding:10px;font-size:12px;}
QLabel[role="section"] {color:#80602a;font-size:11px;font-weight:600;letter-spacing:2px;}
QLabel[role="clock"] {color:#75521d;font-size:22px;font-weight:600;}
QPushButton {background:#fffdf6;color:#3c3527;border:1px solid #c8b78e;border-radius:4px;padding:9px 13px;min-height:18px;}
QPushButton:hover {background:#eee2c7;border-color:#a17a31;}
QPushButton:pressed {background:#decca6;}
QPushButton:focus,QComboBox:focus,QSpinBox:focus {border:2px solid #39858a;}
QPushButton:disabled {background:#efede5;color:#898477;border-color:#d8d2c4;}
QPushButton[role="primary"] {background:#302e29;color:#ffe6a7;border:1px solid #ac8540;border-left:3px solid #c39a50;font-weight:600;}
QPushButton[role="primary"]:hover {background:#4b4230;color:#fff1cb;}
QPushButton[role="primary"]:disabled {background:#dedbd2;color:#898477;border-color:#c7c0b1;}
QPushButton[role="danger"] {color:#9e4438;}
QLineEdit,QPlainTextEdit,QTextBrowser,QComboBox,QSpinBox {background:#fffdf8;color:#322f28;border:1px solid #cfc5af;border-radius:4px;padding:8px;font-size:13px;font-weight:400;selection-background-color:#b7d9d5;selection-color:#182a2b;}
QLineEdit,QPlainTextEdit,QTextBrowser {placeholder-text-color:#82796a;}
QTextBrowser#conversation {placeholder-text-color:#c2bbab;}
QPlainTextEdit:focus,QTextBrowser:focus,QLineEdit:focus {border:2px solid #39858a;}
QTextBrowser#conversation {background:#242827;color:#f2e9d5;border:1px solid #a88a4f;border-top:3px solid #c09a50;padding:16px;selection-background-color:#426260;selection-color:#ffffff;}
QGroupBox {background:#fcfaf4;border:1px solid #d1c19d;border-radius:5px;margin-top:14px;padding:18px 14px 14px;}
QGroupBox::title {subcontrol-origin:margin;left:14px;padding:0 7px;color:#80602a;font-weight:600;}
QCheckBox {spacing:10px;padding:5px 0;}
QCheckBox::indicator {width:17px;height:17px;border:1px solid #ac9564;border-radius:3px;background:#fffdf6;}
QCheckBox::indicator:checked {background:#94702e;image:url("$ASSET_DIR/check.svg");border:1px solid #94702e;}
QCheckBox::indicator:disabled {background:#dedbd2;border-color:#c7c0b1;}
QCheckBox:focus {color:#286b70;}
QComboBox::drop-down {border:none;width:25px;}
QComboBox::down-arrow {image:url("$ASSET_DIR/down.svg");width:16px;height:16px;}
QSpinBox::up-button,QSpinBox::down-button {width:20px;border:none;background:#eee8d9;}
QSpinBox::up-arrow {image:url("$ASSET_DIR/up.svg");width:13px;height:13px;}
QSpinBox::down-arrow {image:url("$ASSET_DIR/down.svg");width:13px;height:13px;}
QScrollArea {border:none;background:transparent;}
QScrollBar:vertical {background:#ece8dd;width:9px;margin:2px;}
QScrollBar::handle:vertical {background:#bdab81;min-height:30px;border-radius:3px;}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {height:0;}
QScrollBar::add-page:vertical,QScrollBar::sub-page:vertical {background:none;}
QTabWidget::pane {border:1px solid #d1c19d;background:#fcfaf4;border-radius:4px;}
QTabBar::tab {background:#e9e4d7;color:#655c47;padding:10px 14px;border-bottom:2px solid transparent;}
QTabBar::tab:selected {background:#fcfaf4;color:#654715;border-bottom:2px solid #ad853b;}
QTableWidget {background:#fffdf8;alternate-background-color:#f0ecdf;color:#38352d;gridline-color:#ded4bd;border:1px solid #cfc5af;selection-background-color:#d1e3dd;selection-color:#243a37;}
QHeaderView::section {background:#eae3d2;color:#65512e;padding:7px;border:none;border-bottom:1px solid #bfa773;}
QMenu,QComboBox QAbstractItemView {background:#fffdf8;color:#38352d;selection-background-color:#e6d7b6;selection-color:#302e29;border:1px solid #c8b78e;}
QToolTip {background:#302e29;color:#fff0ce;border:1px solid #c09a50;padding:6px;}
'''
STYLE = STYLE.replace('$ASSET_DIR', (Path(__file__).resolve().parent / 'assets' / 'interface').as_posix())

WORK_WINDOW = Qt.WindowType.Window | Qt.WindowType.WindowMinimizeButtonHint | Qt.WindowType.WindowCloseButtonHint

WORKSPACE_STYLE = STYLE + """
QFrame[role="card"] {background:#fffcf5;border:1px solid #d7c6a0;border-radius:10px;}
QFrame[role="resume"] {background:#f5ebd5;border:1px solid #c5a260;border-radius:10px;}
QLabel[role="cardTitle"] {color:#493719;font-size:18px;font-weight:600;}
QLabel[role="cardTitle"], QLabel[role="reading"] {font-family:"Segoe UI","Helvetica Neue","DejaVu Sans";}
QLabel[role="reading"] {font-size:14px;}
QLabel[role="muted"] {font-family:"Segoe UI","Helvetica Neue","DejaVu Sans";}
QListWidget[role="flat"] {background:transparent;border:0;border-radius:4px;}
QPushButton[role="primary"] {background:#5b421c;color:#fff8e5;border:1px solid #a27b35;border-radius:6px;}
QPushButton[role="primary"]:hover {background:#755723;}
QPushButton[role="primary"]:focus {border:2px solid #39858a;}
QPushButton[role="primary"]:disabled {background:#dedbd2;color:#655e50;}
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
        super().__init__();self.setFixedSize(52,64)
    def paintEvent(self, event):
        import math
        p=QPainter(self);p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(QPen(QColor('#a47c32'),1.3));p.drawEllipse(QRectF(13,19,26,26));p.drawEllipse(QRectF(20,26,12,12))
        for i in range(12):
            a=i*math.pi/6
            p.drawLine(26+int(17*math.cos(a)),32+int(17*math.sin(a)),26+int(22*math.cos(a)),32+int(22*math.sin(a)))
        p.setPen(QPen(QColor('#39858a'),2));p.drawLine(3,60,15,60)
        p.end()


class PanelHeader(QFrame):
    def __init__(self, section, title, subtitle):
        super().__init__();self.setMinimumHeight(116)
        row=QHBoxLayout(self);row.setContentsMargins(0,10,0,18);row.setSpacing(16);row.addWidget(Sigil())
        text=QVBoxLayout();text.setSpacing(5)
        text.addWidget(role(QLabel('S E N E C A   /   '+section.upper()),'section'))
        heading=QLabel(title);heading.setWordWrap(True)
        family=QApplication.instance().property('senecaDisplayFont') or 'Oxanium'
        heading.setStyleSheet('font-family:"'+family+'";font-size:28px;color:#53401e;')
        text.addWidget(heading);text.addWidget(role(QLabel(subtitle),'muted'));text.itemAt(2).widget().setWordWrap(True)
        row.addLayout(text,1)
    def paintEvent(self,event):
        super().paintEvent(event)
        p=QPainter(self);p.setPen(QPen(QColor('#cbb88e'),1));p.drawLine(0,self.height()-2,self.width(),self.height()-2)
        p.setPen(QPen(QColor('#a47c32'),3));p.drawLine(0,self.height()-2,60,self.height()-2)
        p.setPen(QPen(QColor('#39858a'),2));p.drawLine(self.width()-26,self.height()-2,self.width(),self.height()-2);p.end()
