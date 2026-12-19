# KINETIC MUSIC: PENDULUM — CODEX MASTER EXECUTION PROMPT
## PHASE 02B — REAL MP4 EXPORT 9:16 · OFFLINE OPENGL + SYNCHRONIZED AAC AUDIO

**WORKSPACE:** `D:\PROJECT\KINETIC_PENDULUM`  
**OWNER AUTHORIZATION:** Implement **PHASE 02B only**, after accepted PHASE 02A.  
**PRODUCT:** Kinetic Music: Pendulum (native Android Kotlin, Jetpack Compose).  
**MILESTONE:** Working alpha toward **25 November 2026**; prioritize real functioning user-facing MP4 output over speculative polish.  
**GIT:** Do **not** initialize, commit, push, clean, reset, or delete owner work.  
**OUTPUT:** Actual Android source changes + installable debug APK + documented evidence + **changed-files-only DELTA ZIP**.  
**STOP:** After 02B. Owner UAT must remain PENDING until the owner personally tests.

> **OWNER STATUS / ACCEPTED BASELINE**  
> PHASE 02A WAV Export has **6/6 OWNER UAT PASS**: durations 15/30/60/120, loading/result Lottie, Cancel/Retry, Play/Open/Share, chosen-location save, and non-destructive Composer/My Creations. Treat 02A as accepted and protect it from regressions. PHASE 01A-R3R1 core has 19 genuine animation geometries, 19 built-in templates, 20 synthetic instrument models, eight color palettes and persistent compositions; these remain mandatory and must not regress. The visual owner review of all 19 modes is not retroactively claimed completed. PHASE 02B implements **exported MP4 video**, not WAV again.

---

## 1 — FIRST: READ THE REAL WORKSPACE, NOT A SIMPLIFIED ASSUMPTION

Inspect current files and respect their actual paths/API signatures:

- `AGENTS.md`, project README, current authority/SRD/system architecture, existing approved R4 Hyper Magenta design and latest owner-approved 01A/02A reports.
- `docs/reports/phase_01a_r3r1/` (especially geometry, instrument/palette catalog, preserved schema and native QA evidence).
- `docs/reports/phase_02a/01_PHASE_02A_WAV_EXPORT_IMPLEMENTATION_REPORT.md`.
- `docs/reports/phase_02a/02_OFFLINE_AUDIO_RENDER_AND_WAV_FORMAT_ADR.md`.
- `docs/reports/phase_02a/03_STORAGE_LIFECYCLE_AND_CANCELLATION.md`.
- `docs/reports/phase_02a/06_NEXT_PHASE_MP4_HANDOFF.md` **(explicit handoff for this phase)**.
- `music/src/main/kotlin/com/kineticmusic/pendulum/music/Music.kt` (`Composition`, `PhaseSnapshot`, `TempoPolicy`, `PcmSynth`).
- `music/src/main/kotlin/com/kineticmusic/pendulum/music/KineticCatalog.kt` (`AnimationPattern`, `PatternGeometry`, `ColorPalette`, `TemplateCatalog`).
- `music/src/main/kotlin/com/kineticmusic/pendulum/music/OfflineWavRenderer.kt` (`OfflinePcmRenderer`, `ExportGate`, `RenderCancellation`).
- `app/src/main/java/com/kineticmusic/pendulum/gl/PendulumSurface.kt` (live OpenGL geometry/glow renderer).
- `app/src/main/java/com/kineticmusic/pendulum/audio/WavExportController.kt` (existing MediaStore, SAF, lifecycle, journal, gate contract).
- `app/src/main/java/com/kineticmusic/pendulum/ui/AudioExportFlow.kt`, `ExportPremiumComponents.kt`, `ExportMotionHero.kt`, `PendulumApp.kt`, `PendulumViewModel.kt`, `PremiumComponents.kt`, and application/activity singletons.
- Current `app/build.gradle.kts`, `AndroidManifest.xml`, locale resource catalogs, POCO runner and exact 02A handover APK/DELTA.

**Do not invent class names, file locations, or additional modules if the existing implementation already provides the required behavior.** Record pre-change baseline inventory (path/size/SHA-256), Git state, and scope. Preserve existing app ID, debug signature, sdk/toolchain, saved data and owner references. If 02A source and actual workspace differ from the handoff, document the discrepancy before implementation; do not silently overwrite it.

---

## 2 — NON-NEGOTIABLE PRODUCT OUTCOME

The user can open any template or custom Composer (including unsaved edits), tap **Export → Video (MP4)**, configure portrait export, render a REAL MP4 offline, view progress, cancel/retry, and then **Play/Open, Share, Done, Export another**. The produced MP4 must contain **both moving visual pendulums and musical audio** in one valid Android-playable container.

Mandatory flow:

`Composer → Export → Choose Audio WAV or Video MP4 → MP4 setup (duration, quality, filename) → Render progress / Cancel → MP4 Saved → Play/Open / Share / Done`.

It is acceptable to integrate Audio/Video as a coherent segmented export choice within one premium Export screen; do **not** silently replace or remove the accepted WAV screen, actions, or artifacts. Existing audio export must remain discoverable, fully usable and byte-for-byte deterministic for the same input.

**Zero tolerance for substitutes:** no static slideshow, thumbnail-only output, screen capture, MediaProjection, microphone capture, camera capture, GL on-screen window recording, HTML/WebView video, fake success screen, silent MP4, or MP4 without genuinely animated frames. No FFmpeg requirement or paid/cloud backend. Native Kotlin Android APIs are preferred.

---

## 3 — LOCKED MP4 OUTPUT PROFILE / COMPATIBILITY

### Required baseline profile (P0)

- **Portrait 9:16 — exactly 720 × 1280 pixels** in the encoded video; upright video on ordinary players.
- **30 fps constant-frame-rate intent**, explicitly timestamped (no wall-clock sampling). For D seconds render `D × 30` frames, with `frameIndex = 0..(D×30−1)` and frame presentation `frameIndex × 1_000_000 / 30` microseconds or equivalent nanosecond precision.
- **Video:** AVC / H.264 (`video/avc`) using Android `MediaCodec` encoder with `COLOR_FormatSurface` input and a supported bitrate/bitrate-mode; target approximately 2.5–5 Mb/s subject to capability and chosen quality. Use `MediaCodecList` capability checks and document actual encoder/name/rate/profile; do not claim fixed performance across devices.
- **Audio:** AAC-LC (`audio/mp4a-latm` encoder input configured with AAC LC profile), 48,000 Hz, two channels, recommended ~160–192 kb/s (device capability permitting), encoded from the **same PCM renderer as 02A**. Two identical channels remain acceptable because R3R1 synth is dual-mono; do not invent stereo spatialization.
- **Container:** MPEG-4 `.mp4` with **one video track and one audio track**, `MediaMuxer`. No WAV RIFF header or raw PCM chunks inserted into MP4.
- **Duration:** same supported 02A options **15 / 30 / 60 / 120 seconds**. Validated product result matches selected duration, with last-frame cadence/AAC end padding considered. Explicitly report measured duration and acceptable codec packetization tolerance; do not assert mathematically exact duration without verifying metadata.
- **Frame 0** corresponds to **audio sample frame 0** of the same composition snapshot. Audio time = `sampleIndex * 1_000_000 / 48_000` microseconds. GL visual time = video frame index / 30, **not** device uptime/AudioTrack playback head.
- Actual rendered canvas fills the entire portrait 9:16 frame with **true black** and color/glow/pattern from the selected composition. Use safe margins and cinematic framing; no stretched 16:9 video, black letterboxing due to incorrect orientation or cropped pattern extrema.

### Optional enhanced quality (P1, only after baseline works)

Add 1080 × 1920 @ 30 fps if codec and practical encoder throughput support it; expose as **available only if supported**. Never silently write 720p while labeling the output 1080p. No mandatory 60 fps, HEVC, variable frame rate, 4K, video effects, or filters in this phase. Focus on reliable 720p first. Export quality label must reflect actual encoded width, height, fps, codec and bitrate.

Android reference APIs to consult for exact behavior:
- https://developer.android.com/reference/android/media/MediaCodec
- https://developer.android.com/reference/android/media/MediaMuxer
- https://developer.android.com/reference/android/media/MediaFormat
- https://developer.android.com/media/platform/supported-formats
- Android EGL `EGL14`, `EGLExt.eglPresentationTimeANDROID`, `eglSwapBuffers` and proper recordable EGL configuration.

---

## 4 — ACTUAL OFFLINE VIDEO ENGINE, SHARED GEOMETRY

Implement a real **offscreen EGL/OpenGL ES rendering pipeline** feeding a `MediaCodec` video encoder input `Surface`:

1. Configure the H.264 encoder, create its input surface, build EGL display/context/window surface using a supported recordable EGL config, and manage current GL context correctly.
2. Render each requested frame at its deterministic target timestamp derived from frame index. Use GLES drawing and `EGLExt.eglPresentationTimeANDROID` before swap; drive the encoder and drain its output without deadlock or uncontrolled memory growth.
3. Make GL export use the same `PatternGeometry.position(...)`, `PatternGeometry.anchor(...)`, `AnimationPattern`, `ColorPalette`, and intensity as the live player. Prefer extracting a reusable renderer/scene component from the existing `PendulumSurface.kt`, or an explicit shared drawing contract if live EGL ownership prevents direct sharing. **Do not duplicate the 19 geometry formulas, create a second catalogue, or use screenshots.**
4. Visual phases must derive from `PhaseSnapshot(composition).phase(ballIndex, tNanos)` or the correctly documented equivalent initial phase policy, consistent with the existing music scheduler. On-screen `AudioEngine` must not drive offline frame time.
5. Preserve 19 distinct visual patterns and eight palette choices in MP4, including glow intensity, rod/trail and ball appearance where applicable. Respect `hasRod()` pattern semantics. Color palette is not an audio parameter.
6. Keep exported visual motion cinematic, readable, visually premium, and consistent with the **approved R3/R3R1 Composer appearance**. Pattern must remain in view at extreme 2 and 12 balls. Preserve negative space, no text overlap.
7. If enabling optional overlay such as title or original branded visual motif, it must be **actual rendered pixels**, legible, localized as appropriate, independently togglable and **OFF by default**. Do not bake competitor names or licensed material into the video.
8. `Surface`/EGL/GL resources are created and released on the proper worker/context thread; cleanly handle configure/start/stop/signal EOS/drain/release, shader failures, surface recreation and codec exceptions. No GPU resource leak or OOM during 120-second export.
9. Output must be based on **frame index and immutable snapshot**, not real-time GL animation from a potentially paused on-screen player. The output should be reproducible visually for the same composition/profile, subject to nondeterministic codec bitstreams.

For offscreen renderer QA, verify frames at `t=0`, a middle time and the last time are meaningfully different for moving patterns. At least the four starter patterns **Pendulum, Flower, Wave, Orbit** must be visibly different in exported MP4; at least one complex additional pattern (e.g., Spiral, Heart, Infinity or Helix Bloom) must be verified as well.

---

## 5 — REAL OFFLINE AUDIO → AAC, SAME SYNTH AS WAV

Reuse `OfflinePcmRenderer` and `PcmSynth` from **PHASE 02A**; do not reimplement the 20 programs or create a second event timeline.

- Snapshot `Composition` once at export confirmation, **including unsaved Composer edits**.
- Generate blocks of PCM16 48 kHz stereo from the existing renderer and stream/copy bounded chunks into a separate AAC encoder's input buffers. **Do not forward 44-byte WAV header.**
- Derive AAC input buffer timestamps from the **first sample frame index** of each queued buffer, not wall clock, buffer count multiplied by assumed size, or UI timer.
- Handle `INFO_OUTPUT_FORMAT_CHANGED` to obtain actual `MediaFormat` with Codec Specific Data; register both tracks and start `MediaMuxer` only after both encoder output formats are known. Respect codec config buffers and output EOS; do not send ADTS header into MP4.
- Handle AAC encoder delay/priming, partial frames and end-of-stream honestly. Ensure one export has no missing first audio, no duplicated music phrases, no unexpected silence at end, no audio from previous edit, no speed/pitch change, and no audible pops. Existing 200 ms end fade should remain **inside** selected duration.
- Interleave/drain encoded audio and video in bounded buffers; avoid holding 120 seconds of raw PCM, bitmaps, or encoded media in RAM. Keep timestamps nonnegative and monotonic per track; allow normal encoder output ordering and use `MediaCodec.BufferInfo.presentationTimeUs` correctly.
- Include **all 20 instrument programs** as possible composition values. Representative exported audio tests must include at least Piano, Music Box, Kalimba, Warm Glass and one of Guitar/Koto/Flute/Tabla.
- MP4 AAC audio loudness must not depend on the Android **media volume slider**; playback volume naturally does. Do not ask for or change system volume; do not normalize unpredictably or clip at master 100.
- `masterVolume=0` exports intentionally silent AAC track, not a missing audio track; with nonzero volume audio must be non-silent. Document testing of both.

**Important synchronization rule:** the audio and video are independently rendered against the same origin (`t=0`) and duration; any UI pause/background of live playback must not perturb rendered timestamps. Verify drift near start, middle and end. For motion crossing comparison, derive expected scene event phase from the shared `PhaseSnapshot` / selected `Composition`; do not compare by eyeballing waveform alone.

---

## 6 — SHARED EXPORT COORDINATION AND USER DATA SAFETY

PHASE 02A currently owns an app-level `WavExportController`, and its `ExportGate` lives inside the controller. **Refactor carefully so WAV and MP4 share one logical application-wide export gate, with no automatic queue**. There must never be simultaneous WAV + MP4 jobs. Avoid breaking the existing WAV controller's cancellation and result StateFlow.

Contract:

- Immutable snapshot is held for each export; changing Composer after confirmation must not alter output.
- Foreground-only export policy consistent with accepted 02A: live playback pauses at its current position before export, does not start automatically afterward; rotation may retain the same job; backgrounding cancels with a clear message. For potentially long MP4 jobs, do not claim background support, notification service, or completion after app closes unless genuinely implemented and separately authorized.
- One global export active at a time; explicitly disable other export actions while active and explain the reason. No queue, no implicit replacement of currently rendering job.
- Progress is **real**: report encoded/processed frame counts (video frames and audio frames) and actual muxing/finalization stages. Do not animate percentage independent of renderer. UI may show weighted combined progress but cannot display 100% until verify + successful publication; no fake “complete” after only video frames.
- `Cancel` stops both encoders, closes/relinquishes EGL surfaces/context, releases muxer, and removes only the new incomplete artifact associated with that request. Cancel/Save race is defined (committed success wins only after verification; no deleting a published file due to a late Cancel).
- Use **MediaStore.Video.Media**, `RELATIVE_PATH = Movies/Kinetic Music/`, `MIME_TYPE=video/mp4`, and `IS_PENDING=1` for newly created destination. Use a seekable **ParcelFileDescriptor** opened via ContentResolver for the MP4 muxer. Android MediaMuxer generally requires a seekable file descriptor; if the provider doesn't support it, fail safely rather than corrupt/claim success. Default MediaStore is P0.
- Use durable journal of **only URI(s) created by the app/request** for process-death cleanup, with owner verification and pending-state checks. Clean up stale `IS_PENDING=1` MP4 entries on next launch; preserve published files and previously exported WAV.
- Never delete arbitrary user files, saved creations, other app exports or unrelated MediaStore rows.
- If a custom location via `ACTION_CREATE_DOCUMENT` / SAF is implemented, handle forward-only/nonseekable provider limits accurately. It is **optional P1** for 02B; do not block a working default MediaStore export. Do not claim universal SAF success if MediaMuxer cannot seek the descriptor.
- No broad storage, camera, microphone, MediaProjection, Internet, billing or background service permissions for this phase.
- No Room schema/destructive migration, no implicit Save of an unsaved draft, no change to WAV file behavior.
- Filename sanitization and unique collision-safe `.mp4` naming must be implemented; an exported title should not rename or overwrite an existing composition.

---

## 7 — NATIVE PREMIUM UI / UX (FULL FLOW)

Keep **Hyper Magenta Drive** palette: `#000000` true-black shell, `#FF2BB5` magenta, `#19F1FF` cyan, `#8854FF` violet, optional subtle `#FFCF58`. Reuse approved shared cards, typography, header, buttons, and 02A premium Lottie loading/result components where appropriate. MP4 artwork can reuse approved original art; **do not produce new AI-generated art as an excuse to delay working video**. Only create a new Lottie/illustration if it materially fills a specific missing screen state, with original first-party provenance and actual runtime use.

Mandatory screens/states:

**Export chooser / setup**
- WAV and MP4 discoverable as real choices; WAV journey unchanged.
- MP4 profile label: `Portrait • 9:16 • 720×1280 • 30 fps` (exact actual output), selected duration 15/30/60/120 seconds, safe editable filename, estimated file size labelled as **estimate** (not promised actual), audio included clearly.
- Optional 1080p only when verified supported; disabled with clear explanation otherwise.
- User can export directly from any of the 19 bundled templates and user creations, including an unsaved edited composition.

**Rendering**
- Theme-consistent progress display showing actual percent, elapsed/encoded frames if useful, clearly indicated stage `Rendering video / Encoding audio / Finalizing / Saving` and active Cancel.
- Use cached original artwork/Lottie for visual feedback only; never conflate animation playhead with actual export progress.

**Success**
- Prominent clear `MP4 SAVED` and original product artwork, actual file name, actual resolution, fps, container, approximate final size, duration, saved location.
- Working **Play / Open Video** via external video viewer intent, **Share** via Android sharesheet and proper `content://` grants, `Done`, and optional `Export another`.
- No fake media preview: only show thumbnail/video preview if it comes from actual encoded MP4.

**Error/Cancelled**
- Meaningful localized messages, retry without losing selected settings, cancellation without leaving playable-looking broken outputs. Missing encoder/capability should produce a real in-app error, not a crash.

All UI text must be localized in English + seven existing draft locales (translations marked `UNVERIFIED_TRANSLATION`), with 360dp/393dp and 1.0×/1.3× font-scale layout checks. Preserve Compose navigation state and Safe Areas/insets, no input controls hidden under the keyboard or navigation bar. Existing 02A WAV UX states remain accessible and unchanged.

---

## 8 — IMPLEMENTATION ORDER (NO RESEARCH-ONLY PHASE)

1. Preserve baseline, read actual code and ADRs, check available encoders on the working POCO AVD, choose supported P0 format and resource strategy.
2. Implement **minimal complete real 3-second development render path** using EGL→AVC + reused OfflinePcmRenderer→AAC→MediaMuxer; validate with MediaExtractor/MediaMetadataRetriever. Development-only duration must not be a user-facing option.
3. Extract/reuse shared pattern/color rendering from the live GL path without changing its existing visual timing or playback; ensure frame-index deterministic offscreen 9:16 scene.
4. Implement 15/30/60/120 seconds, bounded encoding/draining, one shared WAV/MP4 gate, cancellation, pending MediaStore cleanup and lifecycle.
5. Implement native premium MP4 setup/loading/result UI and integration from Composer while preserving WAV actions.
6. Validate 19 patterns with representative videos, audio from multiple instruments, saved/unsaved composition, all palette settings and repeated export.
7. Fix actual failures; build APK; package changed-only DELTA; prepare truthful report and owner UAT checklist; STOP.

Avoid sweeping refactors, new architecture layers, custom build toolchains, and irrelevant feature implementations. Do not start Songs Library, camera, AdMob, or release here.

---

## 9 — VALIDATION / ACTUAL EVIDENCE (REQUIRED)

### JVM / native integration

- Run existing 20+ music JVM checks and all new focused tests; do not remove or weaken accepted tests.
- Verify deterministic frame timestamps and sample timestamps, 9:16 orientation, exact expected frame counts, immutable snapshot, gate rejection, cancel/success races, and safe cleanup.
- Build with actual Gradle wrapper and report full executed commands, exit codes, lint warnings/errors, instrumented test results where executed.
- On emulator, generate at least **one complete real 15-second 720×1280 MP4** with music, H.264 video and AAC audio, installed directly from the delivered debug APK.
- Generate 15- and 30-second exports on at least two **different animation patterns** (including Flower/Wave/Orbit) and **different instruments**; confirm native playback and/or Android MediaExtractor tracks. If full120s cannot be run, report NOT RUN and reasons rather than implying all durations tested.
- Verify 19 distinct patterns are selectable and map to the shared export renderer. Provide at least **five representative real video frames or short MP4 evidence** from distinct patterns (Pendulum, Flower, Wave, Orbit + one complex pattern). Static preview thumbnails alone are not enough.
- Verify exported palette/glow reflects the selected configuration with representative RGB sampling or frame evidence.
- Confirm one audio/video MP4 has no audio-track omission, no silent output at nonzero master, and no corrupted finalization. Use `MediaExtractor`, `MediaMetadataRetriever`, or independent host `ffprobe` if actually available. Report actual codec MIME, width, height, track counts, duration, average/first/last timestamps, frame count or an appropriate independently justified measurement.
- Inspect audio sync near **beginning, middle, and end** against the expected crossing/phase timing; define measurable tolerance and capture result, not merely “looked synced.” Account for AAC priming/encoder packetization.
- Test WAV export again after shared-gate refactor: one full WAV from same composition, valid file, Play/Share and no changed bytes for same immutable snapshot; verify `Cancel`/Retry remains functional. No WAV/MP4 concurrency.
- Test `Cancel` while encoding and in finalize/retry, no published broken files; orientation/recreation, Home/background cancellation, process restart pending recovery if feasible and **preserved existing saved creations**. Never wipe POCO AVD or Room DataStore to simplify QA.
- At 360dp/393dp with font 1.0×/1.3× check setup, progress, Cancel, Success and long filenames. Actual native screenshots requested.
- Check Android API29+ compatibility based on minSdk; if no legacy AVD, report NOT RUN instead of claiming a matrix.
- Review short run stability, codec buffer backpressure, cancellation responsiveness, thread safety, release on codec failure and device memory. Do not claim universal thermal/long-term performance from emulator-only tests.

### Independent validation artifact

Create a machine-readable `MP4_VALIDATION.json` with actual measured fields (e.g. file identifier, SHA-256, bytes, codec names, width/height, video fps from timestamps, track count, audio sampling, duration, first/last PTS, AV offset/drift metric, resource cleanup status), and a concise human explanation of methods/limitations.

Do not fake output, measurements, emulator actions or completed QA. If device codecs cannot complete an MP4, mark overall **PARTIAL** or **FAIL** even if code compiles. Real MP4 + actual AAC+AVC mux is a P0 gate.

---

## 10 — REQUIRED DOCUMENTATION & OWNER HANDOVER

Create under `docs/reports/phase_02b/`:

1. `01_PHASE_02B_MP4_EXPORT_IMPLEMENTATION_REPORT.md` — scope, completed, incomplete, versions, user flow, honest outcome.
2. `02_EGL_AVC_AAC_MUXER_ARCHITECTURE_ADR.md` — offscreen EGL, shared pattern renderer, timescale/PTS, codec constraints, buffers/EOS, A/V sync.
3. `03_VIDEO_STORAGE_LIFECYCLE_AND_CANCEL.md` — MediaStore pending/journal cleanup, gate coordination with WAV, rotation/background/OS death, edge-case policy.
4. `04_BUILD_TEST_NATIVE_MP4_EVIDENCE.md` — actual command logs and measured native results, no unexecuted checks labelled PASS.
5. `05_OWNER_POCO_UAT_CHECKLIST_ID.md` — concise Indonesian step-by-step UAT; use current `POCO_F5_PRO`, preserve owner data; explicitly inspect 15/30/60/120, multiple patterns/palettes/instruments, Play/Share, cancel, WAV regression.
6. `06_NEXT_PHASE_GATE_AND_OPEN_ITEMS.md` — continued mandatory backlog: Songs Library, Hand Music Camera, Face Music Camera, AdMob, Lottie polish, localization/legal, accessibility and release; unfinished R3R1 full owner visual review stays open.
7. `DELTA_MANIFEST.csv` — path, ADD/MODIFY/DELETE, bytes, SHA-256 and rationale.
8. `evidence/MP4_VALIDATION.json`, representative real video files or short native screen recordings/screenshots, actual sample metadata, instrumentation evidence and logs as appropriate.

Handover paths:

- APK: `D:\PROJECT\KINETIC_PENDULUM\handover\phase_02b\Kinetic_Music_Pendulum_02B_MP4_Export_debug.apk`.
- DELTA: `D:\PROJECT\KINETIC_PENDULUM\handover\phase_02b\PHASE_02B_MP4_EXPORT_DELTA.zip`.
- Standalone closed container SHA/size: `handover\phase_02b\DELIVERY_INTEGRITY.json` (not recursively inside itself).

Requirements:

- Produce actual build APK, confirm bytes, SHA-256 and correct existing debug application ID/certificate.
- **Only changed/new first-party files** in the DELTA, with preserved relative paths. Do not include compiled APK, build/.gradle/.idea/caches, original competitor media/APKS/OGG, private emulator DBs, credentials/signing materials, unchanged historic documents/assets, or the ZIP itself. Small first-party QA MP4 clips are allowed only if essential for reproducibility; avoid needlessly packaging many huge 120-second samples. Large evidence files may be delivered separately with manifest references and exact hashes.
- Verify ZIP CRC, no unsafe/duplicate paths, exact manifest membership and per-file SHA/size; compare protected baseline hashes. If unrelated owner changes arise during phase, preserve/report them and exclude them from the Codex phase delta.
- Use authentic logs of test/build commands. If unable to produce accepted P0 MP4 on device, report PARTIAL/FAIL and explain technical blocker; do not fabricate or silently switch to WAV.

---

## 11 — PHASE ACCEPTANCE / STOP RULES

### Technical PASS only if ALL mandatory P0 items truly hold

1. Installed native Kotlin APK provides both **WAV (preserved)** and **MP4 (new)** real exports.
2. MP4 at **720×1280, 30fps**, genuine moving GL scene matching selected **19-pattern catalogue**, and AAC-LC audio from existing 20-program synth.
3. Actual file has H.264+AAC tracks, is independently decoded/opened, and audio/video sync is checked with measured evidence.
4. All duration options exist; at least one full native 15s MP4 and at least one additional distinct-pattern export actually executed; unsupported/unrun permutations explicitly documented.
5. Exported pattern/palette/instrument/current unsaved parameter values match frozen Composition; no Room or data loss.
6. Real progress, cancel/retry, error/success, MediaStore publication, Play/Open/Share work.
7. WAV 02A path still works and both formats respect shared global one-at-a-time export gate.
8. Actual Gradle assembleDebug + tests + lint complete successfully; deliver APK + validated DELTA + comprehensive reports.

If these are not met, report **PARTIAL** or **FAIL** with specific missing acceptance items. No autonomous “owner accepted” claim. Manual listening, visual quality, device thermals, export behavior, and owner satisfaction remain **OWNER UAT PENDING** until the owner checks.

**NO GIT INIT / COMMIT / PUSH. NO PHASE 02C/03 AUTOMATIC START.**

### FINAL CODEX RESPONSE (ONLY AFTER WORK COMPLETES)

`PHASE 02B — TECHNICAL PASS / PARTIAL / FAIL · OWNER UAT PENDING`

Provide concise: features delivered; engine/codec/PTS design; tested MP4 codec/duration/resolution/evidence; sync measurements and limits; WAV regression; actual build/tests; APK bytes/SHA; DELTA bytes/SHA; changed-file count, owner-data preservation and Git state; docs/checklist path; remaining limitations; **STOP**.

**BEGIN PHASE 02B IMPLEMENTATION NOW.**
