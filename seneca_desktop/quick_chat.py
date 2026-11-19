"""Compact native text/mic controls and reply bubbles; chat never enters the avatar bridge."""
from PySide6.QtCore import Qt,QTimer
from PySide6.QtGui import QShortcut,QKeySequence
from PySide6.QtWidgets import QDialog,QVBoxLayout,QHBoxLayout,QPushButton,QLabel,QPlainTextEdit,QComboBox,QApplication
from PySide6.QtWidgets import QToolButton,QMenu
from .theme import STYLE,role
from .conversation_view import ConversationView
from .geometry import Rect,chat_positions


class ReplyBubble(QDialog):
    def __init__(self,quick):
        super().__init__(quick.owner,Qt.WindowType.Tool|Qt.WindowType.FramelessWindowHint|Qt.WindowType.WindowStaysOnTopHint)
        self.quick=quick;self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating);self.setWindowTitle('Seneca · Reply');self.setStyleSheet(STYLE);self.resize(420,310)
        layout=QVBoxLayout(self);row=QHBoxLayout();self.heading=role(QLabel('SENECA'),'section');row.addWidget(self.heading);row.addStretch()
        close=QPushButton('×');close.setAccessibleName('Close response bubble');close.clicked.connect(self.hide);row.addWidget(close);layout.addLayout(row)
        self.view=ConversationView();self.view.setObjectName('conversation');self.view.setAccessibleName('Seneca response bubble');layout.addWidget(self.view,1)
        row=QHBoxLayout();self.sources=QPushButton('Sources');self.sources.clicked.connect(quick.study.show_sources);row.addWidget(self.sources)
        self.speak=QPushButton('Read aloud');self.speak.clicked.connect(quick.read_aloud);row.addWidget(self.speak)
        full=QPushButton('History');full.setToolTip('Open full conversation');full.clicked.connect(quick.owner.open_study);row.addWidget(full);layout.addLayout(row)
    def display(self,label,text):
        self.heading.setText(label);self.view.clear();self.view.append_message(label,text,formatted=label=='SENECA')
        from .document_core import citation_check
        _,unknown=citation_check(text,self.quick.study.latest_sources)
        self.sources.setText('Check citations' if unknown else 'Sources')
        self.speak.setVisible(label=='SENECA');self.sources.setVisible(label=='SENECA' and bool(self.quick.study.latest_sources or unknown));self.show();self.quick.reposition()


class QuickChat(QDialog):
    def __init__(self,owner,study):
        super().__init__(owner,Qt.WindowType.Tool|Qt.WindowType.FramelessWindowHint|Qt.WindowType.WindowStaysOnTopHint)
        self.owner=owner;self.study=study;self.awaiting=False
        self.setWindowTitle('Seneca · Quick chat');self.setStyleSheet(STYLE);self.resize(410,198)
        layout=QVBoxLayout(self);layout.setContentsMargins(12,10,12,10);layout.setSpacing(7)
        row=QHBoxLayout();self.chats=QComboBox();self.chats.setAccessibleName('Quick chat conversation');self.chats.activated.connect(self.select_chat);row.addWidget(self.chats,1)
        new=QPushButton('+');new.setAccessibleName('New conversation');new.clicked.connect(study.new_chat);row.addWidget(new)
        close=QPushButton('×');close.setAccessibleName('Close quick chat');close.clicked.connect(self.close);row.addWidget(close);layout.addLayout(row)
        self.input=QPlainTextEdit();self.input.setDocument(study.input.document());self.input.setAccessibleName('Quick message to Seneca');self.input.setPlaceholderText('Ask Seneca… Ctrl+Enter to send');self.input.setMaximumHeight(80);layout.addWidget(self.input)
        row=QHBoxLayout();self.send=role(QPushButton('Send'),'primary');self.send.clicked.connect(self.submit);row.addWidget(self.send)
        self.mic=QPushButton('Hold to talk');self.mic.setAutoDefault(False);self.mic.pressed.connect(self.press);self.mic.released.connect(self.release);row.addWidget(self.mic)
        self.stop=QPushButton('Stop')
        self.stop.clicked.connect(study.stop_all)
        self.stop.hide()
        row.addWidget(self.stop)
        more=QToolButton()
        more.setText('More')
        more.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        actions=QMenu(more)
        for title,action in [
            ('Mainframe',owner.open_study),('Today',owner.open_today),('Workspace',owner.open_workspace),
            ('Paste clipboard',self.paste_clipboard),('AI connection',study.open_connections),
            ('Voice and speakers',study.open_voice),
        ]:
            actions.addAction(title,action)
        more.setMenu(actions)
        row.addWidget(more)
        layout.addLayout(row)
        self.status=QLabel('Type a question or hold the mic. Nothing is sent until you approve.');self.status.setWordWrap(True);self.status.setTextFormat(Qt.TextFormat.PlainText);layout.addWidget(self.status)
        self.shortcut=QShortcut(QKeySequence('Ctrl+Return'),self);self.shortcut.activated.connect(self.submit)
        self.bubble=ReplyBubble(self)
        study.messageAdded.connect(self.incoming);study.stateChanged.connect(self.status.setText);study.busyChanged.connect(self.set_busy);study.historyChanged.connect(self.refresh_history)
        self.voice_timer=QTimer(self);self.voice_timer.setInterval(150);self.voice_timer.timeout.connect(self.voice_status)
        self.refresh_history()
    def paste_clipboard(self):
        text=QApplication.clipboard().text()
        if not text:self.status.setText('The clipboard has no text.');return
        if len(text)+len(self.input.toPlainText())>8000:self.status.setText('Clipboard text plus your draft exceeds 8,000 characters. Nothing was pasted.');return
        self.input.insertPlainText(text);self.status.setText('Clipboard text added to your editable draft. Nothing was sent.')

    def refresh_history(self):
        self.chats.blockSignals(True);self.chats.clear()
        for record in self.study.library.records:self.chats.addItem(record['title'],record['id'])
        self.chats.setCurrentIndex(max(0,self.chats.findData(self.study.library.active)));self.chats.blockSignals(False)
    def select_chat(self,index):self.study.switch_chat(self.chats.itemData(index));self.bubble.hide()
    def submit(self):
        if self.study.conversation.pending:return
        self.awaiting=True;self.study.send_message()
        if self.study.conversation.pending is None:self.awaiting=False
    def incoming(self,label,text):
        if not self.awaiting:return
        if label.startswith('YOU'):self.bubble.display('YOU',text)
        elif label=='SENECA':self.bubble.display(label,text);self.awaiting=False
        elif label in {'REQUEST FAILED','CANCELLED'}:self.bubble.hide();self.awaiting=False
    def set_busy(self,value):
        self.send.setEnabled(not value)
        self.chats.setEnabled(not value)
        self.mic.setEnabled(not value)
        self.stop.setVisible(bool(value or self.study.voice and self.study.voice.busy))
    def ensure_voice(self):
        if self.study.voice is None:self.study.make_voice()
        voice=self.study.voice;voice.quick_host=self;return voice
    def press(self):
        voice=self.ensure_voice()
        if voice.config is None:
            self.status.setText('Configure a transcription connection in Voice & speakers first.');return
        voice.enabled.setChecked(True)
        if voice.devices.count()==0:voice.refresh_devices()
        voice.press();self.voice_timer.start()
    def release(self):
        if self.study.voice:self.study.voice.release()
    def voice_status(self):
        voice=self.study.voice
        self.stop.setVisible(bool(self.study.conversation.pending or voice and (voice.busy or voice.speech.reading)))
        if voice and (voice.busy or voice.speech.reading):self.status.setText(voice.status.text()+' '+voice.indicator.text())
        elif voice:self.voice_timer.stop();self.status.setText(voice.status.text())
    def read_aloud(self):
        voice=self.ensure_voice()
        from .conversation_view import spoken_response
        answer=next((m['content'] for m in reversed(self.study.conversation.messages) if m['role']=='assistant'),'')
        if not answer:self.status.setText('There is no tutor reply to read yet.');return
        voice.last_reply=spoken_response(answer);voice.speech.say(voice.last_reply);self.voice_timer.start()
    def reposition(self):
        work=self.owner._work_area()
        self.resize(min(410,max(350,work.width-12)),self.height())
        self.bubble.resize(min(420,max(350,work.width-12)),self.bubble.height())
        anchor=Rect(self.owner.x(),self.owner.y(),self.owner.width(),self.owner.height())
        quick,bubble=chat_positions(anchor,work,(self.width(),self.height()),(self.bubble.width(),self.bubble.height()))
        self.move(*quick);self.bubble.move(*bubble)
    def showEvent(self,event):super().showEvent(event);self.refresh_history();self.reposition();self.input.setFocus()
    def hideEvent(self,event):
        self.voice_timer.stop();self.awaiting=False;self.bubble.hide()
        if self.study.voice and self.study.voice.quick_host is self:self.study.voice.disable()
        super().hideEvent(event)
    def changeEvent(self,event):
        super().changeEvent(event)
        if event.type()==event.Type.ActivationChange and not self.isActiveWindow() and self.study.voice:
            voice=self.study.voice
            if voice.capture.recording or voice.held or voice.queued_clip is not None:voice.cancel()
