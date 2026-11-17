"""A local daily starting point, linked to existing study controllers."""
from datetime import datetime,timedelta
from PySide6.QtCore import Qt,QTimer
from PySide6.QtWidgets import QDialog,QVBoxLayout,QLabel,QPushButton,QHBoxLayout,QListWidget,QListWidgetItem,QSpinBox,QScrollArea,QWidget,QLayout
from .theme import STYLE,PanelHeader,role
from .daily_core import instant,review_queue


class TodayWindow(QDialog):
    def __init__(self,owner):
        super().__init__(owner,Qt.WindowType.Tool);self.owner=owner;self.setWindowTitle('Seneca · Today');self.resize(650,760);self.setMinimumSize(430,360);self.setStyleSheet(STYLE)
        outer=QVBoxLayout(self);scroll=QScrollArea();scroll.setWidgetResizable(True);outer.addWidget(scroll);body=QWidget();body.setObjectName('settingsContent');scroll.setWidget(body);layout=QVBoxLayout(body);layout.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        layout.addWidget(PanelHeader('One step at a time','Today','A clear place to begin.'))
        row=QHBoxLayout();self.button('Courses',owner.open_courses,row);self.button('Weekly summary',owner.open_weekly,row);self.button('Search',owner.open_search,row);self.button('School day',owner.open_school,row);layout.addLayout(row)
        self.school_summary=QLabel();self.school_summary.setWordWrap(True);layout.addWidget(self.school_summary)
        self.summary=role(QLabel(),'status');self.summary.setWordWrap(True);layout.addWidget(self.summary)
        self.resume=QPushButton('Resume conversation');self.resume.clicked.connect(self.resume_chat);layout.addWidget(self.resume)
        layout.addWidget(role(QLabel('Deadlines · overdue and the next seven days'),'section'))
        self.deadlines=QListWidget();self.deadlines.setFixedHeight(100);layout.addWidget(self.deadlines)
        self.block=QLabel();self.block.setWordWrap(True);layout.addWidget(self.block);self.start=QPushButton('Start next 25-minute study block');self.start.clicked.connect(self.start_focus);layout.addWidget(self.start)
        layout.addWidget(role(QLabel('Review queue'),'section'))
        row=QHBoxLayout();row.addWidget(QLabel('Daily goal · distinct items'));self.limit=QSpinBox();self.limit.setRange(1,50);self.limit.setValue(owner.workspace().data.get('review_goal',10));self.limit.valueChanged.connect(self.refresh);row.addWidget(self.limit);self.button('Refresh',self.refresh,row);layout.addLayout(row)
        self.reviews=QListWidget();self.reviews.setFixedHeight(130);self.reviews.itemDoubleClicked.connect(self.start_review);layout.addWidget(self.reviews)
        self.review_button=QPushButton('Review selected / next due item');self.review_button.clicked.connect(self.start_review);layout.addWidget(self.review_button)
        note=QLabel('Matches or recalled cards return in 1, 3, 7, 14, 30, then 60 days. Misses / Again return in 10 minutes. Unreviewed answer keys stay labeled; scheduling does not prove mastery.');note.setWordWrap(True);layout.addWidget(note)
        layout.addWidget(role(QLabel('Topics to revisit'),'section'));self.topics=QListWidget();self.topics.setFixedHeight(90);self.topics.itemDoubleClicked.connect(self.study_topic);layout.addWidget(self.topics);self.button('Study selected topic',self.study_topic,layout)
        for label in self.findChildren(QLabel):label.setTextFormat(Qt.TextFormat.PlainText)
        self.timer=QTimer(self);self.timer.setInterval(60000);self.timer.timeout.connect(self.refresh)
    def button(self,title,callback,layout):
        b=QPushButton(title);b.clicked.connect(callback);layout.addWidget(b);return b
    def refresh(self,*_):
        model=self.owner.workspace();model.data['review_goal']=self.limit.value();study=self.owner.ensure_study();study.persist();now=instant()
        tasks=sorted((t for t in model.data['tasks'] if not t.get('done')),key=lambda t:datetime.fromisoformat(t['due']))
        near=[t for t in tasks if datetime.fromisoformat(t['due'])<=now+timedelta(days=7)]
        from .school_core import meetings
        upcoming=meetings(model.data,now,now+timedelta(days=7))
        self.school_summary.setText((('In class · '+upcoming[0]['name']+' · until '+upcoming[0]['end'].astimezone().strftime('%H:%M')) if upcoming[0]['start']<=now else 'Next class · '+upcoming[0]['name']+' · '+upcoming[0]['start'].astimezone().strftime('%a %H:%M')) if upcoming else 'No class in the next seven days. Open School day to add or review the timetable.')
        self.deadlines.clear()
        for task in near:
            due=datetime.fromisoformat(task['due']);label=('Overdue · ' if due<now else '')+task['name']+' · '+due.astimezone().strftime('%b %d, %I:%M %p')
            item=QListWidgetItem(label);item.setData(Qt.ItemDataRole.UserRole,task['id']);self.deadlines.addItem(item)
        if not near:self.deadlines.addItem('No deadlines due in the next seven days.')
        plan=model.daily_plan(25);self.next_block=plan[0] if plan else None;self.start.setEnabled(bool(plan))
        self.block.setText('Next study block · '+plan[0]['name']+' · '+str(plan[0]['minutes'])+' min' if plan else 'Add an assignment with remaining work to plan a focus block.')
        self.reviews.clear();queue=review_queue(model.data,now,self.limit.value());self.owner.save_workspace()
        for row in queue:
            item=QListWidgetItem(('New · ' if row['new'] else 'Due · ')+row['name']+' · '+row['prompt'].replace('\n',' ')[:100]);item.setData(Qt.ItemDataRole.UserRole,row);self.reviews.addItem(item)
        self.review_button.setEnabled(bool(queue))
        if not queue:self.reviews.addItem('No reviews due. Add practice in Workspace, or return later.')
        self.topics.clear()
        for s in model.data['subjects']:
            for t in s['topics']:
                if len(t.get('done',[]))<3 or 0<t.get('confidence',0)<=2:
                    item=QListWidgetItem(s['name']+' / '+t['name']);item.setData(Qt.ItemDataRole.UserRole,(s['id'],t['id']));self.topics.addItem(item)
                    if self.topics.count()>=5:break
            if self.topics.count()>=5:break
        records=sorted(study.library.records,key=lambda r:r['updated'],reverse=True)
        self.resume_id=records[0]['id'];self.resume.setText('Resume · '+records[0]['title'])
        self.summary.setText(now.astimezone().strftime('%A, %B %d')+f' · {len(near)} deadline(s) nearby · {len(queue)} review item(s) shown')
    def resume_chat(self):
        study=self.owner.ensure_study();study.switch_chat(self.resume_id);self.owner.open_quick_chat()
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
