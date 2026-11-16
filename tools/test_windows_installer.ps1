param([Parameter(Mandatory=$true)][string]$Installer)
$ErrorActionPreference = "Stop"
$installerPath = (Resolve-Path $Installer).Path
$installDir = Join-Path $env:RUNNER_TEMP "SenecaInstallerQA"
$logDir = Join-Path $PWD "qa"
New-Item -ItemType Directory -Force $logDir | Out-Null
$installArgs = @("/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/SP-", ('/DIR="{0}"' -f $installDir), ('/LOG="{0}"' -f (Join-Path $logDir "windows-install.log")))
$install = Start-Process $installerPath -ArgumentList $installArgs -PassThru -Wait
if ($install.ExitCode -ne 0) { throw "Installer failed with $($install.ExitCode)." }
$app = Join-Path $installDir "Seneca.exe"
if (-not (Test-Path $app)) { throw "Installed executable missing." }
& "$PSScriptRoot/check_windows_package.ps1" -Executable $app -Output "qa/windows-installed-package.json"
# A disposable user-file fixture proves uninstall does not wipe untracked notes.
$sentinel = Join-Path $installDir "qa-user-note.txt"
Set-Content $sentinel "INSTALLER QA FIXTURE ONLY" -NoNewline
$uninstaller = Join-Path $installDir "unins000.exe"
$uninstall = Start-Process $uninstaller -ArgumentList @("/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", ('/LOG="{0}"' -f (Join-Path $logDir "windows-uninstall.log"))) -PassThru -Wait
if ($uninstall.ExitCode -ne 0) { throw "Uninstaller failed with $($uninstall.ExitCode)." }
if (Test-Path $app) { throw "Uninstall did not remove Seneca.exe." }
if (-not (Test-Path $sentinel)) { throw "Uninstall removed an untracked user-file fixture." }
@{
    status = "passed"
    platform = "Windows Server 2022 runner"
    checks = @("silent per-user install", "actual installed EXE package check", "silent uninstall", "untracked note fixture preserved")
} | ConvertTo-Json | Set-Content "qa/windows-installer.json"
