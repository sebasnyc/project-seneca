import json,os,subprocess,sys,textwrap,unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch,MagicMock
from seneca_desktop import startup


class StartupTests(unittest.TestCase):
    def test_signin_registration_only_changes_current_user_seneca_value(self):
        registry=NS(HKEY_CURRENT_USER='CURRENT-USER',KEY_SET_VALUE=2,REG_SZ=1,
                    CreateKeyEx=MagicMock(),SetValueEx=MagicMock(),DeleteValue=MagicMock())
        registry.CreateKeyEx.return_value.__enter__.return_value='OWN-RUN-KEY'
        executable=str(Path.cwd()/'Program Files'/'Seneca.exe')
        with patch.object(sys,'platform','win32'),patch.object(startup,'supported',return_value=True),patch.object(sys,'executable',executable),patch.dict(sys.modules,{'winreg':registry}):
            startup.set_enabled(True);startup.set_enabled(False)
        self.assertEqual(registry.CreateKeyEx.call_args.args[:2],('CURRENT-USER',startup.KEY))
        self.assertEqual(registry.SetValueEx.call_args.args,('OWN-RUN-KEY','Seneca',0,1,'"'+str(Path(executable).resolve())+'"'))
        registry.DeleteValue.assert_called_once_with('OWN-RUN-KEY','Seneca')
    def test_source_mode_never_registers_a_development_interpreter(self):
        with patch.object(startup,'supported',return_value=False):
            with self.assertRaises(OSError):startup.set_enabled(True)
    def test_first_run_buttons_do_not_automatically_connect(self):
        code=r'''
from unittest.mock import patch
from PySide6.QtWidgets import QApplication,QWidget
from PySide6.QtGui import QAction
from seneca_desktop.onboarding import SetupWindow
app=QApplication([])
class Owner(QWidget):
    profile=None
    def __init__(self):super().__init__();self.startup_action=QAction(self,checkable=True);self.calls=[]
    def open_workspace(self):self.calls.append('workspace')
    def open_quick_chat(self):self.calls.append('quick')
    def ensure_study(self):return self
    def open_connections(self):self.calls.append('connection')
    def open_voice(self):self.calls.append('voice')
owner=Owner()
with patch('PySide6.QtNetwork.QNetworkAccessManager.post',side_effect=AssertionError('Unexpected connection')):
    guide=SetupWindow(owner);guide.show();app.processEvents();assert not owner.calls
    guide.connection.click();assert owner.calls==['connection']
    guide.finish()
print('First-run guide made no request or capture.')
'''
        r=subprocess.run([sys.executable,'-c',textwrap.dedent(code)],env={**os.environ,'QT_QPA_PLATFORM':'offscreen'},capture_output=True,text=True,timeout=20)
        self.assertEqual(r.returncode,0,r.stdout+r.stderr)
