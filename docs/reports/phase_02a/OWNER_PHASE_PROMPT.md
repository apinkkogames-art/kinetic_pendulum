# KINETIC MUSIC: PENDULUM — CODEX EXECUTION AUTHORITY
## PHASE 02A — REAL OFFLINE WAV EXPORT (NATIVE KOTLIN)

**Workspace:** `D:\PROJECT\KINETIC_PENDULUM`  
**Executor:** Codex in VS Code, Windows  
**Owner authorization:** Execute **PHASE 02A only**. This is a native production implementation phase, not a prototype or research-only phase.  
**Version baseline:** Latest integrated **PHASE 01A-R3R1** (19 animation patterns, 19 preset compositions, 20 modeled instrument programs, eight palettes, premium native UI, Room, DataStore, deterministic music/AudioTrack).  
**Deadline context:** Alpha target 25 November 2026. Prioritize a working and verifiable WAV export without degrading the core experience.

> **IMPORTANT:** Follow the FULL instructions in this file. Do not treat its title, an earlier prompt, or historical stage restrictions as permission to change unrelated features. Do not ask owner to re-explain already documented requirements. No automatic Git init/commit/push.

---

# 1. OBJECTIVE & PRODUCT DEFINITION

Implement **real user-facing WAV Export** from any currently edited/saved Kinetic composition or built-in template. Export must render music **offline from the existing deterministic musical timeline and original instrument synthesis**, not record the microphone, system speaker, emulator sound, or realtime playback. It must create a genuine playable RIFF/WAVE PCM file, saved using Android-supported storage, with a polished export flow. User must be able to **Open/Play**, **Share**, or **Export another** after success.

This phase must NOT implement MP4, capture OpenGL video, Hand Music, Face Music, AdMob, release signing, new instruments, or new animation modes. It **must** preserve all existing R3R1 functionality.

## Required user journey

Composer (new, edited, saved, or built-in template) → **Export** → choose **Audio (WAV)** → review duration/format/file name → **Export WAV** → progress with Cancel → verified success with real output filename, location and duration → **Play / Share / Done**. A secondary **Save to chosen location** route via Android's system document picker is desirable and should be implemented after the default route is solid; never compromise the primary MediaStore flow.

Do not show an enabled MP4 export button until MP4 exists. If an export format choice is shown, mark MP4 **Coming next** as clearly disabled, not as a fake operation.

---

# 2. NON-NEGOTIABLE PREFLIGHT & PRESERVATION

1. Inspect the actual workspace and record an SHA-256 baseline inventory before editing. Identify latest R3R1 sources, reports, APK and delta. Check current Git state; report `NO_GIT_REPO` if applicable.
2. Read `AGENTS.md`, README, relevant `docs/authority/`, `docs/drafts/v1_1/`, approved Hyper Magenta design system/prototype, latest R3R1 reports, its storage/schema compatibility report, and owner UAT notes. Resolve genuine conflicts by documenting the current explicit **02A owner authorization** in a new scoped ADR; do not rewrite historical locked authorities or imply prior UAT of all 19 modes is complete.
3. Inspect actual implementation before designing APIs. Known latest R3R1 paths:
   - `music/src/main/kotlin/com/kineticmusic/pendulum/music/Music.kt` — `Composition`, `TempoPolicy`, `PhaseSnapshot`, `MusicEvent`, `EventTimeline`, `PcmSynth` relationship.
   - `music/src/main/kotlin/com/kineticmusic/pendulum/music/InstrumentPrograms.kt` — original 20 `InstrumentPrograms` and `PcmSynth.render(startFrame: Long, output: FloatArray)`; `PcmSynth` is **mono float PCM**, block-based, and does **not** require AudioTrack.
   - `app/src/main/java/com/kineticmusic/pendulum/audio/AudioEngine.kt` — live AudioTrack; do not misuse it for offline rendering.
   - `app/src/main/java/com/kineticmusic/pendulum/data/Storage.kt` — `CompositionCodec`, Room schema v1.
   - `app/src/main/java/com/kineticmusic/pendulum/ui/PendulumApp.kt`, `PendulumViewModel.kt`, `KineticConfiguration.kt` and premium UI components.
4. Use current latest workspace contents as authority when line locations differ; do not assume source snapshot still matches the earlier ZIP exactly.
5. Preserve the 19 modes, 19 template definitions, 20 real instrument models, eight palette options, prior creations, translations, responsive native theme, Room schema, sliders, playback, and POCO emulator runner.
6. Do not delete or overwrite owner files, competitor references, old reports or existing design assets. No user-data migration unless truly unavoidable; **Room version should remain unchanged** for this feature.
7. Maintain release application ID/debug certificate and toolchain as-is unless a verifiable blocker forces a minimal, documented change.

---

# 3. LOCKED OUTPUT FORMAT & RENDER CONTRACT

For the initial release of WAV Export, standardize on:

| Property | Specification |
| --- | --- |
| Container | **RIFF/WAVE**, valid little-endian header (`RIFF`, `WAVE`, `fmt `, `data`) |
| Encoding | **Uncompressed signed PCM 16-bit**, WAVE format tag `1` |
| Sample rate | **48,000 Hz** fixed for deterministic export |
| Channels | **2 channels (stereo file)** with **dual-mono** sample duplication from current mono synth. Do not falsely claim stereo panning. True stereo can follow in another phase. |
| Chunk alignment | `blockAlign = channels * bitsPerSample/8 = 4` bytes |
| Byte rate | `sampleRate * blockAlign = 192000` bytes/s |
| Duration choices | **15 s, 30 s, 60 s, 120 s** (exact frame count at 48 kHz). Default 30 s. |
| Output name | Sanitized original title + optional timestamp or collision suffix; extension `.wav` |
| MIME | Prefer `audio/wav` with fallback where needed; check actual Android MIME behavior |
| Storage | Default **MediaStore.Audio** under `Music/Kinetic Music/` on Android API 29+ |
| Source | Immutable snapshot of **current Composer Composition**, including unsaved edits, taken when export begins |
| Offline operation | No network, microphone, audio recording, AudioTrack loopback, or cloud APIs |

The 15/30/60/120-second duration is the **total WAV playback duration**, not duration plus hidden tail. Preserve sound up to the end; apply a short, bounded **end fade-out** (roughly 100–250 ms, documented) to prevent abrupt truncation/clicks. Do not add unrequested silence or a hidden multi-second tail. The first notes must use the same timeline and register/instrument as native playback at composition time 0. Note that some compositions have an intentional opening interval before first center crossing: do not fake a note at t=0 just to avoid initial silence.

**Volume semantics:** Honor `composition.masterVolume` exactly. Master 0 must yield digital silence; master 100 must not clip. Android Media volume 5/15 versus 12/15 **must not alter exported bytes**. WAV export is an offline artifact and should be identical regardless of system audio volume or playback route.

**Musical parity:** The selected `Timbre`, `Scale`, `balls`, `bpm`, `delta`, `root`, `register`, `motif`, `masterVolume` affect output as they do in current synthesis. `pattern`, `palette`, and `intensity` are visual fields and **must not silently alter audio** unless the existing model explicitly defines a musical effect. This separation must be documented and tested.

---

# 4. OFFLINE RENDER ENGINE — REUSE, DON'T REINVENT

Create a platform-independent, testable offline audio renderer (suggested interface `OfflineWavRenderer` / `OfflinePcmRenderer` in `:music`, exact file names determined from current source). Reuse the existing `PcmSynth` synthesis path and deterministic event clock. **Do not implement a second instrument library or second note scheduler.**

Key requirements:

- Render exactly `durationSeconds * 48000` sample frames, from the beginning of the immutable composition.
- Process small fixed blocks, e.g. 1024–8192 **frames**; do not allocate 120 seconds of FloatArray/ByteArray at once. Implement stream-to-output with bounded buffers.
- Preserve `PcmSynth` state between blocks and carry tails; do not reconstruct PcmSynth per block.
- Ensure the same composition + duration + engine version produces **byte-for-byte identical WAV output** independent of block size (e.g., 256, 1024, 4096 frames) and reruns, when optional metadata does not contain time-varying values.
- Avoid hidden dependence on wall-clock, AudioTrack playback head, emulator, MediaStore, or Android `AudioManager` in `:music` tests.
- For PCM16 conversion: handle NaN/infinity safely (count as failure unless specifically bounded), clamp properly to [-1,1], map to signed little-endian samples, preserve negative endpoints, avoid clipping or distortion. Deterministic dither may be used **only if** fixed-seed and proven necessary; otherwise prefer deterministic straightforward quantization.
- The current live engine's `PcmSynth.render` uses one float per mono frame. For WAV stereo, duplicate the resulting PCM16 sample **left/right**; don't label it natural stereo.
- Avoid floating-point frame/byte overflow and invalid RIFF data sizes. Current max 120 seconds is well under 4 GiB; still use Long for arithmetic, guard overflow, and validate WAV size/header.
- When complete, patch final RIFF/data sizes correctly. If writing directly to a forward-only ContentResolver OutputStream, compute exact data size in advance, since duration and sample format are fixed; write a correct header **once before streaming**. Do not assume the provider supports seek/rewrite.
- The progress counter must come from **frames actually rendered/written**, not elapsed wall-clock or a fake timer. Show percentage, elapsed progress, target duration, and clear status.
- Provide deterministic render result metadata (frames, bytes, duration, sample rate, channel count, peak, RMS if measured, checksum if practical) for test/reporting, not as user-facing debug text.
- Handle cancellation cooperatively between blocks and before publish; release all streams reliably. An error must not leave a visible corrupt WAV.
- Avoid spawning new threads or allocating new bank tables per block. Rendering must not block Compose UI or the AudioTrack worker.
- Allow offline export while live playback is paused or playing **without changing current transport state**, if the shared synth/CPU is safe. If resource usage requires pausing playback for stability, do it explicitly with a transparent UI explanation and restoration policy; never silently restart/destroy an active creation.
- Guard concurrency: **at most one export per app at a time**; prevent double taps and overlapping WAV exports, and prepare this ownership gate for later MP4 export. No hidden queue.
- Snapshot unsaved composition state at Export confirmation; subsequent edits must not change the file being rendered. Never automatically Save to Room just because WAV export begins.

Refactor shared DSP only when required and preserve current live API/behavior. Add concise design notes explaining why the offline renderer shares `PcmSynth` correctly and how it will later serve MP4's audio track.

---

# 5. ANDROID STORAGE — REAL USER-FACING FILE

Use modern Android storage at **minSdk 29**; do not request broad storage permissions / `MANAGE_EXTERNAL_STORAGE`.

## Default route (mandatory)

1. Create an audio entry in `MediaStore.Audio.Media` using `ContentResolver`.
2. Set a suitable display filename ending `.wav`, MIME, and `RELATIVE_PATH = Music/Kinetic Music/` (or Android-validated equivalent path).
3. Set `IS_PENDING = 1` during creation/writing so partial output is not publicly exposed.
4. Write via `ContentResolver.openOutputStream(uri, "w")` or a suitable descriptor mode, never via raw storage hard-coded filesystem paths.
5. On success, flush/close, verify output exists and matches expected bytes/headers, then set `IS_PENDING = 0`.
6. On cancellation/failure, delete the owned pending item / clean up safely, with explicit error reporting. Never delete a pre-existing export or user file.
7. Handle duplicate names without overwriting: create unique safe filename/collision behavior and report actual final name.
8. On Android API29 through current emulator API36, no arbitrary storage permission prompt should appear.

## Optional chosen-location route (strongly preferred)

Implement a secondary action using `ActivityResultContracts.CreateDocument` / `ACTION_CREATE_DOCUMENT` for MIME `audio/wav` and a proposed filename. Write directly to the returned URI with the same engine; do not claim user selection can overwrite existing files. If provider deletion is unavailable on cancel/failure, report this limitation and avoid showing a false successful file. Preserve UI state after picker cancellation. If schedule is tight, mark chosen-location support as PARTIAL and retain the fully working MediaStore route.

## Share and open

- Use the final `content://` URI, `ACTION_SEND` with `Intent.EXTRA_STREAM`, `FLAG_GRANT_READ_URI_PERMISSION`, and appropriate MIME. Avoid `file://` URIs.
- **Play/Open** with an available external audio player via `ACTION_VIEW` or a small in-app player if genuinely implemented; gracefully handle `ActivityNotFoundException` / no capable app.
- Success screen must truthfully show actual output name, duration, file location/category and actionable **Play**, **Share**, **Done**; add **Export another** if useful.
- Do not hide the file in private app cache and call that 'export'.

References for Codex to verify while implementing:
- Android MediaStore guidance: `https://developer.android.com/training/data-storage/shared/media`
- Android SAF create document: `https://developer.android.com/training/data-storage/shared/documents-files`

---

# 6. NATIVE PREMIUM UI/UX — NO GENERIC EXPORT PROTOTYPE

Design the export experience using the accepted **Hyper Magenta Drive + Premium Plasma** visual system. Maintain the R3/R3R1 Home, Settings, Templates, My Creations, dialog shapes, control styles, and the visual focus of Composer.

- Provide an obvious **Export** action in Composer (header / overflow / secondary action) and, where appropriate, for a saved creation. Avoid hiding it behind inaccessible scrolling or replacing Save.
- Use an original **Export Audio** sheet/page with filename input, current composition summary, format details `WAV • PCM 16-bit • 48 kHz • Dual mono stereo`, duration chips (15/30/60/120), and estimated file size based on exact bytes.
- Distinguish `Save Composition` (Room) from `Export Audio` (external WAV file). Never label one as the other.
- Export button remains disabled if filename invalid or another export active; keyboard/IME should not obscure primary action.
- During export: real progress, percentage, Cancel action, clear stage ('Rendering' / 'Saving' / 'Finished'). Cancel requires cooperative cleanup and a clear canceled state; no phantom success.
- Provide proper success and error states, with actionable retry. No silent failure, vague 'Done', or debug panel as the primary screen.
- Use Compose native components and existing reusable premium elements; no WebView.
- Screens at **360dp and 393dp**, font scale **1.0x and 1.3x**, long names and non-English localization must remain scrollable and legible.
- Externalize all visible copy to Android resources. Update English and seven draft locale catalogs; label unreviewed translations UNVERIFIED_TRANSLATION, do not claim native-speaker proofreading.
- Observe pause/back/rotation while exporting: avoid duplicate jobs, preserve progress state and document cancellation/background semantics accurately.
- If export cannot safely continue when app backgrounds in this phase, choose a transparent **foreground-only export policy** with cancellation/paused message; **do not claim background export works**. If adding long-running foreground service/WorkManager, implement and test lifecycle/notification rules rather than adding decorative notification code. Avoid introducing unnecessary always-running services.
- Preserve all existing controls: Play/Pause/Reset, live sliders, Animation/Color/Instrument selection, Expanded Player and save dialogs.

---

# 7. TESTS, REAL DEVICE EVIDENCE & ACCEPTANCE CRITERIA

This is a shipping feature, not a testing-only phase. Still, tests and evidence are necessary to avoid writing malformed/corrupt audio and to prepare for MP4.

## JVM tests — mandatory

Add focused tests, not just a single happy-path test:

1. WAV header `RIFF`, `WAVE`, `fmt `, `data`, sizes, sample rate, channels, byte rate, block align, PCM format tag and bit depth; parse with an **independent WAV decoder** in a second check (e.g. Python `wave`, ffprobe, or another library available locally).
2. Exact data sample count and duration for each requested duration; file size matches expected `44 + frames * 4` if standard 44-byte PCM header.
3. Two exports of identical snapshot/duration have **identical SHA-256**; chunk sizes produce identical data.
4. MasterVolume 0 => all samples zero; nonzero volume => non-silent file when there are scheduled note events.
5. All 20 instrument programs render without exceptions, NaNs, Infinity or unexpected full-scale clipping; compare a selection to ensure changing instrument alters PCM content.
6. BPM/root/scale/balls changes alter sound; pattern/palette-only changes preserve identical PCM when all musical fields are the same.
7. End fade-out avoids abrupt nonzero discontinuity; no out-of-bounds buffer operations.
8. Cancellation mid-render closes resources; partial user-visible output is not published.
9. One-export-at-a-time gate rejects second simultaneous attempt; no automatic queue.
10. Existing `:music` JVM tests pass without regressions.

## Native Android integration — mandatory if AVD available

Use existing POCO_F5_PRO AVD when healthy (verify serial via `adb -s SERIAL emu avd name`; do not guess), otherwise document and use other available API36 AVD. Run a genuine native export from UI, **not** only a test harness WAV in evidence. Validate:

- 30s exported WAV from existing **Magenta Current (Piano)** and one distinct template (e.g., **Glass Garden (Music Box)**), and custom edited composition with an unusual BPM, scale, instrument, volume and 19-pattern choice.
- File appears in `Music/Kinetic Music/` or MediaStore Audio and plays externally; seek near start/middle/end, correct duration and content type.
- Stereo channels are both populated but identical (dual-mono); no false claims of stereo spatialization.
- Media volume 5/15 vs 12/15 produces the same WAV bytes for the same snapshot.
- Export does not start the microphone or record background speaker audio; capture no microphone permission.
- Cancel a longer export, verify no published broken file, then export again successfully.
- Share via Android chooser, cancel share, return without losing Composer state.
- Export from an unsaved draft does **not** create a Room record; if saved, original creation ID/title/parameters remain unchanged.
- With previous R1/R2/R3/R3R1 creations present, Save/Open/Play and all latest Composer settings remain functional after export.
- At least one small viewport/font-scale matrix plus background/rotation check.

**Important:** If Android media export is blocked by provider/emulator behavior, do not synthesize a fake PASS. Record actual error and provide honest PARTIAL. Do not modify system volume without explicit owner permission. Do not clear app data or uninstall.

## Numerical evidence

For each exported WAV include:
- Duration / frame count / encoding / channels / sample rate
- Bytes and SHA-256
- Peak and RMS measurement for non-silent content
- Parser output confirming a valid file
- MediaStore URI/path category and whether `IS_PENDING` was cleared
- Evidence of actual native UI creation and playback/open/share
- Cancellation cleanup results

Avoid including user-private compositions or their unconsented sound in handover. QA evidence may use **only original built-in templates** / new test creations.

---

# 8. IMPLEMENTATION ORDER — GET A REAL FILE FIRST

1. Preflight and current source audit, baseline/invariants.
2. Implement `:music` offline PCM render API and PCM16 WAV writer; run focused JVM tests.
3. Implement MediaStore exporter with atomic pending lifecycle and cancellation.
4. Implement native export UI/flow in premium Composer; connect real progress, result, open/share.
5. Add secondary chosen-location route when default export is stable.
6. Run build/lint/music tests and actual native export; fix failures.
7. Validate audio against current R3R1 engine and preserve all 20 instruments/19 patterns/templates.
8. Package honest report, real APK, changed-files-only DELTA ZIP and UAT checklist.

If scope cannot be completed, prioritize **real WAV correctness, MediaStore save, cancellation and usable native UI** over extras; report PARTIAL rather than fabricating features. Do not start the MP4 phase.

---

# 9. BUILD & VERIFICATION COMMANDS

Run the actual Windows Gradle wrapper from the project root (modify only as required by existing modules):

```powershell
.\gradlew.bat :music:test :app:assembleDebug :app:lintDebug
```

Add Android instrumentation/build tasks as needed and **execute** them if claiming native tests. Preserve the currently proven Gradle/AGP/Kotlin/Compose/SDK toolchain. Verify the APK is real, signed for debug installation, and can be installed/started on POCO AVD. Do not assume a compile succeeds just because a previous version compiled.

Record executed commands, result codes, test names/counts, warnings, APK hash, real native screenshots, and precise unsupported/unrun cases.

---

# 10. DOCUMENTS / APK / DELTA

Create:

`docs/reports/phase_02a/`

Required files:

1. `01_PHASE_02A_WAV_EXPORT_IMPLEMENTATION_REPORT.md` — actual scope and owner gate.
2. `02_OFFLINE_AUDIO_RENDER_AND_WAV_FORMAT_ADR.md` — shared DSP, sample-frame arithmetic, WAV encoding, MP4 reuse boundary.
3. `03_STORAGE_LIFECYCLE_AND_CANCELLATION.md` — MediaStore and optional SAF, pending cleanup, lifecycle/concurrency.
4. `04_BUILD_TEST_AND_NATIVE_EXPORT_EVIDENCE.md` — real results, Android POCO if available, hashes/decoding.
5. `05_OWNER_POCO_UAT_CHECKLIST_ID.md` — short Indonesian checklist for installing, exporting, playing, sharing, cancel and regression.
6. `06_NEXT_PHASE_MP4_HANDOFF.md` — accurately describe reusable offline PCM API, no MP4 implementation.
7. `DELTA_MANIFEST.csv` — `path,action,sha256,bytes,reason`.
8. Evidence directory with native screenshots, structural reports, audio samples **only from first-party presets** and optional short native screen capture; label evidence WAV distinctly from product export output.

Create real APK copy:

`handover/phase_02a/Kinetic_Music_Pendulum_02A_WAV_Export_debug.apk`

Create changed/new-only DELTA ZIP:

`handover/phase_02a/PHASE_02A_WAV_EXPORT_DELTA.zip`

DELTA should include all new/modified source, resources, scoped docs, evidence, manifest and required scripts, retaining relative project paths. **Exclude** unchanged baseline, competitor archives/media, previously delivered full APKs, current APK (deliver separately), caches, SDK/local.properties, private Room databases, keys/credentials, and ZIP itself. ZIP must have unique safe paths, valid CRC, exact manifest membership, SHA-256/byte validation. Count ADD/MODIFY/DELETE and compare protected baseline hashes. Put final closed-container hash in a separate integrity record outside the ZIP to avoid recursive self-hashing.

Do not alter old `handover/phase_01a_*` or old reports. No release signing.

---

# 11. GIT, OWNER DATA, SCOPE BOUNDARY

- No Git init, commit, push, reset, clean or branch mutations without explicit owner authorization.
- No Room schema destructive migration, uninstall, clear data or deletion of previous user's exports/creations.
- Do not copy or derive audio assets from the competitor APK; all 20 instrument programs remain original.
- Never claim physical-device quality/performance, native speaker proofreading or legal document approval based solely on emulator evidence.
- Preserve pending owner visual review for the entire 19-animation catalog as a separate note; do not block unrelated WAV engineering without a discovered regression.
- **Backlog remains mandatory for full product:** MP4 9:16 export, Songs library growth, Hand Music Camera, Face Music Camera, AdMob, Lottie/motion polish, localization/accessibility, legal/Play release. Do not implement these in 02A.

---

# 12. PASS / PARTIAL / FAIL GATE

**PASS (technical 02A)** only if all are true:

1. Native UI provides an actual WAV Export from active Composer (including unsaved draft).
2. Shared deterministic offline renderer produces a correct, bounded-memory PCM WAV for all supported durations and instrument/scale configurations.
3. Real `MediaStore.Audio` save works, including pending→published lifecycle and cleanup on cancel/failure.
4. Real Android export demonstrated and output independently parses/plays; filename, duration, output bytes match specification.
5. Progress, Cancel, Success, Open/Share all functional, no fake buttons.
6. No regression to music playback, 19 geometries/presets, 20 instruments, palette, Room, localization and premium UI.
7. Gradle build/test/lint evidence passes (warnings may be documented), APK/DELTA validated and delivered.

If a mandatory criterion is missing, return **PARTIAL** (or **FAIL** for a broken/uninstallable build) and identify precisely what remains. **Owner UAT is always PENDING** until the owner runs the APK; technical PASS does not automatically mean owner acceptance.

## Final Codex response, concise

```
PHASE 02A — PASS / PARTIAL / FAIL
1. Actual exported WAV behavior and supported durations
2. Reused DSP/timeline and any changed contracts
3. MediaStore/SAF + cancel/progress/open/share status
4. Real tests/build/Android device run details
5. Output WAV sample rate, channels, PCM format and verified lengths
6. APK absolute path + bytes + SHA-256
7. DELTA ZIP absolute path + bytes + SHA-256 + change counts
8. User-data/baseline preservation and Git state
9. Owner UAT checklist path and open limitations
STOP. Await owner review before PHASE 02B.
```

**EXECUTE PHASE 02A NOW.**
