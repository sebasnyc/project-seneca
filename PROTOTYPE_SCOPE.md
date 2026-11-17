# Seneca student prototype 0.6

The user requested fresh Seneca code after static analysis of Capri Desktop and CaprICE. Those projects are analysis-only references. No code, translations, artwork, voices, hooks, installers or dependencies from them are included. Seneca's own approved model/avatar renderer and previous native shell are retained; new student-facing components are original work.

## First functional prototype

- Windows 11 first, Python/PySide6 with the approved illustrated 3D avatar.
- Avatar-only desktop window; all controls live in separate Settings; Study opens on demand.
- Safe automatic/on-demand teleporting with pause/cancel and study suppression.
- Flatter cel shading and cartoony motion with the same GLB/identity, informed by the uploaded motion reference.
- Real text tutoring through a user-configured local or cloud OpenAI-compatible endpoint. No connection on launch; no canned AI replies.
- Explain / Guide me / Check my work modes, cancellation and truthful provider errors.
- Cloud requests show their exact text context and destination before sending. API keys stay in native-process memory and never enter the renderer or saved logs.
- Windows-protected local connections, keys, active chat/drafts and preferences persist across launches and updates. New chat clears active history. Restoring does not send requests.
- Opt-in hold-to-talk, reviewed native transcription, editable draft, installed-system-voice replies and explicit interruption; starts off.
- User-operated selected-text read/import, reviewed new-note creation and fixed Windows Calculator launch request, with one-use approvals, cancellation and session-only activity.
- A local focus timer with actual pause/resume/reset/completion.
- Automatic restrained expressions: attention/glance/rest/wake, focus quiet, thinking/success/error; no manual selection required. Pause/reduced-motion startup and support poses are preserved.
- Original read-only selected-window perch implementation for Windows, explicitly pending Windows validation. Geometry/bridge recovery is tested with a labeled fixture.
- Avatar signals remain separate from model credentials and request contents.

## Deferred, with no claims of implementation

Windows certification of the selected-window perch, taskbar anchors and per-pixel click-through; continuous hands-free voice; screen capture; additional app/file tools or model-driven tool invocation; model-managed long-term memory; physical robot; gamers expansion; production animation export. Windows-native acceptance remains required. Earlier HTML/motion and native-shell baselines stay preserved in their separate folders.

## Evidence gate

Exercise domain behavior, HTTP transport against an explicit local protocol fixture, cancellation/error handling, and native Qt UI. A protocol fixture does not prove real-model response quality. Do not report a connected AI or a Windows-tested build until those checks actually occur.
