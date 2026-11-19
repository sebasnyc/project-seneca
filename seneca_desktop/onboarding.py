"""First-run guide; no automatic connection test, speech or AI request."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog,QVBoxLayout,QLabel,QPushButton,QCheckBox
from .strings import STARTUP_UNAVAILABLE
from .theme import STYLE,PanelHeader,role, WORK_WINDOW


class SetupWindow(QDialog):
    def __init__(self,owner):
        super().__init__(owner,WORK_WINDOW);self.owner=owner
        self.setWindowTitle('Welcome to Seneca');self.resize(530,650);self.setStyleSheet(STYLE)
        layout=QVBoxLayout(self);layout.addWidget(PanelHeader('A little company','Welcome','Settle in. Then make it yours.'))
        intro=QLabel('Click Seneca for quick text or hold-to-talk. Replies appear beside him. Right-click or double-click him for Settings. Your saved study data stays on this PC.');intro.setWordWrap(True);layout.addWidget(intro)
        startup=QCheckBox('Launch Seneca when I sign in');startup.setChecked(owner.startup_action.isChecked());startup.setEnabled(owner.startup_action.isEnabled())
        if not startup.isEnabled():startup.setToolTip(STARTUP_UNAVAILABLE)
        owner.startup_action.toggled.connect(startup.setChecked)
        startup.toggled.connect(lambda value:owner.startup_action.trigger() if owner.startup_action.isChecked()!=value else None);layout.addWidget(startup)
        self.connection=QPushButton('1 · Configure and test your AI connection');self.connection.clicked.connect(self.connect_ai);layout.addWidget(self.connection)
        workspace=QPushButton('2 · Add a subject and choose your study material');workspace.clicked.connect(owner.open_workspace);layout.addWidget(workspace)
        quick=role(QPushButton('3 · Open quick chat'),'primary');quick.clicked.connect(owner.open_quick_chat);layout.addWidget(quick)
        voice=QPushButton('Optional · Set up microphone, speakers or Fish Audio');voice.clicked.connect(self.open_voice);layout.addWidget(voice)
        note=QLabel('Saving a key does not send a request. Cloud messages, recordings and Fish Audio speech each have a review step. Voice starts off. You can reopen this guide from Settings.');note.setWordWrap(True);layout.addWidget(note)
        self.status=role(QLabel('Start with the connection, or explore the workspace without AI.'),'status');self.status.setWordWrap(True);layout.addWidget(self.status)
        done=QPushButton('Ready · Keep Seneca on my desktop');done.clicked.connect(self.finish);layout.addWidget(done)
        later=QPushButton('Set up later');later.clicked.connect(self.finish);layout.addWidget(later)
    def connect_ai(self):self.owner.ensure_study().open_connections()
    def open_voice(self):self.owner.ensure_study().open_voice()
    def finish(self):
        if self.owner.profile:
            self.owner.profile.put('onboarding_complete',True);self.owner.profile.flush()
        self.close()
