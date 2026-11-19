param([Parameter(Mandatory=$true)][string]$Installer)
$ErrorActionPreference = "Stop"
$directory = Join-Path $env:RUNNER_TEMP ("Seneca-beta-" + [guid]::NewGuid().ToString("N"))
$exe = Join-Path $directory "Seneca.exe"
$sentinel = Join-Path $directory "student-note-fixture.txt"

function Install-Candidate {
    $arguments = @("/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/SP-", ('/DIR="{0}"' -f $directory))
    $process = Start-Process (Resolve-Path $Installer).Path -ArgumentList $arguments -PassThru -Wait
    if ($process.ExitCode -ne 0 -or -not (Test-Path $exe)) { throw "Beta installer failed." }
}
Install-Candidate
python -m tools.verify_frozen_beta $exe qa/beta/windows-installed.json
if ($LASTEXITCODE -ne 0) { throw "Installed beta failed archive or version verification." }
Set-Content -NoNewline $sentinel "Private disposable QA note"
Install-Candidate
if ((Get-Content -Raw $sentinel) -ne "Private disposable QA note") { throw "Installer changed the note fixture." }
$uninstaller = Join-Path $directory "unins000.exe"
$process = Start-Process $uninstaller -ArgumentList @("/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART") -PassThru -Wait
if ($process.ExitCode -ne 0 -or (Test-Path $exe) -or -not (Test-Path $sentinel)) { throw "Uninstall lost the fixture or kept the app." }
