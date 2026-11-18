# Build on Windows 11. Standard PyInstaller hooks include Qt WebEngine's process,
# resources and locales. This source package does not include a Windows executable.
from pathlib import Path
import sys
from PyInstaller.utils.hooks import copy_metadata,collect_data_files,collect_submodules
base = Path(SPECPATH)
mac = sys.platform == 'darwin'
a = Analysis(
    [str(base / 'native_entry.py')], pathex=[str(base)],
    binaries=[],
    datas=[(str(base / 'seneca_desktop' / 'web'), 'seneca_desktop/web'),
           (str(base / 'seneca_desktop' / 'assets'), 'seneca_desktop/assets'),
           (str(base / 'LICENSE.md'), '.'),(str(base / 'NOTICE.txt'), '.'),
           (str(base / 'THIRD_PARTY_LICENSES'), 'THIRD_PARTY_LICENSES')] +
          copy_metadata('PySide6') + copy_metadata('matplotlib') +
          copy_metadata('mistune') + copy_metadata('pylatexenc') + copy_metadata('pypdf') + copy_metadata('defusedxml') + copy_metadata('cryptography') + copy_metadata('cffi') + copy_metadata('pycparser') + copy_metadata('tzdata') + collect_data_files('tzdata'),
    hiddenimports=collect_submodules('tzdata'), hookspath=[], hooksconfig={"matplotlib": {"backends": ["Agg"]}}, runtime_hooks=[],
    excludes=[], noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='Seneca',
          debug=False, bootloader_ignore_signals=False, strip=False, upx=False,
          console=False, disable_windowed_traceback=False,
          icon=str(base / ('installer/Seneca.icns' if mac else 'seneca_desktop/assets/seneca.ico')),
          version=None if mac else str(base / 'installer' / 'version_info.txt'))
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='Seneca')
if mac:
    from seneca_desktop import __version__
    app = BUNDLE(coll, name='Seneca.app', icon=str(base/'installer/Seneca.icns'),
        bundle_identifier='org.senecaproject.Seneca',
        info_plist={'CFBundleShortVersionString':__version__, 'CFBundleVersion':__version__,
            'NSHighResolutionCapable':True, 'LSMinimumSystemVersion':'12.0',
            'NSMicrophoneUsageDescription':'Seneca records only while you hold the microphone button. You review recordings before transcription.',
            'NSPrincipalClass':'NSApplication'})
