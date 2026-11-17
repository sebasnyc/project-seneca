"""Selected syllabus snapshots to an editable, explicitly approved local course plan."""
import json
from datetime import datetime
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog,QVBoxLayout,QLabel,QPushButton,QPlainTextEdit,QDialogButtonBox,QListWidget,QListWidgetItem
from .theme import STYLE,PanelHeader,role
from .daily_core import parse_syllabus,import_syllabus


class SyllabusWindow(QDialog):
    def __init__(self,owner):
        super().__init__(owner,Qt.WindowType.Tool);self.owner=owner;self.request=None;self.setWindowTitle('Seneca · Syllabus to plan');self.resize(690,720);self.setStyleSheet(STYLE)
        layout=QVBoxLayout(self);layout.addWidget(PanelHeader('Your class, organized','Syllabus','Review the details. Make the plan yours.'))
        note=QLabel('Import and review your syllabus in Workspace → Documents first. Select snapshots below. AI suggests topics and dates; nothing enters your plan until you review and approve it. Missing dates stay unscheduled.');note.setWordWrap(True);layout.addWidget(note)
        self.sources=QListWidget();self.sources.setAccessibleName('Syllabus snapshots');layout.addWidget(self.sources,1)
        refresh=QPushButton('Refresh document snapshots');refresh.clicked.connect(self.refresh);layout.addWidget(refresh)
        generate=role(QPushButton('Draft plan from selected syllabus…'),'primary');generate.clicked.connect(self.generate);layout.addWidget(generate)
        self.editor=QPlainTextEdit();self.editor.setAccessibleName('Editable syllabus plan JSON');self.editor.setPlaceholderText('Or paste a plan JSON with subject, topics, and assignments here. Unknown due dates use null.');layout.addWidget(self.editor,1)
        review=QPushButton('Review and add this plan…');review.clicked.connect(self.review_manual);layout.addWidget(review)
        workspace=QPushButton('Open document workspace');workspace.clicked.connect(lambda:(owner.open_workspace(),owner.workspace_view.tabs.setCurrentIndex(1)));layout.addWidget(workspace)
        self.status=role(QLabel('No course plan has been added.'),'status');self.status.setWordWrap(True);self.status.setTextFormat(Qt.TextFormat.PlainText);layout.addWidget(self.status)
        close=QPushButton('Back');close.clicked.connect(self.close);layout.addWidget(close)
    def refresh(self):
        self.sources.clear()
        for d in self.owner.workspace().data['documents']:
            item=QListWidgetItem(d['name']+f' · {len(d["pages"])} extracted sections');item.setFlags(item.flags()|Qt.ItemFlag.ItemIsUserCheckable);item.setCheckState(Qt.CheckState.Unchecked);item.setData(Qt.ItemDataRole.UserRole,d['id']);self.sources.addItem(item)
    def generate(self):
        selected=[self.sources.item(i).data(Qt.ItemDataRole.UserRole) for i in range(self.sources.count()) if self.sources.item(i).checkState()==Qt.CheckState.Checked]
        documents=[d for d in self.owner.workspace().data['documents'] if d['id'] in selected]
        if not documents:self.status.setText('Choose at least one reviewed syllabus snapshot.');return
        from .document_core import Excerpt
        excerpts=[];size=0
        # Preserve syllabus page order; never silently omit a later deadline page.
        for d in documents:
            for p in d['pages']:
                if not p['text'].strip():continue
                size+=len(p['text'])
                excerpts.append(Excerpt('S'+str(d['citation_id'])+' p.'+str(p['number']),d['id'],d['name'],p['number'],p['label'],p['text']))
        if size>12000 or len(excerpts)>50:
            self.status.setText('Selected syllabus text is too long for one reviewed request. Import a smaller page range, or make separate plans. No pages were silently omitted.');return
        now=datetime.now().astimezone().isoformat()
        prompt='Extract a draft course plan from the complete supplied syllabus snapshots. Current local date/time: '+now+'. Return only JSON: {"subject":"Course name","topics":["Topic"],"assignments":[{"name":"Assignment","due":"2026-12-01T17:00:00-05:00","minutes":60,"topic":"Topic"}]}. Use actual course dates and timezone only when supported by the syllabus. For ambiguous year/time/timezone or unknown deadlines use null; never guess or copy the example date. Topic must be a listed name or null. Estimates are editable suggestions. At most 80 topics and 100 assignments.'
        from .study_request import StudyRequest
        self.request=StudyRequest(self.owner.ensure_study(),prompt,excerpts,self.review,self);self.request.show()
    def review_manual(self):
        try:self.review(self.editor.toPlainText())
        except ValueError as error:self.status.setText(str(error))
    def review(self,raw):
        plan=parse_syllabus(raw)
        dialog=QDialog(self);dialog.setWindowTitle('Approve syllabus plan');dialog.resize(640,650);dialog.setStyleSheet(STYLE);layout=QVBoxLayout(dialog)
        note=QLabel('Edit names, topics, dates and workload estimates below. Use full dates with timezone; unknown dates remain null and appear under Unscheduled assignments. Save adds a new subject and never overwrites an existing course.');note.setWordWrap(True);layout.addWidget(note)
        edit=QPlainTextEdit();edit.setPlainText(json.dumps(plan,indent=2,ensure_ascii=False));edit.setAccessibleName('Reviewed course plan');layout.addWidget(edit,1)
        error=QLabel();error.setWordWrap(True);layout.addWidget(error)
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel);layout.addWidget(buttons);buttons.rejected.connect(dialog.reject)
        def accept():
            try:plan=parse_syllabus(edit.toPlainText())
            except ValueError as e:error.setText(str(e));return
            dialog.plan=plan;dialog.accept()
        buttons.accepted.connect(accept)
        if dialog.exec()!=QDialog.DialogCode.Accepted:return
        subject=import_syllabus(self.owner.workspace(),dialog.plan);self.owner.save_workspace()
        if self.owner.workspace_view:self.owner.workspace_view.refresh()
        self.editor.setPlainText(json.dumps(dialog.plan,indent=2,ensure_ascii=False));self.status.setText('Added '+subject['name']+f'. {len(subject["unscheduled"])} assignment(s) need dates in the workspace. No study activity was marked complete.')
    def showEvent(self,event):super().showEvent(event);self.refresh()
    def closeEvent(self,event):
        if self.request:self.request.cancel()
        event.accept()
    def reject(self):
        if self.request:self.request.cancel()
        super().reject()
