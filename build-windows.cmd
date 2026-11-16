@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run setup-windows.cmd first.
  pause
  exit /b 1
)
if exist RELEASE_MANIFEST.json (
  ".venv\Scripts\python.exe" -m seneca_desktop --verify-package
  if errorlevel 1 goto :failed
)
".venv\Scripts\python.exe" -m pip install -r requirements-build.txt
if errorlevel 1 goto :failed
".venv\Scripts\python.exe" -m PyInstaller --noconfirm Seneca.spec
if errorlevel 1 goto :failed
echo Built dist\Seneca\Seneca.exe. Keep the entire Seneca folder together.
echo Run the Windows acceptance checks before sharing this unsigned alpha.
pause
exit /b 0
:failed
echo Build failed. Review the message above.
pause
exit /b 1
