# Seneca Student Prototype 0.7 — verification

Target: Windows 11 / Python 3.12 / PySide6. Checks here used Linux, Python 3.12.14, Qt/PySide6 6.8.3 and explicit software rendering. The user deferred Windows/real-model/voice acceptance and authorized the next roadmap milestone. Those gates remain pending.

## Automated results

- **51 Python tests passed:** prior shell/perch/teleport/chat/voice/reviewed-tool contracts plus allowlisted headless diagnostics, deterministic own-process sampling, bounded manifest verification and framed single-instance recovery commands.
- **10 avatar tests passed:** actual GLB and 1,417 interruption/contact frames, pause, expressions, teleporting, listening/speaking while seated, and new frame-budget/no-hidden-catch-up checks.
- JavaScript syntax, Python compilation and bundled web build passed.
- **Native health smoke passed**, `qa/linux-health-v07.json`, 2.52 seconds: sensitive fixture values excluded, no audio/tool initialization, safe-mode cancellation of a labeled local HTTP request, native simulated-renderer-failure recovery, actual view reload and preserved pause. Battery sample: 38 frames over 1.398 seconds (27.18 FPS against a 30 FPS target).
- **Native renderer smoke passed**, `qa/linux-native-v07.json`, 7.92 seconds: actual local transparent GLB/cel renderer, controls, contact/pause/audio/mute/recovery/teleport lifecycle. Foreign-window geometry is a labeled fixture.
- **Native student smoke passed**, 1.24 seconds; **voice smoke passed**, 1.00 second; **tools smoke passed**, 1.19 seconds. Reports are `qa/linux-{student,voice,tools}-v07.json`. Student uses a local protocol fixture, voice uses synthetic audio/device/speech adapters, and tools use disposable real files plus a labeled Calculator launcher fixture. None validates a real model, microphone, recognizer, audible speech or real Calculator launch.
- **Avatar-only timed smoke passed**, `qa/linux-soak-v07.json`, 12 seconds requested / 13.00 seconds actual. It records own Python process CPU/RSS and renderer samples. This is a short smoke check, not long-session stability or hardware performance acceptance. The software-rendered environment did not meet the normal 60 FPS target; samples were approximately 21–30 FPS with substantial CPU use. No optimization or battery-life guarantee is claimed.

The health check initially exposed an existing Retry bug: reload was called on QWebEnginePage rather than the view. Retry now reloads QWebEngineView. The check also exposed a harness exit-status ordering bug; failures now exit nonzero before packaging can continue. The corrected native sequence passed all six reports. A simulated failure tests recovery UI routing; it does not certify recovery from a real Windows GPU crash.

## Native UI review

On the actual Linux desktop, F1 opened the separate native Help/diagnostics window and Ctrl+comma opened Settings. The diagnostic JSON displayed only the intended allowlist, disconnected services and explicit process-metric scope. Settings showed its separate scroll area, battery toggle, native help and the existing quiet controls. Closing the panels left only the approved avatar visible with voice/providers off. Real Windows shortcut/focus/high-DPI/scroll behavior remains an acceptance item.

## Remaining gates

Real Windows 11 perching/DPI/tray/focus/path guards/Calculator, real microphones/playback/transcription/system speech, tutoring quality, long-session resource measurements and Windows executable packaging remain pending in WINDOWS_ACCEPTANCE.md. Linux software rendering is not Windows certification. Source manifest checking detects accidental source changes against an unsigned local list; it does not authenticate a publisher or verify a frozen EXE. No executable was built, signed, installed or published.

Taskbar attachment, per-pixel click-through, unrestricted/model-driven tools, additional document parsers, persistence and general computer control remain outside this prototype. Original character assets, earlier versions, PolyForm Noncommercial 1.0.0 and the exact Sebastian Canales Required Notice are preserved.

## Typography update

Bundled Oxanium replaces the default UI/Georgia headings across native panels. An offscreen Qt render of the actual AI connection dialog confirmed Oxanium resolves from the packaged font and the text fits. Python compilation and all 51 Python tests passed again. This cosmetic update did not rerun the earlier native/avatar integration suite; Windows font rendering remains unverified. The font and SIL OFL notice are included in source and the existing assets/legal packaging rules.

## Ivory/gold cyberpunk interface revision — 2026-11-16

Preserves ivory/white/gold, the approved GLB, rig and renderer source. Adds owner-supplied Roguepunk headings/buttons, Oxanium body text, solar header geometry, consistent native control states, gold framing, a dark inset transcript and restrained cyan keyboard focus. Study is titled Mainframe / Study. Settings remains scrollable. Fonts and vector indicators are bundled offline.

This revision: 51 Python tests and 10 avatar tests passed; JavaScript syntax, web build and Python compilation passed. Native renderer, student, health, synthetic voice and reviewed-tools checks passed on Linux using Qt offscreen/software rendering. Reports: `qa/linux-ivory-cyberpunk-*.json`. Protocol, audio/device and Calculator fixtures retain their existing labels and limitations.

Visually inspected offscreen renders of actual Settings, Mainframe, AI connection, Voice and Tools dialogs. No live desktop session was available; these checks do not certify real Windows rendering, DPI, native focus, voice hardware or a real model. Windows checks remain in WINDOWS_ACCEPTANCE.md. The source ZIP’s manifest and bytes are verified separately during packaging; no EXE build or publication is claimed.

## Cyberpunk avatar and Minecraft secondary font — 2026-11-16

Uses the supplied Minecraft regular/bold/italic/bold-italic family for body text; Roguepunk remains the display font. Visually inspected actual offscreen Qt Mainframe at 760×820 and 530×640, Settings and AI connection. The native renderer preview shows the actual approved GLB with updated ivory/gold/cool-mechanical cel colors, fine surface-mounted gold circuits and restrained cyan optic, temple, torso and shin accents. The GLB and original animation/IK engine stay intact. Tiny sun rays use two-sided materials without expanded outlines so they remain gold and visible. No image mockup was substituted for native rendering.

51 Python tests and 11 avatar tests passed. The added avatar check verifies the accents follow approved pivots, stay within a small mesh/vertex budget, preserve seated foot/link constraints and detach on disposal. Syntax checks, Python compilation and web build passed. Native renderer and student integration passed on Linux offscreen/software rendering; reports: `qa/linux-cyber-avatar-{native,student}.json`. Existing voice/tools/health reports belong to the preceding interface revision; those suites were not rerun for this cosmetic revision. Real model/voice hardware, native Windows rendering/DPI, long-session performance and EXE acceptance remain pending.

## OpenRouter free-model access — 2026-11-16

Added an explicit text-only OpenRouter free-model preset with fixed HTTPS endpoint, default `openrouter/free`, session-only key and dedicated free-model validation. Cloud requests retain exact-payload preview and cancellation; outgoing payloads request zero prompt/completion/request prices and contain no paid fallback list. Key/account/quota/unavailable-provider errors remain explicit. Switching connection type clears the key. Voice configuration excludes this preset.

**57 Python tests and 11 avatar tests passed.** New coverage validates free-only endpoints/model IDs, required keys, zero-price payloads, native Authorization separation, credit/quota/unavailable errors without raw response leaks, actual Qt preset restoration/switching, voice separation and cloud-preview Cancel with a network-denying mock. JavaScript syntax checks, Python compilation and web build passed. Native renderer, student and synthetic voice checks passed on Linux offscreen/software rendering: `qa/linux-openrouter-{native,student,voice}.json`.

Actual OpenRouter settings were rendered and visually inspected without a real API key. Provider documentation and the public model catalog were read; the catalog listed `openrouter/free` with zero prompt/completion prices. No live model/account request or real tutoring evaluation was performed. Windows/live-account checks remain pending. A GitHub source-check workflow is included; local verification is distinct from its eventual GitHub result.

## Readable tutor replies — 2026-11-16

Replaced the plaintext transcript with a native QTextBrowser. Assistant Markdown now renders as headings, lists, emphasis, tables and code; delimited LaTeX is converted to readable Unicode/text with grouped fractions, powers, roots and common symbols. Boxed answers and display-size fraction variants are handled without showing their commands. Unknown notation is retained, and this is not a full TeX typesetter. Currency and literal code retain their dollar signs. Speech uses the same cleaned presentation text. Original user input, provider replies, conversation history and cloud previews remain exact.

**62 Python tests and 11 avatar tests passed.** New coverage includes multiple math delimiter styles, nested/grouped fractions, exponents, currency, literal code, unknown/long notation, inert HTML/images/URLs, actual native transcript display, original history/context, speech cleanup and New chat. Syntax/build checks and Python compilation passed. Native renderer, student and synthetic voice checks passed on Linux offscreen/software rendering: `qa/linux-formatting-{native,student,voice}.json`.

An actual native Mainframe render was visually inspected using an explicitly labeled local formatting example, not a generated model response. Mistune and pylatexenc are pinned dependencies and their license notices are bundled. The transcript has no JavaScript and denies resource loading/navigation. No live provider or voice hardware was used for these checks; Windows glyph/DPI and real TTS pronunciation checks remain pending.

## Typeset mathematical notation and open-eyed idle — 2026-11-16

Supported equations now use offline MathText rendering into bounded in-memory images with raised powers, display-sized stacked fractions, radicals, sums and mathematical glyphs. Simple unmarked powers such as `x^2` and `x^(n+1)` are recognized outside code. Original history/provider payloads remain raw. Alternative text, copying and speech retain readable notation. Images are session-only; New chat drops both the asset store and document image resources. Unsupported notation, renderer failures and oversized images use the existing readable fallback. Matplotlib and its bundled-font notices are included; frozen-backend configuration is limited to Agg. No TeX process or external asset fetch is added.

The unattended resting state no longer applies 65 percent lid closure or downward gaze. Natural short blinks, quiet resting motion, pause behavior and all anatomy/contact constraints remain.

**67 Python tests and 12 avatar tests passed.** Added coverage exercises actual equation images, fraction dimensions, repeated-expression caching, image-count/extent/byte boundaries, unknown or external TeX refusal, plain-power recognition, native equation alternative text, emoji-aware copying, external-resource denial and New chat cleanup. A renderer/font-cache failure falls back without breaking the reply. The actual-GLB idle simulation verifies two additional minutes of inactivity with open eyes in more than 90 percent of frames and no sustained blink. JavaScript syntax, Python compilation and web build passed.

Native student, synthetic voice and avatar integration passed on Linux offscreen/software rendering (`qa/linux-typeset-{student,voice,native}.json`). A separate actual native idle run passed after 80.36 animation seconds / 82.94 elapsed seconds with resting state, zero blink closure and neutral gaze (`qa/linux-openeyes-idle.json`). The native math example and idle avatar were visually inspected; README images show those native renders. These are labeled local examples, not live-model/math-quality or real speech evaluations. Windows DPI, screen-reader behavior, real speech pronunciation and frozen-build verification remain pending in WINDOWS_ACCEPTANCE.md.

## Windows packaging implementation and logo

Added a per-user Inno Setup installer, a Windows x64 standalone-app workflow, seven-size ICO and PNG assets for the selected friendly tilted-head logo, version metadata, runtime notice collection and a frozen-app package-check mode. The workflow checks portable and installed app startup/assets/fonts/math and fixture-only provider/voice behavior, then verifies uninstall preserves a disposable untracked note. Artifacts remain private and unsigned.

Local verification uses Linux/source mode; the prepackage report has `frozen=false` and must not be described as a built EXE. Windows executable/installer results will come from the Windows workflow. The Linux source-check workflow was corrected to install `libpulse0`, which its earlier QtTextToSpeech import required. Real Windows 11 desktop acceptance, live providers/audio and signing remain separate gates.

The first Windows packaging attempt stopped at source verification because Git’s Windows checkout converted text to CRLF. Added repository-level canonical LF attributes so the exact manifest/notice bytes survive cross-platform checkouts. No failed build was distributed.

Windows source verification then passed. Two byte-sensitive test fixtures were corrected to write explicit UTF-8 bytes rather than platform-translated text, and the manifest creator now enforces the same exact notice bytes as verification. CRLF snapshot preservation and CRLF notice refusal are explicitly covered. The selected app-logo mark was updated to remove the separate gold dot.

The frozen Windows EXE passed packaged asset/font/math, student and synthetic voice checks. Animation QA timed out before its focus transition; the harness now explicitly resumes motion before animation checks, while normal startup continues to honor OS reduced-motion preferences. A dedicated actual-GLB regression covers reduced-motion startup and explicit resume. Installer generation remains gated on the full frozen sequence passing.

## Verified Windows executable and installer — 2026-11-16

[Windows package run 43980217421](https://github.com/sebasnyc/project-seneca/actions/runs/43980217421) succeeded from commit `21c5028bdea758543bdd898bfb93b9a25e7aa733`. Source integrity, 67 Python tests and 13 actual-GLB JavaScript tests passed. PyInstaller produced the actual Windows x64 app; portable package, student, synthetic voice and native animation modes passed. Inno Setup produced the per-user installer, which was silently installed, tested through its actual installed EXE and uninstalled. A disposable untracked note survived uninstall. Portable and installed reports both confirm `frozen=true`. Reports and build provenance are preserved in `qa/windows-package-verified/`.

The downloaded installer and portable ZIP match their SHA-256 checksums. Their PNG/ICO assets match the selected friendly logo with the separate gold dot removed. The installed Mainframe screenshot was visually inspected for bundled fonts and typeset equations.

This was Windows Server 2022 x64 / Python 3.12.10 / Qt 6.8.3, with software rendering and local labeled protocol/audio/geometry fixtures. Reduced-motion startup was paused; QA explicitly resumed animation. The runner had no tray, so the safe no-tray recovery path passed. Real Windows 11 desktop, mixed DPI, native-window perching, live tutoring, microphones/speech and long-session acceptance remain pending. Both builds are unsigned private prototype candidates; no public release was created.

## Private browser-assisted updater — 0.7.1

Settings and the companion menu now open a scrollable native Updates panel showing the running version. It opens only the fixed private GitHub latest-release page on click; browser login owns authentication. A failed browser launch offers explicit link copying. Quitting to run a downloaded installer requires confirmation and warns about session-only chats/drafts. No background checks, stored GitHub tokens, automatic private-version comparisons or automatic installer execution were added.

Local verification: 68 Python tests, 13 avatar tests, JavaScript syntax and web build passed. Actual native/source package and animation checks passed on Linux/software rendering; the Updates render was inspected and adjusted to prevent clipped instructions. The update test denies app HTTP requests and covers no action on open, fixed browser destination, launch failure, clipboard copying, cancelled quit and confirmed quit. [Windows run 43983689287](https://github.com/sebasnyc/project-seneca/actions/runs/43983689287) passed from commit `230ca57acbb26ffac736a2159d6a450e53dd3da8`, including all source checks and frozen portable/native/student/synthetic-voice tests. The runner installed and checked the actual 0.7.0 EXE, upgraded in place to 0.7.1, checked the new installed EXE/version, verified the pre-existing note, and uninstalled while retaining it. Both portable and installed package reports confirm `frozen=true`. Download checksums, source provenance and packaged dot-free icons were independently verified; the actual installed Updates screenshot was visually inspected. Reports are in `qa/windows-updater-verified/`. This was Windows Server 2022 software rendering, with labeled protocol/audio/geometry fixtures; manual Windows 11, real audio and live-model checks remain pending. The installer and portable ZIP are also distributed through a private GitHub Release, with no public release or automatic publishing workflow.

Private-release publishing is a separate maintainer-dispatched workflow. It verifies the destination is still private, requires a successful Windows-package run and a draft targeting its exact source commit, validates version and both downloaded hashes, then verifies asset names/sizes before publishing. Three additional unit tests cover public/failed/mismatched targets, malformed dispatch input and changed artifact bytes. They passed locally; the 68-test application suite belongs to the already-validated binary commit.

[Private publishing run 43985006408](https://github.com/sebasnyc/project-seneca/actions/runs/43985006408) succeeded. GitHub's latest release is `v0.7.1`, the repository remains private, and all four published assets have the expected sizes and GitHub SHA-256 digests matching the independently verified local files. The updater's fixed latest-release destination is now populated.

## Saved data, taskbar, public updates and owner credit — 0.7.2

Implements the user-authorized persistent Windows profile, taskbar-eligible root window and automatic public-release updater. The complete saved profile is protected by current-user Windows DPAPI; save/backup rotation, failed atomic writes, unknown-schema refusal, actual Qt restore without requests, pending-question recovery, release version/channel/hash bounds, native download redirects/cancel/failure and save-before-install are covered. Local verification: 80 Python tests passed with the real-Windows DPAPI test skipped on Linux; 13 avatar tests, syntax and web build passed. Native package and avatar checks run separately. Windows frozen profile/reinstall/taskbar checks remain pending the new Windows workflow.

The owner states that he is Seneca's artist and holds the art rights. LICENSE.md now includes Seneca-specific copyright/project-credit/artist notices adapted from Capri's notice structure. The standard PolyForm Noncommercial 1.0.0 body was compared and is unchanged; the existing exact owner copyright line remains. Third-party components keep their own notices. No Capri code or artwork was incorporated.

### Verified Windows 0.7.2 distribution

[Windows run 43991951752](https://github.com/sebasnyc/project-seneca/actions/runs/43991951752), commit `f051ff2f51d67fd4a56da9d8c3164bbcdcdcdfdd`, passed source integrity, all 80 Python tests (including real Windows DPAPI), all 13 avatar tests, build freshness and actual frozen portable/native/student/synthetic-voice checks. The qwindows check inspected the actual HWND exclusion bit and stable process AppUserModelID. Installer QA upgraded 0.7.1 → 0.7.2, seeded a real DPAPI profile, restored key/chat/draft/mode/focus/companion state in separate EXE launches, reinstalled the candidate without changing saved profile bytes and restored again. Uninstall retained both the untracked note and protected profile.

[Public publishing run 43992977447](https://github.com/sebasnyc/project-seneca-downloads/actions/runs/43992977447) and [private mirror run 43993189792](https://github.com/sebasnyc/project-seneca/actions/runs/43993189792) succeeded. Both latest releases are v0.7.2 with identical four-asset SHA-256 digests; the source remains private and the downloads repo is public. The outer build archive hash, inner installer/ZIP hashes, provenance, packaged owner notices and dot-free icon bytes were independently checked. The installed Windows Updates render was visually inspected.

[Real public updater run 43993219847](https://github.com/sebasnyc/project-seneca/actions/runs/43993219847) passed in the actual frozen EXE: an explicit older-version comparison fixture checked live public metadata, followed only allowed HTTPS hosts, downloaded 147,812,769 real installer bytes and matched SHA-256 `b5906d37ebacd29c2928f7472a1f9f4010abf1c3d97194df1a377dae860fd35e`. It used no user profile, API key or tutor and did not execute an installer. Installer launch/idle/busy/save-failure boundaries are separately covered with a mocked launcher, and Inno replacement/uninstall are actual Windows tests. Full interactive automatic install/restart, Windows 11 pinning/DPI/perching, hardware speech and live tutoring remain acceptance items. Reports/provenance are in `qa/windows-persistence-public-updater/`.

## 0.8.0 combined student update — local validation

100 Python tests pass locally (one Windows-only DPAPI test skipped), along with 13 avatar tests, JavaScript syntax/build and Python compilation. Linux checks cover named-chat migration, connection controls and key removal from both protected-file fixtures, source extraction/review/cancellation, topic activities/XP, plans/practice, Fish protocol/error/cancellation/output-selection fixtures, held-mic ownership and installed-only startup policy. The workspace integration uses actual native windows, a real avatar click through WebChannel, the actual spawned document reader, local SHA-256, reviewed cloud/Fish cancellation, and profile restoration. It denies all provider POSTs and uses no real audio devices. Source screenshots and the report are under `qa/linux-workspace-flow*`. Windows frozen/migration/installer results are pending the new workflow. Live Fish/transcription/speech, live tutoring quality and hands-on Windows 11 acceptance remain separate checks.

The first Windows 0.8 run built the EXE and passed package/student checks, then the synthetic voice harness stopped on an outdated direct `.engine` assertion after SpeechRouter was introduced. Updated the harness to inspect the native backend; its full synthetic capture/permission/transcription/cancel/speech sequence passes locally (`qa/linux-workspace-voice.json`). Rebuilding and all Windows checks are required before release.

A 650×500 native layout check exposed clipped workspace controls. Added scrollable tab content and a native regression that resizes the real workspace, scrolls to topic controls, then returns to the normal layout. The updated workspace integration passes locally, as does native avatar QA (`qa/linux-workspace-native.json`). Windows packaging must include this final layout correction.
