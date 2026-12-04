"""Local second-brain notebook, native graph and student-owned chronology."""
from .ui import tokens

from datetime import datetime
from PySide6.QtCore import Qt,QTimer,QPointF
from PySide6.QtGui import QColor,QPen,QPainterPath
from PySide6.QtWidgets import (QDialog,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,QComboBox,QLineEdit,QPlainTextEdit,QListWidget,QListWidgetItem,QSplitter,QWidget,QTabWidget,QInputDialog,QMessageBox,QFormLayout,QDialogButtonBox,QGraphicsScene,QFileDialog,QToolButton,QMenu)
from .theme import PanelHeader, role, WORK_WINDOW
from .workspace_core import key
from .brain_core import new_note,update_note,LINK,resolve_link,backlinks,graph_nodes,graph_edges,add_relationship,timeline,stamp,drafts,link_index
from .graph_layout import arrange_map,neighbors
from .map_view import MapNode,StudyMapView,NODE_WIDTH,NODE_HEIGHT


class NotesPane(QWidget):
    def __init__(self, owner, *, embedded=True):
        super().__init__();self.owner=owner;self.embedded=embedded;self.loading=False;self.current=None;self.resume_note=(owner.profile.data.get('last_brain_note') if owner.profile else None) or owner.workspace().data.get('brain_editor_draft',{}).get('note');self.trash=None;self.board_window=None
        layout=QVBoxLayout(self)
        row=QHBoxLayout();self.scope=QComboBox();self.scope.addItem('All classes',None)
        for s in owner.workspace().data['subjects']:self.scope.addItem(s['name'],s['id'])
        self.scope.currentIndexChanged.connect(self.change_scope);row.addWidget(self.scope);self.search=QLineEdit();self.search.setPlaceholderText('Find a note by title, text or tag…');self.search.textChanged.connect(self.refresh_list);row.addWidget(self.search,1);layout.addLayout(row)
        self.tabs=QTabWidget();layout.addWidget(self.tabs,1);self.build_notes();self.build_boards();self.build_map();self.build_timeline()
        self.tabs.tabBar().hide()
        self.status=role(QLabel('Use Link note to connect two ideas.'),'status');self.status.setWordWrap(True);self.status.setTextFormat(Qt.TextFormat.PlainText);layout.addWidget(self.status)
        self.timer=QTimer(self);self.timer.setSingleShot(True);self.timer.setInterval(600);self.timer.timeout.connect(self.save)
        self.tabs.currentChanged.connect(self.tab_changed);self.refresh_list(select_id=self.resume_note,save_current=False)
        for label in self.findChildren(QLabel):label.setWordWrap(True)
    def tab_changed(self,index):
        self.search.setVisible(index==0)
        self.refresh_views(focus_note=self.current if self.tabs.tabText(index)=='Topic map' else None)

    @property
    def data(self):return self.owner.workspace().data
    def button(self,row,name,action):
        b=QPushButton(name);b.clicked.connect(action);row.addWidget(b);return b
    def page(self,name):
        w=QWidget();layout=QVBoxLayout(w);self.tabs.addTab(w,name);return layout
    def menu_button(self,layout,name,actions):
        control=QToolButton()
        control.setText(name)
        control.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        menu=QMenu(control)
        for label,action in actions:
            menu.addAction(label,action)
        control.setMenu(menu)
        layout.addWidget(control)
        return control

    def build_notes(self):
        layout=self.page('Notes')
        split=QSplitter()
        layout.addWidget(split,1)
        library=QWidget()
        ll=QVBoxLayout(library)
        ll.setContentsMargins(0,0,6,0)
        self.list=QListWidget()
        self.list.setAccessibleName('Notes in the selected course')
        self.list.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.list.currentItemChanged.connect(self.pick_note)
        ll.addWidget(self.list,1)
        role(self.button(ll,'New note',self.create_note),'primary')
        self.button(ll,'Ask across notes',lambda:self.owner.open_learning('ask',self.scope.currentData()))
        self.menu_button(ll,'Library actions',[
            ('Capture inbox',lambda:self.owner.open_learning('inbox',self.scope.currentData())),
            ('Copy course notes',self.bring_course),('Import Markdown',self.import_markdown),
        ])
        split.addWidget(library)
        editor=QWidget()
        rr=QVBoxLayout(editor)
        rr.setContentsMargins(6,0,0,0)
        self.title=QLineEdit()
        self.title.setPlaceholderText('Note title')
        self.title.setAccessibleName('Note title')
        self.title.setMaxLength(120)
        rr.addWidget(self.title)
        self.body=QPlainTextEdit()
        self.body.setPlaceholderText('Write a note')
        self.body.setAccessibleName('Note text')
        rr.addWidget(self.body,6)
        self.image_preview = QLabel()
        self.image_preview.setAccessibleName('Saved capture image')
        self.image_preview.setMaximumHeight(150)
        self.image_preview.hide()
        rr.addWidget(self.image_preview)
        self.open_image = QPushButton('View full image')
        self.open_image.clicked.connect(self.view_image)
        self.open_image.hide()
        rr.addWidget(self.open_image)
        self.tags=QLineEdit()
        self.tags.setAccessibleName('Tags')
        self.tags.setPlaceholderText('Tags, separated by commas')
        self.tags.setMaxLength(1000)
        rr.addWidget(self.tags)
        for widget in (self.title,self.tags):
            widget.textEdited.connect(self.schedule_save)
        self.body.textChanged.connect(self.schedule_save)
        actions=QHBoxLayout()
        self.note_buttons=[
            self.button(actions,'Link note…',self.link_note),self.button(actions,'Ask tutor',self.ask),
            self.button(actions,'Practice…',self.practice_note),
        ]
        self.note_menu=self.menu_button(actions,'Note actions',[
            ('Save now',self.save),('Capture selected text',self.capture_selection),
            ('Keep AI interpretation',self.attach_ai),('Evidence passages',self.interpretation_sources),
            ('Original and saved versions',self.history),('Export Markdown',self.export_markdown),
            ('Delete note',self.delete_note),('Undo deletion',self.undo_delete),
        ])
        rr.addLayout(actions)
        self.details=QTabWidget()
        rr.addWidget(self.details,2)
        self.links=QListWidget()
        self.links.itemActivated.connect(self.follow_link)
        self.details.addTab(self.links,'Links')
        self.sources=QListWidget()
        self.sources.itemChanged.connect(self.sources_changed)
        self.details.addTab(self.sources,'Sources')
        from .conversation_view import ConversationView
        self.ai=ConversationView(dark=False)
        self.details.addTab(self.ai,'AI interpretations')
        split.addWidget(editor)
        split.setSizes([210,730])
        split.setCollapsible(1,False)

    def active_note(self):
        return next((n for n in self.data.get('brain_notes',[]) if n['id']==self.current),None)

    def schedule_save(self,*_):
        if self.loading or not self.current:
            return
        if len(self.body.toPlainText())>500000:
            self.body.undo()
            self.status.setText('This draft exceeded the 500,000-character limit.')
            return
        self.timer.start()

    def save(self):
        if self.loading or not self.current:
            return True
        self.timer.stop()
        note=self.active_note()
        if note is None:
            return True
        saved=drafts(self.data)
        fields={'title':self.title.text(),'body':self.body.toPlainText(),'tags':self.tags.text()}
        try:
            changed=update_note(self.data,note,fields['title'],fields['body'],
                                [v.strip() for v in fields['tags'].split(',') if v.strip()])
        except ValueError as error:
            if saved.get(note['id'])!=fields:
                saved[note['id']]=fields
                self.owner.save_workspace()
            self.status.setText(f'{error} Your unfinished draft is saved.')
            return False
        removed=saved.pop(note['id'],None)
        if changed or removed is not None:
            self.owner.save_workspace()
            self.status.setText('Saved')
            self.render_details(note)
            for i in range(self.list.count()):
                item=self.list.item(i)
                if item.data(Qt.ItemDataRole.UserRole)==note['id']:
                    item.setText(note['title'])
                    break
        return True

    def refresh_list(self,*_,select_id=None,save_current=True):
        if save_current:
            self.save()
        previous=select_id or self.current
        subject=self.scope.currentData()
        words=self.search.text().casefold().split()
        self.loading=True
        self.list.clear()
        saved_drafts=drafts(self.data)
        for note in sorted(self.data.get('brain_notes',[]),key=lambda n:n['updated_at'],reverse=True):
            draft=saved_drafts.get(note['id'],{})
            hay=' '.join([note['title'],note['body'],' '.join(note.get('tags',[])),
                          draft.get('title',''),draft.get('body','')]).casefold()
            if (subject is None or note.get('subject')==subject) and all(w.lstrip('#') in hay for w in words):
                item=QListWidgetItem(note['title'])
                item.setData(Qt.ItemDataRole.UserRole,note['id'])
                item.setToolTip(note['title'])
                self.list.addItem(item)
                if note['id']==previous:
                    self.list.setCurrentItem(item)
        if self.list.currentItem() is None and self.list.count():
            self.list.setCurrentRow(0)
        self.loading=False
        self.load_current()

    def pick_note(self,*_):
        if not self.loading:
            self.save()
            self.load_current()

    def load_current(self):
        self.timer.stop()
        item=self.list.currentItem()
        previous=self.current
        self.current=item.data(Qt.ItemDataRole.UserRole) if item else None
        note=self.active_note()
        self.loading=True
        draft=drafts(self.data).get(self.current,{}) if note else {}
        title=draft.get('title',note['title']) if note else ''
        body=draft.get('body',note['body']) if note else ''
        tags=draft.get('tags',', '.join(note.get('tags',[]))) if note else ''
        for field,value in ((self.title,title),(self.tags,tags)):
            if field.text()!=value:
                field.setText(value)
        if self.body.toPlainText()!=body:
            self.body.setPlainText(body)
        from .capture_strip import decode_capture_image
        self.note_image = decode_capture_image(note['capture_image']) if note and note.get('capture_image') else None
        has_image = self.note_image is not None and not self.note_image.isNull()
        self.image_preview.clear()
        if has_image:
            thumbnail = self.note_image.scaled(540, 145, Qt.AspectRatioMode.KeepAspectRatio,
                                               Qt.TransformationMode.SmoothTransformation)
            self.image_preview.setPixmap(thumbnail)
        self.image_preview.setVisible(has_image)
        self.open_image.setVisible(has_image)
        for widget in (self.title,self.body,self.tags,*self.note_buttons):
            widget.setEnabled(note is not None)
        self.sources.clear()
        for source in self.data['documents']:
            chosen=note and source['id'] in note.get('source_ids',[])
            if not chosen and note and note.get('subject') and source.get('subject') not in (None,note['subject']):
                continue
            row=QListWidgetItem(source['name'])
            row.setData(Qt.ItemDataRole.UserRole,source['id'])
            row.setCheckState(Qt.CheckState.Checked if chosen else Qt.CheckState.Unchecked)
            self.sources.addItem(row)
        self.render_details(note)
        if self.current!=previous and self.owner.profile and self.current:
            self.owner.profile.put('last_brain_note',self.current)
        if previous!=self.current:
            self.status.setText('Unfinished draft' if draft else 'Saved locally' if note else 'Create a note to start.')
        self.loading=False

    def view_image(self):
        dialog = QDialog(self)
        dialog.setWindowTitle('Saved capture')
        from PySide6.QtWidgets import QScrollArea
        layout = QVBoxLayout(dialog)
        scroll = QScrollArea()
        view = QLabel()
        view.setPixmap(self.note_image)
        scroll.setWidget(view)
        layout.addWidget(scroll, 1)
        self.button(layout, 'Close', dialog.accept)
        dialog.resize(750, 570)
        dialog.exec()

    def add_note_link_item(self,label,target):
        item=QListWidgetItem(label)
        item.setData(Qt.ItemDataRole.UserRole,target)
        self.links.addItem(item)

    def render_details(self,note):
        self.links.clear()
        self.ai.clear()
        if not note:
            return
        notes=self.data.get('brain_notes',[])
        index=link_index(notes)
        listed=set()
        for title in dict.fromkeys(LINK.findall(note['body'])):
            target=resolve_link(notes,title,note.get('subject'),index=index)
            if target and target['id']!=note['id']:
                listed.add(target['id'])
                self.add_note_link_item('→ '+target['title'],target['id'])
            elif not target:
                self.add_note_link_item('Unresolved · '+title,None)
        for other in backlinks(self.data,note['id']):
            if other['id'] not in listed:
                self.add_note_link_item('← '+other['title'],other['id'])
                listed.add(other['id'])
        for edge in self.data.get('knowledge_links',[]):
            if note['id'] not in (edge['from_id'],edge['to_id']):
                continue
            identity=edge['to_id'] if edge['from_id']==note['id'] else edge['from_id']
            target=next((n for n in notes if n['id']==identity),None)
            if target and identity not in listed:
                listed.add(identity)
                self.add_note_link_item('Linked · '+target['title'],identity)
        for interpretation in note.get('interpretations',[]):
            self.ai.append_message('AI INTERPRETATION · '+interpretation['when'],interpretation['body'],formatted=True)

    def open_note(self,identity):
        self.save()
        note=next((n for n in self.data.get('brain_notes',[]) if n['id']==identity),None)
        if note is None:
            self.status.setText('This note is no longer available.')
            return
        self.refresh_scope(note.get('subject'))
        self.scope.blockSignals(True)
        self.scope.setCurrentIndex(max(0,self.scope.findData(note.get('subject'))))
        self.scope.blockSignals(False)
        self.search.blockSignals(True)
        self.search.clear()
        self.search.blockSignals(False)
        self.refresh_list(select_id=identity,save_current=False)
        self.tabs.setCurrentIndex(0)

    def follow_link(self,item):
        identity=item.data(Qt.ItemDataRole.UserRole)
        if identity:
            self.open_note(identity)
        else:
            self.status.setText('Choose an existing note with Link note, or create a note with the exact title.')

    def link_note(self):
        note=self.active_note()
        if not note or not self.save():
            return
        notes=[item for item in self.data.get('brain_notes',[]) if item['id']!=note['id']]
        if not notes:
            self.status.setText('Create another note before linking.')
            return
        courses={course['id']:course['name'] for course in self.data['subjects']}
        labels=[f"{i+1}. {item['title']} · {courses.get(item.get('subject'),'Unfiled')}" for i,item in enumerate(notes)]
        value,ok=QInputDialog.getItem(self,'Link notes','Choose the other note',labels,editable=False)
        if ok:
            other=notes[labels.index(value)]
            try:
                add_relationship(self.data,note['id'],other['id'],'related')
                self.owner.save_workspace()
                self.render_details(note)
                self.refresh_views()
                self.details.setCurrentWidget(self.links)
                self.status.setText('Linked to '+other['title'])
            except ValueError as error:
                self.status.setText(str(error))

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
        self.save()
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
    def sources_changed(self,changed):
        if self.loading or not self.current:return
        n=next(n for n in self.data['brain_notes'] if n['id']==self.current);ids=[self.sources.item(i).data(Qt.ItemDataRole.UserRole) for i in range(self.sources.count()) if self.sources.item(i).checkState()==Qt.CheckState.Checked and any(d['id']==self.sources.item(i).data(Qt.ItemDataRole.UserRole) for d in self.data['documents'])]
        if len(ids)>20:
            self.sources.blockSignals(True)
            changed.setCheckState(Qt.CheckState.Unchecked)
            self.sources.blockSignals(False)
            self.status.setText('Attach up to 20 sources.')
            return
        n['source_ids']=ids;self.owner.save_workspace()
    def ask(self):
        if not self.current or not self.save():return
        value=self.body.textCursor().selectedText().replace('\u2029','\n') or self.body.toPlainText();study=self.owner.ensure_study()
        if study.conversation.pending or study.focus.clock.started is not None:self.status.setText('Pause focus or stop the response before changing note context.');return
        if len(value)>7000:self.status.setText('Select up to 7,000 characters for a question. Nothing was sent.');return
        note=next(n for n in self.data['brain_notes'] if n['id']==self.current)
        from .document_core import note_source_draft
        addition = note_source_draft(note, value)
        if getattr(study,'brain_note_id',None)!=note['id']:
            previous=next((r for r in study.library.records if r['state'].get('brain_note_id')==note['id']),None)
            if previous:study.switch_chat(previous['id'])
            else:
                study.new_chat();study.brain_note_id=note['id'];study.subject_id=note.get('subject');study.topic_id=note.get('topic');study.library.rename(study.library.active,('Note · '+note['title'])[:80]);study.refresh_history()
        draft=study.input.toPlainText()
        if len(draft+'\n\n'+addition)>8000:self.status.setText('Shorten the existing note question first. Its draft is still saved.');return
        study.source_ids=[v for v in note.get('source_ids',[]) if any(d['id']==v for d in self.data['documents'])];study.input.setPlainText(draft+'\n\n'+addition if draft else addition);study.persist();(self.owner.open_study if self.embedded else self.owner.open_quick_chat)();self.status.setText('Opened this note’s unsent conversation. Other chats and drafts stay saved; cloud sends still require review.')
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
        self.trash=(deepcopy(next(n for n in self.data['brain_notes'] if n['id']==self.current)),[e for e in self.data.get('knowledge_links',[]) if self.current in (e['from_id'],e['to_id'])]);self.data['brain_notes']=[n for n in self.data['brain_notes'] if n['id']!=self.current];self.data['knowledge_links']=[e for e in self.data.get('knowledge_links',[]) if self.current not in (e['from_id'],e['to_id'])];drafts(self.data).pop(self.current,None);self.current=None;self.owner.save_workspace();self.refresh_list()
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
        self.map_focus.setAccessibleName('Select a note, topic or source')
        self.map_focus.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.map_focus.setMinimumContentsLength(12)
        self.map_depth=QComboBox()
        self.map_depth.setAccessibleName('Graph depth')
        self.map_depth.addItem('Overview',None)
        self.map_depth.addItem('Direct links',1)
        self.map_depth.addItem('Two links out',2)
        toolbar=QHBoxLayout()
        toolbar.addWidget(self.map_focus,1)
        toolbar.addWidget(self.map_depth)
        layout.addLayout(toolbar)

        self.scene=QGraphicsScene(self)
        self.map=StudyMapView(self.scene)
        panes=QSplitter(Qt.Orientation.Horizontal)
        panes.addWidget(self.map)
        inspector=QWidget()
        inspector.setMinimumWidth(168)
        side=QVBoxLayout(inspector)
        side.setContentsMargins(8,2,0,0)
        self.map_selection=role(QLabel(),'cardTitle')
        self.map_selection.setTextFormat(Qt.TextFormat.PlainText)
        self.map_selection.setWordWrap(True)
        side.addWidget(self.map_selection)
        self.map_hint=role(QLabel(),'muted')
        self.map_hint.setTextFormat(Qt.TextFormat.PlainText)
        self.map_hint.setWordWrap(True)
        side.addWidget(self.map_hint)
        self.map_open=self.button(side,'Open selected item',self.open_map_selection)
        side.addWidget(role(QLabel('Connections'),'section'))
        self.relations=QListWidget()
        self.relations.setAccessibleName('Connections for the selected item')
        self.relations.itemActivated.connect(self.open_link_in_map)
        side.addWidget(self.relations,1)
        self.map_remove=self.button(side,'Remove selected link',self.remove_relationship)
        self.relations.currentItemChanged.connect(
            lambda current,_:self.map_remove.setEnabled(bool(current and current.data(Qt.ItemDataRole.UserRole))))
        panes.addWidget(inspector)
        panes.setStretchFactor(0,1)
        panes.setSizes([740,210])
        panes.setChildrenCollapsible(False)
        layout.addWidget(panes,1)
        tools=QHBoxLayout()
        self.button(tools,'−',lambda:self.map.zoom(.83)).setAccessibleName('Zoom out')
        self.button(tools,'Fit map',self.map.fit_nodes)
        self.button(tools,'+',lambda:self.map.zoom(1.2)).setAccessibleName('Zoom in')
        tools.addStretch(1)
        self.button(tools,'Add link',self.relationship)
        self.button(tools,'Across classes',lambda:self.owner.open_learning('connections'))
        layout.addLayout(tools)
        self.map_focus.currentIndexChanged.connect(self.render_map)
        self.map_depth.currentIndexChanged.connect(self.render_map)

    def open_link_in_map(self,item):
        self.select_map_node(item.data(Qt.ItemDataRole.UserRole+1))

    def select_map_node(self,identity):
        index=self.map_focus.findData(identity)
        if index>=0 and index!=self.map_focus.currentIndex():
            QTimer.singleShot(0,lambda:self.map_focus.setCurrentIndex(index))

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
    def refresh_views(self,*_,focus_note=None):
        if not hasattr(self,'events'):return
        self.boards.clear()
        for b in self.data.get('brain_boards',[]):
            if self.scope.currentData() is None or b.get('subject')==self.scope.currentData():item=QListWidgetItem(b['title']);item.setData(Qt.ItemDataRole.UserRole,b['id']);self.boards.addItem(item)
        self.events.clear()
        for when,kind,title,note in timeline(self.data):
            item=QListWidgetItem(datetime.fromisoformat(when).astimezone().strftime('%b %d %H:%M')+' · '+kind+' · '+title);item.setData(Qt.ItemDataRole.UserRole,note);self.events.addItem(item)
        records=graph_nodes(self.data,self.scope.currentData())
        selected=focus_note or self.map_focus.currentData() or self.current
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
        geometry=(depth,tuple(positions.items()))
        fit=geometry!=getattr(self,'map_geometry',None)
        self.map_geometry=geometry
        old_center=self.map.mapToScene(self.map.viewport().rect().center())
        self.scene.clear()
        self.map_labels=[]
        self.map_items=[]
        self.relations.clear()
        self.map_remove.setEnabled(False)
        highlighted={active,*links.get(active,())} if active and depth is None else positions
        labels={'prerequisite':'Prerequisite','source':'Source used','note link':'Note link',
                'related':'Related','course association':'Course / topic'}
        drawn=set()
        for edge in edges:
            source,target=edge['from_id'],edge['to_id']
            kind=edge['kind']
            if source not in positions or target not in positions:
                continue
            category=(source,target,kind) if kind=='prerequisite' else (*sorted((source,target)),kind)
            if category in drawn:
                continue
            drawn.add(category)
            a,b=positions[source],positions[target]
            color=QColor(tokens.MAP_EDGES[kind])
            if active and active not in (source,target):
                color.setAlpha(112)
            style=Qt.PenStyle.DashLine if kind=='course association' else Qt.PenStyle.SolidLine
            pen=QPen(color,2.4 if active in (source,target) else 1.6,style)
            if kind=='prerequisite':
                self.scene.addLine(*a,*b,pen)
                angle=atan2(b[1]-a[1],b[0]-a[0])
                x,y=cos(angle),sin(angle)
                offset=min((NODE_WIDTH/2+4)/max(abs(x),.001),(NODE_HEIGHT/2+4)/max(abs(y),.001))
                tip=(b[0]-x*offset,b[1]-y*offset)
                for wing in (-.47,.47):
                    self.scene.addLine(*tip,tip[0]-11*cos(angle+wing),tip[1]-11*sin(angle+wing),pen)
            else:
                path=QPainterPath(QPointF(*a))
                middle=(a[0]+b[0])/2
                path.cubicTo(QPointF(middle,a[1]),QPointF(middle,b[1]),QPointF(*b))
                self.scene.addPath(path,pen)
            if active in (source,target):
                other=target if active==source else source
                detail=f"{lookup[other]['label']} · {labels[kind]}"
                item=QListWidgetItem(detail)
                item.setData(Qt.ItemDataRole.UserRole,edge.get('id'))
                item.setData(Qt.ItemDataRole.UserRole+1,other)
                self.relations.addItem(item)

        for identity,(x,y) in positions.items():
            visual=MapNode(lookup[identity],identity==active,identity in highlighted,self.select_map_node,
                           lambda record:QTimer.singleShot(0,lambda:self.open_map_node(record)))
            visual.setPos(x,y)
            self.scene.addItem(visual)
            self.map_items.append(visual)
            self.map_labels.append(visual.title_label)
        selected=lookup.get(active)
        self.map_selection.setText(selected['label'] if selected else 'Map overview')
        self.map_open.setEnabled(bool(selected))
        if selected:
            detail=f"{selected['kind'].title()} · {self.relations.count()} links"
        elif not positions:
            detail='Add a note, topic or source to start.'
        else:
            detail=f'{len(positions)} items · {len(drawn)} links. Select an item to inspect its connections.'
        self.map_hint.setText(detail)
        if not self.relations.count():
            self.relations.addItem('No links for this item.' if selected else 'Select a node on the map.')
        if positions:
            bounds=self.scene.itemsBoundingRect().adjusted(-45,-45,45,45)
            self.scene.setSceneRect(bounds)
            if fit:
                self.map.fit_nodes()
            else:
                self.map.centerOn(old_center)

    def refresh_scope(self,subject=None, *, exact=False):
        if subject is None and not exact:subject=self.scope.currentData()
        self.scope.blockSignals(True);self.scope.clear();self.scope.addItem('All classes',None)
        for s in self.data['subjects']:self.scope.addItem(s['name'],s['id'])
        self.scope.setCurrentIndex(max(0,self.scope.findData(subject)));self.scope.blockSignals(False)
    def showEvent(self,event):super().showEvent(event);self.refresh_scope();self.refresh_list();self.refresh_views()
    def closeEvent(self,event):
        self.save()
        if self.board_window:self.board_window.close()
        event.accept()
