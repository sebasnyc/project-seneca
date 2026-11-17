"""Combined second-brain/school-day QA. All student/provider data are explicit fixtures."""
import json,sys,tempfile,time,traceback
from pathlib import Path
from datetime import datetime,timedelta,timezone
from unittest.mock import patch
from PySide6.QtCore import QObject,QTimer,Qt
from PySide6.QtWidgets import QApplication,QDialog,QDialogButtonBox,QInputDialog,QLineEdit
from . import __version__
from .saved_state import SavedState
from .profile import WindowsProtection
from .workspace_smoke import FixtureProtection

class SchoolSmoke(QObject):
    def __init__(self,window,output):
        super().__init__(window);self.window=window;self.output=Path(output);self.started=time.monotonic();self.timer=QTimer(self);self.timer.setInterval(150);self.timer.timeout.connect(self.poll);self.done=False
        self.report={'version':__version__,'frozen':bool(getattr(sys,'frozen',False)),'checks':[],'backend':'Disposable local school/note/calendar/provider fixtures; no real API, account, microphone or measured study time'}
    def start(self):self.timer.start()
    def mark(self,text):self.report['checks'].append(text)
    def poll(self):
        if self.done:return
        if not self.window.ready and time.monotonic()-self.started<90:return
        self.done=True;self.timer.stop();w=self.window
        try:
            assert w.ready
            with tempfile.TemporaryDirectory(prefix='SenecaSchoolQA-') as temp,patch('PySide6.QtNetwork.QNetworkAccessManager.post',side_effect=AssertionError('Unexpected provider call')),patch('PySide6.QtNetwork.QNetworkAccessManager.get',side_effect=AssertionError('Unexpected internet lookup')):
                protection=WindowsProtection() if sys.platform=='win32' else FixtureProtection();w.profile=SavedState(root=temp,protection=protection);w.workspace_model=None;model=w.workspace();s=model.add_subject('Biology · LOCAL QA');t=model.add_topic(s['id'],'Cell cycle')
                from .workspace_core import key
                from .brain_core import new_note,backlinks,clean_canvas,stamp
                a=new_note(model.data,'Division','ORIGINAL STUDENT FIXTURE: see [[Cells]]',s['id']);b=new_note(model.data,'Cells','A local idea.',s['id'],t['id']);w.open_brain(s['id']);brain=w.brain;brain.open_note(b['id']);assert any('Division' in brain.links.item(i).text() for i in range(brain.links.count()))
                brain.body.setPlainText('REVISED STUDENT FIXTURE');assert brain.save();assert b['original']['body']=='A local idea.'
                brain.title.clear();brain.body.setPlainText('UNFINISHED NOTE DRAFT');assert not brain.save();assert w.save_all();reload=SavedState(root=temp,protection=protection);assert reload.data['workspace']['brain_editor_draft']['body']=='UNFINISHED NOTE DRAFT';brain.title.setText('Cells');assert brain.save()
                self.mark('native linked notes/backlinks preserve original words and an invalid-title unfinished draft through actual protected reload')
                study=w.ensure_study();study.input.setPlainText('EXISTING UNSENT DRAFT');old_chat=study.library.active;brain.ask();assert study.library.select(old_chat)['draft']=='EXISTING UNSENT DRAFT';study.library.select(next(r['id'] for r in study.library.records if r['state'].get('brain_note_id')==b['id']));assert 'UNFINISHED NOTE DRAFT' in study.input.toPlainText() and study.transport.reply is None
                turn=study.conversation.prepare('LOCAL PROTOCOL FIXTURE','Explain');study.conversation.begin(turn);study.success(turn.token,'AI INTERPRETATION FIXTURE · not a real model response')
                def approve():
                    dialog=QApplication.activeModalWidget();buttons=dialog.findChild(QDialogButtonBox);buttons.button(QDialogButtonBox.StandardButton.Save).click()
                QTimer.singleShot(30,approve);brain.attach_ai();assert b['body']=='UNFINISHED NOTE DRAFT' and b['interpretations'][0]['body'].startswith('AI INTERPRETATION')
                self.mark('Ask opens an unsent note-scoped conversation and keeps the previous draft without a provider request; reviewed tutor interpretations are stored separately from student notes')
                now=stamp();board={'id':key(),'title':'Local study board','subject':s['id'],'topic':None,'created_at':now,'updated_at':now,'nodes':[],'edges':[]};model.data.setdefault('brain_boards',[]).append(board);brain.show_board(board);bw=brain.board_window
                with patch.object(QInputDialog,'getMultiLineText',return_value=('First idea',True)):bw.add()
                with patch.object(QInputDialog,'getMultiLineText',return_value=('Second idea',True)):bw.add()
                for card in bw.cards.values():card.setSelected(True)
                QTimer.singleShot(30,approve);bw.connect_cards();assert len(board['nodes'])==2 and len(board['edges'])==1
                bw.undo();assert not board['edges'];canvas=clean_canvas(board)
                from .exchange_files import write_new,read_selected
                path=Path(temp)/'study.canvas';write_new(str(path),json.dumps(canvas),{'.canvas'});assert clean_canvas(json.loads(read_selected(str(path),{'.canvas'})))==canvas
                from PySide6.QtWidgets import QGraphicsTextItem
                labels=[item for item in bw.scene.items() if isinstance(item,QGraphicsTextItem)]
                assert len(labels)==2 and all(item.defaultTextColor().name()=='#49391e' for item in labels)
                brain.refresh_views();labels=[item for item in brain.scene.items() if isinstance(item,QGraphicsTextItem)]
                assert labels and all(item.toPlainText() and item.defaultTextColor().name()=='#49391e' for item in labels)
                self.mark('native board card creation, directional connection and Undo work; actual JSON Canvas file roundtrips without opening links')
                from .school_core import import_ics,catch_up_plan,apply_plan
                ics='BEGIN:VCALENDAR\nBEGIN:VEVENT\nSUMMARY:DST FIXTURE\nDTSTART;TZID=America/New_York:20261026T090000\nDTEND;TZID=America/New_York:20261026T100000\nRRULE:FREQ=WEEKLY;COUNT=3\nEND:VEVENT\nEND:VCALENDAR'
                rows,warnings=import_ics(ics,datetime(2026,10,25,tzinfo=timezone.utc),4);assert not warnings and len(rows[0]['meetings'])==3
                self.mark('frozen/source timezone database resolves a weekly New York calendar across daylight saving; dates are explicit local fixtures')
                now_dt=datetime.now().astimezone();model.data['school_classes']=[{'id':key(),'name':'CURRENT CLASS FIXTURE','subject':s['id'],'topic':None,'meetings':[{'start':(now_dt-timedelta(minutes=1)).isoformat(),'end':(now_dt+timedelta(minutes=20)).isoformat()}]}];model.data['school_preferences']={'available_from':'00:00','available_until':'23:55','daily_minutes':90,'quiet_during_class':True};w.refresh_class_quiet();assert w.class_quiet
                model.data['school_classes'][0]['meetings'][0]['end']=(now_dt-timedelta(seconds=1)).isoformat();model.data['school_classes'][0]['meetings'][0]['start']=(now_dt-timedelta(minutes=20)).isoformat();w.refresh_class_quiet();assert not w.class_quiet
                w.open_school();school=w.school;school.capture_course.setCurrentIndex(school.capture_course.findData(s['id']));school.clicked.setPlainText('WHAT CLICKED FIXTURE');school.unclear.setPlainText('A question');school.next.setPlainText('Review the diagram');school.save_capture();assert model.data['school_captures'] and any('WHAT CLICKED FIXTURE' in n['body'] for n in model.data['brain_notes'])
                task=model.add_task('LOCAL DEADLINE FIXTURE',(now_dt+timedelta(days=2)).isoformat(),30,s['id'],t['id']);school.refresh();school.set_stage(task['id'],'Working');assert task['stage']=='Working';other=model.add_task('OTHER BOARD SELECTION FIXTURE',(now_dt+timedelta(days=3)).isoformat(),10,s['id']);school.refresh();school.mode.setCurrentIndex(1)
                first=school.columns[0].item(0);school.columns[0].setCurrentItem(first);school.choose_assignment(first,school.columns[0]);working=school.columns[1].item(0);school.columns[1].setCurrentItem(working);school.choose_assignment(working,school.columns[1]);assert school.selected_task()==task['id']
                school.mode.setCurrentIndex(2);school.calendar_day();original_due=task['due']
                plan=catch_up_plan(model.data,days=2,daily_minutes=90);apply_plan(model.data,plan);assert task['due']==original_due;school.refresh();school.blocks.setCurrentRow(0);school.start_block();assert w.focus_task and w.focus_task.get('school_block');study.focus.clock.started=None;study.focus.clock.left=0;w.record_focus();assert model.data['school_blocks'][0]['done']
                self.mark('native check-in becomes a dated note; assignment checklist/board/calendar share status; reviewed plan preserves deadlines; synthetic completion updates the assigned block; class quiet boundaries work')
                w.open_personal();w.personal.accent.setCurrentText('Solar gold');w.personal.pose.setCurrentIndex(1);w.personal.rewards.setChecked(True);w.personal.save();assert w.profile.data['personal_touches']['accent']=='Solar gold';assert w.profile.data['personal_touches']['earned']
                from .backup_core import encode,decode,read_backup,write_backup
                from .backup_crypto import encrypt
                w.save_all();backup=encode(w.profile.data);backup_path=Path(temp)/'school.seneca-backup';write_backup(str(backup_path),encrypt(backup,'SCHOOL QA password'));assert read_backup(str(backup_path),'SCHOOL QA password')==decode(backup)
                again=SavedState(root=temp,protection=protection);assert again.data['workspace']['brain_notes'][0]['body']==a['body'] and again.data['workspace']['school_captures'];assert again.data['workspace']['brain_boards'];assert again.data['personal_touches']['pose']=='sit'
                self.mark('new note/board/timetable/capture/plan data roundtrip through a real password backup and protected reload; cosmetic preferences and earned effort milestones persist')
                self.output.parent.mkdir(parents=True,exist_ok=True);brain.refresh_list();brain.refresh_views();brain.tabs.setCurrentIndex(0);brain.show();QApplication.processEvents();brain.grab().save(str(self.output.with_name(self.output.stem+'-notes.png')));brain.tabs.setCurrentIndex(2);QApplication.processEvents();brain.grab().save(str(self.output.with_name(self.output.stem+'-map.png')))
                school.show();school.tabs.setCurrentIndex(2);school.mode.setCurrentIndex(1);QApplication.processEvents();school.grab().save(str(self.output.with_name(self.output.stem+'-assignments.png')));school.tabs.setCurrentIndex(3);QApplication.processEvents();school.grab().save(str(self.output.with_name(self.output.stem+'-plan.png')))
                w.save_all();w.study.shutdown();w.study.profile=None;w.profile.timer.stop();w.profile=None
            self.report['status']='passed'
        except Exception as error:self.report.update(status='failed',error=type(error).__name__+': '+str(error),trace=traceback.format_exc())
        self.output.parent.mkdir(parents=True,exist_ok=True);self.output.write_text(json.dumps(self.report,indent=2)+'\n',encoding='utf-8');w.request_quit(0 if self.report['status']=='passed' else 1)
