"""Only Seneca's current-user Windows sign-in entry; no service or admin access."""
from pathlib import Path
import sys

VALUE='Seneca'
KEY=r'Software\Microsoft\Windows\CurrentVersion\Run'


def supported():return sys.platform=='win32' and bool(getattr(sys,'frozen',False)) and (Path(sys.executable).resolve().parent/'unins000.exe').is_file()


def set_enabled(enabled):
    if not supported():raise OSError('Startup registration is available in the installed Windows app.')
    import winreg
    with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER,KEY,0,winreg.KEY_SET_VALUE) as key:
        if enabled:
            command='"'+str(Path(sys.executable).resolve())+'"'
            winreg.SetValueEx(key,VALUE,0,winreg.REG_SZ,command)
        else:
            try:winreg.DeleteValue(key,VALUE)
            except FileNotFoundError:pass
