# Seneca roadmap position — prototype 0.7

The uploaded project plan is a milestone sequence with acceptance gates. Later user direction selected a full 3D avatar in an illustrated 2D art style, Windows 11 first, and original implementation rather than copied reference-repository code.

- **Approved visual/motion baseline:** retained. Exactly two legs, two feet and zero arms. Original model, base rig and illustration shader stay unchanged.
- **Production animation workflow (Phase 3):** the prototype retains the subsequently approved illustrated 3D renderer. It does not claim an editable Spine project or production asset certification.
- **Native shell (Phase 4):** transparency, dragging, recoverable placement, pause/mute, conditional tray recovery and single-instance restore exist. Version 0.4 improves a read-only selected-window perch implementation with projected seated contact and safe fallback. Its real Windows gate is **pending**, as are taskbar attachment, click-through and Windows packaging validation.
- **Student conversation (Phase 5):** explicit provider configuration, real asynchronous text client, tutoring modes, cancellation and cloud request preview exist. Version 0.4 retains automatic restrained activity/focus expressions without manual pose selection. Protocol fixtures pass; real-model educational quality remains unevaluated.
- **Next acceptance work:** run WINDOWS_ACCEPTANCE.md on Windows 11, exercise real window perching/DPI/focus/recovery, connect a chosen real model and review tutoring quality. These gates precede calling the shell/student alpha validated.
- **Voice/tools (Phase 6):** the user authorized proceeding with opt-in voice before their deferred real-model check. Version 0.5 adds push-to-talk/reviewed transcription/system speech/interruption. Hardware and real-recognizer acceptance remain pending. Version 0.6 adds a small user-operated file/Calculator allowlist with exact-action reviews, cancellation and session activity; real Windows checks remain pending.

## Inspiration review

Capri Desktop's `cross/Pet.cs` was reviewed statically (main blob `941fec65bf07e26da8fd663769b2ad06780876c3`), particularly the tick/settling and idle/wake behavior around lines 1259, 1693–1732 and 3000–3055. Reference: https://github.com/lachydotmcg/capri-desktop/blob/main/cross/Pet.cs

The conceptual takeaway was to react to activity, settle when unattended, and wake on interaction. Seneca uses a fresh animation-time expression scheduler, bounded blended gaze/lid/illumination cues, and explicit study flags. It does not reproduce the reference state machine, platform hooks, source, assets, sleep effects or installers. No Capri/CaprICE dependency was added. Windows perching is separately implemented using standard read-only Win32 geometry calls and Seneca's own projected support contract.

## Latest user-directed iteration

Settings were moved off the avatar into a separate window. Original teleporting now allows free desktop relocation within work areas. Perch selection, display matching, transient recovery and stale-pose rejection were corrected. The uploaded motion reference informed a flatter cel-rendering and cartoon follow-through pass. The approved GLB remains unchanged. Windows acceptance and real-model educational review remain pending.

## Voice iteration 0.5

The user reports v0.4 works on Windows. Optional voice is now implemented behind an off-by-default panel with explicit capture/upload and draft review. The prior real-model gate remains pending, rather than being presented as passed. That voice iteration added no app/file tools or background listening.

## Study tools iteration 0.6

The user again deferred testing and authorized the next step. Selected local text/Markdown reads, reviewed new-note creation and a fixed Calculator launch request now implement the small allowlisted-tool slice of Phase 6. No model/voice command execution or general computer control was introduced. The next roadmap phase is beta reliability/performance/packaging work; prior hardware/model/Windows gates are still pending rather than silently passed.

## Beta-readiness iteration 0.7 (Phase 7)

The user authorized the next step with testing later. Native Help/diagnostics, renderer-independent recovery, quiet software safe launch, application-local keyboard shortcuts, scrollable Settings, battery-aware frame/report scheduling, own-process metrics, a timed avatar-only harness and source manifest packaging are implemented. This advances beta support; it does not complete the beta acceptance gate.

Real Windows 11 recovery/perch/DPI/tray/file/Calculator/EXE checks, real models, microphone/transcription/speech and long-session CPU/memory/GPU/battery measurements remain pending. No executable was built, signed or published. Physical-product and other audience expansions remain future work.

## Private update downloads — 0.7.1

Adds a user-opened Updates panel in Settings and the companion menu, showing the installed version and opening the private GitHub latest-release page through browser login. Download/install remain explicit, with a confirmed quit warning for session-only chats and drafts. No background polling or GitHub credentials are added. The actual frozen Windows build, in-place upgrade from 0.7.0 to 0.7.1 and uninstall passed on Windows Server 2022; an untracked note survived upgrade and uninstall. Manual Windows 11/hardware/live-model acceptance remains separate.

## Saved Windows profile and public automatic updates — 0.7.2

The owner authorized saved keys/connections/chat/drafts/preferences, normal taskbar presence and automatic newest-release updates, and selected a public downloads-only repo with private source. Implemented a current-user DPAPI profile outside the install directory, fixed process/shortcut taskbar identity, and fixed-channel public release scanning/hash-verified idle installation. Both private and public v0.7.2 downloads are published with identical assets. Automated Windows build, real DPAPI, separate-process restore, installer replacement/uninstall and the actual frozen public metadata/download path passed. Full interactive Windows 11 auto-install/restart and the existing hardware/model/perching gates remain pending. The owner is credited as Seneca’s artist and art rights holder, with required project credit and the unchanged standard PolyForm Noncommercial terms.
