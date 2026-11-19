"""A local daily starting point, linked to existing study controllers."""
from datetime import datetime,timedelta
from pathlib import Path
from PySide6.QtCore import Qt,QTimer
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QDialog,QVBoxLayout,QLabel,QPushButton,QHBoxLayout,QGridLayout,QListWidget,QListWidgetItem,QSpinBox,QScrollArea,QWidget,QLayout
from .theme import WORK_WINDOW,WORKSPACE_STYLE,PanelHeader,role,workspace_card
from .daily_core import instant,review_queue


class TodayWindow(QDialog):
    def __init__(self,owner):
        super().__init__(owner,WORK_WINDOW)
        self.owner=owner
        self.setWindowTitle('Seneca · Today')
        self.resize(800,760)
        self.setMinimumSize(460,360)
        self.setStyleSheet(WORKSPACE_STYLE)
        outer=QVBoxLayout(self);scroll=QScrollArea();scroll.setWidgetResizable(True);outer.addWidget(scroll);body=QWidget();body.setObjectName('settingsContent');scroll.setWidget(body);layout=QVBoxLayout(body);layout.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        layout.setSpacing(12)
        layout.addWidget(PanelHeader('Study workspace','Today',''))
        self.summary=role(QLabel(),'muted')
        self.summary.setWordWrap(True)
        layout.addWidget(self.summary)

        hero, hero_layout = workspace_card('Continue studying', 'resume')
        row = QHBoxLayout()
        actions = QVBoxLayout()
        self.resume_title = role(QLabel(),'reading')
        self.resume_title.setWordWrap(True)
        actions.addWidget(self.resume_title)
        self.resume=role(self.button('Resume study',self.resume_chat,actions),'primary')
        self.block=role(QLabel(),'muted')
        self.block.setWordWrap(True)
        actions.addWidget(self.block)
        self.start=self.button('Start next study block',self.start_focus,actions)
        row.addLayout(actions,1)
        avatar=QLabel()
        art=Path(__file__).parent/'assets'/'seneca.png'
        avatar.setPixmap(QPixmap(str(art)).scaled(90,90,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation))
        row.addWidget(avatar,0,Qt.AlignmentFlag.AlignVCenter)
        hero_layout.addLayout(row)
        layout.addWidget(hero)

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
        content.addWidget(self.deadlines)
        row.addWidget(card,1)
        layout.addLayout(row)

        card, review_layout=workspace_card('Ready to review')
        layout.addWidget(card)
        row=QHBoxLayout();row.addWidget(QLabel('Daily goal'));self.limit=QSpinBox();self.limit.setRange(1,50);self.limit.setValue(owner.workspace().data.get('review_goal',10));self.limit.valueChanged.connect(self.refresh);row.addWidget(self.limit);self.button('Refresh',self.refresh,row);review_layout.addLayout(row)
        self.reviews=role(QListWidget(),'flat');self.reviews.setFixedHeight(97);self.reviews.itemDoubleClicked.connect(self.start_review);review_layout.addWidget(self.reviews)
        self.review_button=self.button('Review selected or next item',self.start_review,review_layout)
        layout.addWidget(role(QLabel('Topics to revisit'),'section'));self.topics=QListWidget();self.topics.setFixedHeight(90);self.topics.itemDoubleClicked.connect(self.study_topic);layout.addWidget(self.topics);self.button('Study selected topic',self.study_topic,layout)
        navigation=QGridLayout()
        for index,(label,action) in enumerate([
            ('Courses',owner.open_courses),('Second Brain',owner.open_brain),('Mainframe',owner.open_study),
            ('Study with me',lambda:owner.open_learning('session')),
            ('Capture inbox',lambda:owner.open_learning('inbox')),('Study room',owner.open_group),
        ]):
            control=QPushButton(label);control.clicked.connect(lambda _checked,action=action:action())
            navigation.addWidget(control,index//3,index%3)
        outer.addLayout(navigation)
        shortcuts=QHBoxLayout()
        self.button('Weekly summary',owner.open_weekly,shortcuts)
        self.button('Search',owner.open_search,shortcuts)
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
        self.resume_id=records[0]['id']
        self.resume_title.setText(records[0]['title'])
        self.summary.setText(now.astimezone().strftime('%A, %B %d')+f' · {len(near)} deadline(s) nearby · {len(queue)} review item(s) shown')
    def resume_chat(self):
        study=self.owner.ensure_study();study.switch_chat(self.resume_id)
        if study.library.active==self.resume_id:self.owner.open_quick_chat()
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
