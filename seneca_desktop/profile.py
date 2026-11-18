"""Version-independent user data, protected by Windows DPAPI; no plaintext fallback."""
import ctypes
from ctypes import wintypes
import json
import os
from pathlib import Path
import sys
import tempfile

MAX_BYTES = 16 * 1024 * 1024
CURRENT_SCHEMA = 2


class ProfileError(Exception):
    pass


class WindowsProtection:
    class Blob(ctypes.Structure):
        _fields_ = [('size', wintypes.DWORD), ('data', ctypes.POINTER(ctypes.c_ubyte))]

    def _run(self, value, decrypt=False):
        if sys.platform != 'win32':
            raise ProfileError('Saved profiles require Windows encryption. Nothing was saved to disk.')
        buffer = ctypes.create_string_buffer(value)
        source = self.Blob(len(value), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_ubyte)))
        output = self.Blob()
        crypt = ctypes.WinDLL('crypt32', use_last_error=True)
        kernel = ctypes.WinDLL('kernel32', use_last_error=True)
        operation = crypt.CryptUnprotectData if decrypt else crypt.CryptProtectData
        operation.argtypes = [ctypes.POINTER(self.Blob), ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(self.Blob)]
        operation.restype = wintypes.BOOL
        kernel.LocalFree.argtypes = [ctypes.c_void_p]
        kernel.LocalFree.restype = ctypes.c_void_p
        if not operation(ctypes.byref(source), None, None, None, None, 1, ctypes.byref(output)):
            raise ProfileError('Windows could not unlock or save this profile. Your previous saved data was kept.')
        try:
            return ctypes.string_at(output.data, output.size)
        finally:
            kernel.LocalFree(output.data)

    def encrypt(self, value): return self._run(value)
    def decrypt(self, value): return self._run(value, True)


class ProfileFile:
    def __init__(self, root, protection=None):
        self.root = Path(root)
        self.path = self.root / 'profile.dat'
        self.backup = self.root / 'profile.bak'
        self.protection = protection if protection is not None else native_protection()
        self.blocked = False
        self.recovered = False
        self.loaded_schema = None

    def _read(self, path):
        if path.is_symlink() or path.stat().st_size > MAX_BYTES + 65536:
            raise ProfileError('Saved profile could not be read. The original file has been kept.')
        raw = self.protection.decrypt(path.read_bytes())
        if len(raw) > MAX_BYTES: raise ProfileError('Saved profile is too large.')
        data = json.loads(raw)
        if not isinstance(data, dict) or type(data.get('schema')) is not int or data.get('schema') not in (1,CURRENT_SCHEMA) or not isinstance(data.get('data'), dict):
            raise ProfileError('This profile needs a compatible Seneca version. The original file has been kept.')
        self.loaded_schema=data['schema']
        return data['data']

    def load(self):
        if not self.path.exists() and not self.backup.exists(): return {}
        try:
            if self.path.exists(): return self._read(self.path)
        except (OSError, ValueError, ProfileError):
            # Never downgrade a newer schema even when an older backup exists.
            try: metadata = json.loads(self.protection.decrypt(self.path.read_bytes()))
            except (OSError, ValueError, ProfileError): metadata = None
            if isinstance(metadata, dict) and metadata.get('schema') not in (1,CURRENT_SCHEMA):
                self.blocked = True
                raise ProfileError('This profile needs a newer Seneca version. Nothing was overwritten.')
        try:
            data = self._read(self.backup)
            self.recovered = True
            return data
        except (OSError, ValueError, ProfileError):
            self.blocked = True
            raise ProfileError('Saved data could not be unlocked. Both saved files were kept; nothing will overwrite them.') from None

    def save(self, data):
        if self.blocked: raise ProfileError('Saved data is protected from overwrite until it can be recovered.')
        raw = json.dumps({'schema': CURRENT_SCHEMA, 'data': data}, ensure_ascii=False).encode('utf-8')
        if len(raw) > MAX_BYTES: raise ProfileError('Saved data exceeds 16 MB. The previous save was kept.')
        encrypted = self.protection.encrypt(raw)
        self.root.mkdir(parents=True, exist_ok=True)
        if self.path.is_symlink() or self.backup.is_symlink(): raise ProfileError('Saved profile path is unavailable.')
        # Keep only a known-decryptable prior save as the recovery copy.
        if self.path.exists() and not self.recovered:
            self._read(self.path)
            self._replace(self.backup, self.path.read_bytes())
        self._replace(self.path, encrypted)
        self.recovered = False

    def discard_previous(self):
        if self.blocked:raise ProfileError('Saved data is protected from overwrite.')
        self._read(self.path)
        self._replace(self.backup,self.path.read_bytes())

    def _replace(self, path, value):
        fd, name = tempfile.mkstemp(prefix='.seneca-', dir=self.root)
        try:
            with os.fdopen(fd, 'wb') as stream:
                stream.write(value); stream.flush(); os.fsync(stream.fileno())
            os.replace(name, path)
        finally:
            if os.path.exists(name): os.unlink(name)


# QObject/timers live outside the headless domain module.

def native_protection():
    if sys.platform == 'darwin':
        from .mac_protection import MacProtection
        return MacProtection()
    return WindowsProtection()
