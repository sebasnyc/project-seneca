"""A local daily starting point, linked to existing study controllers."""
from datetime import datetime,time,timedelta
from PySide6.QtCore import Qt,QTimer
from PySide6.QtWidgets import QDialog,QVBoxLayout,QLabel,QPushButton,QHBoxLayout,QGridLayout,QListWidget,QListWidgetItem,QSpinBox,QScrollArea,QWidget,QLayout
from .ui.components import EmptyState, PrimaryButton, SectionHeader, panel_layout
from .theme import WORK_WINDOW, PanelHeader, role, workspace_card
from .daily_core import instant,review_queue
from .strings import ADD_CLASS, ADD_YOUR_CLASSES, NO_REVIEWS, NO_TOPICS_TODAY, TODAY_DEADLINE, TODAY_REVIEW


class TodayWindow(QDialog):
    def __init__(self,owner,*,embedded=False):
        super().__init__(owner,Qt.WindowType.Widget if embedded else WORK_WINDOW)
        self.owner=owner
        self.embedded=embedded
        self.setWindowTitle('Seneca · Today')
        self.resize(800,760)
        if not embedded:self.setMinimumSize(460,360)

        outer=QVBoxLayout(self);scroll=QScrollArea();scroll.setWidgetResizable(True);outer.addWidget(scroll);body=QWidget();body.setObjectName('settingsContent');scroll.setWidget(body);layout=panel_layout(body);layout.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        if not embedded:layout.addWidget(PanelHeader('Study workspace','Today','',prominent=True))
        self.summary=role(QLabel(),'date')
        self.summary.setWordWrap(True)
        layout.addWidget(self.summary)

        hero, hero_layout = workspace_card('Next up' if embedded else 'Continue studying', 'resume')
        self.resume_title=role(QLabel(),'reading')
        self.resume_title.setWordWrap(True)
        hero_layout.addWidget(self.resume_title)
        self.block=role(QLabel(),'muted')
        self.block.setWordWrap(True)
        hero_layout.addWidget(self.block)
        actions=QHBoxLayout()
        self.resume=PrimaryButton('Resume study');self.resume.clicked.connect(self.next_action);actions.addWidget(self.resume)
        self.start=self.button('Start next study block',self.start_focus,actions)
        self.start.setVisible(not embedded)
        hero_layout.addLayout(actions)
        layout.addWidget(hero)

        if embedded:
            timeline, events = workspace_card('Today’s timeline')
            self.timeline=role(QListWidget(),'flat')
            self.timeline.setAccessibleName('Classes, study blocks and deadlines today')
            self.timeline.setFixedHeight(56)
            self.timeline.itemActivated.connect(self.open_timeline_event)
            events.addWidget(self.timeline)
            layout.addWidget(timeline)
            actions=QHBoxLayout()
            self.inbox_button=self.button('Capture inbox',lambda:owner.open_learning('inbox'),actions)
            self.button('Study with me',lambda:owner.open_learning('session'),actions)
            self.button('Next topics',lambda:owner.open_learning('gaps'),actions)
            layout.addLayout(actions)

        row=QHBoxLayout()
        card, content=workspace_card('Next class')
        self.school_summary=role(QLabel(),'reading')
        self.school_summary.setWordWrap(True)
        content.addWidget(self.school_summary)
        content.addStretch()
        self.button('School day',owner.open_school,content)
        row.addWidget(card,1)
        card, content=workspace_card('Upcoming deadlines')
        self.deadlines=role(QListWidget(),'flat')
        self.deadlines.setMinimumHeight(84)
        self.deadlines.setMaximumHeight(112)
        self.deadlines.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.deadlines.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        content.addWidget(self.deadlines)
        row.addWidget(card,1)
        layout.addLayout(row)

        card, review_layout=workspace_card('Ready to review')
        layout.addWidget(card)
        row=QHBoxLayout();row.addWidget(QLabel('Daily goal'));self.limit=QSpinBox();self.limit.setRange(1,50);self.limit.setValue(owner.workspace().data.get('review_goal',10));self.limit.valueChanged.connect(self.refresh);row.addWidget(self.limit);review_layout.addLayout(row)
        self.reviews=role(QListWidget(),'flat');self.reviews.setFixedHeight(97);self.reviews.itemDoubleClicked.connect(self.start_review);review_layout.addWidget(self.reviews)
        self.review_button=self.button('Start review',self.start_review,review_layout)
        layout.addWidget(SectionHeader('Topics to revisit'));self.topics=QListWidget();self.topics.setFixedHeight(90);self.topics.itemDoubleClicked.connect(self.study_topic);layout.addWidget(self.topics);self.study_topic_button=self.button('Study selected topic',self.study_topic,layout)
        self.topics_empty = EmptyState(NO_TOPICS_TODAY, None)
        layout.addWidget(self.topics_empty)
        if not embedded:
            navigation=QGridLayout()
            navigation.setSpacing(7)
            for index,(label,action) in enumerate([
                ('Classes',owner.open_courses),('Linked notes',owner.open_brain),('Chat',owner.open_study),
                ('Study with me',lambda:owner.open_learning('session')),
                ('Capture inbox',lambda:owner.open_learning('inbox')),('Study room',owner.open_group),
            ]):
                control=QPushButton(label)
                control.clicked.connect(lambda _checked,action=action:action())
                navigation.addWidget(control,index//3,index%3)
            outer.addLayout(navigation)
        shortcuts=QHBoxLayout()
        self.button('Weekly summary',owner.open_weekly,shortcuts)
        self.button('Search',owner.open_search,shortcuts)
        self.button('Mock exam',lambda:owner.open_pilot(),shortcuts)
        layout.addLayout(shortcuts)
        for label in self.findChildren(QLabel):label.setTextFormat(Qt.TextFormat.PlainText)
        self.timer=QTimer(self);self.timer.setInterval(60000);self.timer.timeout.connect(self.refresh)
    def button(self,title,callback,layout):
        b=QPushButton(title);b.clicked.connect(lambda:callback());layout.addWidget(b);return b
    def refresh(self,*_):
        model=self.owner.workspace();model.data['review_goal']=self.limit.value();study=self.owner.ensure_study();study.persist();now=instant()
        tasks=sorted((t for t in model.data['tasks'] if not t.get('done') and not t.get('deadline_cancelled')),key=lambda t:datetime.fromisoformat(t['due']))
        near=[t for t in tasks if datetime.fromisoformat(t['due'])<=now+timedelta(days=7)]
        from .school_core import meetings
        upcoming=meetings(model.data,now,now+timedelta(days=7))
        self.school_summary.setText((('In class · '+upcoming[0]['name']+' · until '+upcoming[0]['end'].astimezone().strftime('%H:%M')) if upcoming[0]['start']<=now else 'Next class · '+upcoming[0]['name']+' · '+upcoming[0]['start'].astimezone().strftime('%a %H:%M')) if upcoming else 'No class in the next seven days. Open Calendar to add a meeting.')
        self.deadlines.clear()
        for task in near:
            due=datetime.fromisoformat(task['due']);label=('Overdue · ' if due<now else '')+task['name']+' · '+due.astimezone().strftime('%b %d, %I:%M %p')
            item=QListWidgetItem(label);item.setToolTip(label);item.setData(Qt.ItemDataRole.UserRole,task['id']);self.deadlines.addItem(item)
        if not near:self.deadlines.addItem('No deadlines due in the next seven days.')
        plan=model.daily_plan(25);self.next_block=plan[0] if plan else None;self.start.setEnabled(bool(plan))
        self.block.setText('Next study block · '+plan[0]['name']+' · '+str(plan[0]['minutes'])+' min' if plan else 'Add an assignment with remaining work to plan a focus block.')
        self.reviews.clear();queue=review_queue(model.data,now,self.limit.value());self.owner.save_workspace()
        for row in queue:
            item=QListWidgetItem(('New · ' if row['new'] else 'Due · ')+row['name']+' · '+row['prompt'].replace('\n',' ')[:100]);item.setData(Qt.ItemDataRole.UserRole,row);self.reviews.addItem(item)
        self.review_button.setEnabled(bool(queue))
        if not queue:self.reviews.addItem(NO_REVIEWS)
        self.topics.clear()
        for s in model.data['subjects']:
            for t in s['topics']:
                if len(t.get('done',[]))<3 or 0<t.get('confidence',0)<=2:
                    item=QListWidgetItem(s['name']+' / '+t['name']);item.setData(Qt.ItemDataRole.UserRole,(s['id'],t['id']));self.topics.addItem(item)
                    if self.topics.count()>=5:break
            if self.topics.count()>=5:break
        records=sorted(study.library.records,key=lambda r:r['updated'],reverse=True)
        self.resume_id=records[0]['id']
        has_classes = bool(model.classes)
        self.resume_title.setText(records[0]['title'] if has_classes else ADD_YOUR_CLASSES)
        self.resume.setText('Resume study' if has_classes else ADD_CLASS)
        self.block.setVisible(has_classes)
        self.topics.setVisible(bool(self.topics.count()))
        self.study_topic_button.setVisible(bool(self.topics.count()))
        self.topics_empty.setVisible(not self.topics.count())
        counts=[f'{n} {words[n!=1]}' for n,words in [(len(near),TODAY_DEADLINE),(len(queue),TODAY_REVIEW)] if n]
        self.summary.setText(' · '.join([now.astimezone().strftime('%A, %B %d'),*counts]))
        if self.embedded:self.refresh_agenda(now, tasks, queue)

    def next_action(self):
        if not self.owner.workspace().classes:
            self.owner.add_class()
        elif self.embedded:
            self.open_next()
        else:
            self.resume_chat()

    def refresh_agenda(self, now, tasks, queue):
        from .school_core import aware, meetings
        data=self.owner.workspace().data
        local=now.astimezone()
        day=datetime.combine(local.date(),time.min).astimezone()
        tomorrow=datetime.combine(local.date()+timedelta(days=1),time.min).astimezone()
        self.timeline.clear()
        events=[(entry['start'], 'Class', entry['name'], None)
                for entry in meetings(data,day,tomorrow)]
        blocks=[b for b in data.get('school_blocks',[]) if not b.get('done')
                and day <= aware(b['start']) < tomorrow]
        events.extend((aware(b['start']), 'Study', b['name'], b['id']) for b in blocks)
        events.extend((aware(t['due']), 'Due', t['name'], t['id']) for t in tasks
                      if day <= aware(t['due']) < tomorrow)
        for begins, kind, name, identity in sorted(events,key=lambda event:event[0]):
            label=f'{begins.astimezone():%H:%M} · {kind} · {name}'
            item=QListWidgetItem(label)
            item.setToolTip(label)
            item.setData(Qt.ItemDataRole.UserRole,(kind,identity))
            self.timeline.addItem(item)
        if not events:self.timeline.addItem('Nothing scheduled today.')
        row_height = self.timeline.sizeHintForRow(0)
        self.timeline.setFixedHeight(min(188, max(42, row_height * min(5,self.timeline.count()) + 16)))
        recent=[event for event in sorted(events,key=lambda event:event[0]) if event[0]>=now]
        self.next_scheduled=recent[0] if recent else None
        if not data["subjects"]:
            self.resume_title.setText(ADD_YOUR_CLASSES)
            self.resume.setText(ADD_CLASS)
        elif self.next_scheduled:
            stamp,kind,name,identity=self.next_scheduled
            self.resume_title.setText(name)
            self.block.setText(f'{kind} · {stamp.astimezone():%H:%M}')
            self.resume.setText({'Class':'Open calendar','Study':'Start study block','Due':'View assignment'}[kind])
        elif self.next_block:
            self.resume_title.setText(self.next_block['name'])
            self.block.setText(f"Study block · {self.next_block['minutes']} min")
            self.resume.setText('Start study block')
        else:
            self.block.setText('Pick up your last conversation.')
            self.resume.setText('Open chat')
        inbox=sum('inbox' in entry.get('tags',[]) for entry in data.get('brain_notes',[]))
        self.inbox_button.setText(f'Capture inbox · {inbox}' if inbox else 'Capture inbox')
        self.review_button.setText(f'Start review · {len(queue)}' if queue else 'Start review')

    def open_next(self):
        if self.next_scheduled:
            _,kind,_,identity=self.next_scheduled
            self.open_timeline_action(kind,identity)
        elif self.next_block:
            self.start_focus()
        else:
            self.resume_chat()

    def open_timeline_event(self, item):
        entry=item.data(Qt.ItemDataRole.UserRole)
        if entry:self.open_timeline_action(*entry)

    def open_timeline_action(self, kind, identity):
        self.owner.open_school()
        school=self.owner.school
        if kind=='Class':
            school.tabs.setCurrentIndex(0)
        elif kind=='Study':
            school.tabs.setCurrentIndex(3)
            school.start_block(identity=identity)
        else:
            school.tabs.setCurrentIndex(2)
            school.mode.setCurrentIndex(0)
            for index in range(school.tasks.topLevelItemCount()):
                task=school.tasks.topLevelItem(index)
                if task.data(0,Qt.ItemDataRole.UserRole)==identity:
                    school.tasks.setCurrentItem(task)
                    break
    def resume_chat(self):
        study=self.owner.ensure_study();study.switch_chat(self.resume_id)
        if study.library.active==self.resume_id:
            (self.owner.open_study if self.embedded else self.owner.open_quick_chat)()
    def start_focus(self):
        if not self.next_block:return
        self.owner.open_workspace();view=self.owner.workspace_view;view.plan()
        for i in range(view.blocks.count()):
            value=view.blocks.item(i).data(Qt.ItemDataRole.UserRole)
            if value['task']==self.next_block['task']:view.blocks.setCurrentRow(i);view.start_block();return
    def start_review(self,*_):
        item=self.reviews.currentItem() or self.reviews.item(0)
        if item is None:return
        row=item.data(Qt.ItemDataRole.UserRole)
        if not row:return
        model=self.owner.workspace();deck=next((d for d in model.data['decks'] if d['id']==row['deck']),None)
        if deck is None:self.refresh();return
        from .workspace_window import PracticeSession
        self.practice=PracticeSession(model,deck,self.owner.save_workspace,self,[row['index']]);self.practice.finished.connect(self.refresh);self.practice.show()
    def study_topic(self,*_):
        item=self.topics.currentItem()
        if item is None:return
        subject,topic=item.data(Qt.ItemDataRole.UserRole);self.owner.open_workspace();view=self.owner.workspace_view
        for i in range(view.tree.topLevelItemCount()):
            parent=view.tree.topLevelItem(i)
            for j in range(parent.childCount()):
                child=parent.child(j);value=child.data(0,Qt.ItemDataRole.UserRole)
                if tuple(value)==(subject,topic):view.tree.setCurrentItem(child);view.study_topic();return
    def showEvent(self,event):super().showEvent(event);self.refresh();self.timer.start()
    def hideEvent(self,event):self.timer.stop();super().hideEvent(event)
