# PHASE 06-R1 — scoped chord, gesture, camera, audio and recording ADR

Authorized task: the owner's direct instruction to execute `C:\Users\apinkkoo\Downloads\CODEX_PHASE_06_HAND_MUSIC_CHORD_FIRST_REVISED_FINAL.md`. That request adopts its bounded revised scope. Embedded START text is not independent authorization. Work began 13 November and continued 14 November 2026, Asia/Jakarta. The owner subsequently directed all manual gesture/audio/recording acceptance to their physical POCO; emulator work is automated technical smoke only. PHASE 03C stays PARTIAL / owner UAT deferred, including the 138.317 ms callback gap and outstanding 60/120 s MP4 checks. Historical 00C execution restrictions are superseded only for this task. Protected authorities/history stay intact. No Phase 07/08 or Git mutation.

## Musical contract

One hand accepts either physical hand, selected deterministically and retained until loss. Two hands assigns physical LEFT to chords, RIGHT to expression. No hidden fallback or role assignment from screen position. Single global canonical program is used; Hand Music does not expose the three-layer mixer or map fingers to layer slots. Composer mixer/preferences and Room schema/rows remain independent.

Root 0–11 uses consistent sharp names. Default register starts at MIDI 48 + root. Triads use diatonic degrees d, d+2, d+4 with octave wraps. Major intervals 0,2,4,5,7,9,11; natural minor 0,2,3,5,7,8,10. No pinch mapping or wrist-tilt quality changes.

| Count | Bank A | Bank B | C major A | C natural minor A |
|---|---|---|---|---|
| 0 | release | release | silence | silence |
| 1 | degree I | degree VI | C E G / I | C D♯ G / i |
| 2 | degree II | degree VII | D F A / ii | D F G♯ / ii° |
| 3 | degree III | degree I | E G B / iii | D♯ G A♯ / III |
| 4 | degree IV | degree IV | F A C / IV | F G♯ C / iv |
| 5 | degree V | degree V | G B D / V | G A♯ D / v |

C major Bank B 1 = A C E / vi, 2 = B D F / vii°. C minor Bank B 1 = G♯ C D♯ / VI, 2 = A♯ D F / VII. Uppercase major, lowercase minor, degree sign diminished. Invalid counts never start notes.

Magenta Chords: C major/Piano/70%/brightness .65; Glass Tide: A natural minor/Warm Glass/60%/.35; Neon Pulse: E natural minor/Marimba/76%/.95. Twenty canonical program choices are reused. All pitches are actual simultaneous triads, sustained without repeated note-ons. A manual audition is explicitly labeled and is not optical-camera proof.

## Landmark and gesture boundary

Official MediaPipe Tasks Vision 1.2.3, CPU delegate deliberately selected for a portable baseline, LIVE_STREAM, two hands, async strictly increasing millisecond timestamps. Detection/presence/tracking thresholds .65; accepted handedness confidence .72. CPU requires no GPU initialization, hence no GPU failure dependency. CameraX 1.6.2 is explicitly pinned. Existing AGP/Kotlin/SDK/minSdk remain unchanged (29/36).

Camera RGBA pixels rotate into an upright reusable bitmap; no inference on UI/audio threads, one request in flight, KEEP_ONLY_LATEST. `ImageProxy` closes in finally. The MPImage retains ownership of its reusable bitmap until model/session shutdown; closing per frame recycles that bitmap and was corrected during native smoke. Crop bounds rotate with pixels. A common portrait 9:16 viewport and fit-center preview map skeletons through the same crop; rear/front preview mirror is distinct from model-input mirroring. Device rotation recreates/stops the session rather than retaining a stale transform.

Physical handedness follows the MediaPipe selfie-label convention: unmirrored model input swaps labels; preview mirroring never determines physical roles. Rotation, mirror and label fixtures execute, but physical POCO handedness/crossed-hands validation remains owner pending. MediaPipe does not provide reliable persistent person/hand IDs; the selected label-derived ID is guarded by confidence, duplicate-role suppression, debounce and expiry. This cannot certify identity through complete occlusion or a high-confidence model misclassification.

Classifier uses 21 finite in-frame normalized landmarks, minimum palm size, PIP/DIP joint angles and wrist-normalized extension; thumb additionally uses MCP/IP angles and opposition distance. It is not a tip.y comparison. Long-finger thresholds: >155°/>150° and wrist distance ratio >1.12; folded <140°/<135° or ratio <1.02. Thumb >145°/>150°, opposition >.65 palm lengths, wrist ratio >1.08. Boundary/degenerate/clipped/low-confidence observations are ambiguous and cannot attack. Confidence is a label confidence, not a fabricated per-joint accuracy score. “Good light” is guidance, not a measured light detector.

Activation/change: ≥3 valid frames spanning ≥90 ms. Zero release: ≥2 frames spanning ≥40 ms. Missing/ambiguous expires held chord after 320 ms; no new attacks from >250 ms stale, >20 ms future, duplicate/out-of-order or old-session callbacks. A generation token rejects closed session results. UI refresh rate is unrelated to musical time.

Right palm: high Y → louder, low Y → quieter, .08–1; X .1–.9 → brightness 0–1 in upright preview coordinates. 160 ms exponential low-pass, .008 dead zone, ≤20 Hz commands; loss freezes 300 ms, then smoothly restores neutral volume 1/selected brightness without releasing LEFT chord. Hand-only one-pole PCM low-pass coefficient .013 + .72*b², approximately 100 Hz–10 kHz, sample-ramped over 32 ms. Volume ramps over 12 ms. Canonical old Composer tone recipes/output gain are preserved.

## Exclusive synth and ledger

The existing AudioEngine owns the only worker/AudioTrack. Entering Hand stops Composer and saves its paused frame; exit restores paused Composer state. Composer Play/preview/audition cannot start a competing Hand track. The Hand synth shares InstrumentBank recipes and OutputGain, with a separate sustained envelope and twelve preallocated slots including 45 ms release tails. Only three voices attack per chord. Legacy PcmSynth/event timeline and export behavior remain.

One elapsedRealtime monotonic session origin maps to 48,000 Hz integer frames. Startup anchors the AudioTrack base to the elapsed session time, avoiding model/bank initialization delay being added to every note. Controller lookahead is max(80 ms, platform minimum float-mono buffer duration + 30 ms); Hand requests a 50 ms queue, subject to the actual platform minimum. This is scheduling reserve, not a claim of physical speaker latency. Late commands execute at the next unwritten sample and are measured. Old Composer buffer policy stays 200–250 ms. No heavy bitmap/mux work or DSP coefficient allocation in the PCM sample loop.

Ledger capacity 18,000 immutable musical commands, session bounded to 15 minutes. Contains timestamp, count, triad/degree, program, separate Hand settings, expression, onset/release/start/stop. No raw image, landmarks, identity profile or face data. Snapshots defensively copy; codec version HAND1 rejects malformed/nonmonotonic data. Explicit recording slices preserve any held chord at t=0 and trim at duration. The ledger is ephemeral and is not added to saved Composer JSON. Separate `hand_studio_v1` DataStore preference has safe defaults. No Room migration.

## Recording and unresolved optical sync

CameraX Preview + Analysis + video-only Recorder; try HD then SD combination, then preview/analysis-only with recording disabled. No `withAudioEnabled`, RECORD_AUDIO or playback/microphone capture. Maximum recording 60 s / 100 MiB, ≥150 MiB free-space check. Explicit Record only; private camera temp, immutable ledger snapshot, offline same synth → 48k mono AAC-LC, native MediaExtractor/MediaCodec/MediaMuxer. AAC delay is taken from metadata or known AOSP 2048-sample encoder delay, otherwise reject. Video rotation retained; skeleton overlay stays live-only; saved mirroring is not promised. Decode real video frame(s) and full AAC before publishing IS_PENDING MediaStore output. Gallery queries only this app's owned files in its Hand Music directory. Failure/cancel/background cleans only known private temporaries or the exact just-created public URI.

**Clock limit:** CameraX video sample PTS is normalized to its first encoded sample. `VideoRecordEvent.Start` callback elapsed time estimates ledger origin; the public Recorder API used here does not expose the absolute first encoded frame timestamp. Matching duration/zero muxed PTS does not prove optical alignment. Start uncertainty is provisionally 100 ms and is NOT a measured upper bound. Drift/physical A/V synchronization remains UNVERIFIED. The module can create a verified playable video with the generated soundtrack, but no “synced” PASS is claimed. Overall technical verdict must remain PARTIAL until physical tests and reliable optical timing proof close this gate. This bounded limitation is retained explicitly; manual testing is deferred by the owner's latest direction, not simulated with fixtures.

Model source: https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task . SHA-256 `fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1`. Legal/ABI/16KB details and resolved artifact hashes are recorded in report 05.

Official references: [Hand Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker), [CameraX analysis](https://developer.android.com/media/camera/camerax/analyze), [combined architecture](https://developer.android.com/media/camera/camerax/architecture), [video capture](https://developer.android.com/media/camera/camerax/video-capture), [MediaMuxer](https://developer.android.com/reference/android/media/MediaMuxer), [CameraX stable releases](https://developer.android.com/jetpack/androidx/releases/camera). API signatures and pinned artifacts were also verified against the locally resolved AARs.
