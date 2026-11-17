# Windows packaging

Seneca has an automated Windows x64 packaging workflow and local build recipes.
End users of a successful portable/installer build do not need Python or Node.

The first verified candidate is [run 43980217421](https://github.com/sebasnyc/project-seneca/actions/runs/43980217421), built from `21c5028bdea758543bdd898bfb93b9a25e7aa733`. Portable, native/student/synthetic-voice, installed-app and uninstall checks passed. Both download checksums were independently verified. The packaged PNG/ICO match the dot-free selected logo.

The updater candidate **0.7.1** is available from the [private release page](https://github.com/sebasnyc/project-seneca/releases/tag/v0.7.1). [Run 43983689287](https://github.com/sebasnyc/project-seneca/actions/runs/43983689287), commit `230ca57acbb26ffac736a2159d6a450e53dd3da8`, passed all frozen checks and an actual 0.7.0 → 0.7.1 in-place upgrade preserving an untracked note. The latest-release URL used by the updater points to this release. Checksums and source provenance were verified after download.

## Download a candidate

In the private repository, open **Actions → Windows package**, select a successful
run, and download **Seneca-Windows-x64**. The artifact contains:

- `Seneca-0.7.1-Windows-x64-Portable.zip`: extract the entire archive and run
  `Seneca/Seneca.exe`. Keep the `_internal` directory beside it.
- `Seneca-0.7.1-Windows-x64-Setup.exe`: a per-user installer with Start menu
  shortcuts, an optional desktop shortcut and a normal Windows uninstaller.
- `SHA256SUMS.txt` and `build-info.json`: checksums and the exact source commit.

Artifacts are private and retained for 14 days. There is no automatic public
release, background updater, startup entry or service. Builds are unsigned: Windows may
show a publisher/reputation warning. Only install artifacts from this repository
or a trusted source. Quit older/source Seneca sessions before starting a new build.

## What the automated build checks

The workflow runs on **Windows Server 2022 x64**, using Python 3.12 to build with
PyInstaller and Inno Setup 6 to create the installer. Python is a build tool, not
an end-user requirement.

The job checks source integrity, Python tests, JavaScript syntax/avatar tests and
web-bundle freshness, then starts the actual standalone executable. Packaged QA
checks the real GLB/bridge, bundled Minecraft and Roguepunk fonts, app icons,
typeset equations and disconnected OpenRouter preset/cloud-preview behavior.
Student/native/synthetic-voice smoke modes exercise the frozen control path;
they do not contact a real AI model or open a real microphone.

The installer is installed silently into a disposable per-user test directory.
The installed executable runs the package check, then the uninstaller runs. A
disposable untracked note must remain after uninstall. No wildcard user-file
deletion is configured.

The **Seneca-Windows-QA** artifact holds reports, own-window screenshots and
install/uninstall logs. A failed build must not be described as a usable installer.
A successful automated Server run is separate from real Windows 11 human
acceptance, perching/DPI/tray behavior, provider quality and physical voice tests.

## Private updates

Installable versions are also attached to private GitHub Releases. **Settings → Updates** opens [the latest release](https://github.com/sebasnyc/project-seneca/releases/latest), where the installer and portable ZIP can be downloaded directly from Assets. Release downloads do not expire with Actions artifacts. Publishing a new private release is a separate maintainer action after its Windows checks pass; the package workflow does not publish automatically. Maintainers can dispatch **Publish private Windows release** with a successful build run and existing draft tag. The publishing helper refuses public repositories, unsuccessful/non-Windows runs, mismatched draft source commits, versions or hashes, and verifies uploaded asset names/sizes before publishing.

Version 0.7.1 adds **Settings → Updates** and **Updates…** in the companion menu. It shows the running version and opens the fixed project latest-release page only when requested. Browser login handles private-repository access. The app does not fetch private metadata, retain a token or claim that it has compared versions. A failed browser launch offers a copyable page link. Quitting for an update requires confirmation because chats/drafts are session-only.

Run the newer installer into the same directory after quitting Seneca. The stable Inno AppId preserves the existing installation identity. Portable copies should be extracted into a separate folder. Upgrade QA can be requested by dispatching the workflow with an earlier successful `baseline_run_id` while that run's artifacts still exist. It installs and checks the older EXE, upgrades in place, verifies the new EXE/version and preservation of an untracked note, then uninstalls. Normal builds do not depend on an expiring baseline artifact.

## Run another build

In **Actions → Windows package → Run workflow**, select the intended branch.
Changes to packaging files also trigger the job on main. No deployment approval,
signing identity or API key is embedded by this workflow.

## Build locally on Windows

1. Run `setup-windows.cmd`.
2. Run `build-windows.cmd`; this produces `dist\Seneca\Seneca.exe`.
3. For an installer, install [Inno Setup 6](https://jrsoftware.org/isinfo.php),
   then run `build-installer-windows.cmd`.
4. Run the executable/package checks and the manual Windows acceptance checklist.

Developer QA commands (PowerShell):

```powershell
./tools/check_windows_package.ps1 -Executable dist/Seneca/Seneca.exe -Output qa/windows-portable-package.json
./tools/check_windows_package.ps1 -Executable dist/Seneca/Seneca.exe -Output qa/windows-portable-student.json -Mode "--student-smoke"
```

The package check writes only its explicitly requested QA report and own-window
screenshots. It makes no remote provider call and opens no audio device.
`--verify-package` still verifies the source manifest only; it is not a frozen
binary signature check.

## Branding and legal files

The icon uses the selected friendly tilted-head concept in ivory, gold and
charcoal. PNG and seven-size Windows ICO assets are bundled. The avatar itself
retains its existing design.

PolyForm Noncommercial 1.0.0, the exact Sebastian Canales Required Notice and
third-party notices are included in the application package and installer.
