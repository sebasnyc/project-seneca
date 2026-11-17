import argparse
import json
import os
import sys
import time


def main():
    launch_started=time.monotonic()
    parser=argparse.ArgumentParser(description='Seneca illustrated desktop companion')
    parser.add_argument('--software-rendering',action='store_true',help='Use local software WebGL for GPU troubleshooting')
    parser.add_argument('--safe-mode',action='store_true',help='Quiet recovery mode; a fresh launch also uses software graphics')
    info=parser.add_mutually_exclusive_group()
    info.add_argument('--diagnostics',action='store_true',help='Print sanitized package/runtime facts without starting the GUI')
    info.add_argument('--verify-package',action='store_true',help='Verify the downloaded source bundle against its unsigned manifest')
    checks=parser.add_mutually_exclusive_group()
    checks.add_argument('--school-smoke',metavar='REPORT',help='Local second-brain and school-day fixtures; no real providers')
    checks.add_argument('--support-smoke',metavar='REPORT',help='Combined student-update fixtures; disposable profile and no real providers')
    checks.add_argument('--workspace-smoke',metavar='REPORT',help='Explicit local workspace/document/quick-chat fixtures; no provider calls')
    checks.add_argument('--update-smoke',metavar='REPORT',help='Explicit real public release download QA; never installs')
    checks.add_argument('--profile-smoke',metavar='REPORT',help='Disposable Windows encrypted-profile persistence QA')
    checks.add_argument('--package-smoke',metavar='REPORT',help='Packaged assets, fonts, typeset math and disconnected provider check')
    checks.add_argument('--smoke-test',metavar='REPORT',help='Native renderer fixture')
    checks.add_argument('--student-smoke',metavar='REPORT',help='Native student UI with a labeled HTTP fixture')
    checks.add_argument('--voice-smoke',metavar='REPORT',help='Synthetic voice fixture; never opens real audio devices')
    checks.add_argument('--tools-smoke',metavar='REPORT',help='Disposable files and a synthetic Calculator launcher')
    checks.add_argument('--health-smoke',metavar='REPORT',help='Sanitized diagnostics and simulated renderer-recovery check')
    checks.add_argument('--soak-smoke',metavar='REPORT',help='Timed avatar-only endurance/performance check; no providers or tools')
    parser.add_argument('--soak-seconds',type=int,default=60,help='Endurance duration, 10–3600 seconds')
    args=parser.parse_args()
    smoke=any((args.school_smoke,args.support_smoke,args.workspace_smoke,args.update_smoke,args.profile_smoke,args.package_smoke,args.smoke_test,args.student_smoke,args.voice_smoke,args.tools_smoke,args.health_smoke,args.soak_smoke))
    if (args.safe_mode or args.diagnostics or args.verify_package) and smoke:parser.error('Choose recovery/diagnostics or a single native check, not both.')
    if not 10<=args.soak_seconds<=3600:parser.error('Soak duration must be 10–3600 seconds.')
    if args.diagnostics:
        from .diagnostics import runtime_report
        print(json.dumps(runtime_report(),indent=2));return 0
    if args.verify_package:
        from pathlib import Path
        from .release_core import verify_manifest
        result=({'status':'unavailable','checked':0,'issues':['source_manifest_check_requires_the_source_bundle']} if getattr(sys,'frozen',False) else verify_manifest(Path(__file__).resolve().parents[1]))
        print(json.dumps(result,indent=2));return 0 if result['status']=='passed' else 1
    recorder=None
    if not smoke:
        try:
            from .crash_core import CrashStore,CrashRecorder,default_root
            recorder=CrashRecorder(CrashStore(default_root()));recorder.install()
        except OSError:pass
    # Informational commands above need no GUI/audio backend, renderer or account.
    from PySide6.QtCore import QCoreApplication,QEvent,Qt
    from PySide6.QtWidgets import QApplication
    from .web_runtime import register_scheme
    software=args.software_rendering or args.safe_mode
    if software:
        os.environ['QSG_RHI_BACKEND']='opengl'
        from PySide6.QtQuick import QQuickWindow,QSGRendererInterface
        QQuickWindow.setGraphicsApi(QSGRendererInterface.GraphicsApi.OpenGL)
        flags=os.environ.get('QTWEBENGINE_CHROMIUM_FLAGS','')
        os.environ['QTWEBENGINE_CHROMIUM_FLAGS']=flags+' --disable-gpu-compositing --use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader --ignore-gpu-blocklist'
    QCoreApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts);register_scheme()
    from .windows_identity import set_app_id
    set_app_id()
    app=QApplication(sys.argv[:1]);app.setApplicationName('Seneca');app.setOrganizationName('SenecaProject');app.setQuitOnLastWindowClosed(False)
    from .typography import apply_typography
    apply_typography(app)
    from .single_instance import SingleInstance
    instance=SingleInstance(app,recovery=args.safe_mode)
    if not smoke and not instance.acquire():
        if recorder:recorder.uninstall()
        return 0
    if recorder:recorder.start_session()
    from .window import CompanionWindow
    from .saved_state import SavedState
    profile=None if smoke else SavedState(app)
    if profile:
        from .daily_extras import apply_scale
        apply_scale(profile.data.get('interface_scale',100))
    window=CompanionWindow(started_at=launch_started,profile=profile,crash_recorder=recorder);window.software_rendering=software
    instance.restore.connect(lambda:(window.show_companion(),window.open_controls()))
    instance.recover.connect(window.enter_safe_mode)
    window.show_companion()
    if args.safe_mode:window.enter_safe_mode()
    controller=None
    if args.school_smoke:
        from .school_smoke import SchoolSmoke
        controller=SchoolSmoke(window,args.school_smoke)
    elif args.support_smoke:
        from .support_smoke import SupportSmoke
        controller=SupportSmoke(window,args.support_smoke)
    elif args.workspace_smoke:
        from .workspace_smoke import WorkspaceSmoke
        controller=WorkspaceSmoke(window,args.workspace_smoke)
    elif args.update_smoke:
        from .update_smoke import UpdateSmoke
        controller=UpdateSmoke(window,args.update_smoke)
    elif args.profile_smoke:
        from .profile_smoke import ProfileSmoke
        controller=ProfileSmoke(window,args.profile_smoke)
    elif args.package_smoke:
        from .package_smoke import PackageSmoke
        controller=PackageSmoke(window,args.package_smoke)
    elif args.smoke_test:
        from .smoke import NativeSmoke
        controller=NativeSmoke(window,args.smoke_test)
    elif args.student_smoke:
        from .student_smoke import StudentSmoke
        controller=StudentSmoke(window,args.student_smoke)
    elif args.voice_smoke:
        from .voice_smoke import VoiceSmoke
        controller=VoiceSmoke(window,args.voice_smoke)
    elif args.tools_smoke:
        from .tools_smoke import ToolsSmoke
        controller=ToolsSmoke(window,args.tools_smoke)
    elif args.health_smoke:
        from .health_smoke import HealthSmoke
        controller=HealthSmoke(window,args.health_smoke)
    elif args.soak_smoke:
        from .soak import Soak
        controller=Soak(window,args.soak_smoke,args.soak_seconds)
    if controller:controller.start()
    result=app.exec()
    window.page.deleteLater();QCoreApplication.sendPostedEvents(None,QEvent.Type.DeferredDelete)
    window.web.runtime_objects[0].deleteLater();QCoreApplication.sendPostedEvents(None,QEvent.Type.DeferredDelete)
    window.deleteLater();QCoreApplication.sendPostedEvents(None,QEvent.Type.DeferredDelete)
    if recorder:recorder.clean_session();recorder.uninstall()
    return result

if __name__=='__main__':
    import multiprocessing
    multiprocessing.freeze_support()
    raise SystemExit(main())
