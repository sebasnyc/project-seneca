"""Explicit workspace/quick-chat integration fixtures; no AI, Fish or audio device use."""
import hashlib,json,platform,sys,tempfile,time
from dataclasses import asdict
from datetime import datetime,timedelta,timezone
from pathlib import Path
from unittest.mock import patch
from PySide6.QtCore import QObject,QTimer
from PySide6.QtWidgets import QApplication,QDialog,QPlainTextEdit
from . import __version__
from .profile import WindowsProtection,CURRENT_SCHEMA
from .saved_state import SavedState
from .tutor_core import OPENROUTER_URL


class FixtureProtection:
    def encrypt(self,value):return b'WORKSPACE-QA:'+value[::-1]
    def decrypt(self,value):
        if not value.startswith(b'WORKSPACE-QA:'):raise ValueError('Fixture data mismatch')
        return value[13:][::-1]


class WorkspaceSmoke(QObject):
    def __init__(self,window,output):
        super().__init__(window);self.window=window;self.output=Path(output);self.started=time.monotonic();self.stage='load';self.busy=False;self.done=False
        self.report={'version':__version__,'platform':platform.system(),'frozen':bool(getattr(sys,'frozen',False)),
                     'backend':'Explicit local study/material/key fixtures; no real model, Fish Audio, microphone or speech playback','checks':[]}
        self.temporary=tempfile.TemporaryDirectory(prefix='SenecaWorkspaceQA-');self.root=Path(self.temporary.name)
        self.protection=WindowsProtection() if sys.platform=='win32' else FixtureProtection()
        self.guard=patch('PySide6.QtNetwork.QNetworkAccessManager.post',side_effect=AssertionError('Unexpected provider request during workspace QA'))
        self.guard.start()
        self.timer=QTimer(self);self.timer.setInterval(150);self.timer.timeout.connect(self.poll)
    def start(self):self.timer.start()
    def mark(self,text):self.report['checks'].append(text)
    def poll(self):
        if self.done or self.busy:return
        self.busy=True
        try:
            if time.monotonic()-self.started>100:raise AssertionError('Workspace QA timed out at '+self.stage)
            if not self.window.ready:return
            if self.stage=='load':self.prepare()
            elif self.stage=='quick':
                if self.window.quick is not None and self.window.quick.isVisible():self.prepare_quick()
            elif self.stage=='document':
                if self.reader.document is None:
                    if self.reader.process is None and time.monotonic()-self.document_started>1:raise AssertionError(self.reader.status.text())
                    return
                self.document_ready()
            elif self.stage=='hash':
                if not getattr(self,'hashed',False):return
                self.finish_checks()
        except Exception as error:self.finish(False,str(error))
        finally:self.busy=False
    def prepare(self):
        legacy={'study':{'provider':{'kind':'cloud','base_url':OPENROUTER_URL,'model':'openrouter/free','api_key':'WORKSPACE-TUTOR-QA-NOT-A-REAL-KEY','free_only':True},
                        'messages':[{'role':'user','content':'LEGACY QA question'},{'role':'assistant','content':'LEGACY QA answer'}],
                        'entries':[['YOU','LEGACY QA question'],['SENECA','LEGACY QA answer']],'draft':'Legacy unsent draft','mode':'Guide me','minutes':31,'focus_left':1200}}
        (self.root/'profile.dat').write_bytes(self.protection.encrypt(json.dumps({'schema':1,'data':legacy}).encode()))
        self.window.profile=SavedState(root=self.root,protection=self.protection)
        self.study=self.window.ensure_study();assert self.study.config.api_key==legacy['study']['provider']['api_key']
        assert self.study.input.toPlainText()=='Legacy unsent draft' and len(self.study.conversation.messages)==2
        self.legacy_id=self.study.library.active;self.study.new_chat();self.study.library.rename(self.study.library.active,'BIO · Mitosis QA');self.study.refresh_history()
        assert len(self.study.library.records)==2 and self.study.library.select(self.legacy_id)['draft']=='Legacy unsent draft'
        self.study.library.select(self.study.library.records[-1]['id']);self.study.apply_chat(self.study.library.current['state'])
        self.mark('legacy schema-1 key/chat/draft migrated into a named library without copying credentials into chat records')
        model=self.window.workspace();subject=model.add_subject('BIOLOGY · QA FIXTURE');topic=model.add_topic(subject['id'],'Mitosis · QA fixture')
        model.mission(subject['id'],topic['id'],0,True);model.mission(subject['id'],topic['id'],0,False);model.mission(subject['id'],topic['id'],0,True)
        topic['confidence']=3
        assert model.xp==10 and model.progress(subject['id'])==33
        model.add_task('QA fixture assignment',(datetime.now(timezone.utc)+timedelta(days=2)).isoformat(),60,subject['id'],topic['id'])
        model.add_deck('QA fixture quiz','quiz',[{'question':'LOCAL FIXTURE: 2²?','choices':['2','4'],'answer':1,'explanation':'Explicit local key fixture, not generated by an AI.'}],subject['id'],topic['id'],True)
        self.window.save_workspace();self.window.open_workspace();view=self.window.workspace_view
        view.tree.setCurrentItem(view.tree.topLevelItem(0).child(0));assert view.selected()==(subject['id'],topic['id'])
        assert view.topic_progress.value()==33 and view.confidence.value()==3
        view.plan();assert view.blocks.count()==3
        self.output.parent.mkdir(parents=True,exist_ok=True);app=QApplication.instance();app.processEvents()
        view.resize(650,500);app.processEvents();scroll=view.tabs.widget(0)
        assert scroll.verticalScrollBar().maximum()>0
        scroll.ensureWidgetVisible(view.gamification);app.processEvents()
        assert view.grab().save(str(self.output.parent/(self.output.stem+'-small.png')))
        self.mark('small-window workspace scrolls to all topic controls instead of overlapping or clipping them')
        view.resize(900,760);app.processEvents();scroll.verticalScrollBar().setValue(0);app.processEvents()
        assert view.grab().save(str(self.output.parent/(self.output.stem+'-subjects.png')))
        view.tabs.setCurrentIndex(2);app.processEvents();assert view.grab().save(str(self.output.parent/(self.output.stem+'-planner.png')))
        view.tabs.setCurrentIndex(3);app.processEvents();assert view.grab().save(str(self.output.parent/(self.output.stem+'-practice.png')))
        view.hide();self.mark('native subject/topic activity, self-confidence, non-repeatable XP, deadline plan and reviewed quiz UI work with local fixtures')
        self.window.page.runJavaScript("const c=document.querySelector('canvas');c.dispatchEvent(new PointerEvent('pointerdown',{button:0,buttons:1,clientX:120,clientY:150}));c.dispatchEvent(new PointerEvent('pointerup',{button:0,buttons:0,clientX:120,clientY:150}));")
        self.stage='quick'
    def prepare_quick(self):
        quick=self.window.quick
        self.mark('avatar single-click crosses the zero-argument native bridge and opens quick chat without opening Mainframe')
        assert not self.study.isVisible()
        app=QApplication.instance()
        quick.input.setPlainText('QUICK QA unsent draft');assert self.study.input.toPlainText()=='QUICK QA unsent draft'
        quick.bubble.display('SENECA',r'**LOCAL UI QA — not an AI response.** $x^2$ and $\frac{1}{2x}$ render here.')
        app.processEvents();assert quick.grab().save(str(self.output.parent/(self.output.stem+'-quick.png')))
        assert quick.bubble.grab().save(str(self.output.parent/(self.output.stem+'-bubble.png')))
        self.mark('compact native draft is shared with full chat; reply bubble renders offline mathematical notation without avatar chat data')
        source=self.root/'QA-study-notes.md';source.write_text('Mitosis produces two daughter cells.\nThis is explicit local QA study material, not a model answer.\n')
        from .document_window import DocumentImport
        self.reader=DocumentImport(str(source),quick);self.reader.first.setValue(1);self.reader.last.setValue(1);self.reader.show();self.reader.extract()
        self.document_started=time.monotonic();self.stage='document'
    def document_ready(self):
        document=self.reader.document;self.reader.accept();model=self.window.workspace();document=model.add_document(document)
        self.study.source_ids=[document['id']];self.window.save_workspace()
        from .document_core import retrieve
        self.study.latest_sources=retrieve(model.data['documents'],self.study.source_ids,'Mitosis daughter cells')
        assert self.study.latest_sources and 'two daughter' in self.study.latest_sources[0].text
        from .study_window import RequestPreview
        seen=[]
        def cancel_cloud():
            dialog=QApplication.activeModalWidget();assert isinstance(dialog,RequestPreview)
            body=dialog.findChild(QPlainTextEdit).toPlainText();assert 'WORKSPACE-TUTOR-QA-NOT-A-REAL-KEY' not in body and 'quoted-source' in body
            seen.append(True);dialog.reject()
        QTimer.singleShot(60,cancel_cloud);self.study.send_message();assert seen and self.study.transport.reply is None and self.study.conversation.pending is None
        self.mark('actual bounded document child process extracted a reviewed local snapshot; source excerpts appear in exact cloud preview and Cancel sends nothing')
        self.study.open_connections();manager=self.study.connection_manager
        manager.disconnect();assert self.study.config is None and self.study.saved_config.api_key
        manager.reconnect();assert self.study.config is not None
        def cancel_test():
            dialog=QApplication.activeModalWidget();assert isinstance(dialog,RequestPreview)
            body=dialog.findChild(QPlainTextEdit).toPlainText();assert 'Connection test only' in body and 'LEGACY QA question' not in body and 'quoted-source' not in body
            dialog.reject()
        QTimer.singleShot(60,cancel_test);manager.test();assert manager.transport.reply is None;manager.close()
        self.mark('connection manager disconnect/reconnect preserves the saved key; reviewed connection test contains no conversation or document history')
        voice=self.study.make_voice();voice.quick_host=self.window.quick
        from .fish_audio import FishConfig
        voice.speech.config=FishConfig('WORKSPACE-FISH-QA-NOT-A-REAL-KEY')
        self.window.profile.put('fish_audio',asdict(voice.speech.config));voice.speech_mode.setCurrentIndex(1)
        from .fish_window import SpeechReview
        def cancel_speech():
            dialog=QApplication.activeModalWidget();assert isinstance(dialog,SpeechReview)
            assert dialog.text.toPlainText()=='Approved speech-text review fixture.';dialog.reject()
        QTimer.singleShot(60,cancel_speech);voice.speech.say('Approved speech-text review fixture.')
        assert voice.speech.fish.reply is None and voice.speech.native.engine is None and voice.speech.player.player is None
        voice.show();QApplication.processEvents();assert voice.grab().save(str(self.output.parent/(self.output.stem+'-voice.png')));voice.close()
        self.mark('Fish Audio exact-text review Cancel makes no request or playback; speaker selector is populated without opening capture or a speech engine')
        self.window.open_security();security=self.window.security;security.run('security; unsupported-command');assert security.runner.process is None
        source=self.root/'hash-fixture.bin';source.write_bytes(b'LOCAL HASH FIXTURE')
        from .security_core import hash_plan
        def result(token,value):
            assert value['sha256']==hashlib.sha256(b'LOCAL HASH FIXTURE').hexdigest();self.hashed=True
        security.runner.result.connect(result);security.token=security.runner.hash(hash_plan(str(source)));self.stage='hash'
    def finish_checks(self):
        self.window.security.close();self.window.quick.close()
        assert self.window.save_all()
        raw=(self.root/'profile.dat').read_bytes()
        decoded=json.loads(self.protection.decrypt(raw));assert decoded['schema']==CURRENT_SCHEMA
        from .study_window import StudyWindow
        reopened=StudyWindow(profile=SavedState(root=self.root,protection=self.protection))
        assert len(reopened.library.records)==2 and reopened.config.api_key=='WORKSPACE-TUTOR-QA-NOT-A-REAL-KEY'
        assert reopened.source_ids and reopened.latest_sources and reopened.input.toPlainText()=='QUICK QA unsent draft'
        assert all('api_key' not in record['state'] for record in reopened.library.records)
        reopened.shutdown()
        self.mark('actual local SHA-256 succeeds; unsupported terminal commands never become process arguments')
        self.mark('named chats, source excerpts, draft and connections restore from schema-2 profile; Windows uses real DPAPI and Linux uses an explicit reversible fixture')
        if sys.platform=='win32':
            assert b'WORKSPACE-TUTOR-QA' not in raw and b'WORKSPACE-FISH-QA' not in raw
            self.mark('saved Windows bytes contain no plaintext tutor/Fish fixture keys')
        self.finish(True)
    def finish(self,ok,error=None):
        if self.done:return
        self.done=True;self.timer.stop();self.report.update(status='passed' if ok else 'failed',stage=self.stage,duration_seconds=round(time.monotonic()-self.started,2))
        if error:self.report['error']=error
        self.output.parent.mkdir(parents=True,exist_ok=True);self.output.write_text(json.dumps(self.report,indent=2))
        if hasattr(self,'reader'):self.reader.stop()
        self.guard.stop();self.window.request_quit(0 if ok else 1)
