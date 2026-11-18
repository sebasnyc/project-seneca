"""Archive an already-tested app; include binary provenance without source."""
import hashlib,json,os,platform,shutil,subprocess,plistlib
from pathlib import Path
from seneca_desktop import __version__

def main():
    assert platform.system()=='Darwin'
    arch=platform.machine();assert arch in {'arm64','x86_64'}
    minimum=plistlib.loads(Path('dist/Seneca.app/Contents/Info.plist').read_bytes())['LSMinimumSystemVersion']
    dist=Path('dist');stage=dist/'mac-release';stage.mkdir(exist_ok=True)
    subprocess.run(['/usr/bin/ditto','dist/Seneca.app',str(stage/'Seneca.app')],check=True)
    for name in ['LICENSE.md','NOTICE.txt']:shutil.copy(name,stage/name)
    (stage/'README.txt').write_text('Seneca '+__version__+' for macOS '+arch+'\n\nMove Seneca.app to Applications, then open it. Requires macOS '+minimum+' or newer.\nThis prototype is ad-hoc signed, not Developer ID signed or notarized. If blocked, review System Settings > Privacy & Security > Open Anyway. Never disable Gatekeeper.\n\nTo update: quit Seneca and replace only the app. Your profile stays in ~/Library/Application Support/Seneca; its encryption key stays in Keychain. Keep both. A new unsigned build may ask for Keychain access again.\n\nUse the correct processor download. Apple Silicon uses arm64; Intel uses x86_64. Window/taskbar perching, Windows global shortcut and Windows security queries are unavailable. Held microphone needs explicit macOS permission; no screen/accessibility permission is needed.\n\nHelp & About > Updates checks and verifies Mac downloads; app replacement is manual. Organization/planning works locally without an API. Optional AI/voice follows the same privacy review as Windows.\n',encoding='utf-8')
    info={'version':__version__,'commit':os.environ['GITHUB_SHA'],'platform':'macOS','minimum_macos':minimum,'architecture':arch,'bundle_id':'org.senecaproject.Seneca','developer_id_signed':False,'notarized':False,'manual_replacement':True,'physical_mac_acceptance':'pending'}
    (stage/'build-info.json').write_text(json.dumps(info,indent=2)+'\n')
    name=f'Seneca-{__version__}-macOS-{arch}.zip'
    subprocess.run(['/usr/bin/ditto','-c','-k','--sequesterRsrc',str(stage),str(dist/name)],check=True)
    digest=hashlib.file_digest((dist/name).open('rb'),'sha256').hexdigest()
    print(name,digest)

if __name__=='__main__':main()
