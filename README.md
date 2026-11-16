# Project Seneca — Student Prototype 0.7

An original student-first desktop companion built from your Seneca brief. The approved illustrated 3D droid remains intact: ivory/gold shell, amber optics, sun emblem, two articulated legs, two feet and zero arms. The new study interface and client code are Seneca-specific. Capri Desktop and CaprICE were analyzed only; none of their code, translations, art, hooks or installers are included.

**Windows 11 is the first target. Native execution was tested here on Linux with Qt/software rendering. Windows execution and an EXE build are still unverified.** This download is runnable Python source with the web avatar already bundled.

The ivory-and-gold cyberpunk interface uses the owner-supplied **Roguepunk** font for headings and buttons, with the supplied **Minecraft** font for chat, input and longer explanations. Solar seals, fine gold framing, muted cyan focus accents and a dark inset conversation panel preserve Seneca’s ancient-futuristic identity. Fonts load offline; notices and font provenance are in `THIRD_PARTY_LICENSES`.

**Mainframe** is the Study workspace. Open it from Settings → **Open Mainframe · Study**. Extract this ZIP into a fresh folder before running setup and launch. Seneca now has cleaner ivory armor, antique-gold circuitry, dark mechanical recesses and restrained cyan optic/body/shin accents. The approved GLB, anatomy, sun emblem and movements are preserved.

<p><img src="docs/images/seneca-avatar.png" alt="Seneca ivory-and-gold cyberpunk avatar" width="250"> <img src="docs/images/mainframe.png" alt="Seneca mainframe with Minecraft body text" width="420"></p>

## Start on Windows

1. Install **Python 3.12, 64-bit**, including the Python launcher.
2. Extract the entire ZIP into a writable folder.
3. Double-click **setup-windows.cmd** once.
4. Double-click **launch-windows.cmd**.
5. Seneca appears alone. **Right-click or double-click him** to open **Settings**, then choose **Open Study**. Closing Settings leaves him on the desktop. Running the launcher again restores him and opens Settings.

Node.js is not needed merely to run this build. If rendering fails, use `diagnose-windows.cmd` to see the error. `diagnose-windows.cmd --software-rendering` enables the explicit VM/GPU fallback that was required here.

## Recovery and support

Press **F1** for a separate native Help/diagnostics window, **Ctrl+,** for Settings, **Ctrl+Shift+P** to pause/resume, or **Ctrl+Shift+H** to return home. Shortcuts work while a Seneca window has focus. Settings scrolls on smaller displays. **Battery saver** targets 30 FPS; normal motion targets 60 FPS. Paused or hidden animation does not accumulate catch-up time.

If the renderer fails, a native recovery window offers Retry, Safe mode/Settings, Help and Quit. **safe-mode-windows.cmd** starts a quiet software-rendered session. It pauses/mutes the avatar and disables automatic movement; pending study, voice and tool work is cancelled. Drafts stay in memory. A running session can enter quiet mode, but changing graphics requires quitting and launching again.

**check-release-windows.cmd** checks the unsigned source-package manifest and prints basic diagnostics without starting the GUI. Diagnostics are allowlisted and stay local; copying a report is an explicit action. See **BETA_READINESS.md** for metrics, limitations and later acceptance work. This is beta-readiness support, not a certified beta or a built Windows EXE.

## Connect a real tutor

Seneca starts **disconnected**. The avatar and focus timer work without an AI service. Optional voice transcription uses a separate, explicitly configured service. No model response is fabricated. The first request requires you to supply a working model endpoint.

### Free cloud tutoring with OpenRouter

1. Create an [OpenRouter account and API key](https://openrouter.ai/settings/keys).
2. Open **Settings → Open Mainframe · Study → AI connection**.
3. Choose **OpenRouter · free models**. Seneca fills in the endpoint and `openrouter/free`.
4. Paste your key and Save. Saving makes no request.
5. Type a question, press Send, review the outgoing context, and approve **Send to cloud**.

The default router chooses an available free model. You can instead enter a currently listed `provider/model:free` ID. This preset rejects paid model IDs and requests zero prompt/completion/request prices without a paid fallback. Free capacity and usage quotas are controlled by OpenRouter; requests can be limited or unavailable. The generic Custom Cloud option remains separate and may use paid models.

Your questions go to OpenRouter and its selected provider after approval. Seneca keeps your key in memory for this session and does not save it. OpenRouter does not configure voice transcription. See [OPENROUTER_GUIDE.md](OPENROUTER_GUIDE.md) for setup, limits, privacy and troubleshooting.

### Local Ollama or compatible server

- Install/start your local model server separately and make an appropriate model available there. This prototype does not download a model or choose one based on unverified GPU assumptions.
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

- **Explain:** a clear explanation with a worked example.
- **Guide me:** focused hints/questions that develop your reasoning.
- **Check my work:** inspect your argument or calculation and find unsupported steps.
- **Stop:** abort an in-flight request. Cancellation cannot undo text already delivered to the selected provider.
- **New chat:** clear the current session conversation. Failed/cancelled requests never become completed context for later sends.
- **Focus:** a real monotonic-clock countdown with Start/Pause/Resume/Reset and a completion indication. It can continue while the study panel is closed. It does not control other applications.

Responses are generated by your configured provider and can be wrong. Real-model tutoring quality has not been evaluated in this workspace. The tests use explicit protocol fixtures, not fabricated demonstrations presented as AI.

## Seneca on his own

No header, footer or settings buttons surround the character. Right-click or double-click Seneca to open a separate **Settings** window. It contains Study, motion/sound toggles, movement previews, teleporting, perching, home/reset, retry and Quit. Drag the avatar to move him. The tray menu also provides recovery when a usable tray is available; launching again opens Settings. Closing Settings does not close Seneca.

The new cel treatment uses flat painted shadow bands, stronger outlines and a more frontal view. Springier head/body motion, bounded head squash/stretch and follow-through make movement more cartoony while keeping the original ivory/gold binocular-head design, sun emblem and armless two-leg anatomy. See **CARTOON_STYLE.md** for the uploaded video's influence and the distinction between cel rendering and hand-drawn assets.

## Teleporting and expressions

**Teleport around the desktop** starts on. Seneca can relocate to safe positions across connected displays about every 25–50 seconds, with a stretch/pinch, disappearance and eased reappearance. The initial wait is 30 seconds. **Teleport now** works on demand. He stays fully inside each monitor's available work area.

Automatic teleporting is suppressed while paused/hidden, perched/selecting a perch, thinking, in a focus session, or while Study/Settings/the tray menu is open. Dragging postpones the next move. Pause freezes an in-flight teleport; Resume continues it. Return home, dragging and Retry cancel the effect safely. Turn off teleporting in Settings to keep him in one place.

Expressions continue automatically: occasional glances, softened lids after 75 seconds without pointer attention, and waking on pointer movement or Study typing. Focus stays quiet; actual thinking/success/error events drive expression cues without exposing prompts or keys to WebEngine. No system-wide keyboard tracking is used. Sound starts off; automatic expressions and teleports make no unsolicited chirps. Avatar pause does not cancel an AI request—use Study's Stop button.

## Perching on Windows

Choose **Settings → Perch on a window…**, then click the target application's title bar within 15 seconds. The command waits for an actual external-window selection rather than sampling at exactly three seconds. It resumes motion for the seated transition. Place that window low enough to leave room for Seneca above its top edge.

This update addresses the reported **window unavailable** failure path: Win32/Qt display aliases are normalized, a single display is unambiguous even when driver names differ, brief resize/DPI read failures get a one-second recovery period, and an old standing snapshot cannot prematurely reject a valid seat. Windows spanning monitors use the visible portion of the top edge on the selected monitor. Specific messages distinguish unavailable geometry, hidden/minimized windows and insufficient headroom. Dragging/manual previews/Home detach; a persistently lost or minimized target returns Seneca home.

Only the selected window's read-only geometry/visibility/process identity is queried; no titles, enumeration, hooks or control of other applications. **The Windows API path still needs verification on Windows 11.** Linux native tests use a labeled geometry fixture, not a real foreign-window perch. The selection button is disabled on Linux. Taskbar anchors and per-pixel click-through remain unimplemented; transparent avatar margins can receive clicks.

## Opt-in voice

Open **Settings → Open Study → Voice…**. Configure a separate compatible transcription service, enable push-to-talk and choose a microphone. Hold to record (maximum 20 seconds), release, then review/listen before uploading. The transcript becomes an editable draft; you still press Send to ask the tutor. Cloud text requests retain their exact-text preview.

Spoken replies start off. Enable **Read new tutor replies aloud** to use an installed system voice. Stop voice interrupts playback/capture/transcription; starting push-to-talk also interrupts speech. Closing Voice switches voice off. No background listening or automatic voice commands are included. See **VOICE_GUIDE.md** for setup, privacy and hardware requirements. Ollama chat alone does not provide transcription.

## Reviewed study tools

Open **Settings → Open Study → Tools…** to read one chosen local UTF-8 text/Markdown file into a preview, add its reviewed snapshot to the draft, create a new note from edited text, or review a Windows Calculator launch. Every file/app action requires a fresh exact-action approval; existing files are never overwritten. Cancel and a session-only activity log are included.

Tools do not invoke AI, upload files, execute model instructions, run shell commands or control other apps. Reading/adding text never sends it to a tutor automatically; cloud text requests still show their exact outgoing context. See **TOOLS_GUIDE.md** for limits and **TOOLS_POLICY.md** for the permission boundary. Calculator is Windows-only; its actual Windows launch remains unverified here.

## Privacy and scope

Chat, settings, keys, unsaved note-editor text and the tool activity log stay in memory. Approved note saves are explicit disk writes. No transcript/preferences database, telemetry, automatic cloud connection, background microphone capture, screen capture, unrestricted file/app access or computer control is included. The three user-operated tools above are explicitly scoped and reviewed. Microphone capture and speech are available only through the explicit Voice opt-in controls. Audio stays in memory and is sent for transcription only after recording review; no audio or keys enter the avatar renderer. The renderer loads only packaged assets through a restricted local Qt scheme. Only explicit native chat/transcription clients can make configured requests after their respective Send/review action. Closing an active study request cancels it; quitting closes the whole app.

The original handoff, earlier 2.5D/3D previews and native alpha are preserved separately. No external publication or upload occurred.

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

See **TEST_STATUS.md** for exact results, **PROTOTYPE_SCOPE.md** for scope, **ARCHITECTURE.md** for boundaries, and **WINDOWS_ACCEPTANCE.md** for unverified Windows checks. `build-windows.cmd` is a recipe to run on Windows; no prebuilt EXE is supplied.

## License

Original Seneca project content is licensed under the [PolyForm Noncommercial License 1.0.0](LICENSE.md). The required copyright notice is in [NOTICE.txt](NOTICE.txt).

Third-party components retain their own licenses; see `THIRD_PARTY_LICENSES`. Separately installed dependencies also retain their respective license terms.
