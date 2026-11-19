"""First-run setup in Home. Every choice is local until the student opens a connection."""
from datetime import datetime, timedelta
from PySide6.QtCore import QTime, Qt
from PySide6.QtWidgets import (QCheckBox, QComboBox, QFileDialog, QFormLayout, QHBoxLayout, QLabel,
                               QLineEdit, QListWidget, QPushButton, QStackedWidget, QTimeEdit, QVBoxLayout, QWidget)
from .nudge import MOMENTS, night_time
from .school_core import DAYS, import_ics, manual_class
from .theme import role
from .ui.components import PrimaryButton, Toast, panel_layout

PAGES = ('Your name', 'Your classes', 'AI tutor', 'Study nudges', 'Ready to study')
PRIVACY = 'Study data stays on this device. Review what you share before sending a cloud request.'


class SetupPage(QWidget):
    def __init__(self, owner):
        super().__init__()
        self.owner = owner
        self.classes = {}
        self.meetings = []
        self.manual_specs = {}
        self.data = owner.profile.data if owner.profile else {}
        shell = panel_layout(self)
        self.heading = role(QLabel(), 'title')
        shell.addWidget(self.heading)
        self.steps = QStackedWidget()
        shell.addWidget(self.steps, 1)
        self.message = Toast('')
        shell.addWidget(self.message)
        line = QHBoxLayout()
        self.back = QPushButton('Back')
        self.back.clicked.connect(lambda: self.go(self.steps.currentIndex()-1))
        self.skip = QPushButton('Skip')
        self.skip.clicked.connect(self.skip_step)
        self.next = PrimaryButton('Continue')
        self.next.clicked.connect(self.advance)
        line.addWidget(self.back)
        line.addStretch()
        line.addWidget(self.skip)
        line.addWidget(self.next)
        shell.addLayout(line)

        name = self.page()
        self.name = QLineEdit(self.data.get('student_name', ''))
        self.name.setAccessibleName('Your name')
        self.name.setMaxLength(64)
        self.name.setPlaceholderText('Name or nickname')
        self.name.returnPressed.connect(self.advance)
        name.addWidget(self.name)
        self.label(name, PRIVACY)
        name.addStretch()

        classes = self.page()
        row = QHBoxLayout()
        self.class_names = QLineEdit()
        self.class_names.setMaxLength(2000)
        self.class_names.setAccessibleName('Class names')
        self.class_names.setPlaceholderText('Class names separated by commas')
        self.class_names.returnPressed.connect(self.add_names)
        row.addWidget(self.class_names, 1)
        add = QPushButton('Add')
        add.clicked.connect(self.add_names)
        row.addWidget(add)
        import_button = QPushButton('Import .ics')
        import_button.clicked.connect(self.import_calendar)
        row.addWidget(import_button)
        classes.addLayout(row)
        self.preview = QListWidget()
        self.preview.setAccessibleName('Classes to add')
        classes.addWidget(self.preview, 1)
        self.hours = QCheckBox('Add weekly meeting time for the selected class')
        classes.addWidget(self.hours)
        timetable = QWidget()
        row = QHBoxLayout(timetable)
        row.setContentsMargins(0, 0, 0, 0)
        self.weekday = QComboBox()
        self.weekday.setAccessibleName('Meeting day')
        self.weekday.addItems(DAYS)
        self.begins = QTimeEdit(QTime(9, 0))
        self.begins.setAccessibleName('Class begins')
        self.ends = QTimeEdit(QTime(10, 0))
        self.ends.setAccessibleName('Class ends')
        row.addWidget(self.weekday)
        row.addWidget(self.begins)
        row.addWidget(self.ends)
        save = QPushButton('Set meeting time')
        save.clicked.connect(self.add_manual_meeting)
        row.addWidget(save)
        timetable.hide()
        self.hours.toggled.connect(timetable.setVisible)
        classes.addWidget(timetable)

        ai = self.page()
        self.label(ai, 'Connect your tutor now or set it up later in Settings.')
        self.connection = QPushButton('Open AI connection')
        self.connection.clicked.connect(self.connect_ai)
        ai.addWidget(self.connection)
        ai.addStretch()

        nudges = self.page()
        self.moments = {}
        for key, title in MOMENTS.items():
            box = QCheckBox(title)
            box.setChecked(self.data.get('nudge_moments', {}).get(key, True))
            nudges.addWidget(box)
            self.moments[key] = box
        form = QFormLayout()
        night = night_time(self.data)
        self.night = QTimeEdit(QTime(night.hour, night.minute))
        self.night.setAccessibleName('Night review time')
        form.addRow('Night review time', self.night)
        nudges.addLayout(form)
        nudges.addStretch()

        done = self.page()
        self.label(done, 'Seneca will show your next study suggestion. You can change your choices in Settings.')
        self.usage = QCheckBox('Share anonymous usage counts')
        self.usage.setVisible('usage_opt_in' not in self.data)
        done.addWidget(self.usage)
        from .usage import ENDPOINT
        note = ('Daily counts include app activity, version and OS.' if ENDPOINT else
                'This build stores daily counts locally when enabled.')
        self.label(done, note).setVisible('usage_opt_in' not in self.data)
        done.addStretch()
        self.go(0)

    def page(self):
        widget = QWidget()
        self.steps.addWidget(widget)
        return QVBoxLayout(widget)

    @staticmethod
    def label(layout, text):
        label = QLabel(text)
        label.setTextFormat(Qt.TextFormat.PlainText)
        label.setWordWrap(True)
        layout.addWidget(label)
        return label

    def go(self, index):
        if index < 0:
            if hasattr(self.owner, 'open_today'):
                self.owner.open_today()
            return
        self.steps.setCurrentIndex(index)
        self.heading.setText(PAGES[index])
        self.next.setText('Finish setup' if index == len(PAGES)-1 else 'Continue')
        self.skip.setText('Skip for now' if index == 2 else 'Skip')
        self.message.setText('')
        if index == 0:
            self.name.setFocus()

    def advance(self):
        index = self.steps.currentIndex()
        if index == 1 and not self.add_names():
            return
        if index == len(PAGES)-1:
            self.finish()
        else:
            self.go(index+1)

    def skip_step(self):
        index = self.steps.currentIndex()
        if index == len(PAGES)-1:
            self.usage.setChecked(False)
            self.finish()
        else:
            self.go(index+1)

    def add_names(self):
        names = [name.strip() for name in self.class_names.text().split(',') if name.strip()]
        if any(len(name) > 80 for name in names) or len(self.classes)+len(names) > 80:
            self.message.setText('Use up to 80 classes with names up to 80 characters.')
            return False
        for name in names:
            if name.casefold() not in self.classes:
                self.classes[name.casefold()] = name
                self.preview.addItem(name)
        self.class_names.clear()
        return True

    def import_calendar(self):
        path, _ = QFileDialog.getOpenFileName(self, 'Import class calendar', '', 'Calendar (*.ics)')
        if not path:
            return
        from .exchange_files import read_selected
        try:
            rows, warnings = import_ics(read_selected(path, {'.ics'}))
            if len(rows)+len(self.meetings)>200:
                raise ValueError('Import up to 200 class series.')
            for row in rows:
                name = row['name'][:80]
                if name.casefold() not in self.classes:
                    self.classes[name.casefold()] = name
                    self.preview.addItem(name)
            self.meetings.extend(rows)
            self.message.setText(f'{len(rows)} class series ready to add.' + (f' {len(warnings)} entries could not be imported.' if warnings else ''))
        except (OSError, ValueError) as error:
            self.message.setText(str(error))

    def add_manual_meeting(self):
        row = self.preview.currentItem()
        if row is None or self.ends.time() <= self.begins.time():
            self.message.setText('Choose a class and set an end time after its start.')
            return
        name = row.text()
        now = datetime.now().astimezone().date()
        self.manual_specs[name.casefold()] = manual_class(name, None, self.weekday.currentIndex(),
            self.begins.time().toString('HH:mm'), self.ends.time().toString('HH:mm'),
            now.isoformat(), (now+timedelta(weeks=16)).isoformat())
        self.message.setText(f'Weekly time set for {name}.')

    def connect_ai(self):
        self.owner.ensure_study().open_connections()

    def finish(self):
        owner = self.owner
        if owner.profile:
            model = owner.workspace()
            from copy import deepcopy
            from .workspace_core import Workspace
            staged = Workspace(model.data)
            by_name = {row['name'].casefold(): row['id'] for row in staged.classes}
            for normalized, name in self.classes.items():
                if normalized not in by_name:
                    by_name[normalized] = staged.add_subject(name)['id']
            previous = staged.data.setdefault('school_classes', [])
            imports = {row.get('import_key') for row in previous if row.get('import_key')}
            for row in [*self.meetings, *self.manual_specs.values()]:
                if row.get('import_key') not in imports:
                    series = deepcopy(row)
                    series['subject'] = by_name.get(row['name'][:80].casefold())
                    previous.append(series)
                    if row.get('import_key'):
                        imports.add(row['import_key'])
            if len(previous)>200 or sum(len(row['meetings']) for row in previous)>3000:
                self.message.setText('The timetable is full. Finish setup without the new calendar import.')
                self.meetings.clear()
                self.manual_specs.clear()
                return
            profile = owner.profile
            before = dict(profile.data)
            profile.put('workspace', staged.data)
            profile.put('student_name', self.name.text().strip())
            profile.put('nudge_moments', {key: box.isChecked() for key, box in self.moments.items()})
            profile.put('night_review_time', self.night.time().toString('HH:mm'))
            profile.put('onboarding_complete', True)
            if 'usage_opt_in' not in profile.data:
                profile.put('usage_opt_in', self.usage.isChecked())
            if not profile.flush():
                profile.data = before
                self.message.setText('Setup could not be saved. '+profile.message)
                return
            # Keep existing controllers' data object shared.
            model.data.update(staged.data)
            profile.data['workspace'] = model.data
        if hasattr(owner, 'finish_setup'):
            owner.finish_setup()
        else:
            self.hide()
