# PHASE 06-R1 — PARTIAL · OWNER UAT PENDING

Kinetic Music: Pendulum. Handover prepared 2026-11-14T00:50:41+07:00 (Asia/Jakarta). The owner directly requested execution of `CODEX_PHASE_06_HAND_MUSIC_CHORD_FIRST_REVISED_FINAL.md`, then directed manual testing to their physical POCO later. This delivery implements that revised chord-first scope only. No Face Music, ads, publishing or successor phase. The baseline is the local 03C implementation, still PARTIAL / owner UAT deferred; it is not relabeled accepted.

## Delivered implementation and objective status

| Scope | Delivered behavior | Evidence / limit |
|---|---|---|
| Chord-first music | 12 roots, major/natural minor, triads, exhaustive A/B banks, correct qualities/octave wraps, zero release | Executed JVM tests; no pinch melody or wrist-tilt mapping |
| Gesture core | 21-landmark joint/palm geometry including thumb, rotated fixtures, confidence/identity/session guards, timed hysteresis and stale release | Pure Kotlin tests executed; physical optical classification remains NOT RUN |
| Two hands | Physical LEFT chord role, RIGHT continuous volume/real PCM brightness; smoothed return after right loss | Mapper/state/DSP tests executed; physical labels, crossing and gesture expression pending POCO |
| Synth ownership | Same first-party bank and OutputGain; sustained triads and bounded release slots; one existing AudioTrack worker, exclusive Composer/Hand ownership | Native live synthetic-command audio executes; legacy 20 Single PCM hashes remain exact |
| Original templates | Magenta Chords / Glass Tide / Neon Pulse have different key/scale/program/volume/brightness | Three real settings; 20-program chooser; no per-finger layer claims |
| Camera | CameraX preview/analysis/video, bundled official two-hand LIVE_STREAM CPU model, reusable buffers, token-safe cleanup, portrait crop/overlay | Real AVD image inference executed (zero hands in scene); front/rear lifecycle smoke executed |
| Premium UI | Home entry → Hub, tutorial/privacy/mode/key/scale/instrument/manual audition → live skeleton/chord/bank/record/volume → result/gallery | Four Hub width/font cases with bank selection and Start reachability execute. Live screen, TalkBack speech and full error-state UX still need physical manual review |
| Recording | Real CameraX video-only temporary, immutable music ledger, offline same-synth AAC, native mux/verification, MediaStore publish only on success, cancel/retry/temp cleanup | 10.6381 s / 720×1280 AVD camera MP4, non-silent generated AAC; native + independent full decode and exact second source render |
| Result/gallery | Internal video player, Open, Share URI grants, Save copy via SAF; gallery restricted to app-owned Hand Music files | Implemented; native publication/gallery exercised. Manual interaction with external share targets/player/SAF remains pending |
| Privacy/data | CAMERA requested only at explicit activation; no mic/network permissions; ephemeral vision data, separate Hand settings; Room unchanged | Final merged manifest inspected; original three complete owner rows remain exact |
| Localization | English + seven existing locale resource files; draft localized instructions/privacy/errors | UNVERIFIED_TRANSLATION, native-language proofreading deferred |

## Measured verification

Debug APK, Android test APK and lint build successfully. **78 JVM tests** (58 existing + 20 Hand tests), zero failures/errors/skips. Android lint: **0 errors, 77 warnings**; warnings are retained in external evidence, not suppressed to obtain a result. Six native instrumentation modes execute: Hand camera, Hand PCM, Hand Hub UI, mixer core, mixer exports and Composer/FPS smoke. These are assertion runners, not an invented AndroidJUnit count.

Final camera window: 301 analysis callbacks, 223 model results, 78 busy drops; analysis 26.21 FPS, inference p50/p95 19.169/38.800 ms. These are AVD observations, not physical POCO FPS. Independent decoded video cadence is 27.347 FPS; p95 interval 45.267 ms, maximum 126.534 ms. No guaranteed 30 FPS claim.

During camera recording with explicitly synthetic musical commands, live synth render p95 0.804 ms across 942 blocks, 0 underruns / 0 write errors; peak 0.4413. Separate rapid-chord native stress is recorded in pcm.json. Actual platform minimum buffer is 4360 frames; controller lookahead 120.833 ms. These are digital/buffer measurements, not speaker latency or distortion-free listening certification.

Native expected PCM SHA-256 equals the AAC encoder input's digest exactly after a second render with a different block size. Independent AAC/reference correlations at 1/5/9.5 s are all >.9997 with zero-sample digital lag/drift in those windows. AAC decodes to 509952 frames versus 510629 expected frames (end difference 677 samples, approximately 14.104 ms). **Digital correspondence does not prove optical gesture/video sync.**

## Preservation and unresolved gates

Three owner creations retain every original field/byte, canonical full-row SHA-256 `8febe3e8fe591216e96120a73c31b88a3ac16a4a5331cfed9b47ada2493bf2d3`. Four explicitly created mixer QA rows were removed by their owning test; arbitrary owner rows were not modified. The baseline APK matches the delivered 03C APK and uses the same signing certificate. Room v1, composition schema v1, score format, favorites/source catalogs, 19 geometries/templates, 20 instruments, 8 palettes, 12 Songs, editor, Auto/30/60 and production Composer exports are preserved. Native 03C Single/Layered/Mute/Solo, Song edits, save/reopen/copy/SavedStateHandle, WAV 30 s and MP4 15 s regressions pass. Baseline file protection is certified separately in DELIVERY_INTEGRITY.json.

**Overall PARTIAL.** Physical hand inference/handedness/occlusion/crossing, functional two-hand optical expression, device listening/latency/thermals, full live/error/permission UI and external share/save interactions are pending the physical POCO UAT requested by the owner. CameraX Start-callback time only estimates the first encoded video-frame origin; a reliable optical start/end/drift correlation is unverified. No “synced” success is claimed. Other APIs/vendor camera combinations, 16KB-kernel runtime testing, native-language proofreading and manual accessibility remain open. The old 03C 138.317 ms callback gap and 60/120 s MP4 owner checks stay unresolved.

One installable debug APK is delivered separately from the lean source DELTA. The 129,472,667-byte APK includes the offline model and native libraries for all four existing ABI targets; no ABI was silently dropped to reduce its size. Its SHA-256 exactly matches the APK installed for native testing, and its signature and 16KB ZIP alignment verify. The ZIP contains changed/new source, required production model/licenses, tests and concise reports/manifest only. No APK, private database, bulk screenshots/media/logs, SDK/cache/build tree or unchanged source tree is inside it. Exact absolute paths, byte counts, SHA-256, CRC/member checks, counts and protection results: `handover/phase_06_r1/DELIVERY_INTEGRITY.json`. Optional evidence is outside DELTA and indexed by `OPTIONAL_EVIDENCE_INDEX.csv`.

Indonesian UAT: `04_OWNER_HAND_MUSIC_UAT_ID.md`. Git: **NO_GIT_REPO**; no init/commit/push/reset/clean. STOP — AWAIT OWNER REVIEW.
