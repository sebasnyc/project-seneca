"""One Windows registered hotkey. No keyboard hooks or clipboard monitoring."""
import sys,ctypes
from PySide6.QtCore import QObject,QAbstractNativeEventFilter,Signal

HOTKEY_ID=0x5343
MODIFIERS=0x4003  # Ctrl + Alt + NOREPEAT
VIRTUAL_KEY=0x53  # S


class Filter(QAbstractNativeEventFilter):
    def __init__(self,owner):super().__init__();self.owner=owner
    def nativeEventFilter(self,event_type,message):
        if bytes(event_type) not in (b'windows_generic_MSG',b'windows_dispatcher_MSG'):return False,0
        from ctypes import wintypes
        msg=ctypes.cast(int(message),ctypes.POINTER(wintypes.MSG)).contents
        if msg.message==0x0312 and msg.wParam==HOTKEY_ID and self.owner.registered:
            self.owner.activated.emit();return True,0
        return False,0


class GlobalHelp(QObject):
    activated=Signal()
    def __init__(self,app,callback,api=None):
        super().__init__(app);self.app=app;self.registered=False;self.api=api;self.filter=Filter(self)
        self.activated.connect(callback)
        self.status='Global quick help is available on Windows. Use the avatar on other platforms.'
    def set_enabled(self,enabled):
        if not enabled:self.close();self.status='Global shortcut off.';return True
        if self.registered:return True
        if self.api is None:
            if sys.platform!='win32':return False
            from ctypes import wintypes
            self.api=ctypes.WinDLL('user32',use_last_error=True)
            self.api.RegisterHotKey.argtypes=[wintypes.HWND,ctypes.c_int,wintypes.UINT,wintypes.UINT];self.api.RegisterHotKey.restype=wintypes.BOOL
            self.api.UnregisterHotKey.argtypes=[wintypes.HWND,ctypes.c_int];self.api.UnregisterHotKey.restype=wintypes.BOOL
        if not self.api.RegisterHotKey(None,HOTKEY_ID,MODIFIERS,VIRTUAL_KEY):
            self.status='Ctrl+Alt+S is unavailable or used by another app. Use Quick chat in Settings.';return False
        self.registered=True;self.app.installNativeEventFilter(self.filter);self.status='Ctrl+Alt+S opens quick help from any app.';return True
    def close(self):
        if self.registered:
            self.app.removeNativeEventFilter(self.filter);self.api.UnregisterHotKey(None,HOTKEY_ID);self.registered=False
