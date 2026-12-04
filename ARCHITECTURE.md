# Student prototype architecture

The user selected Windows 11 and approved Seneca's illustrated 3D design and movement. They then required fresh Seneca code based on their brief, with external repositories used for analysis only. Version 0.7 builds a student-facing prototype around Seneca's own native shell and renderer; no Capri/CaprICE code or assets were adopted.

## Components

- **Native shell** (`window.py`): transparent companion, quiet controls, on-demand study panel, tray/screen recovery, native cursor attention and lifecycle.
- **Approved avatar** (`websrc/avatar.js`, `illustration.js`, GLB): Seneca's own approved GLB with updated cel rendering and spring/head deformation, as requested. `expressions.js` is an original animation-time scheduler; `student_avatar.js` blends its gaze/lid/illumination cues into the rig. It receives only activity/focus/attention flags, never chat or credentials.
- **Study UI** (`study_window.py`): native formatted conversation, tutoring mode, provider configuration, exact cloud-request preview, Stop/New chat and a real focus timer.
- **Session/domain** (`tutor_core.py`): immutable validated provider configuration, transaction IDs, complete-exchange history, bounded outgoing context and monotonic focus-clock logic.
- **Transport** (`tutor_transport.py`): asynchronous Qt Network HTTP. Explicit Send is required. Local requests use literal loopback and bypass proxies; Cloud requires HTTPS and the visible preview. No redirects, ignored certificate errors, hidden context collection or tool execution.
- **Avatar boundary** (`web_runtime.py`): packaged asset allowlist, off-the-record WebEngine profile, denied remote/file/capture access and bounded structured bridge messages.

## Home and focus

`home_window.py` owns one window and four navigation destinations. The companion routes existing study controllers into that window. Files and notes use the same class and topic IDs as Workspace, and the protected profile keeps the existing schema and encrypted storage. Geometry and the shared focus duration are optional fields. Class notes and linked notebook notes retain their existing records and references.

`focus_timer.py` owns a single monotonic clock. Calendar, Chat, Home, and guided sessions use the same service. Changing a conversation leaves a running timer and its original class context intact. Class context changes select or create a saved conversation locally and preserve other drafts. Existing provider transports and cloud review remain in the Study UI.

## Offline Markdown notebook

The encrypted workspace keeps the durable Markdown records and attachment content. `notebook_core.py` materializes rows and a SQLite FTS5 index in memory. A separate off-the-record WebEngine page runs packaged CodeMirror and KaTeX, with its own note-only WebChannel, asset origin and network policy. `constellation.py` draws cached Qt paths and uses a spatial grid for hit testing. `notebook_sync.py` merges note versions over the existing encrypted revision graph before atomically applying the result. See the [Second Brain guide](docs/SECOND_BRAIN.md) for the storage rationale and sync workflow.

## Request lifecycle

Preparing a request produces a concrete text payload without adding it to completed conversation history or making a connection. For Cloud, the UI previews that exact payload and endpoint before the user authorizes submission. API keys remain outside the JSON body and web renderer.

A pending request has a unique token. Success commits exactly one user/assistant exchange. Failure/cancellation restores the draft and commits no assistant turn; New chat invalidates pending tokens so a late response cannot enter the new conversation. The displayed transcript labels failures/cancellations explicitly. The network client has an idle transfer timeout, total deadline and response-size limit. UI work is not blocked by model latency.

Outgoing context retains recent whole exchanges within a character budget, rather than silently cutting a mathematical argument mid-step. The cloud preview shows the exact system instructions and selected history. There is no regex-based promise that every secret is automatically removed: the prototype collects only what the user types and lets them inspect cloud context.

## Focus and expressions

The focus clock uses monotonic elapsed time, independent of animation frame rate. It can pause/resume/reset; completion produces a local status and quiet avatar success cue. If a tutor request is still pending, focus completion does not replace the thinking state.

Avatar pause/reduced motion is respected by automatic expression activity. The renderer remains independent of provider settings and cannot initiate tutoring requests. Opt-in voice capture/transcription/system speech is now native-only; no screen capture or unrestricted OS action tool has been introduced. Native user-operated study tools are separately reviewed below.

## Standalone avatar and controls

The companion widget contains only a transparent WebEngine view. `controls.py` owns all visible settings and status in a separate closeable Tool window. A narrowly scoped WebChannel slot opens it on avatar right-click/double-click. Relaunch restores the avatar and opens controls for recovery. Opening controls is an explicit user action; roaming/tracking never activate a window.

## Teleport contract

`teleport.py` chooses bounded Qt-logical destinations from available screen rectangles, including negative origins. The native roaming clock schedules occasional moves and suppresses them during study, focus, thinking, pause, hiding, perching or direct interaction. `websrc/teleport.js` produces the animation-time warp/opacity. The native shell moves only after receiving `out-done`, the invisible midpoint, then sends `in`. Pausing freezes the animation clock and therefore native relocation. Drag/Home/Retry cancel pending relocation and restore normal canvas appearance. This visual warp does not alter the rig's IK solve.

## Window perch preview

The selected-window command now polls for an external foreground window for up to 15 seconds, rather than racing a fixed three-second sample. One reusable timer is cancelled on detach/retry/quit. Display names are normalized across Qt/Win32 aliases, with an unambiguous single-screen fallback. Cross-monitor spanning bounds are clipped to the selected screen's usable top-edge segment. DWM/Win32 adapter failures expose specific reasons.

The renderer projects the hip-contact midpoint into CSS pixels. Native placement validates finite, in-viewport support coordinates and matching viewport dimensions. It waits for the seated blend before applying room constraints, rather than rejecting a seat using a stale standing snapshot. Tracking tolerates one second of unavailable read/display data before recovering home. It never moves or focuses the foreign window. Geometry/selection/recovery is tested with labeled fixtures on Linux; real Windows validation remains a gate.

## Opt-in voice boundary

`voice_window.py` is a separate, initially disabled panel opened from Study. `voice_devices.py` creates no audio device or speech engine until the relevant user opt-in; microphone capture additionally requires a configured transcription service, selected input, granted OS permission and a held button. A delayed permission callback cannot start capture after release/cancel. Capture has a byte cap and 20-second monotonic deadline; release preserves the queued tail, closes the source and produces an in-memory PCM WAV. Focus loss, close, Stop or new text work discard/cancel voice safely.

`voice_core.py` validates recording duration/format and a transcription configuration independent of chat. `voice_transport.py` posts only a user-reviewed WAV/model through native Qt Network multipart, with literal-loopback/proxy restrictions, HTTPS for cloud, manual redirects, bounded responses and cancellation/deadlines. A per-request token/epoch prevents cancelled or late results from entering a new draft. Successful text appends to the existing draft and never auto-submits a tutor request.

Recording review displays duration, size, destination/model and a local Listen preview; Cancel uploads nothing. No recording is saved to a file. Keys stay out of multipart bodies, previews and the avatar bridge. Spoken answers use an explicitly enabled installed system engine/voice. Stop, push-to-talk, new chat/send and close interrupt playback. No remote TTS provider or always-on voice loop is added. Qt Multimedia input and system output still require real device checks.

The avatar receives only listening/thinking/speaking/idle/error activity flags, and roaming suppresses movement in those active states. Text requests take thinking priority. Voice smoke uses explicit synthetic microphone/speech adapters and WAV data; it cannot be treated as hardware or recognition validation.

## Reviewed study tools

`tools_window.py` is a separate Tools panel under Study, with native picker/review flows for selected file reads and new note creation, a Windows-only Calculator review, and a bounded in-memory activity table. It reads no content on launch. Adding a visible snapshot to the draft is a separate user action and never initiates model requests.

`tools_core.py` defines exact frozen read/save/Calculator plans and one-use approval capabilities; `tool_files.py` provides local-path/type/size checks, anchored/no-follow directory access, Windows no-reparse handle guards, identity rechecks and atomic no-clobber saves. `tools_runner.py` dispatches only the three native action types on a bounded worker, with cancellation before commit and truthful outcomes after it. The production app launcher resolves only system Calculator and uses no shell/arguments. It reports a process-start request, not verified app visibility.

No command or file tool is exposed to the renderer, model or voice transcript. Provider requests still consume explicit text drafts, and their cloud review includes imported content if the user chooses Send. The tool activity log stores selected paths/outcomes but no content, keys or audio; it stays in memory. Unsaved note-editor text is kept for the app session; only approved saves write user files. See TOOLS_POLICY.md for the permission model and TOOLS_GUIDE.md for observable behavior and limits.

## Deliberate limits

Selected-window perching is a Windows implementation preview awaiting target-machine validation. Taskbar anchors, native click-through, continuous hands-free voice, richer document formats, additional/model-driven tools, model-managed long-term memory, manufacturing and gamers expansion remain separate milestones. Windows Server frozen EXE/install/upgrade checks have passed; real Windows 11 DPI/multi-monitor acceptance remains pending. Linux shared-code checks are not Windows certification.

The user reported v0.4 works on their Windows machine and explicitly deferred the real-model check while authorizing this voice milestone. That report is not independent Windows certification or tutoring evaluation.

## Reliability and support (0.7)

Native `health_window.py` provides Help and renderer-independent recovery. Page load has a 25-second deadline. Retry reloads the actual WebEngine view; recovery remains available when the page cannot run. Safe mode cancels active study/voice/tool work, detaches the perch, stops teleporting and pauses/mutes motion. Fresh safe launch selects software graphics; an existing process cannot switch its backend in place. Draft/history data is retained in the protected user profile.

`diagnostics.py` constructs an allowlisted JSON object: versions, generic platform, boolean feature state, failure enums/count, startup timing and own-process CPU/RSS. It never serializes arbitrary objects, provider configuration, raw errors, text, paths, window titles or audio/device identity. Startup measures Python main entry to first avatar handshake, excluding OS/interpreter startup. CPU/RSS describe only the Python process, not WebEngine/GPU children. Frame counters are host-report metadata outside the avatar snapshot contract.

`render_policy.js` targets 60 FPS or 30 FPS in battery mode. Hidden/paused frames accumulate no simulation time; dirty paused repaints use zero elapsed time. Snapshot reporting runs at 250 ms normally, 50 ms while perched/teleporting and 1000 ms hidden/paused. Commands still report immediately. Native Settings uses a scroll area and visible keyboard focus. Shortcuts are application-local, with no global hooks.

`single_instance.py` uses the stable SenecaDesktopSession-v1 endpoint and a bounded newline-framed show/recover allowlist. Older prototype namespaces must be closed manually. `release_core.py` verifies bounded regular source files against an unsigned SHA-256 manifest, rejects unsafe paths/symlinks, and checks required assets and exact notice. It detects source changes; it does not authenticate a publisher. Frozen EXE verification is separate and unsupported by this source checker. Packaging includes the project and third-party legal notices.

## Ivory/gold interface revision

`theme.py` centralizes native dialog colors, control states, solar header geometry and packaged vector indicators. `typography.py` registers the owner-supplied Roguepunk display font and Minecraft body font offline, with Oxanium as a fallback. Qt Fusion provides consistent styled controls. The theme applies to native panels; the avatar-only transparent overlay and GLB stay intact. Mainframe is the renamed Study window; configuration, review and cancellation semantics are preserved.

## Cyberpunk avatar and secondary font

The owner-supplied Minecraft OTF family is registered offline for body text; Roguepunk stays on headings/buttons. Original font binaries and provenance are bundled. `cyber_details.js` projects thin gold/cyan circuits onto existing head/torso/shin surfaces and batches them into at most eight meshes attached to the approved moving pivots. The optic arcs stay inside existing rings; no limb/support geometry is replaced. Materials in `illustration.js` keep ivory/gold dominant with cooler mechanics and small two-sided sun rays. Details use static materials with no flashing, postprocessing, new service, bridge data or continuous effect scheduler. Details dispose alongside the avatar.

## OpenRouter free-model preset

`ProviderConfig.free_only` is a native policy flag that retains `kind=cloud`, so the existing mandatory cloud preview is used. Validation binds this flag to the exact OpenRouter HTTPS base URL, requires a key and rejects paid/auto/preset model IDs. `PreparedTurn.payload` supplies zero prompt/completion/request price limits and no paid fallback list. The same payload is previewed and posted; the key is attached only as a native Authorization header. The connection and key are retained in the Windows-protected user profile. Saving, opening the dialog and changing presets make no request. The voice-provider subclass excludes the text-only preset.

## Native response formatting

`ConversationView` uses QTextBrowser for native Markdown presentation. `response_format.py` parses Markdown with Mistune and converts common delimited LaTeX to readable Unicode/text through pylatexenc. Fractions retain grouped numerators/denominators; simple powers use superscripts. This is readable notation, not a complete TeX typesetting engine. Unknown or oversized formulas retain their source notation. Code spans/fences and currency remain literal. Parsing has an input/formula budget and a safe escaped fallback.

Only assistant replies are formatted. User text, review payloads, completed history and subsequent model context stay original. TTS derives plain text from the same local formatting pass. Model HTML is escaped, images are omitted, links remain text, and the native transcript denies external resource loading and navigation. No TeX process, web renderer, remote font, script or external resource is used. The avatar bridge and its asset allowlist are unchanged.

## Typeset equations and open-eyed idle

`math_render.py` uses Matplotlib MathText to draw supported equations into transparent in-memory QImages. It never invokes TeX, subprocesses, pyplot or a GUI backend. The renderer lazily uses bundled math fonts; only a temporary font-index cache is written, with no expression or image files. Vector extents are checked before rasterization. Each transcript has image-count, dimension and byte limits; unsupported or oversized expressions retain readable text.

The text document resolves only exact internally generated `seneca-math:` image IDs. Model images, file paths, URLs and scripts remain inert. Equation alternative text and native copy/export produce readable notation instead of image replacement characters. New chat drops equation images and cached document resources. Mistune detects unmarked simple powers outside code spans/fences. Raw user questions, provider replies, cloud previews and model history remain unchanged.

Unattended `resting` keeps a quiet body and neutral gaze without sustained lid closure. The base avatar still controls natural brief blinks, including pause semantics. The GLB, limb geometry, contact solve and avatar bridge stay unchanged.

## Windows distribution pipeline

The Windows x64 workflow builds the app using PyInstaller on a Windows Server 2022 runner, bundles native Qt/WebEngine, approved icon files, typography/math assets and runtime notices, then invokes QA modes in the actual EXE. `PackageSmoke` checks local GLB rendering, fonts, equation images and a disconnected fixture-key OpenRouter preview. It opens no audio device and makes no remote provider request.

Inno Setup creates a per-user installer with optional desktop/launch actions and Start menu/Safe mode shortcuts. Automated install/uninstall uses a disposable test directory and verifies untracked note preservation. Artifacts are private, unsigned and separate from source-manifest verification and Windows 11 human acceptance. The user-opened Updates panel shows the current version and opens the fixed private GitHub latest-release page through QDesktopServices; browser login handles authentication. It provides explicit link copy and confirmed session quit, with no background request, GitHub token, automatic version comparison or execution of downloaded files. No startup entry, service or public release is created. Validated installers can be attached to private GitHub Releases for durable browser downloads.

## Saved profile, taskbar and automatic updates — 0.7.2

`profile.py` stores a schema-versioned JSON envelope protected with current-user Windows DPAPI (UI forbidden; no machine-wide or plaintext fallback). `SavedState` debounces writes, atomically replaces `profile.dat` under the stable Windows LocalAppData/Seneca folder, and keeps a decryptable recovery copy. Corrupt/unreadable or newer-schema data is preserved, with writes blocked rather than silently reset. Stored state includes validated tutor/transcription configs, completed raw history, transcript entries, unsent/pending drafts, note draft, study mode, paused focus time and companion preferences. Restore does not replay requests or enable voice. Uninstaller and installer never own this profile directory. All QA uses no profile or an explicitly disposable fixture directory. Linux source mode does not persist secrets.

The root avatar is a frameless translucent Qt Window instead of a Tool, with a stable process/shortcut AppUserModelID. Hidden-to-tray remains explicit; normal launch shows a taskbar-eligible window. Native qwindows QA inspects the actual HWND tool-window bit and process ID; real Windows 11 pinning/DPI acceptance remains separate.

`Updater` checks only the fixed public downloads repository, initially after ten seconds and then every six hours while enabled. Stable semantic versions must be newer; installer name, version URL, size and GitHub asset SHA-256 are validated. HTTPS redirects are restricted to GitHub and its release-assets host, with no API key/token attached. Metadata and download sizes/time are bounded; failure/cancel removes partial files. Installation rehashes the verified installer, requires an installed frozen Windows copy, successful profile flush, no active tutor/focus/voice/tool operation, and (for automatic installs) two minutes of Windows input inactivity. Only elapsed idle time is read, without key/text/window capture. Inno installs into the same directory and restarts via a fixed update flag. Portable copies retain manual downloads. No startup entry, service or model-driven command is introduced.

## Version 0.8 student workspace

Native-only quick chat reuses the full conversation controller and draft document. The avatar bridge gains only a zero-argument openQuickChat action; no chat, credentials, audio, files or commands cross into WebEngine. Named ChatLibrary snapshots exclude provider credentials. Workspace owns subjects, topic activities/confidence, deadlines, reviewed document snapshots, decks and attempt records. Source metadata is committed only for successful replies and retained by assistant-message index.

Document extraction runs in a cancellable spawn process with fixed size/range/time bounds, local pypdf and defusedxml. Selected excerpts are appended to a prepared request, leaving original history untouched. Exact cloud review includes these untrusted quotations. Generated outlines/practice use a separate reviewed request and require editable result review before importing. No generated command execution.

Fish uses a fixed HTTPS endpoint, separate protected key, per-request text review, bounded MP3 validation and in-memory playback. Output IDs are explicit; an unavailable selected device fails instead of rerouting. System voice routing uses a fixed Windows script with text passed only as JSON stdin. Security uses exact command aliases and fixed read-only scripts, not a general shell. Startup uses the current user's Seneca Run value only for installed frozen Windows copies.

The profile envelope advances to schema 2, accepts schema 1, and refuses unknown versions. The installer never writes profile data. Credential forgetting replaces the previous-save copy after a successful protected save. Update checkpoints, last-check time and successful version survive relaunch.

## Version 0.9 daily workflow

Today is a native scrollable view over the existing study/focus/workspace controllers. `daily_core` schedules deterministic practice review dates and enforces the chosen daily distinct-item goal; answer-key review status remains separate. Syllabus extraction uses all selected snapshot sections within the existing request bounds, then editable structured validation and atomic staging before adding a new course. Ambiguous dates remain unscheduled.

`global_help` registers one Ctrl+Alt+S binding through RegisterHotKey/UnregisterHotKey and receives WM_HOTKEY through a Qt native filter. It has no keyboard hook. Quick chat reads clipboard text only on explicit Paste. No new avatar bridge messages are added. Safe mode cancels both chat and separate generation requests; busy gates include them.

`backup_core` reconstructs only allowlisted study schemas and enforces list/text/date/reference bounds. It omits connections and all keys/configuration fields rather than trying to redact a whole profile. Export uses guarded regular local paths and atomic non-overwriting publication. Restore remaps record IDs and workspace source numbers while retaining historical request citation labels and exact quotes/text, merges copies without deleting current records, preflights the profile size, and commits through the protected atomic profile writer before replacing in-memory controllers. The portable file is intentionally readable; Windows DPAPI continues to protect the live profile. Schema 2 remains compatible because the new study fields are additive.

## 0.10.0 course and privacy integration

CourseWindow shares the protected Workspace with existing study controllers. Local vector strokes, notes, glossary, checkpoints, resource completion, focus sessions and assignment timestamps serialize into the existing profile; backups validate the same records and remap identifiers. Password backups use random-salt scrypt plus authenticated AES-256-GCM and fixed bounded KDF parameters. Sharing exports reviewed course structures/practice/glossary without private notes, personal activity, chat, sources or credentials. Local search allowlists study collections rather than traversing the entire profile.

Privacy protects the prepared outgoing message copy before the cloud preview, keeps original chat local and guards the actual transports. Saved private terms and keys never enter the avatar. Audio defaults to blocked cloud uploads; explicit privacy opt-in and recording review are both required. Crash hooks save only allowlisted codes/frame metadata without raw exception values; public issue drafts remain browser-submitted by the user. YouTube discovery parses bounded public search metadata, separately checks selected links, and fails visibly rather than inventing URLs or bypassing challenges.

## 0.10.1 navigation

ControlsWindow is now the four-action native launcher. PreferencesWindow separates three scrollable settings pages and keeps movement controls collapsed. AboutWindow owns support entry points. Existing native controllers and QAction preference bindings are reused. Last study destination and settings page are optional protected-profile metadata; no study/schema/credential migration is required. Course actions groups imports/exports and Today owns weekly summaries. Closing the launcher leaves the avatar running.

## 0.11.0 local second brain and school day

brain_core/brain_window implement a native linked notebook, original/recent versions, separately attached formatted tutor interpretations, bounded topic graph and dated timeline. BoardWindow uses Qt graphics items and guarded JSON Canvas interchange, not embedded third-party applications; URL/file cards are inert. Basic wikilinks resolve within course first and leave ambiguity explicit. Note conversations are scoped by a preserved brain_note_id and reuse native transport/privacy previews with only chosen note text/sources; other chats and drafts are retained.

school_core imports bounded local ICS meetings with explicit supported recurrence/timezones and exclusions; unsupported events produce review warnings. Native school views share existing assignment records across checklist, draggable board and calendar. Catch-up proposals use dated classes, buffers, breaks and explicit availability, preserve deadlines, report unplaced minutes and are guarded by an input fingerprint before approval. Focus completion updates the linked planned block; self-reported completion is distinct. Optional class quiet state is derived locally. Personal touches send only one of three allowlisted accent names and existing pose enums to the avatar, never study data. Original GLB anatomy/assets are unchanged.

All new study collections remain in Workspace and the existing Windows DPAPI schema-2 profile. Backup validation checks bounds, IDs/references, timezones, note/board shapes and prerequisite acyclicity; merge remaps note/chat/graph/canvas/calendar/block references and retains unfinished drafts. JSON Canvas/Markdown/ICS file operations use guarded regular local files and non-overwriting exports. tzdata is bundled explicitly for Windows IANA timezone conversion.

## macOS platform support (0.11.1)

The same student/companion code builds separate Apple Silicon and Intel app bundles. `mac_protection.py` stores only a random 256-bit AES key in the user's Keychain; authenticated schema-2 profiles stay under Qt's GenericDataLocation/Seneca (~/Library/Application Support/Seneca), outside the bundle. Missing/denied keys fail closed and preserve files. Windows continues DPAPI unchanged. Password backups remain the explicit cross-device study-data path and omit provider keys.

`mac_platform.py` owns the stable org.senecaproject.Seneca bundle identity and only its own current-user login LaunchAgent, available after moving the bundle into /Applications or ~/Applications. No shell, administrator service or Accessibility permission. Windows-only perch, security queries and global shortcut remain unavailable on Mac. Qt supplies native held-microphone permission and system voice; live hardware remains unverified.

The updater accepts exact per-platform/per-processor asset names and fixed public repository URLs/digests. Mac verifies downloaded ZIP bytes and lets the user save a new file; replacing the app is manual. It never launches a Windows installer or automatically replaces a bundle. Windows installer/idle safeguards stay intact. Mac packaging includes local assets/notices and ad-hoc integrity signing; no Developer ID identity or notarization is claimed.
