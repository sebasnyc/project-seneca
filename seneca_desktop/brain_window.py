"""Local second-brain notebook, native graph and student-owned chronology."""
from datetime import datetime
from PySide6.QtCore import Qt,QTimer,QRectF
from PySide6.QtGui import QColor,QPen,QBrush,QPainter
from PySide6.QtWidgets import (QDialog,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,QComboBox,QLineEdit,QPlainTextEdit,QListWidget,QListWidgetItem,QSplitter,QWidget,QTabWidget,QInputDialog,QMessageBox,QFormLayout,QDialogButtonBox,QGraphicsScene,QGraphicsView,QGraphicsRectItem,QGraphicsTextItem,QFileDialog)
from .theme import WORKSPACE_STYLE,PanelHeader,role, WORK_WINDOW
from .workspace_core import key
from .brain_core import new_note,update_note,LINK,resolve_link,backlinks,graph_nodes,graph_edges,add_relationship,timeline,stamp
from .graph_layout import arrange_map,neighbors


class BrainWindow(QDialog):
    def __init__(self,owner):
        super().__init__(owner,WORK_WINDOW);self.owner=owner;self.loading=False;self.current=None;self.resume_note=owner.workspace().data.get('brain_editor_draft',{}).get('note');self.trash=None;self.board_window=None
        self.setWindowTitle('Seneca · Second Brain');self.resize(1000,800);self.setMinimumSize(650,450);self.setStyleSheet(WORKSPACE_STYLE)
        layout=QVBoxLayout(self);layout.addWidget(PanelHeader('Keep ideas connected','Second brain','Your words. Your connections. Kept close.'))
        row=QHBoxLayout();self.scope=QComboBox();self.scope.addItem('All courses',None)
        for s in owner.workspace().data['subjects']:self.scope.addItem(s['name'],s['id'])
        self.scope.currentIndexChanged.connect(self.change_scope);row.addWidget(self.scope);self.search=QLineEdit();self.search.setPlaceholderText('Find a title, phrase or #tag…');self.search.textChanged.connect(self.refresh_list);row.addWidget(self.search,1);layout.addLayout(row)
        self.tabs=QTabWidget();layout.addWidget(self.tabs,1);self.build_notes();self.build_boards();self.build_map();self.build_timeline()
        self.status=role(QLabel('Notes stay local. [[Note title]] creates a connection; ambiguous titles are never guessed.'),'status');self.status.setWordWrap(True);self.status.setTextFormat(Qt.TextFormat.PlainText);layout.addWidget(self.status)
        self.timer=QTimer(self);self.timer.setSingleShot(True);self.timer.setInterval(600);self.timer.timeout.connect(self.save)
        self.tabs.currentChanged.connect(self.refresh_views);self.refresh_list(select_id=self.resume_note,save_current=False)
        for label in self.findChildren(QLabel):label.setWordWrap(True)
    @property
    def data(self):return self.owner.workspace().data
    def button(self,row,name,action):
        b=QPushButton(name);b.clicked.connect(action);row.addWidget(b);return b
    def page(self,name):
        w=QWidget();layout=QVBoxLayout(w);self.tabs.addTab(w,name);return layout
    def build_notes(self):
        layout=self.page('Notes');split=QSplitter();layout.addWidget(split,1);left=QWidget();ll=QVBoxLayout(left);self.list=QListWidget();self.list.currentItemChanged.connect(self.pick_note);ll.addWidget(self.list,1)
        self.button(ll,'Capture selection',self.capture_selection);self.button(ll,'Ask across notes',lambda:self.owner.open_learning('ask',self.scope.currentData()));self.button(ll,'Capture inbox',lambda:self.owner.open_learning('inbox',self.scope.currentData()));self.button(ll,'New note',self.create_note);self.button(ll,'Bring course notes here',self.bring_course);self.button(ll,'Import Markdown note',self.import_markdown);split.addWidget(left)
        right=QWidget();rr=QVBoxLayout(right);self.title=QLineEdit();self.title.setPlaceholderText('Note title');self.title.setMaxLength(120);rr.addWidget(self.title)
        self.tags=QLineEdit();self.tags.setPlaceholderText('Tags, separated by commas');self.tags.setMaxLength(1000);rr.addWidget(self.tags)
        self.body=QPlainTextEdit();self.body.setPlaceholderText('Write freely. Use [[Another note]] to connect an idea.');rr.addWidget(self.body,2)
        for w in (self.title,self.tags):w.textEdited.connect(self.schedule_save)
        self.body.textChanged.connect(self.schedule_save)
        row=QHBoxLayout();self.button(row,'Save',self.save);self.button(row,'Ask tutor…',self.ask);self.button(row,'Practice this note…',self.practice_note);rr.addLayout(row)
        self.details=QTabWidget();rr.addWidget(self.details,1)
        self.links=QListWidget();self.links.itemActivated.connect(self.follow_link);self.details.addTab(self.links,'Links / backlinks')
        self.sources=QListWidget();self.sources.itemChanged.connect(self.sources_changed);self.details.addTab(self.sources,'Sources')
        from .conversation_view import ConversationView
        self.ai=ConversationView();self.details.addTab(self.ai,'AI interpretations')
        row=QHBoxLayout();self.button(row,'Keep AI interpretation',self.attach_ai);self.button(row,'Evidence passages',self.interpretation_sources);rr.addLayout(row)
        row=QHBoxLayout();self.button(row,'Original / saved versions',self.history);self.button(row,'Export Markdown',self.export_markdown);rr.addLayout(row);row=QHBoxLayout();self.button(row,'Delete note',self.delete_note);self.button(row,'Undo deletion',self.undo_delete);rr.addLayout(row)
        split.addWidget(right);split.setSizes([230,740])
    def schedule_save(self,*_):
        if not self.loading and self.current:
            if len(self.body.toPlainText())>500000:
                self.body.undo();self.status.setText('This input exceeded the 500,000-character draft limit and was not added.');return
            self.timer.start()
    def save(self):
        if not self.current or self.loading:return True
        self.timer.stop();note=next((n for n in self.data.get('brain_notes',[]) if n['id']==self.current),None)
        if note is None:return True
        try:update_note(self.data,note,self.title.text(),self.body.toPlainText(),[v.strip() for v in self.tags.text().split(',') if v.strip()])
        except ValueError as e:
            self.data['brain_editor_draft']={'note':note['id'],'title':self.title.text(),'body':self.body.toPlainText(),'tags':self.tags.text()};self.owner.save_workspace();self.status.setText(str(e)+' Your unfinished draft is kept locally.');return False
        if self.data.get('brain_editor_draft',{}).get('note')==note['id']:self.data.pop('brain_editor_draft',None)
        self.owner.save_workspace();self.status.setText('Saved locally · original and up to 19 recent versions retained.');self.render_details(note)
        for i in range(self.list.count()):
            item=self.list.item(i)
            if item.data(Qt.ItemDataRole.UserRole)==note['id']:item.setText(note['title'])
        return True
    def refresh_list(self,*_,select_id=None,save_current=True):
        if save_current and not self.save():return
        self.loading=True;previous=select_id or self.current;self.list.clear();q=self.search.text().casefold();subject=self.scope.currentData()
        for n in self.data.get('brain_notes',[]):
            hay=(n['title']+' '+n['body']+' '+' '.join(n.get('tags',[]))).casefold()
            if (subject is None or n.get('subject')==subject) and all(w.lstrip('#') in hay for w in q.split()):
                item=QListWidgetItem(n['title']);item.setData(Qt.ItemDataRole.UserRole,n['id']);self.list.addItem(item)
                if n['id']==previous:self.list.setCurrentItem(item)
        if self.list.currentItem() is None and self.list.count():self.list.setCurrentRow(0)
        self.loading=False;self.load_current()
    def pick_note(self,current,previous):
        if self.loading:return
        if not self.save():
            self.loading=True;self.list.setCurrentItem(previous);self.loading=False;return
        self.load_current()
    def load_current(self):
        self.timer.stop();item=self.list.currentItem();self.current=item.data(Qt.ItemDataRole.UserRole) if item else None;note=next((n for n in self.data.get('brain_notes',[]) if n['id']==self.current),None);self.loading=True
        draft=self.data.get('brain_editor_draft',{}) if note and self.data.get('brain_editor_draft',{}).get('note')==note['id'] else {}
        self.title.setText(draft.get('title',note['title']) if note else '');self.body.setPlainText(draft.get('body',note['body']) if note else '');self.tags.setText(draft.get('tags',', '.join(note.get('tags',[]))) if note else '')
        for w in (self.title,self.body,self.tags):w.setEnabled(note is not None)
        self.sources.clear()
        for d in self.data['documents']:
            item=QListWidgetItem(d['name']);item.setData(Qt.ItemDataRole.UserRole,d['id']);item.setFlags(item.flags()|Qt.ItemFlag.ItemIsUserCheckable);item.setCheckState(Qt.CheckState.Checked if note and d['id'] in note.get('source_ids',[]) else Qt.CheckState.Unchecked);self.sources.addItem(item)
        self.render_details(note);self.loading=False
    def render_details(self,note):
        self.links.clear();self.ai.clear()
        if not note:return
        for title in dict.fromkeys(LINK.findall(note['body'])):
            target=resolve_link(self.data.get('brain_notes',[]),title,note.get('subject'));item=QListWidgetItem(('→ ' if target else 'Unresolved · ')+title);item.setData(Qt.ItemDataRole.UserRole,target['id'] if target else None);self.links.addItem(item)
        for n in backlinks(self.data,note['id']):
            item=QListWidgetItem('← '+n['title']);item.setData(Qt.ItemDataRole.UserRole,n['id']);self.links.addItem(item)
        for a in note.get('interpretations',[]):self.ai.append_message('AI INTERPRETATION · '+a['when'],a['body'],formatted=True)
    def open_note(self,identity):
        if not self.save():return
        self.scope.blockSignals(True);n=next((n for n in self.data.get('brain_notes',[]) if n['id']==identity),None);self.scope.setCurrentIndex(max(0,self.scope.findData(n.get('subject') if n else None)));self.scope.blockSignals(False);self.search.blockSignals(True);self.search.clear();self.search.blockSignals(False);self.refresh_list(select_id=identity,save_current=False);self.tabs.setCurrentIndex(0)
        if not any(n['id']==identity for n in self.data.get('brain_notes',[])):self.status.setText('This note has been removed; its saved historical record may remain in the timeline.')
    def follow_link(self,item):
        identity=item.data(Qt.ItemDataRole.UserRole)
        if identity:self.open_note(identity)
        else:self.status.setText('Create a note with that title, or rename duplicate titles within this course to resolve the link.')

    def practice_note(self):
        if not self.save():
            return
        note=next((n for n in self.data.get('brain_notes',[]) if n['id']==self.current),None)
        if not note or not note['body'].strip():
            self.status.setText('Write a note before turning it into practice.')
            return
        self.owner.open_workspace()
        workspace=self.owner.workspace_view
        workspace.tabs.setCurrentIndex(3)
        workspace.generate_practice(note_id=note['id'],selection=(note.get('subject'),note.get('topic')))
    def change_scope(self,*_):self.refresh_list();self.refresh_views()
    def create_note(self):
        if not self.save():return
        title,ok=QInputDialog.getText(self,'New connected note','Title · unique within this course')
        if not ok:return
        try:n=new_note(self.data,title,subject=self.scope.currentData());self.owner.save_workspace();self.open_note(n['id'])
        except ValueError as e:self.status.setText(str(e))
    def bring_course(self):
        subject=self.scope.currentData()
        if not subject:self.status.setText('Choose a course first.');return
        s=self.owner.workspace().subject(subject);rows=[(s['name'],s.get('notes',''),None)]+[(t['name'],t.get('notes',''),t['id']) for t in s['topics'] if t.get('notes')]
        choices=[name for name,body,_ in rows if body.strip()];mapping=[r for r in rows if r[1].strip()]
        if not choices:self.status.setText('This course has no existing notes to copy.');return
        value,ok=QInputDialog.getItem(self,'Copy existing course notes','Original course notes are kept unchanged',choices,editable=False)
        if not ok:return
        title,body,topic=mapping[choices.index(value)]
        try:n=new_note(self.data,title+' notes',body,subject,topic,origin='import');self.owner.save_workspace();self.open_note(n['id'])
        except ValueError as e:self.status.setText(str(e))
    def import_markdown(self):
        path,_=QFileDialog.getOpenFileName(self,'Choose one Markdown note','','Markdown (*.md *.txt)')
        if not path:return
        from .exchange_files import read_selected
        from pathlib import Path
        try:
            body=read_selected(path,{'.md','.txt'},160000)
            if len(body)>40000:raise ValueError('Choose a note up to 40,000 characters.')
            d=QDialog(self);d.setWindowTitle('Review imported note');d.resize(650,500);layout=QVBoxLayout(d);preview=QPlainTextEdit();preview.setReadOnly(True);preview.setPlainText(body);layout.addWidget(preview);buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel);buttons.accepted.connect(d.accept);buttons.rejected.connect(d.reject);layout.addWidget(buttons)
            if d.exec()!=QDialog.DialogCode.Accepted:return
            n=new_note(self.data,Path(path).stem,body,self.scope.currentData(),origin='import');self.owner.save_workspace();self.open_note(n['id'])
        except (OSError,ValueError) as e:self.status.setText(str(e))
    def sources_changed(self,*_):
        if self.loading or not self.current:return
        n=next(n for n in self.data['brain_notes'] if n['id']==self.current);ids=[self.sources.item(i).data(Qt.ItemDataRole.UserRole) for i in range(self.sources.count()) if self.sources.item(i).checkState()==Qt.CheckState.Checked and any(d['id']==self.sources.item(i).data(Qt.ItemDataRole.UserRole) for d in self.data['documents'])]
        if len(ids)>20:self.status.setText('Attach up to 20 sources.');self.load_current();return
        n['source_ids']=ids;self.owner.save_workspace()
    def ask(self):
        if not self.current or not self.save():return
        value=self.body.textCursor().selectedText().replace('\u2029','\n') or self.body.toPlainText();study=self.owner.ensure_study()
        if study.conversation.pending or study.focus.clock.started is not None:self.status.setText('Pause focus or stop the response before changing note context.');return
        addition='Help me understand this note: '+self.title.text()+'\n\n'+value
        if len(value)>7000:self.status.setText('Select up to 7,000 characters for a question. Nothing was sent.');return
        note=next(n for n in self.data['brain_notes'] if n['id']==self.current)
        if getattr(study,'brain_note_id',None)!=note['id']:
            previous=next((r for r in study.library.records if r['state'].get('brain_note_id')==note['id']),None)
            if previous:study.switch_chat(previous['id'])
            else:
                study.new_chat();study.brain_note_id=note['id'];study.subject_id=note.get('subject');study.topic_id=note.get('topic');study.library.rename(study.library.active,('Note · '+note['title'])[:80]);study.refresh_history()
        draft=study.input.toPlainText()
        if len(draft+'\n\n'+addition)>8000:self.status.setText('Shorten the existing note question first. Its draft is still saved.');return
        study.source_ids=[v for v in note.get('source_ids',[]) if any(d['id']==v for d in self.data['documents'])];study.input.setPlainText(draft+'\n\n'+addition if draft else addition);study.persist();self.owner.open_quick_chat();self.status.setText('Opened this note’s unsent conversation. Other chats and drafts stay saved; cloud sends still require review.')
    def capture_selection(self):
        value=self.body.textCursor().selectedText().replace('\u2029','\n').strip()
        self.owner.open_learning('inbox')
        if value and not self.owner.learning.capture.toPlainText().strip():
            self.owner.learning.capture.setPlainText(value)
            self.owner.learning.capture_source.setText('Second Brain · '+self.title.text())

    def interpretation_sources(self):
        note=next((n for n in self.data.get('brain_notes',[]) if n['id']==self.current),None)
        if not note:return
        from .document_core import Excerpt
        from .document_window import SourceWindow
        rows=[(a.get('label','Tutor response'),[Excerpt(**e) for e in a['sources']],a['body'])
              for a in note.get('interpretations',[]) if a.get('sources')]
        if not rows:
            self.status.setText('This note has no interpretation with saved evidence passages.');return
        self.interpretation_view=SourceWindow(rows[-1][1],rows[-1][2],self,rows)
        self.interpretation_view.show()

    def attach_ai(self):
        if not self.current or not self.save():return
        study=self.owner.ensure_study();answer=next((m['content'] for m in reversed(study.conversation.messages) if m['role']=='assistant'),'')
        if not answer:self.status.setText('Choose a completed tutor response first.');return
        n=next(n for n in self.data['brain_notes'] if n['id']==self.current)
        if len(answer)>40000 or len(n.get('interpretations',[]))>=20:self.status.setText('This note supports up to 20 interpretations of 40,000 characters.');return
        dialog=QDialog(self);dialog.setWindowTitle('Keep tutor interpretation separately?');dialog.resize(650,500);layout=QVBoxLayout(dialog);view=QPlainTextEdit();view.setReadOnly(True);view.setPlainText(answer);layout.addWidget(view);buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel);buttons.accepted.connect(dialog.accept);buttons.rejected.connect(dialog.reject);layout.addWidget(buttons)
        if dialog.exec()==QDialog.DialogCode.Accepted:n.setdefault('interpretations',[]).append({'id':key(),'body':answer,'when':stamp(),'chat':study.library.active,'label':'Tutor response · attached by you'});self.owner.save_workspace();self.render_details(n)
    def history(self):
        if not self.current:return
        n=next(n for n in self.data['brain_notes'] if n['id']==self.current);d=QDialog(self);d.setWindowTitle('Original and recent saved versions');d.resize(700,650);layout=QVBoxLayout(d);view=QPlainTextEdit();view.setReadOnly(True);view.setPlainText('\n\n'.join(v['when']+' · '+v['title']+'\n'+v['body'] for v in [n['original']]+n.get('revisions',[])));layout.addWidget(view);d.exec()
    def export_markdown(self):
        if not self.current or not self.save():return
        path,_=QFileDialog.getSaveFileName(self,'Save a new Markdown note','Seneca-note.md','Markdown (*.md)')
        if not path:return
        from .exchange_files import write_new
        try:write_new(path,'# '+self.title.text()+'\n\n'+self.body.toPlainText(),{'.md'});self.status.setText('New Markdown file saved. AI interpretations were excluded.')
        except (OSError,ValueError) as e:self.status.setText(str(e))
    def delete_note(self):
        if not self.current or not self.save():return
        if QMessageBox.question(self,'Delete this note?','Remove this note, its versions and attached interpretations? Other notes and sources remain. Undo is available until the next deletion or exit.',QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.Cancel,QMessageBox.StandardButton.Cancel)!=QMessageBox.StandardButton.Yes:return
        from copy import deepcopy
        self.trash=(deepcopy(next(n for n in self.data['brain_notes'] if n['id']==self.current)),[e for e in self.data.get('knowledge_links',[]) if self.current in (e['from_id'],e['to_id'])]);self.data['brain_notes']=[n for n in self.data['brain_notes'] if n['id']!=self.current];self.data['knowledge_links']=[e for e in self.data.get('knowledge_links',[]) if self.current not in (e['from_id'],e['to_id'])];self.current=None;self.data.pop('brain_editor_draft',None);self.owner.save_workspace();self.refresh_list()
    def undo_delete(self):
        if not self.trash:return
        note,edges=self.trash;self.data.setdefault('brain_notes',[]).append(note);self.data.setdefault('knowledge_links',[]).extend(edges);self.trash=None;self.owner.save_workspace();self.open_note(note['id'])
    def build_boards(self):
        layout=self.page('Boards');layout.addWidget(QLabel('Movable cards, arrows and open JSON Canvas files. Linked files/URLs are labels, never opened automatically.'));self.boards=QListWidget();layout.addWidget(self.boards,1);self.boards.itemDoubleClicked.connect(self.open_board)
        row=QHBoxLayout();self.button(row,'New board',self.new_board);self.button(row,'Open board',self.open_board);layout.addLayout(row)
    def new_board(self):
        title,ok=QInputDialog.getText(self,'New study board','Board name')
        if not ok:return
        from .workspace_core import text
        try:
            title=text(title,120)
            if len(self.data.get('brain_boards',[]))>=100:raise ValueError('Up to 100 boards are supported.')
            now=stamp();b={'id':key(),'title':title,'subject':self.scope.currentData(),'topic':None,'nodes':[],'edges':[],'created_at':now,'updated_at':now};self.data.setdefault('brain_boards',[]).append(b);self.owner.save_workspace();self.refresh_views();self.show_board(b)
        except ValueError as e:self.status.setText(str(e))
    def open_board(self,*_):
        item=self.boards.currentItem()
        if item:self.show_board(next(b for b in self.data['brain_boards'] if b['id']==item.data(Qt.ItemDataRole.UserRole)))
    def show_board(self,board):
        from .board_window import BoardWindow
        if self.board_window:self.board_window.close()
        self.board_window=BoardWindow(self.owner,board,self);self.board_window.show()
    def build_map(self):
        layout=self.page('Topic map')
        self.map_focus=QComboBox()
        self.map_focus.setAccessibleName('Selected idea on the map')
        self.map_focus.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.map_focus.setMinimumContentsLength(20)
        self.map_depth=QComboBox()
        self.map_depth.addItem('All connections',None)
        self.map_depth.addItem('Direct connections',1)
        self.map_depth.addItem('Two links out',2)
        row=QHBoxLayout()
        row.addWidget(self.map_focus,1)
        row.addWidget(self.map_depth)
        self.button(row,'Open selected',self.open_map_selection)
        layout.addLayout(row)
        self.map_hint=role(QLabel(),'muted')
        self.map_hint.setTextFormat(Qt.TextFormat.PlainText)
        layout.addWidget(self.map_hint)
        self.scene=QGraphicsScene(self)
        self.map=QGraphicsView(self.scene)
        self.map.setAccessibleName('Connected courses, topics, notes and sources')
        self.map.setMinimumHeight(250)
        self.map.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.map.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.map.setBackgroundBrush(QColor('#f5f0e5'))
        layout.addWidget(self.map,1)
        row=QHBoxLayout();self.button(row,'Fit',lambda:self.map.fitInView(self.scene.itemsBoundingRect(),Qt.AspectRatioMode.KeepAspectRatio));self.button(row,'Add relationship',self.relationship);self.button(row,'Remove relationship',self.remove_relationship);self.button(row,'Across classes',lambda:self.owner.open_learning('connections'));self.button(row,'+',lambda:self.map.scale(1.25,1.25));self.button(row,'−',lambda:self.map.scale(.8,.8));layout.addLayout(row)
        self.relations=QListWidget();self.relations.setMaximumHeight(110);layout.addWidget(self.relations)
        self.map_focus.currentIndexChanged.connect(self.render_map)
        self.map_depth.currentIndexChanged.connect(self.render_map)

    def open_map_selection(self):
        identity=self.map_focus.currentData()
        node=next((n for n in self.map_records if n['id']==identity),None) if hasattr(self,'map_records') else None
        if node:
            self.open_map_node(node)

    def open_map_node(self,node):
        if node['kind']=='note':
            self.open_note(node['id'])
        elif node['kind'] in {'course','topic'}:
            self.owner.open_courses()
            courses=self.owner.course_view
            courses.courses.setCurrentIndex(courses.courses.findData(node['subject']))
            courses.topics.setCurrentIndex(max(0,courses.topics.findData(node['topic'])))
        else:
            doc=next((d for d in self.data['documents'] if d['id']==node['id']),None)
            if doc:
                dialog=QDialog(self)
                dialog.setWindowTitle(doc['name'])
                dialog.resize(650,600)
                layout=QVBoxLayout(dialog)
                view=QPlainTextEdit()
                view.setReadOnly(True)
                view.setPlainText('\n\n'.join(p['label']+'\n'+p['text'] for p in doc['pages']))
                layout.addWidget(view)
                dialog.exec()
    def relationship(self):
        nodes=graph_nodes(self.data,self.scope.currentData())
        if len(nodes)<2:self.status.setText('Create at least two notes or topics first.');return
        d=QDialog(self);d.setWindowTitle('Link two ideas');form=QFormLayout(d);source=QComboBox();target=QComboBox()
        for n in nodes:
            course=next((s['name'] for s in self.data['subjects'] if s['id']==n.get('subject')),'Unfiled');label=course+' · '+n['kind']+' · '+n['label'];source.addItem(label,n['id']);target.addItem(label,n['id'])
        target.setCurrentIndex(1);kind=QComboBox();kind.addItems(['related','prerequisite']);form.addRow('From',source);form.addRow('To',target);form.addRow('Relationship',kind);buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel);buttons.accepted.connect(d.accept);buttons.rejected.connect(d.reject);form.addRow(buttons)
        if d.exec()!=QDialog.DialogCode.Accepted:return
        try:add_relationship(self.data,source.currentData(),target.currentData(),kind.currentText());self.owner.save_workspace();self.refresh_views()
        except ValueError as e:self.status.setText(str(e))
    def remove_relationship(self):
        item=self.relations.currentItem()
        if item:self.data['knowledge_links']=[e for e in self.data.get('knowledge_links',[]) if e['id']!=item.data(Qt.ItemDataRole.UserRole)];self.owner.save_workspace();self.refresh_views()
    def build_timeline(self):
        layout=self.page('Timeline');layout.addWidget(QLabel('Latest 300 dated records · your notes and attached AI interpretations stay separately labeled. Older underlying records are kept.'));self.events=QListWidget();self.events.itemActivated.connect(self.open_event);layout.addWidget(self.events,1);self.button(layout,'Refresh timeline',self.refresh_views)
    def open_event(self,item):
        identity=item.data(Qt.ItemDataRole.UserRole)
        if identity:self.open_note(identity)
    def refresh_views(self,*_):
        if not hasattr(self,'events'):return
        self.boards.clear()
        for b in self.data.get('brain_boards',[]):
            if self.scope.currentData() is None or b.get('subject')==self.scope.currentData():item=QListWidgetItem(b['title']);item.setData(Qt.ItemDataRole.UserRole,b['id']);self.boards.addItem(item)
        self.events.clear()
        for when,kind,title,note in timeline(self.data):
            item=QListWidgetItem(datetime.fromisoformat(when).astimezone().strftime('%b %d %H:%M')+' · '+kind+' · '+title);item.setData(Qt.ItemDataRole.UserRole,note);self.events.addItem(item)
        records=graph_nodes(self.data,self.scope.currentData())
        selected=self.map_focus.currentData() or self.current
        self.map_records=records[:200]
        if selected and all(n['id']!=selected for n in self.map_records):
            chosen=next((n for n in records if n['id']==selected),None)
            if chosen:
                self.map_records=self.map_records[:199]+[chosen]
        self.map_edges=graph_edges(self.data,self.scope.currentData())
        # Course and topic assignments make visible associations in the map.
        for node in self.map_records:
            parent=node.get('topic') if node['kind'] in {'note','source'} else None
            parent=parent or (node.get('subject') if node['kind']!='course' else None)
            if parent and parent!=node['id']:
                self.map_edges.append({'from_id':parent,'to_id':node['id'],'kind':'course association'})
        self.map_focus.blockSignals(True)
        self.map_focus.clear()
        self.map_focus.addItem('Select an idea…',None)
        for node in self.map_records:
            self.map_focus.addItem(node['kind'].title()+' · '+node['label'],node['id'])
        self.map_focus.setCurrentIndex(max(0,self.map_focus.findData(selected)))
        self.map_focus.blockSignals(False)
        self.render_map()

    def render_map(self,*_):
        from math import atan2,cos,sin
        records=getattr(self,'map_records',[])
        edges=getattr(self,'map_edges',[])
        active=self.map_focus.currentData()
        depth=self.map_depth.currentData()
        links=neighbors(records,edges)
        positions=arrange_map(links,active,depth)
        lookup={n['id']:n for n in records}
        self.scene.clear()
        self.map_labels=[]
        self.relations.clear()
        highlighted={active,*links.get(active,())} if active and depth is None else positions
        colors={'prerequisite':'#a47527','source':'#3f817d','note link':'#76678f','related':'#86704e','course association':'#c4b797'}
        drawn=set()
        for edge in edges:
            source,target=edge['from_id'],edge['to_id']
            if source not in positions or target not in positions:
                continue
            relationship=(source,target,edge['kind'])
            if relationship in drawn:
                continue
            drawn.add(relationship)
            a,b=positions[source],positions[target]
            style=Qt.PenStyle.DashLine if edge['kind']=='course association' else Qt.PenStyle.SolidLine
            color=QColor(colors.get(edge['kind'],'#a58e5a'))
            if source not in highlighted or target not in highlighted:
                color.setAlpha(84)
            pen=QPen(color,2,style)
            self.scene.addLine(a[0],a[1],b[0],b[1],pen)
            if edge['kind']=='prerequisite':
                angle=atan2(b[1]-a[1],b[0]-a[0])
                x,y=cos(angle),sin(angle)
                offset=min(76/max(abs(x),.001),28/max(abs(y),.001))
                tip=(b[0]-x*offset,b[1]-y*offset)
                for curve in (-.44,.44):
                    self.scene.addLine(tip[0],tip[1],tip[0]-12*cos(angle+curve),tip[1]-12*sin(angle+curve),pen)
            if edge.get('id'):
                item=QListWidgetItem(lookup[source]['label']+' → '+lookup[target]['label']+' · '+edge['kind'])
                item.setData(Qt.ItemDataRole.UserRole,edge['id'])
                self.relations.addItem(item)

        window=self
        class Node(QGraphicsRectItem):
            def mouseDoubleClickEvent(node,event):
                record=node.record
                QTimer.singleShot(0,lambda:window.open_map_node(record))
                event.accept()

            def mouseReleaseEvent(node,event):
                index=window.map_focus.findData(node.record['id'])
                if index>=0 and index!=window.map_focus.currentIndex():
                    QTimer.singleShot(0,lambda:window.map_focus.setCurrentIndex(index))
                super().mouseReleaseEvent(event)

        fills={'course':'#eddbad','topic':'#f3e4c3','note':'#fffdf6','source':'#e5f1ed'}
        for identity,(x,y) in positions.items():
            node=lookup[identity]
            item=Node(-76,-28,152,56)
            item.record=node
            item.setFlag(QGraphicsRectItem.GraphicsItemFlag.ItemIsSelectable)
            from html import escape
            item.setToolTip(escape(node['kind'].title()+' · '+node['label']))
            item.setPos(x,y)
            item.setBrush(QBrush(QColor(fills[node['kind']])))
            item.setPen(QPen(QColor('#358585' if identity==active else '#ad9460'),2.5 if identity==active else 1.2))
            item.setOpacity(1 if identity in highlighted else .48)
            self.scene.addItem(item)
            label=QGraphicsTextItem(item)
            self.map_labels.append(label)
            label.setDefaultTextColor(QColor('#49391e'))
            label.setPlainText(node['label'][:48]+('…' if len(node['label'])>48 else ''))
            label.setTextWidth(144)
            label.setPos(-72,-24)
            label.setAcceptedMouseButtons(Qt.MouseButton.NoButton)
        summary=f'{len(positions)} items · {len(drawn)} connections. Drag the background to pan. Gold arrows show prerequisites.'
        self.map_hint.setText(summary if positions else 'Add notes, topics or sources to build your map.')
        if positions:
            bounds=self.scene.itemsBoundingRect().adjusted(-18,-18,18,18)
            self.scene.setSceneRect(bounds)
            self.map.fitInView(bounds,Qt.AspectRatioMode.KeepAspectRatio)
            if self.map.transform().m11()>1.7:
                self.map.resetTransform()
                self.map.centerOn(bounds.center())

    def refresh_scope(self,subject=None):
        if subject is None:subject=self.scope.currentData()
        self.scope.blockSignals(True);self.scope.clear();self.scope.addItem('All courses',None)
        for s in self.data['subjects']:self.scope.addItem(s['name'],s['id'])
        self.scope.setCurrentIndex(max(0,self.scope.findData(subject)));self.scope.blockSignals(False)
    def showEvent(self,event):super().showEvent(event);self.refresh_scope();self.refresh_list();self.refresh_views()
    def closeEvent(self,event):
        if not self.save():event.ignore();return
        if self.board_window:self.board_window.close()
        event.accept()
