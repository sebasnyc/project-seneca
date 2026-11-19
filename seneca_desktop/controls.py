"""A small launcher, grouped preferences and a separate support panel."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QDialog,QVBoxLayout,QLabel,QCheckBox,QHBoxLayout,QPushButton,QComboBox,QGroupBox,QScrollArea,QWidget,QTabWidget,QLayout,QToolButton)
from .ui.components import panel_layout
from .theme import PanelHeader, role, WORK_WINDOW
from .strings import STARTUP_UNAVAILABLE


def button(layout,text,callback,primary=False):
    b=QPushButton(text);b.clicked.connect(callback);layout.addWidget(b)
    if primary:role(b,'primary')
    return b


def toggle(layout,text,action):
    box=QCheckBox(text);box.setChecked(action.isChecked());box.setEnabled(action.isEnabled())
    if not action.isEnabled() and action.toolTip():box.setToolTip(action.toolTip())
    action.toggled.connect(box.setChecked);action.changed.connect(lambda:box.setEnabled(action.isEnabled()))
    box.toggled.connect(lambda value:action.trigger() if action.isChecked()!=value else None);layout.addWidget(box);return box


class ControlsWindow(QDialog):
    def __init__(self,owner):
        super().__init__(owner,WORK_WINDOW);self.owner=owner
        self.setWindowTitle('Seneca · Menu');self.resize(380,465);self.setMinimumSize(330,360)
        outer=QVBoxLayout(self);scroll=QScrollArea();scroll.setWidgetResizable(True);outer.addWidget(scroll);body=QWidget();body.setObjectName('settingsContent');scroll.setWidget(body)
        layout=QVBoxLayout(body);layout.setContentsMargins(16,12,16,14);layout.setSpacing(8)
        layout.addWidget(PanelHeader('Companion menu','Seneca',''))
        self.navigation=[]
        for name,callback in [
            ('Today',owner.open_today),('Classes',owner.open_courses),
            ('Chat',owner.open_study),('Calendar',owner.open_school),('Settings',owner.open_preferences),
        ]:
            control=button(layout,name,lambda checked=False,callback=callback:(self.close(),callback()),primary=name=='Today')
            if name=='Today':
                control.setObjectName('menuToday')
            else:
                role(control,'navigation')
            self.navigation.append(control)
        layout.addStretch();role(owner.state,'muted');layout.addWidget(owner.state)
        row=QHBoxLayout()
        button(row,'Help && About',owner.open_about)
        row.addStretch(1)
        button(row,'Close',self.close)
        role(button(row,'Quit',owner.request_quit),'danger')
        layout.addLayout(row)


class PreferencesWindow(QDialog):
    def __init__(self,owner):
        super().__init__(owner,WORK_WINDOW);self.owner=owner
        self.setWindowTitle('Seneca · Settings');self.resize(570,640);self.setMinimumSize(430,360)
        layout=panel_layout(self);layout.addWidget(PanelHeader('Settings','Settings',''))
        self.tabs=QTabWidget();layout.addWidget(self.tabs,1)
        companion=self.page('Companion')
        self.quiet_box=QCheckBox('Quiet Study');self.quiet_box.setToolTip('Temporarily mute companion sounds and reminders, and pause roaming and pointer tracking.');self.quiet_box.setChecked(owner.quiet);self.quiet_box.toggled.connect(owner.set_quiet);companion.addWidget(self.quiet_box)
        for name,action in [('Gentle sounds',owner.sound_action),('Pause motion',owner.pause_action),('Always on top',owner.top_action),('Launch Seneca when I sign in',owner.startup_action),('Assignment reminders',owner.reminder_action)]:toggle(companion,name,action)
        if not owner.startup_action.isEnabled():
            companion.addWidget(role(QLabel(STARTUP_UNAVAILABLE), 'muted'))
        button(companion,'Text size, reduced motion && quiet hours',owner.open_comfort)
        button(companion,'Personal touches',owner.open_personal)
        self.movement=role(QToolButton(),'expander')
        self.movement.setText('Movement and advanced controls')
        self.movement.setCheckable(True)
        self.movement.setArrowType(Qt.ArrowType.RightArrow)
        self.movement.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.movement_body=QWidget()
        options=QVBoxLayout(self.movement_body)
        options.setContentsMargins(8,0,0,0)
        for name,action in [('Automatic expressions',owner.auto_action),('Teleport around the desktop',owner.roam_action),('Follow the pointer',owner.attention_action),('Battery saver · 30 FPS target',owner.battery_action),('Global quick help · Ctrl+Alt+S',owner.global_help_action)]:toggle(options,name,action)
        button(options,'Perch on a window…',owner.choose_perch).setEnabled(owner.surface_reader.supported)
        button(options,'Perch on the taskbar',owner.perch_taskbar).setEnabled(owner.taskbar_reader.supported)
        row=QHBoxLayout();button(row,'Leave perch',owner.detach_perch);button(row,'Return home',owner.reset_position);options.addLayout(row)
        button(options,'Teleport now',owner.teleport_random)
        preview=QComboBox();preview.setAccessibleName('Preview a movement');preview.addItem('Preview a movement…',None)
        for label,name in [('Stand','idle'),('Look left','left'),('Look right','right'),('Sit','sit'),('Hop','hop'),('Dance','dance'),('Bright eyes','glow')]:preview.addItem(label,name)
        def perform(index):
            if preview.itemData(index):owner.perform(preview.itemData(index));preview.setCurrentIndex(0)
        preview.activated.connect(perform);options.addWidget(preview)
        self.movement_body.hide()
        self.movement.toggled.connect(self.movement_body.setVisible)
        self.movement.toggled.connect(lambda opened:self.movement.setArrowType(Qt.ArrowType.DownArrow if opened else Qt.ArrowType.RightArrow))
        companion.addWidget(self.movement)
        companion.addWidget(self.movement_body)
        companion.addStretch()
        ai=self.page('AI && Voice');note=QLabel('Choose your tutor and voice connections here. Opening settings does not send a request or turn on the microphone.');note.setWordWrap(True);ai.addWidget(note)
        button(ai,'AI tutor connection',lambda:owner.ensure_study().open_connections())
        button(ai,'Microphone, transcription and speakers',lambda:owner.ensure_study().open_voice())
        ai.addStretch()
        privacy=self.page('Privacy && Data');note=QLabel('Your saved connections and study work stay on this PC. Review cloud-sharing choices and keep a backup here.');note.setWordWrap(True);privacy.addWidget(note)
        button(privacy,'Privacy && cloud-sharing controls',owner.open_privacy)
        button(privacy,'Backup && restore',owner.open_backup)
        button(privacy,'Encrypted sync',lambda:owner.open_pilot(page=3))
        if owner.profile:
            saved=QLabel(owner.profile.message);saved.setWordWrap(True);privacy.addWidget(saved);owner.profile.changed.connect(saved.setText)
        privacy.addStretch()
        row=QHBoxLayout();button(row,'Help && About',owner.open_about);button(row,'Back',self.close);layout.addLayout(row)
        self.tabs.currentChanged.connect(self.remember)
        if owner.profile:self.tabs.setCurrentIndex(max(0,min(2,owner.profile.data.get('settings_page',0))))
    def page(self,title):
        scroll=QScrollArea();scroll.setWidgetResizable(True);body=QWidget();body.setObjectName('settingsContent');scroll.setWidget(body);layout=QVBoxLayout(body);layout.setSpacing(12);layout.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize);self.tabs.addTab(scroll,title);return layout
    def remember(self,index):
        if self.owner.profile:self.owner.profile.put('settings_page',index)


class AboutWindow(QDialog):
    def __init__(self,owner):
        super().__init__(owner,WORK_WINDOW);self.setWindowTitle('Seneca · Help & About');self.resize(470,590);self.setMinimumSize(380,360)
        outer=QVBoxLayout(self);scroll=QScrollArea();scroll.setWidgetResizable(True);outer.addWidget(scroll);body=QWidget();scroll.setWidget(body);layout=QVBoxLayout(body)
        from . import __version__
        layout.addWidget(PanelHeader('Support and updates','Help & About','Seneca '+__version__))
        note=QLabel('By Sebastian Canales, Seneca’s original artist and art rights holder.\n\nCtrl+K opens quick actions. F1 opens diagnostics.');note.setWordWrap(True);layout.addWidget(note)
        for name,callback in [('Updates',owner.open_updates),('Report a problem',owner.open_reports),('Help && diagnostics',owner.open_health),('Setup guide',owner.open_setup),('Study tools && local security',lambda:owner.ensure_study().open_tools()),('Retry avatar',owner.retry)]:button(layout,name,callback)
        layout.addStretch();button(layout,'Back',self.close)
