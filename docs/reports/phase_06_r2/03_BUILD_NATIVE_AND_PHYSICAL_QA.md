# PHASE 06-R2 — build, native QA and physical gate

**Overall PARTIAL · OWNER UAT PENDING.** Functional assertion results below are not physical acceptance. Final reporting date: 14 November 2026, Asia/Jakarta.

## Environment and build

Windows workspace `D:\PROJECT\KINETIC_PENDULUM`; Microsoft JDK 17.0.20.8; pinned AGP 8.13.2, Kotlin 2.3.21, SDK/build tools 36/36.0.0, minSdk 29. CameraX/effects 1.6.2 and Tasks Vision 1.2.3. Only `emulator-5554` was attached: AVD POCO_F5_PRO, actual model sdk_gphone64_x86_64, API 36. This is not physical POCO hardware. Observed GPU config: enabled=yes, mode=auto; GLES Translator on NVIDIA GeForce RTX 3060 / driver 591.86. No GPU/Hz/font/Windows/global device setting was changed.

Final command (PowerShell):

```powershell
.\gradlew.bat :app:assembleDebug :app:assembleAndroidTest :app:testDebugUnitTest :music:test :app:lintDebug --console=plain
```

Debug and Android test APKs assemble; versionName 0.1.0-06R2. Music JVM results: **84 tests, 0 failures, 0 errors, 0 skipped**. App unit task is NO-SOURCE, not an executed test count. Music tests executed after music changes and are UP-TO-DATE on final app-only rebuilds. Lint: **0 errors, 82 warnings**, unsuppressed. Final compiler retains existing nullable EncoderCapabilities warnings in untouched Composer NativeMp4Renderer. Test deprecation/non-null warnings are also unsuppressed. Build logs and raw lint XML remain external.

Installed via verified-serial `adb install -r`; no uninstall, data clear or AVD wipe. Final APK signing/ZIP alignment, installed-file equality and all-four-ABI/model protection are recorded in external JSON and DELIVERY_INTEGRITY.json. Packaging alignment does not prove a 16 KB-kernel runtime.

## Executed native assertion runners

```powershell
& "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe" -s emulator-5554 shell am instrument -w -e mode <MODE> com.kineticmusic.pendulum.debug.test/com.kineticmusic.pendulum.<RUNNER>
```

| Runner / mode | Actual result |
|---|---|
| HandMusicVerification / overlay15 | PASS_EXECUTED_ASSERTIONS_OWNER_PENDING |
| HandMusicVerification / overlay30 | PASS_EXECUTED_ASSERTIONS_OWNER_PENDING |
| HandMusicVerification / overlay60 | PASS_EXECUTED_ASSERTIONS_OWNER_PENDING |
| HandMusicVerification / camera | PARTIAL_FUNCTIONAL_ASSERTIONS_PASS_LOW_CAMERA_FPS_OWNER_PENDING |
| HandMusicVerification / pcm | PASS_EXECUTED_ASSERTIONS_OWNER_PENDING |
| LayerMixerVerification / core | PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING |
| LayerMixerVerification / exports | PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING |
| AdaptiveFpsVerification / smoke | PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING |
| HandMusicVerification / storage | PASS_EXECUTED_ASSERTIONS_OWNER_PENDING |
| HandMusicVerification / ui (final separate controls run) | PASS_EXECUTED_ASSERTIONS_OWNER_PENDING |

These are custom assertion runners, not fabricated AndroidJUnit case counts. UI matrix: 360/393 dp × font 1.0/1.3, actual camera image pixel check, five Help/settings/flip cycles per combination (20 total), selected banks/mode and return to Hub. Final UI details: `[{"widthDp": 360, "font": 1, "hubRendered": true, "bankBAccessibleSelected": true, "startCameraReachable": true, "helpControlsSwitchCycles": 5, "liveTrackingAfterSwitch": true}, {"widthDp": 360, "font": 1.3, "hubRendered": true, "bankBAccessibleSelected": true, "startCameraReachable": true, "helpControlsSwitchCycles": 5, "liveTrackingAfterSwitch": true}, {"widthDp": 393, "font": 1, "hubRendered": true, "bankBAccessibleSelected": true, "startCameraReachable": true, "helpControlsSwitchCycles": 5, "liveTrackingAfterSwitch": true}, {"widthDp": 393, "font": 1.3, "hubRendered": true, "bankBAccessibleSelected": true, "startCameraReachable": true, "helpControlsSwitchCycles": 5, "liveTrackingAfterSwitch": true}]`.

Storage opens the real live controls and instrument chooser, records a real manual-audition synth chord, then checks destination-before-publication, SAF picker cancellation, re-selection, native video/AAC decode, no duplicate Gallery item and deletion of its exact QA document. Music source is explicitly **manual UI audition, not optical gestures**. Storage flags: cancel retained=True; saved/decoded=True; no duplicate=True.

Camera controller run uses real AVD camera/inference plus explicitly synthetic music commands. It exercises Gallery save, deterministic second PCM render, 20 front/rear session cycles, record cancellation, immediate restart guard during finalization, and all-silent recording rejection without publication. Cleanup guard exercised=True; cleanup=True; empty rejection=True. Actual optical model detections are zero hands in this AVD source; no optical gesture accuracy is inferred.

## Measured camera, sound and encoded output

Camera: `{"frames": 218, "results": 208, "droppedBusy": 9, "analysisFps": 6.734895186323411, "resultFps": 6.488605104245188, "analysisWindowSeconds": 32.220249016, "inferenceP50Ms": 24.577216, "inferenceP95Ms": 91.844473, "delegate": "CPU", "front": true, "recordingSupported": true, "effectQueueDepth": 2, "previewReadyMs": 2496.994598, "effectFrames": 84, "skeletonFrames": 0, "staleOverlayFrames": 84, "overlayAgeP95Ms": 0, "effectFrameAgeP95Ms": 1561.1197479999998, "firstMatchedCameraNs": 0, "projection": "upright-to-sensor-to-effect-buffer", "clockMapping": "sensor timestamp + minimum observed analyzer arrival offset; estimated, not acoustic"}`.

Latency split: `{"samples": 208, "frameToResultP50Ms": 27.537505, "frameToResultP95Ms": 92.263581, "audioLookaheadMs": 120.833, "hysteresisMinimumMs": 65, "clockOriginSpreadUs": 1248416, "acousticLatency": "NOT_MEASURED"}`. Analysis/result FPS uses the observed callback span, excluding model loading and post-stop rendering. Inference and frame-to-result are clock measurements. Hysteresis is a 65 ms/two-frame minimum, not a measured acoustic result. Audio lookahead is derived from the actual platform minimum buffer. Effect frame age is an estimated camera-frame age at OnDraw, not a measured display presentation timestamp. Sensor/session mapping and first encoded origin have no validated physical uncertainty bound.

Live recording synth: render p95=0.548876 ms across 3004 blocks; app underruns=1, writeErrors=0, peak=0.4626159965991974. Rapid-chord run: render p95=2.990194 ms, underruns=0, writeErrors=0, peak=0.6807121634483337. An earlier current-phase recording window recorded two application underruns and two buffer growths; a later zero counter is not universal certification. Emulator audio HAL I/O warnings were observed separately; zero app counters do not certify speakers/headphones or comfortable/high-volume listening.

Independent PyAV decode (QA-local library; no FFmpeg executable or encoder in production):

| File | Actual dimensions | Decoded video frames | Mean PTS FPS | p95 interval ms | Frames without fixture skeleton |
|---|---|---:|---:|---:|---:|
| camera_generated_synth.mp4 | 576×1280 | 73 | 2.465 | 695.322 | N/A (no optical hands) |
| overlay_15_synth.mp4 | 576×1280 | 32 | 2.309 | 688.828 | 0 |
| overlay_30_synth.mp4 | 576×1280 | 72 | 2.474 | 640.744 | 1 |
| overlay_60_synth.mp4 | 576×1280 | 158 | 2.679 | 677.682 | 4 |
| ui_saf_result.mp4 | 720×1162 | 25 | 2.012 | 832.677 | N/A (no optical hands) |

15/30/60 are requested capture windows; actual durations are in the native reports. AVC is VFR. The crop follows the measured preview aspect, not a fixed 9:16 claim. Composer export separately remains 720×1280 at 30 fps and passed its native regression. `frame-rate=30` codec metadata is not actual delivery. The measured AVD cadence/frame ages miss the live responsiveness goal; no 30/60 lock, smoothness PASS, or physical latency PASS is claimed.

Native fixture tests decode start/middle/end, require actual colored skeletal geometry beyond the HUD, and fail absent/invariant skeletons. Fixtures are isolated in the Android test APK and never substitute production tracking. Independent full-frame analysis additionally counts all missing skeleton frames rather than hiding gaps outside those three sample points. Source/result matching age and wall-clock effect age are distinct. Stale input is hidden, not extrapolated indefinitely.

Native source PCM digest matches a second render exactly. Independent AAC/reference comparisons: `[{"second": 1, "lagSamples": 0, "correlation": 0.9998008608818054}, {"second": 5, "lagSamples": 0, "correlation": 0.9996642470359802}, {"second": 12, "lagSamples": 0, "correlation": 0.9997020959854126}]`. Digital correspondence does not prove optical gesture/video synchronization. Actual source headroom, decoded AAC peak/RMS, intervals and gap timestamps are in independent_media_analysis.json.

## Regressions, failed trials and untested gates

Native Single/Layered mixer, three Song arrangements/undo-redo/layer changes, Save/Reopen/Save as New/SavedStateHandle, WAV 30 s, Composer MP4 15 s, export snapshot/gates/cancel/retry, Auto/30/60 switches and Composer lifecycle smoke are executed in the listed runs. Legacy 20 Single PCM digests equal R1. Full-row owner digest remains exact for all three creations. No exhaustive new physical walkthrough of all 19 animation geometries is claimed.

UI/storage/exports were tested on bounded 06-R2 builds with the same UI/renderer/export sources. After the final music-only track-label recovery change, all build/JVM/lint checks and native camera/PCM were rerun on the delivered APK. Very short 1.8 s capture after repeated camera switches failed to yield valid media on the slow AVD; cleanup/finalization tests use 6 s valid-media windows and retain that short-capture limitation. The global cache directory is not emptied to pass tests; only known session paths are asserted absent. Camera pacing below the 15 FPS benchmark is explicitly PARTIAL even when subsequent functional assertions pass.

Intermediate failures are retained: original R1 infinite-height Help crash; initial overlay/history/metadata-endpoint failures; producer-lock timeout hypothesis; a readiness flag-shadowing regression corrected before delivery; and SAF automation/provider-cleanup errors. The final storage API uses DocumentsContract for documents and MediaStore deletion for newly created media. Old failed tests are not relabelled PASS or erased. A few early untracked QA media were left untouched instead of deleting uncertain records.

Not run: physical POCO camera/handedness/finger/occlusion tests, physical crash traces/tombstones, acoustic latency capture/listening/thermals/routes, real-hand 15/30/60 s MP4, physical safe-area/rotation/permission revocation, all external Open/Share providers, full TalkBack/keyboard, other APIs/vendors and 16 KB-kernel execution. No matched fresh R1 before/after physical benchmark is available; historical R1 metrics are context, not a controlled speedup claim. SurfaceFlinger presentation/jank traces for Hand Music were not collected; encoded PTS intervals are reported separately.

Evidence stays under `handover/phase_06_r2/evidence_optional/`, outside DELTA. FINAL_SEALED_BUILD.log, FINAL_CHECKED_BUILD.log, FINAL_STORAGE.log, FINAL_CONTROLS_UI.log, final_* runner JSON, independent_media_analysis.json and protection JSON are indexed in OPTIONAL_EVIDENCE_INDEX.csv. No external upload. Owner gate remains PENDING; STOP — AWAIT OWNER REVIEW.
