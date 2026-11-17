# Project Seneca — Student Prototype 0.7.2

An original student-first desktop companion.

I’m building Seneca to make studying feel a little less solitary: a small animated droid who keeps you company, helps work through questions, and stays out of the way when you need to focus.

His design combines an ancient-futuristic feel with restrained cyberpunk details: ivory armor, antique gold, amber optics, a sun emblem, and subtle cyan circuitry. He has two articulated legs, two feet, and no arms.

**Seneca is a work in progress targeting Windows 11.** Automated checks cover Linux and actual frozen executables on Windows Server 2022, including installation and uninstallation. Full Windows 11 desktop acceptance remains pending. The repository contains runnable Python source and a Windows packaging workflow for portable and installer candidates.

The ivory-and-gold cyberpunk interface uses **Roguepunk** for headings and buttons, with **Minecraft** for chat, input and longer explanations. Solar seals, fine gold framing, muted cyan focus accents and a dark inset conversation panel preserve Seneca’s ancient-futuristic identity. Fonts load offline; notices and font provenance are in `THIRD_PARTY_LICENSES`.

**Mainframe** is the Study workspace. Open it from Settings → **Open Mainframe · Study**. The character and workspace share the same white-and-gold palette, with darker mechanical details and small cyan accents.

<p><img src="docs/images/seneca-avatar.png" alt="Seneca ivory-and-gold cyberpunk avatar" width="250"> <img src="docs/images/mainframe.png" alt="Seneca mainframe with Minecraft body text" width="420"></p>

## Windows app builds

For a build that runs without Python, see [WINDOWS_PACKAGING.md](WINDOWS_PACKAGING.md). The **Windows package** workflow creates a portable ZIP and per-user installer, then checks the actual standalone and installed executables. Builds remain unsigned prototype candidates, with real Windows 11 acceptance tracked separately.

The app icon uses the friendly tilted-head mark in ivory, gold and charcoal.

## Updating Seneca

I keep Seneca’s source private and publish installers in [project-seneca-downloads](https://github.com/sebasnyc/project-seneca-downloads/releases/latest). Your team can download and test it without access to the source repo.

Installed Windows copies check for updates shortly after launch and every six hours. They download a newer stable release, verify its GitHub SHA-256 digest, and install after at least two minutes of inactivity, once tutoring, focus, voice and file operations have finished. Seneca saves your data before installation and restarts afterward. **Settings → Updates** lets you check immediately, install a verified download, or switch automatic updates off. Portable copies use the manual download path.

## Saved connections and data

On Windows, Seneca saves AI/transcription connections, API keys, current chat, drafts, note-editor text, study mode/focus duration and companion preferences under `%LOCALAPPDATA%\Seneca`. Windows DPAPI encrypts the complete profile for your Windows account. A previous-save recovery copy is kept. The installer and uninstaller leave this folder alone, so replacing or updating the app retains your data. Restoring a connection never sends a request; voice starts off and interrupted questions return as unsent drafts. Focus time restores paused.

Version 0.7.1 and earlier did not save session data, so enter your connection once after installing 0.7.2. This cannot recover data that was already discarded by an older version. The avatar has a normal taskbar entry and stable Windows app identity; use its icon to restore it or pin it.

## Run from source on Windows

1. Install **Python 3.12, 64-bit**, including the Python launcher.
2. Clone this repository, or download and extract the entire ZIP into a writable folder.
3. Double-click **setup-windows.cmd** once.
4. Double-click **launch-windows.cmd**.
5. Seneca appears alone. **Right-click or double-click him** to open **Settings**, then choose **Open Mainframe · Study**. Closing Settings leaves him on the desktop. Running the launcher again restores him and opens Settings.

Node.js is not needed merely to run this build. If rendering fails, use `diagnose-windows.cmd` to see the error. `diagnose-windows.cmd --software-rendering` enables software rendering for GPU or virtual-machine troubleshooting.

## Recovery and support

Press **F1** for a separate native Help/diagnostics window, **Ctrl+,** for Settings, **Ctrl+Shift+P** to pause/resume, or **Ctrl+Shift+H** to return home. Shortcuts work while a Seneca window has focus. Settings scrolls on smaller displays. **Battery saver** targets 30 FPS; normal motion targets 60 FPS. Paused or hidden animation does not accumulate catch-up time.

If the renderer fails, a native recovery window offers Retry, Safe mode/Settings, Help and Quit. **safe-mode-windows.cmd** starts a quiet software-rendered session. It pauses/mutes the avatar and disables automatic movement; pending study, voice and tool work is cancelled. Drafts are retained in the Windows-protected profile. A running session can enter quiet mode, but changing graphics requires quitting and launching again.

**check-release-windows.cmd** checks the unsigned source-package manifest and prints basic diagnostics without starting the GUI. Diagnostics are allowlisted and stay local; copying a report is an explicit action. See **BETA_READINESS.md** for metrics, limitations and later acceptance work. Unsigned executable packaging is verified on Windows Server 2022; manual Windows 11 acceptance remains in progress.

## Connect an AI tutor

Seneca starts **disconnected**. The avatar and focus timer work without an AI service. Optional voice transcription uses a separate, explicitly configured service. Tutoring uses the provider you configure; Seneca does not generate placeholder answers or connect automatically.

### Free cloud tutoring with OpenRouter

1. Create an [OpenRouter account and API key](https://openrouter.ai/settings/keys).
2. Open **Settings → Open Mainframe · Study → AI connection**.
3. Choose **OpenRouter · free models**. Seneca fills in the endpoint and `openrouter/free`.
4. Paste your key and Save. Saving makes no request.
5. Type a question, press Send, review the outgoing context, and approve **Send to cloud**.

The default router chooses an available free model. You can instead enter a currently listed `provider/model:free` ID. This preset rejects paid model IDs and requests zero prompt/completion/request prices without a paid fallback. Free capacity and usage quotas are controlled by OpenRouter; requests can be limited or unavailable. The generic Custom Cloud option remains separate and may use paid models.

Your questions go to OpenRouter and its selected provider after approval. Seneca saves your connection and key in your Windows-protected profile. OpenRouter does not configure voice transcription. See [OPENROUTER_GUIDE.md](OPENROUTER_GUIDE.md) for setup, limits, privacy and troubleshooting.

### Local Ollama or compatible server

- Install/start your local model server separately and make an appropriate model available there. Model installation and selection are handled outside Seneca.
- In **Study → AI connection**, choose **Local**.
- For Ollama, leave the base URL as **http://127.0.0.1:11434/v1**.
- Enter the exact installed model name. Save, then write a question and press **Send**.

Other OpenAI-compatible local servers can be configured with their own loopback base URL, port and model ID. `localhost` is normalized to `127.0.0.1`; LAN and external destinations are rejected in Local mode. Local describes the endpoint address, not a guarantee about what an independently installed server does with the text.

### Cloud provider

- Choose **Cloud**, enter the provider's HTTPS OpenAI-compatible base URL, model ID and API key if required.
- Save only configures the client; it makes no connection.
- Each **Send** opens a native preview of the exact text request, model and destination. **Send to cloud** submits it; **Cancel** submits nothing.
- Your API key is placed in the native authorization header, not in the preview, chat payload, renderer or a saved settings file. Provider usage may be billed by your provider.

The endpoint must support POST `<base URL>/chat/completions` with a non-streaming OpenAI-compatible response. Redirects are not followed. TLS validation remains enabled. All settings and keys are kept only for the current app process; enter them again after quitting.

## Student features

- **Clear mathematical notation:** equations display with raised powers, stacked fractions, radicals and mathematical symbols. Plain expressions such as `x^2` are recognized in replies too. Code examples and prices keep their literal characters. Equations render offline; unsupported notation keeps a readable text fallback. Copying and spoken replies use readable text, while the original provider response stays intact in conversation history.
- **Explain:** a clear explanation with a worked example.
- **Guide me:** focused hints/questions that develop your reasoning.
- **Check my work:** inspect your argument or calculation and find unsupported steps.
- **Stop:** abort an in-flight request. Cancellation cannot undo text already delivered to the selected provider.
- **New chat:** clear the current session conversation. Failed/cancelled requests never become completed context for later sends.
- **Focus:** a real monotonic-clock countdown with Start/Pause/Resume/Reset and a completion indication. It can continue while the study panel is closed. It does not control other applications.

Responses are generated by your configured provider and can be wrong. Live-model tutoring quality still needs evaluation. Automated checks use labeled protocol fixtures to verify request handling; they do not evaluate an AI model.

## Seneca on his own

No header, footer or settings buttons surround the character. Right-click or double-click Seneca to open a separate **Settings** window. It contains Study, motion/sound toggles, movement previews, teleporting, perching, home/reset, retry and Quit. Drag the avatar to move him. The tray menu also provides recovery when a usable tray is available; launching again opens Settings. Closing Settings does not close Seneca.

I want Seneca to feel expressive without losing his mechanical character. His cel shading uses flat shadow bands and outlined forms, while springy head/body motion and small follow-through movements give him a more illustrated feel. His binocular head, sun emblem and two-legged silhouette remain central to the design.

## Teleporting and expressions

**Teleport around the desktop** starts on. Seneca can relocate to safe positions across connected displays about every 25–50 seconds, with a stretch/pinch, disappearance and eased reappearance. The initial wait is 30 seconds. **Teleport now** works on demand. He stays fully inside each monitor's available work area.

Automatic teleporting is suppressed while paused/hidden, perched/selecting a perch, thinking, in a focus session, or while Study/Settings/the tray menu is open. Dragging postpones the next move. Pause freezes an in-flight teleport; Resume continues it. Return home, dragging and Retry cancel the effect safely. Turn off teleporting in Settings to keep him in one place.

Expressions continue automatically: occasional glances, a quiet idle posture after 75 seconds without pointer attention, and renewed attention on pointer movement or Study typing. Seneca keeps his eyes open between normal brief blinks, including when the pointer is still. Focus stays quiet; actual thinking/success/error events drive expression cues without exposing prompts or keys to WebEngine. No system-wide keyboard tracking is used. Sound starts off; automatic expressions and teleports make no unsolicited chirps. Avatar pause does not cancel an AI request—use Study's Stop button.

## Perching on Windows

Choose **Settings → Perch on a window…**, then click the target application's title bar within 15 seconds. Seneca waits for your selection and resumes motion for the seated transition. Place that window low enough to leave room for Seneca above its top edge.

Seneca follows the selected window as it moves or resizes. Windows spanning monitors use the visible portion of the top edge on the selected monitor. Brief geometry interruptions have a recovery period, and status messages distinguish unavailable geometry, hidden/minimized windows and insufficient headroom. Dragging Seneca, previewing a movement, or choosing Return home detaches him. A persistently lost or minimized target returns him home.

Only the selected window's read-only geometry/visibility/process identity is queried; no titles, enumeration, hooks or control of other applications. **The Windows API path still needs verification on Windows 11.** Linux native tests use a labeled geometry fixture, not a real foreign-window perch. The selection button is disabled on Linux. Taskbar anchors and per-pixel click-through remain unimplemented; transparent avatar margins can receive clicks.

## Opt-in voice

Open **Settings → Open Mainframe · Study → Voice…**. Configure a separate compatible transcription service, enable push-to-talk and choose a microphone. Hold to record (maximum 20 seconds), release, then review/listen before uploading. The transcript becomes an editable draft; you still press Send to ask the tutor. Cloud text requests retain their exact-text preview.

Spoken replies start off. Enable **Read new tutor replies aloud** to use an installed system voice. Stop voice interrupts playback/capture/transcription; starting push-to-talk also interrupts speech. Closing Voice switches voice off. No background listening or automatic voice commands are included. See **VOICE_GUIDE.md** for setup, privacy and hardware requirements. Ollama chat alone does not provide transcription.

## Reviewed study tools

Open **Settings → Open Mainframe · Study → Tools…** to read one chosen local UTF-8 text/Markdown file into a preview, add its reviewed snapshot to the draft, create a new note from edited text, or review a Windows Calculator launch. Every file/app action requires a fresh exact-action approval; existing files are never overwritten. Cancel and a session-only activity log are included.

Tools do not invoke AI, upload files, execute model instructions, run shell commands or control other apps. Reading/adding text never sends it to a tutor automatically; cloud text requests still show their exact outgoing context. See **TOOLS_GUIDE.md** for limits and **TOOLS_POLICY.md** for the permission boundary. Calculator is Windows-only; its actual Windows launch remains pending validation.

## Privacy and scope

Chat, settings, keys and note-editor drafts are saved in a Windows-protected local profile; the tool activity log and audio remain session-only. Approved note exports are explicit file writes. No telemetry, automatic tutoring request, background microphone capture, screen capture, unrestricted file/app access or computer control is included. The three user-operated tools above are explicitly scoped and reviewed. Microphone capture and speech are available only through the explicit Voice opt-in controls. Audio stays in memory and is sent for transcription only after recording review; no audio or keys enter the avatar renderer. The renderer loads only packaged assets through a restricted local Qt scheme. Chat/transcription requests still require their respective Send/review action. The native updater separately checks the fixed public release channel and downloads verified installers. Closing an active study request cancels it; quitting closes the whole app.

## Verification and development

```sh
python -m venv .venv
# Activate it, then:
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m seneca_desktop
```

Optional web development requires Node 20+:

```sh
npm ci
npm run check
npm run test:avatar
npm run build
```

Run **test-prototype-windows.cmd** for the Python and native integration checks. The student smoke uses a clearly labeled temporary loopback HTTP fixture and never a live cloud account. The voice smoke uses synthetic audio/microphone/speech fixtures and never opens a real microphone. The tools smoke uses disposable files and a labeled launcher fixture, not user files or a real Calculator launch. `--software-rendering` can be passed to the test script for troubleshooting.

See **TEST_STATUS.md** for exact results, **PROTOTYPE_SCOPE.md** for scope, **ARCHITECTURE.md** for boundaries, and **WINDOWS_ACCEPTANCE.md** for unverified Windows checks. `build-windows.cmd` is a recipe to run on Windows; portable/installer build instructions are in **WINDOWS_PACKAGING.md**.

## License

I created Seneca’s original art and hold the rights to it. Original Seneca project content is licensed under the [PolyForm Noncommercial License 1.0.0](LICENSE.md). The required copyright, project-credit and artist notices are in [NOTICE.txt](NOTICE.txt).

Third-party components retain their own licenses; see `THIRD_PARTY_LICENSES`. Separately installed dependencies also retain their respective license terms.
