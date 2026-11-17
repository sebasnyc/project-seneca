"""Explicit local export and non-destructive restore of reviewed study data."""
import json
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog,QVBoxLayout,QLabel,QPushButton,QFileDialog,QPlainTextEdit,QDialogButtonBox
from .theme import STYLE,PanelHeader,role
from .profile import ProfileError
from .backup_core import encode,read_backup,write_backup,merge


class BackupWindow(QDialog):
    def __init__(self,owner):
        super().__init__(owner,Qt.WindowType.Tool);self.owner=owner;self.setWindowTitle('Seneca · Backup and restore');self.resize(590,500);self.setStyleSheet(STYLE)
        layout=QVBoxLayout(self);layout.addWidget(PanelHeader('Your work, kept close','Backup','Keep a copy. Carry your studies with you.'))
        note=QLabel('Export subjects, documents, assignments, practice schedules, chats and note drafts. Backups contain readable private study text. Saved AI/Fish/transcription keys and all connection, device, startup and update settings are excluded. Restoring merges a separate copy without replacing your existing work or connections.');note.setWordWrap(True);layout.addWidget(note)
        export=role(QPushButton('Export study backup…'),'primary');export.clicked.connect(self.export);layout.addWidget(export)
        restore=QPushButton('Review and restore backup…');restore.clicked.connect(self.restore);layout.addWidget(restore)
        self.status=role(QLabel('No backup file has been read or written.'),'status');self.status.setWordWrap(True);self.status.setTextFormat(Qt.TextFormat.PlainText);layout.addWidget(self.status)
        close=QPushButton('Back');close.clicked.connect(self.close);layout.addWidget(close)
    def review(self,title,data):
        dialog=QDialog(self);dialog.setWindowTitle(title);dialog.resize(650,650);dialog.setStyleSheet(STYLE);layout=QVBoxLayout(dialog)
        label=QLabel('Review the study contents below. Connection settings and API keys are not exported or restored. Text you typed into chats or documents can still contain personal information.');label.setWordWrap(True);layout.addWidget(label)
        preview=QPlainTextEdit();preview.setReadOnly(True);preview.setPlainText(json.dumps(data,indent=2,ensure_ascii=False));preview.setAccessibleName('Backup contents');layout.addWidget(preview,1)
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel);buttons.accepted.connect(dialog.accept);buttons.rejected.connect(dialog.reject);layout.addWidget(buttons)
        return dialog.exec()==QDialog.DialogCode.Accepted
    def export(self):
        try:
            self.owner.ensure_study().persist();self.owner.save_workspace()
            data=dict(self.owner.profile.data) if self.owner.profile else {'workspace':self.owner.workspace().data,'chat_library':self.owner.ensure_study().library.export()}
            raw=encode(data)
            if not self.review('Review export · readable study backup',json.loads(raw)['data']):self.status.setText('Export cancelled. Nothing was written.');return
            path,_=QFileDialog.getSaveFileName(self,'Choose a new backup filename','Seneca-study.seneca-backup','Seneca backup (*.seneca-backup)')
            if not path:return
            write_backup(path,raw);self.status.setText('Study backup saved. Keys and connection settings were excluded.')
        except (OSError,ValueError) as error:self.status.setText(str(error))
    def restore(self):
        if self.owner.profile is None:self.status.setText('Restore requires the Windows-protected profile. Export is still available.');return
        if self.owner.updater.busy():self.status.setText('Finish or pause active study, focus, voice or file work before restoring.');return
        path,_=QFileDialog.getOpenFileName(self,'Choose local Seneca study backup','','Seneca backups (*.seneca-backup *.json)')
        if not path:return
        try:
            imported=read_backup(path)
            if not self.review('Review restore · add separate copies',imported):self.status.setText('Restore cancelled. Nothing was changed.');return
            self.apply(imported);self.status.setText('Study data restored as separate copies. Existing work and all connections were kept.')
        except (OSError,ValueError,RuntimeError,ProfileError) as error:self.status.setText(str(error))
    def apply(self,imported):
        if self.owner.updater.busy():raise ValueError('Finish or pause active work before restoring.')
        if not self.owner.save_all():raise ValueError('Save your current data successfully before restoring.')
        profile=self.owner.profile;prepared=merge(profile.data,imported)
        # Atomic protected write succeeds before any in-memory controller changes.
        profile.timer.stop();profile.file.save(prepared);profile.data=prepared
        from .workspace_core import Workspace
        from .chat_history import ChatLibrary
        self.owner.workspace_model=Workspace(prepared['workspace']);study=self.owner.ensure_study()
        study.library=ChatLibrary(prepared);study.apply_chat(study.library.current['state'])
        if self.owner.workspace_view:self.owner.workspace_view.model=self.owner.workspace_model;self.owner.workspace_view.refresh()
        if self.owner.today:self.owner.today.refresh()
