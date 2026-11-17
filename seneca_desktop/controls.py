"""All companion controls live here; closing this window leaves Seneca alone."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog,QVBoxLayout,QLabel,QCheckBox,QHBoxLayout,QPushButton,QComboBox,QGroupBox,QScrollArea,QWidget

from .theme import STYLE, PanelHeader, role

class ControlsWindow(QDialog):
    def __init__(self,owner):
        super().__init__(owner,Qt.WindowType.Tool)
        self.setWindowTitle('Seneca · Settings');self.resize(480,800)
        self.setStyleSheet(STYLE)
        self.setMinimumSize(400,360)
        outer=QVBoxLayout(self);scroll=QScrollArea();scroll.setWidgetResizable(True);outer.addWidget(scroll)
        content=QWidget();content.setObjectName("settingsContent");scroll.setWidget(content)
        layout=QVBoxLayout(content);layout.setContentsMargins(22,20,22,20);layout.setSpacing(12)
        layout.addWidget(PanelHeader('Companion controls','Settings','Ancient soul. Future companion.'))
        hint=QLabel('Right-click or double-click Seneca to return here.\nDrag him to move. Closing Settings leaves him on his own.');hint.setWordWrap(True);layout.addWidget(hint)
        role(owner.state,'status');layout.addWidget(owner.state)
        def button(text,callback,row=None):
            b=QPushButton(text);b.clicked.connect(callback);(row or layout).addWidget(b);return b
        role(button('Today · deadlines and review',owner.open_today),'primary')
        button('Open study workspace',owner.open_workspace)
        button('My courses · videos and notes',owner.open_courses)
        button('Quick actions · Ctrl+K',owner.open_palette)
        button('Search my study material',owner.open_search)
        button('Weekly study summary',owner.open_weekly)
        button('Privacy controls',owner.open_privacy)
        button('Report a problem',owner.open_reports)
        button('Reading and quiet hours',owner.open_comfort)
        quiet=QCheckBox('Quiet Study · mute companion and pause roaming');quiet.setChecked(owner.quiet);quiet.toggled.connect(owner.set_quiet);self.quiet_box=quiet;layout.addWidget(quiet)
        button('Syllabus to plan',owner.open_syllabus)
        button('Backup and restore',owner.open_backup)
        button('Quick text / microphone',owner.open_quick_chat)
        button('Open full conversation · Mainframe',owner.open_study)
        button('Study tools & local security',lambda:owner.ensure_study().open_tools())
        button('Setup guide',owner.open_setup)
        button('Help and diagnostics · F1',owner.open_health)
        button('Updates…',owner.open_updates)
        if owner.profile:
            saved=QLabel(owner.profile.message);saved.setWordWrap(True);layout.addWidget(saved)
            owner.profile.changed.connect(saved.setText)
        group=QGroupBox('Companion');options=QVBoxLayout(group)
        for text,action in [('Automatic expressions',owner.auto_action),('Teleport around the desktop',owner.roam_action),('Follow the pointer',owner.attention_action),('Always on top',owner.top_action),('Gentle sounds',owner.sound_action),('Pause motion',owner.pause_action),('Battery saver · 30 FPS target',owner.battery_action),('Launch Seneca when I sign in',owner.startup_action),('Assignment reminders',owner.reminder_action),('Global quick help · Ctrl+Alt+S',owner.global_help_action)]:
            box=QCheckBox(text);box.setChecked(action.isChecked());box.setEnabled(action.isEnabled())
            action.toggled.connect(box.setChecked);action.changed.connect(lambda a=action,b=box:b.setEnabled(a.isEnabled()))
            box.toggled.connect(lambda v,a=action:a.trigger() if a.isChecked()!=v else None);options.addWidget(box)
        layout.addWidget(group)
        row=QHBoxLayout();button('Teleport now',owner.teleport_random,row);button('Perch on a window…',owner.choose_perch,row).setEnabled(owner.surface_reader.supported);layout.addLayout(row)
        button('Perch on the taskbar',owner.perch_taskbar).setEnabled(owner.taskbar_reader.supported)
        row=QHBoxLayout();button('Leave perch',owner.detach_perch,row);button('Return home',owner.reset_position,row);layout.addLayout(row)
        preview=QComboBox();preview.setAccessibleName('Preview a movement');preview.addItem('Preview a movement…',None)
        for label,name in [('Stand','idle'),('Look left','left'),('Look right','right'),('Sit','sit'),('Hop','hop'),('Dance','dance'),('Bright eyes','glow')]:preview.addItem(label,name)
        def perform(index):
            if preview.itemData(index):owner.perform(preview.itemData(index));preview.setCurrentIndex(0)
        preview.activated.connect(perform);layout.addWidget(preview)
        row=QHBoxLayout();button('Retry avatar',owner.retry,row);button('Quit Seneca',owner.request_quit,row);layout.addLayout(row)
        button('Back to Seneca',self.close)
        layout.addWidget(role(QLabel('IVORY / GOLD   ·   SENECA COMPANION'),'section'))
