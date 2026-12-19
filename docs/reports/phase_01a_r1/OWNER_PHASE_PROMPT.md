# CODEX MASTER EXECUTION PROMPT — PHASE 01A-R1
## Kinetic Music: Pendulum — Native Android MVP Vertical Slice

**WORKSPACE:** `D:\PROJECT\KINETIC_PENDULUM`  
**EXECUTOR:** Codex inside VS Code (Windows)  
**OWNER AUTHORIZATION:** Execute **PHASE 01A-R1 only**. This is **production implementation**, not a stand-alone timing experiment or diagnostics phase.  
**SUPERSEDES:** Any prior `CODEX_PHASE_01A_ANDROID_FOUNDATION_MUSIC_CLOCK.md` instruction to build only a technical timing lab. Do **not** run both prompts. Preserve prior design documents and historical prompts as references.  
**DEADLINE CONTEXT:** Two-week alpha milestone, November 25, 2026. Prioritize functioning software and the critical Home → Composer → Play → Save/Reopen journey.

---

## 1. Role, authority, and boundaries

Act as Senior Android Engineer, Audio/Graphics Engineer, UI/UX Implementer, and Quality-focused Tech Lead. **Write actual Kotlin Android code now.** You are authorized to create the Android project, resource files, real domain logic, renderer, audio playback, minimal persistence, reports, and a debug APK within this phase.

The owner has accepted the **PHASE 00B-02R1 Home and onboarding visual direction** for alpha implementation. This changes the previous visual-review gate, **not** unrelated unresolved product assumptions. Onboarding content, backgrounds, and home composition should resemble the approved project-authored captures; adapt responsively for native Android rather than pixel-positioning HTML.

**Locked design:** listing name `Kinetic Music: Pendulum`; foundation `#000000`; Hyper Magenta `#FF2BB5`, laser cyan `#19F1FF`, violet `#8854FF`, limited gold `#FFCF58`; expressive localized glow; rich Home and three onboarding background WebPs; Composer canvas predominantly black, not wallpapered.

**Architecture direction:** Kotlin first-party application source, Jetpack Compose + Material 3, real OpenGL ES pendulum scene, deterministic audio/event scheduling, Room for saved creations, DataStore for settings, offline-first, no backend/AI subscription. XML is allowed for manifests/resources/adaptive icons, not legacy XML UI layouts. Camera/MediaPipe Hand Music, AdMob/UMP, video export, full 19-instrument library and full 15-pattern parity are **out of scope this phase**.

**Safety:** No Git init, commit, reset, clean or push; never overwrite historical docs or competitor references; no copied competitor content, APIs, audio assets or artwork. Never expose secrets or sign a release APK. Do not advance to 01B automatically.

## 2. Preflight — inspect workspace before changes

1. Confirm exactly `D:\PROJECT\KINETIC_PENDULUM`. Inventory files and hashes (at minimum active authority, existing design sources, and production assets). Record Git state as `NO_GIT_REPO` if absent.
2. Read `AGENTS.md`, `README.md`, `docs/authority/*`, active drafts under `docs/drafts/v1_1/`, `design/authority/*`, prior reports from 00B-01, 00B-02, 00B-02R1, including:
   - `docs/reports/phase_00b_02r1/01_PHASE_00B_02R1_REPORT.md`
   - `docs/reports/phase_00b_02r1/03_ASSET_HANDOVER.md`
   - `docs/reports/phase_00b_02r1/05_ANDROID_INTEGRATION_NOTES.md`
   - `design/inventory/PHASE_00B_02R1_PREMIUM_BACKGROUND_REVIEW.html`
   - `design/inventory/PHASE_00B_02R1_CONTACT_SHEET.png`
   - `docs/drafts/v1_1/03_SRD_PRODUCT_REQUIREMENTS_v1.1.md`
   - `docs/drafts/v1_1/06_UI_UX_DESIGN_SYSTEM_AND_SCREENS_v1.1.md`
   - global localization specification if present.
3. Inspect exact existing SVG/WebP filenames and image dimensions. **Do not invent asset paths**. Reuse the actual approved project-authored exports from 00B-01, 00B-02 and 00B-02R1; preserve the editable SVG masters in `design/source`.
4. If old `AGENTS.md` or historical phase gates mention a stopped prior phase, document this explicit newer owner's phase authorization in a new ADR. Do not rewrite original authority documents.
5. Discover available JDK, Android SDK, build-tools, Android emulator/ADB, Gradle cache and network access. Select **verified mutually compatible stable** Gradle/AGP/Kotlin/Compose compiler/Compose BOM versions; pin exact versions and rationale. Android's official compatibility guidance takes precedence over guesses. Use Gradle Kotlin DSL and authentic Gradle Wrapper, never a fake JAR. Choose provisional namespace/applicationId `com.kineticmusic.pendulum` (debug should have `.debug` suffix), document that release applicationId remains OWNER_REVIEW. Provisional minSdk 29 unless documented device/toolchain evidence requires owner review. Do not claim a Play-release targetSdk was approved.

## 3. End-of-phase product: working native vertical slice

Deliver an **installable debug APK** that boots into actual user-facing app UI (not a lab screen). Main critical journey must work:

**First launch → Onboarding (3 screens) → Home → Create → Composer → Play real audible notes + visible synchronized pendulums → Pause/Resume → Edit controls → Save → My Creations → Reopen and play**.

A bundled Template must be selectable and open the same Composer with real parameters. Settings must let the user choose the app language. Offline use is required. All visible tappable actions must do what their labels claim; remove or disable unfinished features with honest copy, **do not create fake interactive placeholders**.

### 3A. Native project and production UI

Use only a few real Gradle modules (for example `:app` and optionally `:core:music`), not 14 empty modules. Favor cohesive feature packages, ViewModels and StateFlow, a single immutable composition model, clear repository interfaces, and scoped coroutines. Avoid adding Hilt solely for decoration; constructor/manual DI is acceptable.

Implement:

1. **Onboarding:** real 3-step flow **Hear motion / Shape sound / Share creation**, step dots, Skip, Continue, Get started, stored completion state. Compose layouts separate labels from imagery. Use the 720px project-authored atmosphere WebPs below transparent foreground assets. Respect safe text zones and 360dp / 393dp / 1.3 font scale. If foreground is opaque and hides glow, select the existing transparent candidate only if consistent with owner preview, document the choice.
2. **Home:** approved brand mark/wordmark, heading **Turn motion into music.**, local Premium Plasma behind hero, functional **Create your melody** CTA, **Templates** and **My creations** illustrated cards. Match approved hierarchy, CTA, spacing, neon focus and black system/nav surfaces. Bottom navigation: only destinations actually implemented in this phase; no fake Songs/Hand Music/Export entry. Home must remain scrollable on small screens.
3. **Composer:** real full-viewport black OpenGL scene + compact control area (bottom sheet / segmented tabs). Start with **Simple** controls (ball count, BPM, tempo delta, key, scale), **Sound** (two explicitly synthetic timbres), **Visual** (one functional luminous pattern and intensity). Include Play/Pause/Resume/Reset, Save and Back. Do not put a fixed massive footer over the visual viewport. Values update engine and UI; not decorative. Set limits with visible labels, sensible defaults, and validation. The on-screen title and current settings must match active immutable composition state. Do not show WAV/MP4 export buttons until implemented in later phase.
4. **Templates:** initially 4 genuinely working built-in composition presets, with original names, configuration and project-authored visual thumbnails or renderer-backed previews. Choosing one opens Composer and works. Clearly distinguish bundled read-only templates from saved user creations.
5. **My Creations:** real Room-backed empty state, list of saved items, reopen, rename and delete with confirmation. Save edits without corrupting previous projects. Store stable IDs, human-readable title, schema version, created/updated timestamps, and the exact playable composition fields. Keep DB off main thread. Distinguish save-new from update-existing; reasonable naming conflict policy.
6. **Settings/Language:** language selector and onboarding replay (optional). No pretend privacy policy, purchases, or ads controls unless functional.
7. **System UI:** black status/navigation bars, correct insets/gesture navigation, touch targets at least 48dp, content descriptions for controls, support 360/393dp and long translated labels. App does not need a light theme for this alpha.

**Runtime asset integration:** source 00B-02R1 families are under `design/export/webp/backgrounds/phase_00b_02r1/`. Prefer 512 Home or 720 variants, and 720 onboarding backgrounds; do not decode multiple 1440×1800 full-size backgrounds simultaneously. Put only assets used by real app into `app/src/main/res/drawable-nodpi` (or documented equivalent) with valid Android names. Render over literal black and layer under separate foreground art and text. Keep Composer free of background WebP. Never copy QA contact sheets or competitor files into runtime resources. No SVG filters incorrectly translated to VectorDrawable.

### 3B. Actual deterministic music engine

Implement a pure Kotlin **immutable `Composition`**, `MusicEvent`, `TempoPolicy`, `EventTimeline` and `Transport` contract separate from Compose/Android. Reuse domain clock semantics across audio and graphics; do not calculate note times from frame count. Use monotonic time (`System.nanoTime`/injected monotonic clock) for transport and integer/sample-compatible timestamps for scheduling; stable tie ordering by event time and ball index. Define a half-open query interval to avoid duplicate/lost crossing events. Pause freezes virtual position, Resume continues, Reset returns to origin. Changing tempo/ball count must have explicit deterministic policy (recommended: reset scheduled future events at a known transport boundary, preserving valid state and no duplicate audio notes).

**Important:** the old candidate `f_i=(BPM/60)*(1+i/X)` is unverified competitor behavior. Document the selected frequency interpretation, note crossing semantics and phase offset in a PROVISIONAL ADR. Never claim exact competitor engine parity. Do not imply visual oscillations create sound without actual event scheduling.

Use at least an eight-ball playable demo default. Support 2–12 balls as a practical UI range (or 1–16 if straightforward); user controls actually change number/frequency/notes. Root key and scale must map to audible pitches, not merely labels. Provide a small well-defined musical scale mapping (e.g. A minor pentatonic) and make selection meaningful.

### 3C. Real audible music (no silent mock)

Implement an initial **real PCM synthesis/mixing pipeline** with Android `AudioTrack` in `MODE_STREAM` (or a documented, equivalent supported realtime Android audio output; do not substitute a beep UI or TTS). Keep audio write/mixing off the main thread and decoupled from visual frame delivery. Use a sensible device-compatible sample rate, deterministic event-to-sample mapping, bounded polyphony, simple anti-click envelope and safe headroom; handle underruns/error returns and AudioTrack release. For speed, use **two original synthesized timbres**, e.g. `Neon Pluck` and `Crystal Bell`, with different audible timbres and an honest UI label. Do not fabricate the 19-instrument library or copy OGG samples from competitor. Respect Android audio focus/volume and pause/stop lifecycle.

**Synchronization:** the renderer and audio events must reference the same virtual transport time and immutable event plan, with reasonable frame latency. The music should be audible on emulator speakers/headphones. Do not schedule notes from the OpenGL render callback.

### 3D. Real OpenGL ES scene

Implement an actual `GLSurfaceView` / EGL-backed OpenGL ES renderer embedded in Compose with `AndroidView` (or similarly real native GL integration), and a clear renderer lifecycle. First production pattern: dark, elegant neon pendulum(s) with colored rods, glowing balls, trajectory/arc and constrained light trails. Colors magenta/cyan/violet. Bloom can be approximated with layered alpha geometry in this initial build; avoid requiring heavy multisample or expensive full-screen blur. Base phase/positions are analytically derived from absolute transport time and the same composition parameters (no independent accumulating animation clock). Preserve aspect ratio, handle surface resize, pause/background and release GL resources; don't allocate textures or bitmaps each frame. Display a non-intrusive loading/error fallback if GL initialization fails and record limitation (no fake successful music scene).

### 3E. Local persistence and localization

Use **Room** for saved compositions and **DataStore** for onboarding completion, language preference and minor settings. Provide stable schema and migration policy; destructive database fallback should not silently delete user creations. App functionality (play/save/templates) must work with Wi-Fi disabled.

Target requested locale roster: `en`, `de-DE`, `fr-FR`, `es-ES`, `ja-JP`, `ko-KR`, `pt-BR`, `zh-Hant`. Externalize every user-visible Compose string (including accessibility labels, plural counts and error messages). Implement working System Default and user-selected locale persistence, with Android 13+ per-app language behavior and a documented support path for older Android versions. Ship English as complete default and provide P1 UI translation candidates for other locales if feasible; flag all unreviewed translations **UNVERIFIED_TRANSLATION** in the report, never claim native speaker approval. Use Android string resources and appropriate BCP-47 resource folder naming; fallback to English for missing strings. Avoid text embedded in images. Locale change must not lose an edited composition.

## 4. Sequence of work — prioritize a usable APK

Implement in this order, completing/building each relevant part before extending scope:

**Step 1 — Foundation:** Gradle wrapper, app module, version catalog if useful, Compose theme, navigation, strings, resource loading and successful launch on black background.

**Step 2 — Native visual:** full Onboarding and Home using approved WebPs, responsive composition and functional navigation; save onboarding completion.

**Step 3 — Composer:** immutable music model, deterministic transport/event scheduling, functional parameters, actual OpenGL scene.

**Step 4 — Sound:** actual synthesized note mixer + AudioTrack integration. Ensure visible pendulum and audible notes share transport.

**Step 5 — Storage:** Room-backed save/reopen, My Creations, four playable Templates; language selector and preferences.

**Step 6 — Finish:** fix build/runtime errors, create APK, report and DELTA ZIP; provide owner UAT actions.

If time/toolchain blocks a later step, **finish and hand over the highest-functioning honest APK** and mark phase **PARTIAL**, detailing exact missing features. Do not swap unfinished features for fake UI or claim PASS. Do not spend the entire phase building test harnesses before coding actual product UI.

## 5. Validation policy — implementation first, no separate test phase

Owner specifically wants implementation rather than a standalone test/spike phase. Therefore **do not create a large test suite or extra diagnostic application**. Nevertheless, these minimum gates are mandatory for a usable handover:

- Run actual `gradlew.bat :app:assembleDebug` (or equivalent) and fix compile/build failures; record toolchain versions, command, final exit code.
- Execute a **small focused JVM verification** of event timestamp ordering / adjacent-window determinism / pause-resume if quick; do not turn this into a separate phase. If skipped for environment reasons, disclose it, not PASS.
- If ADB/emulator is available, install and launch the produced APK, inspect Logcat for startup crashes and capture screenshots of Home, Onboarding, Composer. Mark emulator check `NOT RUN` if unavailable and provide owner UAT commands.
- Basic smoke check: first-run onboarding, create opens Composer, pendulum visibly moves, notes audible, pause stops, save/reopen preserves parameters; report actual PASS/FAIL/NOT RUN individually. Never claim tests that weren't executed.
- Keep resource memory sane; do not ship full-resolution desktop preview bitmaps into Android resources. No runtime network requirement. Do not add unsupported paid services.

Do not perform a separate performance benchmark campaign, export testing, AdMob tests or P2 device testing in this phase.

## 6. Required documentation and owner UAT

Create `docs/reports/phase_01a_r1/` containing:

- `01_PHASE_01A_R1_IMPLEMENTATION_REPORT.md` — accurate scope and technical choices, working vs pending features, changed files, commands/results, blockers.
- `02_ARCHITECTURE_AND_TIMELINE_ADR.md` — module/package mapping; clock/crossing policy; audio sample mapping; GL integration; provisional app ID/SDK decisions.
- `03_BUILD_AND_SMOKE_RESULTS.md` — toolchain, assembleDebug, focused checks, emulator result or NOT RUN, logs/screenshot paths.
- `04_OWNER_EMULATOR_UAT_CHECKLIST.md` — 360/393dp, onboarding, Home, Play/Pause and audible notes, BPM/balls/scale, selected template, save/rename/delete/reopen, offline and language switch, return/back, backgrounding; all owner outcomes PENDING.
- `05_NEXT_PHASE_SCOPE.md` — remaining release-critical features and next incremental Codex phase; no automatic execution.
- `DELTA_MANIFEST.csv` with `path,action,sha256,bytes,reason`.

When emulator available store native screenshots under `docs/reports/phase_01a_r1/evidence/`; otherwise do not invent screenshots. Document actual APK path in report.

## 7. APK and changed-only DELTA ZIP contract

- Provide **real built APK** at `app/build/outputs/apk/debug/app-debug.apk` and optionally copy to `handover/phase_01a_r1/Kinetic_Music_Pendulum_01A_debug.apk` as the user-visible APK artifact. Record file size and SHA-256.
- Create `handover/phase_01a_r1/PHASE_01A_R1_NATIVE_IMPLEMENTATION_DELTA.zip` with only source/resource/Gradle/scripts/docs actually added or modified during this phase, preserving root-relative paths. **Do not include full historical design packs, competitor ZIP, huge caches, `.git`, `.gradle`, build/intermediates, secrets or the APK inside DELTA**; APK is delivered separately.
- Include authentic `gradle/wrapper/gradle-wrapper.jar` (required to build), `gradlew`/`gradlew.bat`, project Gradle config, app source/res, newly introduced project settings, and reports. Include `DELTA_MANIFEST.csv` exactly once but exclude its self-hash row. Do not include ZIP inside itself.
- Verify ZIP CRC, member uniqueness, safe paths, manifest membership, byte counts and SHA-256. Preserve baseline files and report actual ADD/MODIFY/DELETE. Never delete/overwrite previous phase assets or reports without explicit authorization.
- If `local.properties` contains local Android SDK path, **exclude it from DELTA**. No release signing keys/keystores/passwords.
- Git: observe state only; **NO INIT, NO COMMIT, NO PUSH**.

## 8. Acceptance contract

**PASS** only if: an actual Kotlin/Compose debug APK builds successfully; native Home and 3-step onboarding use the accepted R1 atmosphere; Composer has genuine controls, real moving GL pendulums and audible generated music; Save/Reopen works via Room; initial Templates work; baseline settings/language handling works; delivered artifacts verified. Subjective owner UAT remains **PENDING** until owner reports acceptance.

**PARTIAL** if only some items are genuinely working or an environment/toolchain issue blocks completion. Identify precise blocker and the shortest corrective action. **FAIL** if project cannot produce an installable APK or critical files are corrupted.

Stop after the phase. Do **not** start MediaCodec WAV/MP4 export, Ads, Hand Music, Songs library, 19 instruments or 15-pattern parity. They are subsequent authorized phases. Do not silently claim full feature parity or native runtime performance.

## 9. Final Codex response — exact format

`PHASE 01A-R1 — PASS / PARTIAL / FAIL`

1. Functional Android implementation completed (not just project scaffold).
2. Exact Kotlin/Gradle/AGP/Compose/SDK versions and modules.
3. Actual completed screens and actions.
4. Engine/AudioTrack/OpenGL/Room/localization behavior and limitations.
5. Real build command/result and any focused checks/emulator results.
6. Debug APK absolute path, bytes and SHA-256.
7. Full ADD/MODIFY/DELETE summary and protected file status.
8. Report locations and DELTA ZIP absolute path, bytes and SHA-256.
9. Git state and confirmation no commit/push.
10. Owner emulator UAT instructions and currently PENDING items.
11. Known issues, remaining 25 November alpha critical path, proposed next phase.
12. `STOP — await owner review before next Codex phase.`

**BEGIN PHASE 01A-R1 NOW.**
