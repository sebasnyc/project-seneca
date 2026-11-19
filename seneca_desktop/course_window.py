"""A student-facing home for persistent courses and original study workflows."""
from datetime import datetime
from copy import deepcopy
from PySide6.QtCore import Qt,QDateTime
from PySide6.QtWidgets import (QDialog,QVBoxLayout,QHBoxLayout,QLabel,QComboBox,QPushButton,QTabWidget,QWidget,QPlainTextEdit,QListWidget,QListWidgetItem,QInputDialog,QMessageBox,QFileDialog,QDateTimeEdit,QSpinBox,QFormLayout,QDialogButtonBox,QCheckBox,QScrollArea,QLayout,QToolButton,QMenu)
from .strings import ADD_CLASS, NO_CLASSES, NO_TOPICS
from .theme import STYLE,PanelHeader,role, WORK_WINDOW
from .workspace_core import key,text
from .course_core import LEVELS,APPROACHES,make_revision,study_pack


class CourseWindow(QDialog):
    def __init__(self,owner):
        super().__init__(owner,WORK_WINDOW);self.owner=owner;self.loading=False;self.player=None;self.lookup=None
        self.setWindowTitle('Seneca · My courses');self.resize(900,760);self.setMinimumSize(600,450);self.setStyleSheet(STYLE)
        layout=QVBoxLayout(self);layout.addWidget(PanelHeader('A place for your learning','Courses','Continue at your own pace.'))
        row=QHBoxLayout();self.courses=QComboBox();self.courses.setAccessibleName('Saved courses');self.courses.currentIndexChanged.connect(self.select_course);row.addWidget(self.courses,1)
        self.topics=QComboBox();self.topics.setAccessibleName('Course topic');self.topics.currentIndexChanged.connect(self.select_topic);row.addWidget(self.topics,1);layout.addLayout(row)
        row=QHBoxLayout();self.button('Today',owner.open_today,row);self.button('Ask Seneca',lambda:self.template('Help me understand'),row);self.button('Continue studying',self.continue_study,row);self.button('Review',self.review,row);layout.addLayout(row)
        self.courses.setPlaceholderText(NO_CLASSES)
        self.topics.setPlaceholderText(NO_TOPICS)
        self.empty_class=QWidget()
        empty=QHBoxLayout(self.empty_class)
        empty.addWidget(QLabel(NO_CLASSES))
        self.button(ADD_CLASS,owner.add_class,empty)
        layout.addWidget(self.empty_class)
        self.tabs=QTabWidget();layout.addWidget(self.tabs,1)
        self.build_notes();self.build_videos();self.build_practice();self.build_plan();self.build_scratch();self.build_terms()
        row=QHBoxLayout();self.button('Manage classes && study material',owner.open_workspace,row)
        more=QToolButton();more.setText('Course actions');more.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup);menu=QMenu(more)
        for name,callback in [('Import syllabus',owner.open_syllabus),('Export revision pack',self.export_revision),('Share study pack',self.export_pack)]:menu.addAction(name,callback)
        menu.addAction('Adaptive course path',lambda:self.owner.open_learning('path',*self.selection()))
        menu.addAction('Learning gaps',lambda:self.owner.open_learning('gaps',*self.selection()))
        menu.addAction('Concept lab',lambda:self.owner.open_learning('lab',*self.selection()))
        menu.addAction('Writing studio',lambda:self.owner.open_learning('writing',*self.selection()))
        menu.addAction('Mock exam',lambda:self.owner.open_pilot(self.selection()[0]))
        menu.addAction('Research library',lambda:self.owner.open_pilot(self.selection()[0],1))
        menu.addAction('Deadline inbox',lambda:self.owner.open_pilot(self.selection()[0],2))
        more.setMenu(menu);row.addWidget(more);layout.addLayout(row)
        self.tabs.currentChanged.connect(self.remember_tab)
        self.status=role(QLabel('Your courses stay on this PC and resume when you return.'),'status');self.status.setWordWrap(True);self.status.setTextFormat(Qt.TextFormat.PlainText);layout.addWidget(self.status)
    def button(self,name,callback,layout):
        b=QPushButton(name);b.clicked.connect(callback);layout.addWidget(b);return b
    def page(self,title):
        page=QWidget();layout=QVBoxLayout(page);layout.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize);scroll=QScrollArea();scroll.setWidgetResizable(True);scroll.setWidget(page);self.tabs.addTab(scroll,title);return layout
    def remember_tab(self,index):
        if self.owner.profile:self.owner.profile.put('course_tab',index)
    def selection(self):return self.courses.currentData(),self.topics.currentData()
    def record(self):
        s,t=self.selection()
        if not s:return None
        model=self.owner.workspace();return model.topic(s,t) if t else model.subject(s)
    def refresh(self):
        previous=self.selection();self.loading=True;self.courses.clear()
        for s in self.owner.workspace().data['subjects']:self.courses.addItem(s['name'],s['id'])
        stored=self.owner.profile.data.get('active_course') if self.owner.profile else None
        self.empty_class.setVisible(self.courses.count()==0)
        i=self.courses.findData(previous[0] or stored);self.courses.setCurrentIndex(max(0,i));self.loading=False;self.select_course()
        if self.owner.profile:self.tabs.setCurrentIndex(max(0,min(5,self.owner.profile.data.get('course_tab',0))))
    def select_course(self,*_):
        if self.loading:return
        s=self.courses.currentData();old=self.topics.currentData() or (self.owner.profile.data.get('active_course_topic') if self.owner.profile else None);self.loading=True;self.topics.clear();self.topics.addItem('Whole course',None)
        if s:
            for t in self.owner.workspace().subject(s)['topics']:self.topics.addItem(t['name'],t['id'])
            if self.owner.profile:self.owner.profile.put('active_course',s)
        self.topics.setCurrentIndex(max(0,self.topics.findData(old)) if s else -1);self.topics.setEnabled(bool(s));self.loading=False;self.select_topic()
    def select_topic(self,*_):
        if self.loading:return
        record=self.record();self.loading=True
        if self.owner.profile:self.owner.profile.put('active_course_topic',self.topics.currentData())
        self.notes.setPlainText(record.get('notes','') if record else '');self.scratch.setPlainText(record.get('scratchpad','') if record else '')
        self.checkpoint.setPlainText(record.get('checkpoint','') if record else '')
        self.level.setCurrentText(record.get('level','General') if record else 'General');self.approach.setCurrentText(record.get('approach','Worked examples') if record else 'Worked examples')
        self.pins.clear();self.glossary.clear();self.rubrics.clear();self.exams.clear()
        for field,widget in [('bookmarks',self.pins),('glossary',self.glossary),('rubrics',self.rubrics),('exams',self.exams)]:
            for item in record.get(field,[]) if record else []:
                label=item.get('title',item.get('term',item.get('text',item.get('name',''))))
                if field=='glossary':label+=' · '+item['definition']
                if field=='exams':
                    due=datetime.fromisoformat(item['due']).astimezone();days=(due.date()-datetime.now().astimezone().date()).days
                    label+=' · '+due.strftime('%b %d')+(' · '+str(days)+' day(s) away' if days>=0 else ' · passed')
                line=QListWidgetItem(label);line.setData(Qt.ItemDataRole.UserRole,item['id'])
                if field=='rubrics':line.setFlags(line.flags()|Qt.ItemFlag.ItemIsUserCheckable);line.setCheckState(Qt.CheckState.Checked if item.get('done') else Qt.CheckState.Unchecked)
                widget.addItem(line)
        s,t=self.selection();self.videos.clear();self.decks.clear()
        for resource in self.owner.workspace().data.get('resources',[]):
            if resource.get('subject')==s and (not t or resource.get('topic')==t):
                item=QListWidgetItem(('Watched · ' if resource.get('watched') else '')+resource['title']+' · '+resource.get('channel',''));item.setData(Qt.ItemDataRole.UserRole,resource['id']);self.videos.addItem(item)
        for deck in self.owner.workspace().data['decks']:
            if deck.get('subject')==s and (not t or deck.get('topic')==t):
                item=QListWidgetItem(deck['name']+' · '+deck['kind']);item.setData(Qt.ItemDataRole.UserRole,deck['id']);self.decks.addItem(item)
        self.canvas.load(record.get('drawing',[]) if record else [])
        self.loading=False
    def save_field(self,field,editor,limit):
        if self.loading:return
        r=self.record()
        if r is None:return
        value=editor.toPlainText()
        if len(value)>limit:self.status.setText('This section reached its text limit. Shorten it before saving.');return
        r[field]=value;self.owner.save_workspace()
    def build_notes(self):
        layout=self.page('Notes');self.button('Open my second brain',lambda:self.owner.open_brain(self.courses.currentData()),layout);self.notes=QPlainTextEdit();self.notes.setPlaceholderText('Notes for this course or topic…');self.notes.textChanged.connect(lambda:self.save_field('notes',self.notes,20000));layout.addWidget(self.notes,1)
        self.checkpoint=QPlainTextEdit();self.checkpoint.setMaximumHeight(80);self.checkpoint.setPlaceholderText('Where should I continue next time?');self.checkpoint.textChanged.connect(lambda:self.save_field('checkpoint',self.checkpoint,1000));layout.addWidget(self.checkpoint)
        row=QHBoxLayout();self.level=QComboBox();self.level.addItems(LEVELS);self.level.currentTextChanged.connect(self.save_preferences);row.addWidget(self.level)
        self.approach=QComboBox();self.approach.addItems(APPROACHES);self.approach.currentTextChanged.connect(self.save_preferences);row.addWidget(self.approach);layout.addLayout(row)
        self.pins=QListWidget();self.pins.setMaximumHeight(110);self.pins.itemDoubleClicked.connect(self.show_pin);layout.addWidget(self.pins)
        self.button('Pin the current tutor answer',self.pin_answer,layout)
    def save_preferences(self,*_):
        if self.loading:return
        r=self.record()
        if r:r.update(level=self.level.currentText(),approach=self.approach.currentText());self.owner.save_workspace()
    def build_videos(self):
        layout=self.page('Videos');note=QLabel('Resources you select for this course. Check the source and explanation; search metadata does not certify accuracy. Videos play through the official YouTube player.');note.setWordWrap(True);layout.addWidget(note)
        self.videos=QListWidget();self.videos.itemDoubleClicked.connect(self.play_video);layout.addWidget(self.videos,1)
        row=QHBoxLayout();self.button('Find / add a video',self.find_video,row);self.button('Play selected video',self.play_video,row);self.button('Remove saved link',self.remove_video,row);layout.addLayout(row)
        row=QHBoxLayout();self.button('Mark watched',lambda:self.set_video_watched(True),row);self.button('Mark unwatched',lambda:self.set_video_watched(False),row);layout.addLayout(row)
    def set_video_watched(self,watched):
        item=self.videos.currentItem()
        if item is None:self.status.setText('Choose a saved video first.');return
        identity=item.data(Qt.ItemDataRole.UserRole)
        resource=next((v for v in self.owner.workspace().data.get('resources',[]) if v['id']==identity),None)
        if resource is None:return
        from .video_core import mark_watched
        mark_watched(resource,watched);self.owner.save_workspace();self.select_topic()
        for i in range(self.videos.count()):
            if self.videos.item(i).data(Qt.ItemDataRole.UserRole)==identity:self.videos.setCurrentRow(i);break
        self.status.setText('Marked watched and saved. You can mark it unwatched anytime.' if watched else 'Marked unwatched and saved.')
    def find_video(self):
        s,t=self.selection()
        if not s:self.status.setText('Add a course in Manage subjects first.');return
        from .video_window import VideoSearch
        model=self.owner.workspace()
        def save(v):model.data.setdefault('resources',[]).append({'id':key(),**v,'subject':s,'topic':t});self.owner.save_workspace();self.select_topic()
        self.lookup=VideoSearch(self.owner,model.subject(s),model.topic(s,t) if t else None,save,self);self.lookup.show()
    def play_video(self,*_):
        item=self.videos.currentItem()
        if item is None:return
        resource=next((v for v in self.owner.workspace().data.get('resources',[]) if v['id']==item.data(Qt.ItemDataRole.UserRole)),None)
        if resource:
            from .video_window import VideoWindow
            if self.player:self.player.close()
            self.player=VideoWindow(resource['video'],self);self.player.show()
    def remove_video(self):
        item=self.videos.currentItem()
        if item is None:return
        if QMessageBox.question(self,'Remove saved link?','Remove this link from the course? The video on YouTube is unchanged.',QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.Cancel,QMessageBox.StandardButton.Cancel)!=QMessageBox.StandardButton.Yes:return
        model=self.owner.workspace();model.data['resources']=[v for v in model.data.get('resources',[]) if v['id']!=item.data(Qt.ItemDataRole.UserRole)];self.owner.save_workspace();self.select_topic()
    def build_practice(self):
        layout=self.page('Practice');self.decks=QListWidget();layout.addWidget(self.decks,1)
        row=QHBoxLayout();self.button('Start saved practice',self.start_practice,row);self.button('Five-minute review',lambda:self.start_practice(short=True),row);layout.addLayout(row)
        self.templates=QComboBox();self.templates.addItems(['Quiz me','Prepare for an exam','Help me explain this back','Hints for a problem']);layout.addWidget(self.templates)
        self.button('Use this study template',lambda:self.template(self.templates.currentText()),layout)
        self.button('Generate reviewed quiz / flashcards',self.generate_practice,layout)
    def start_practice(self,*_,short=False):
        item=self.decks.currentItem()
        if item is None:self.status.setText('Choose a saved deck, or generate reviewed practice.');return
        deck=next(d for d in self.owner.workspace().data['decks'] if d['id']==item.data(Qt.ItemDataRole.UserRole))
        from .workspace_window import PracticeSession
        self.practice=PracticeSession(self.owner.workspace(),deck,self.owner.save_workspace,self,list(range(min(5,len(deck['items'])))) if short else None);self.practice.show()
        if short:self.status.setText('A short set of up to five items. Five minutes is a suggested budget, not a forced timer.')
    def generate_practice(self):
        self.sync_workspace();self.owner.workspace_view.tabs.setCurrentIndex(3);self.owner.workspace_view.generate_practice()
    def sync_workspace(self):
        s,t=self.selection();self.owner.open_workspace();v=self.owner.workspace_view
        for i in range(v.tree.topLevelItemCount()):
            parent=v.tree.topLevelItem(i)
            for item in [parent]+[parent.child(j) for j in range(parent.childCount())]:
                if tuple(item.data(0,Qt.ItemDataRole.UserRole))==(s,t):v.tree.setCurrentItem(item);return
    def template(self,prefix):
        r=self.record()
        if r is None:self.status.setText('Choose or add a course first.');return
        self.sync_workspace()
        if not self.owner.workspace_view.study_topic():return
        study=self.owner.ensure_study()
        if study.conversation.pending:return
        draft=prefix+' about '+r['name']+'. Level: '+r.get('level','General')+'. Approach: '+r.get('approach','Worked examples')+'.'
        if prefix=='Help me explain this back':draft+=' Ask me to explain one idea, then help me find gaps.'
        existing=study.input.toPlainText().strip()
        study.input.setPlainText(existing+'\n\n'+draft if existing else draft);self.owner.open_quick_chat()
    def continue_study(self):
        self.sync_workspace();self.owner.workspace_view.study_topic()
        r=self.record()
        if r and r.get('checkpoint'):self.status.setText('Continue here: '+r['checkpoint'])
    def review(self):self.owner.open_today()
    def build_plan(self):
        layout=self.page('Plan');self.button('School day · timetable, assignments and catch-up plan',self.owner.open_school,layout);self.exams=QListWidget();self.exams.setMaximumHeight(130);layout.addWidget(self.exams)
        row=QHBoxLayout();self.button('Add exam',self.add_exam,row);self.button('Make exam study blocks',self.exam_blocks,row);layout.addLayout(row)
        layout.addWidget(QLabel('Rubric checklist · your checks, not an automatic grade'))
        self.rubrics=QListWidget();self.rubrics.itemChanged.connect(self.rubric_changed);layout.addWidget(self.rubrics,1)
        row=QHBoxLayout();self.button('Add checklist criteria',self.add_rubric,row);self.button('Remove selected criterion',self.remove_rubric,row);layout.addLayout(row)
    def add_exam(self):
        r=self.record()
        if r is None:return
        d=QDialog(self);d.setWindowTitle('Plan an exam');f=QFormLayout(d)
        from PySide6.QtWidgets import QLineEdit
        name=QLineEdit();f.addRow('Exam',name);due=QDateTimeEdit(QDateTime.currentDateTime().addDays(7));due.setCalendarPopup(True);f.addRow('When',due)
        minutes=QSpinBox();minutes.setRange(5,600);minutes.setValue(120);f.addRow('Total study minutes',minutes)
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel);buttons.accepted.connect(d.accept);buttons.rejected.connect(d.reject);f.addRow(buttons)
        if d.exec()!=QDialog.DialogCode.Accepted:return
        try:value=text(name.text())
        except ValueError as e:self.status.setText(str(e));return
        r.setdefault('exams',[]).append({'id':key(),'name':value,'due':due.dateTime().toPython().astimezone().isoformat(),'minutes':minutes.value()});self.owner.save_workspace();self.select_topic()
    def exam_blocks(self):
        item=self.exams.currentItem();r=self.record()
        if item is None or r is None:return
        exam=next(e for e in r['exams'] if e['id']==item.data(Qt.ItemDataRole.UserRole));s,t=self.selection();model=self.owner.workspace()
        if any(a.get('exam')==exam['id'] for a in model.data['tasks']):self.status.setText('This exam already has study blocks. Edit or remove those assignments in Workspace.');return
        from datetime import timedelta
        due=datetime.fromisoformat(exam['due']);now=datetime.now().astimezone()
        if due<=now:self.status.setText('Choose a future exam date before planning.');return
        blocks=[];left=exam['minutes'];count=(left+24)//25
        for i in range(count):
            n=min(25,left);when=now+(due-now)*(i+1)/(count+1);blocks.append((n,when));left-=n
        if QMessageBox.question(self,'Add study blocks?',f'Add {len(blocks)} editable assignments totaling {exam["minutes"]} minutes before {exam["name"]}?',QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.Cancel,QMessageBox.StandardButton.Cancel)!=QMessageBox.StandardButton.Yes:return
        for i,(n,when) in enumerate(blocks):
            task=model.add_task(exam['name']+f' · review {i+1}',when.isoformat(),max(5,n),s,t);task['minutes']=n;task['exam']=exam['id']
        self.owner.save_workspace();self.status.setText('Exam review blocks added. Their dates and completion remain under your control.')
    def add_rubric(self):
        r=self.record()
        if r is None:return
        value,ok=QInputDialog.getMultiLineText(self,'Add rubric criteria','One criterion per line')
        if not ok:return
        rows=[v.strip() for v in value.splitlines() if v.strip()]
        if len(rows)>50 or any(len(v)>500 for v in rows):self.status.setText('Use up to 50 criteria of 500 characters.');return
        r.setdefault('rubrics',[]).extend({'id':key(),'text':v,'done':False} for v in rows);self.owner.save_workspace();self.select_topic()
    def rubric_changed(self,item):
        if self.loading or self.record() is None:return
        for v in self.record().get('rubrics',[]):
            if v['id']==item.data(Qt.ItemDataRole.UserRole):v['done']=item.checkState()==Qt.CheckState.Checked
        self.owner.save_workspace()
    def remove_rubric(self):
        item=self.rubrics.currentItem();r=self.record()
        if item is None or r is None:return
        r['rubrics']=[v for v in r.get('rubrics',[]) if v['id']!=item.data(Qt.ItemDataRole.UserRole)];self.owner.save_workspace();self.select_topic()
    def build_scratch(self):
        layout=self.page('Scratchpad');self.scratch=QPlainTextEdit();self.scratch.setPlaceholderText('Work through a problem here. Nothing is sent automatically.');self.scratch.textChanged.connect(lambda:self.save_field('scratchpad',self.scratch,20000));layout.addWidget(self.scratch,1)
        self.button('Put scratchpad into an unsent question',self.use_scratch,layout)
        from .scratch_canvas import ScratchCanvas
        self.canvas=ScratchCanvas();self.canvas.changed.connect(self.save_drawing);layout.addWidget(self.canvas,1)
        row=QHBoxLayout();self.button('Undo stroke',self.canvas.undo,row);self.button('Clear drawing',self.canvas.clear,row);layout.addLayout(row)
    def save_drawing(self):
        if not self.loading and self.record() is not None:self.record()['drawing']=self.canvas.strokes.copy();self.owner.save_workspace()
    def use_scratch(self):
        if len(self.scratch.toPlainText())>7000:self.status.setText('Choose up to 7,000 characters for one question.');return
        self.template('Help me check my reasoning')
        study=self.owner.ensure_study()
        if not study.conversation.pending and (study.subject_id,study.topic_id)==self.selection():study.input.appendPlainText(self.scratch.toPlainText())
    def build_terms(self):
        layout=self.page('Glossary');self.glossary=QListWidget();layout.addWidget(self.glossary,1)
        row=QHBoxLayout();self.button('Add / edit term',self.edit_term,row);self.button('Remove selected term',self.remove_term,row);layout.addLayout(row)
    def edit_term(self):
        r=self.record()
        if r is None:return
        selected=self.glossary.currentItem();old=next((v for v in r.get('glossary',[]) if selected and v['id']==selected.data(Qt.ItemDataRole.UserRole)),None)
        term,ok=QInputDialog.getText(self,'Course glossary','Term',text=old['term'] if old else '')
        if not ok:return
        definition,ok=QInputDialog.getMultiLineText(self,'Reviewed definition','Definition',old['definition'] if old else '')
        if not ok:return
        try:term=text(term,120);definition=text(definition,2000)
        except ValueError as e:self.status.setText(str(e));return
        if old:old.update(term=term,definition=definition)
        else:r.setdefault('glossary',[]).append({'id':key(),'term':term,'definition':definition})
        self.owner.save_workspace();self.select_topic()
    def remove_term(self):
        item=self.glossary.currentItem();r=self.record()
        if item is None or r is None:return
        r['glossary']=[v for v in r.get('glossary',[]) if v['id']!=item.data(Qt.ItemDataRole.UserRole)];self.owner.save_workspace();self.select_topic()
    def pin_answer(self):
        r=self.record();study=self.owner.ensure_study();answer=next((m['content'] for m in reversed(study.conversation.messages) if m['role']=='assistant'),'')
        if r is None or not answer:self.status.setText('Choose a course and a tutor answer first.');return
        if len(answer)>20000:self.status.setText('This answer is too long to pin. Copy a shorter excerpt into Notes.');return
        title,ok=QInputDialog.getText(self,'Pin to selected course / topic','Name for this answer',text='Saved explanation')
        if not ok:return
        try:title=text(title,120)
        except ValueError as e:self.status.setText(str(e));return
        r.setdefault('bookmarks',[]).append({'id':key(),'title':title,'text':answer});self.owner.save_workspace();self.select_topic()
    def show_pin(self,*_):
        item=self.pins.currentItem();r=self.record()
        if item is None or r is None:return
        pin=next(v for v in r['bookmarks'] if v['id']==item.data(Qt.ItemDataRole.UserRole));d=QDialog(self);d.setWindowTitle(pin['title']);d.resize(650,600);layout=QVBoxLayout(d)
        from .conversation_view import ConversationView
        view=ConversationView();view.append_message('PINNED ANSWER',pin['text'],formatted=True);layout.addWidget(view);d.exec()
    def export_revision(self):
        s,_=self.selection()
        if not s:return
        answer=QMessageBox.question(self,'Include answer keys?','Include saved quiz answers and flashcard backs in the revision pack?',QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No|QMessageBox.StandardButton.Cancel,QMessageBox.StandardButton.No)
        if answer==QMessageBox.StandardButton.Cancel:return
        try:
            raw=make_revision(self.owner.workspace(),s,answer==QMessageBox.StandardButton.Yes)
            path,_=QFileDialog.getSaveFileName(self,'New Markdown revision pack','Seneca-revision.md','Markdown (*.md)')
            if not path:return
            from .tool_files import save_new,directory_identity,selected_path,parent_guard
            from types import SimpleNamespace
            import os
            p=selected_path(path)
            with parent_guard(p) as parent:identity=directory_identity(os.fstat(parent.fd) if parent.fd is not None else os.stat(p.parent))
            save_new(SimpleNamespace(path=path,text=raw,parent_identity=identity));self.status.setText('Revision pack saved to a new file.')
        except (OSError,ValueError) as e:self.status.setText(str(e))
    def export_pack(self):
        s,_=self.selection()
        if not s:return
        self.owner.open_backup();backup=self.owner.backups
        from .backup_core import encode,write_backup
        data=study_pack(self.owner.workspace(),s,False)
        if not backup.review('Share study pack · review the exact contents',data):return
        try:
            raw=encode(data)
            if backup.protect.isChecked():
                password=backup.password(True)
                if password is None:return
                from .backup_crypto import encrypt
                raw=encrypt(raw,password)
            path,_=QFileDialog.getSaveFileName(self,'New study pack file','Seneca-course.seneca-backup','Seneca pack (*.seneca-backup)')
            if path:write_backup(path,raw);self.status.setText('Study pack saved. Share the file yourself; classmates import it through Backup / restore. Personal chat, progress and source documents were excluded.')
        except (OSError,ValueError) as e:self.status.setText(str(e))
    def showEvent(self,event):super().showEvent(event);self.refresh()
    def closeEvent(self,event):
        if self.player:self.player.close()
        if self.lookup:self.lookup.close()
        event.accept()
