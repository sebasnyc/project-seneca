"""Shared widgets and window placement for the native interface."""
from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QColor, QGuiApplication, QPainter, QPen
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout

from ..geometry import Rect, clamp_position
from .tokens import BORDER, GOLD, SPACE, WINDOW_PADDING

WORK_WINDOW = Qt.WindowType.Window | Qt.WindowType.WindowMinimizeButtonHint | Qt.WindowType.WindowCloseButtonHint


def workspace_card(title, kind='card'):
    frame = Card(title, kind)
    return frame, frame.content


def restore_window(window, *, screen=None):
    if not window.isVisible() and not window.isMinimized():
        parent=window.parentWidget()
        screen=screen or (parent.screen() if parent else QGuiApplication.primaryScreen())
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
    previous = widget.property('role')
    widget.setProperty('role', name)
    if previous and previous != name and widget.isVisible():
        widget.style().unpolish(widget)
        widget.style().polish(widget)
    return widget


def panel_layout(widget, *, compact=False):
    padding = SPACE * 2 if compact else WINDOW_PADDING
    layout = QVBoxLayout(widget)
    layout.setContentsMargins(padding, padding, padding, padding)
    layout.setSpacing(SPACE)
    return layout


class Sigil(QFrame):
    """Small native solar seal, echoing the character's existing sun emblem."""
    def __init__(self):
        super().__init__()
        self.setFixedSize(40,44)

    def paintEvent(self, event):
        import math
        p=QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(QPen(QColor(GOLD),1.5))
        p.drawEllipse(QRectF(11,13,18,18))
        p.drawEllipse(QRectF(16,18,8,8))
        for i in range(12):
            a=math.tau*i/12
            p.drawLine(round(20+12*math.cos(a)),round(22+12*math.sin(a)),
                       round(20+16*math.cos(a)),round(22+16*math.sin(a)))
        p.end()


class PanelHeader(QFrame):
    def __init__(self, section, title, subtitle, *, prominent=False):
        super().__init__()
        self.setAccessibleName(section)
        row=QHBoxLayout(self)
        row.setContentsMargins(0, SPACE, 0, SPACE * 2)
        row.setSpacing(SPACE)
        row.addWidget(Sigil(),0,Qt.AlignmentFlag.AlignVCenter)
        text=QVBoxLayout()
        text.setSpacing(4)
        heading=QLabel(title)
        heading.setWordWrap(True)
        role(heading, 'hero' if prominent else 'title')
        text.addWidget(heading)
        if subtitle:
            description=role(QLabel(subtitle),'muted')
            description.setWordWrap(True)
            text.addWidget(description)
        row.addLayout(text,1)

    def paintEvent(self,event):
        super().paintEvent(event)
        p=QPainter(self)
        p.setPen(QPen(QColor(BORDER),1))
        p.drawLine(0,self.height()-1,self.width(),self.height()-1)
        p.setPen(QPen(QColor(GOLD),2))
        p.drawLine(0,self.height()-1,40,self.height()-1)
        p.end()


class PrimaryButton(QPushButton):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        role(self, 'primary')


class SecondaryButton(QPushButton):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        role(self, 'secondary')


class DangerButton(QPushButton):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        role(self, 'danger')


class SectionHeader(QLabel):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        role(self, 'section')
        self.setTextFormat(Qt.TextFormat.PlainText)
        self.setWordWrap(True)


class Card(QFrame):
    def __init__(self, title, kind='card', parent=None):
        super().__init__(parent)
        role(self, kind)
        self.content = QVBoxLayout(self)
        self.content.setContentsMargins(SPACE * 2, SPACE * 2, SPACE * 2, SPACE * 2)
        self.content.setSpacing(SPACE)
        heading = SectionHeader(title)
        role(heading, 'cardTitle')
        self.content.addWidget(heading)


class EmptyState(QFrame):
    def __init__(self, text, action, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, SPACE, 0, SPACE)
        layout.setSpacing(SPACE)
        description = role(QLabel(text), 'empty')
        description.setTextFormat(Qt.TextFormat.PlainText)
        description.setWordWrap(True)
        layout.addWidget(description)
        if action:
            title, callback = action
            self.action = PrimaryButton(title)
            self.action.clicked.connect(callback)
            layout.addWidget(self.action)


class Sidebar(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        role(self, 'sidebar')


class Chip(QLabel):
    def __init__(self, text='', parent=None):
        super().__init__(text, parent)
        role(self, 'chip')
        self.setTextFormat(Qt.TextFormat.PlainText)


class Toast(QLabel):
    def __init__(self, text='', parent=None):
        super().__init__(text, parent)
        role(self, 'status')
        self.setTextFormat(Qt.TextFormat.PlainText)
        self.setWordWrap(True)
        if not text:
            self.hide()

    def setText(self, text):
        super().setText(text)
        self.setVisible(bool(text))
