# PHASE 06-R1 — executed evidence and unexecuted gates

Prepared 2026-11-14T00:50:41+07:00. Technical verdict PARTIAL; OWNER UAT PENDING. Manual testing is deferred to physical POCO by the owner's direct instruction. Automated emulator smoke is not physical gesture validation.

## Environment and commands

Windows / PowerShell; JDK 17.0.20, Gradle 8.14.3, AGP 8.13.2, Kotlin 2.3.21; Android compile/target/build tools 36, minSdk 29. Device `emulator-5554`, AVD `POCO_F5_PRO`, API36 x86_64 `sdk_gphone64_x86_64`: **an emulator, not physical POCO hardware**. No global wm/density/font/volume/Hz settings, wipe, snapshots or app data clear were used. UI tests override Compose configuration only; app-local rotations are exercised.

Executed build command (PowerShell):

```powershell
.\gradlew.bat :music:test :app:assembleDebug :app:assembleDebugAndroidTest :app:lintDebug '-PkineticTestRunner=com.kineticmusic.pendulum.HandMusicVerification' --console=plain
adb -s emulator-5554 install -r app/build/outputs/apk/debug/app-debug.apk
adb -s emulator-5554 install -r app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk
adb -s emulator-5554 shell am instrument -w -e mode camera com.kineticmusic.pendulum.debug.test/com.kineticmusic.pendulum.HandMusicVerification
adb -s emulator-5554 shell am instrument -w -e mode pcm com.kineticmusic.pendulum.debug.test/com.kineticmusic.pendulum.HandMusicVerification
adb -s emulator-5554 shell am instrument -w -e mode ui com.kineticmusic.pendulum.debug.test/com.kineticmusic.pendulum.HandMusicVerification
```

Baseline JVM tasks were forced with `:music:test --rerun-tasks` before changes. Final 78 tests, 0 failures/errors/skips; all suite XMLs are optional evidence. Final Gradle call succeeds with cached unchanged tasks accurately labeled UP-TO-DATE; `final_validation.log` and `jvm_final.log` retain the earlier real test executions. Lint is **0 errors, 77 warnings**. Android test APK was compiled and installed, then assertion runners actually executed.

The existing `LayerMixerVerification` test APK was built with its named `kineticTestRunner`, installed with -r, and modes core/exports executed. `AdaptiveFpsVerification` was likewise built/installed and mode smoke / label 06r1_regression executed. Exact commands, durations and exits are in NATIVE_COMMANDS.json and REGRESSION_COMMANDS.json. Current hand camera final proof is hand_camera_final.log/camera.json; current Hub rerun is native_ui3.log/ui.json. The first orchestration's hand_ui.log is a retained failure, not the final result.

## Native results

| Executed mode | Result |
|---|---|
| Hand camera | Official bundled model loads; CameraX image input and async inference execute; zero hands in AVD source. Genuine optical gestures NOT RUN. 10 front/rear lifecycle cycles pass; cancellation cleans known temp files; exact QA-published URI removed after keeping optional evidence |
| Hand recording | 10.6381 s camera imagery, 291 AVC frames, 498 AAC packets, 720×1280. Three explicitly synthetic test chord commands; not falsely presented as optical hand control. Native frame/AAC decode and MediaStore result/gallery pass |
| Hand PCM | 20 × 144,384-frame Single probes exactly match prior baseline hashes. Rapid triad/brightness changes use existing AudioTrack; bounded render and no measured underrun/write error in the recorded window |
| Hand Hub UI | 360/393dp × font1.0/1.3, rendered Hub, accessible selected Bank B and reachable Start Camera pass. No OS configuration changes |
| Mixer core | Three Songs, score/layer edits and history, Single/Layered/Mute/Solo/program/gain/preview, Save/Reopen/Save as New/codec/SavedStateHandle; four known QA UUIDs cleaned, three owner rows exact |
| Mixer exports | WAV30 frozen unsaved mixer PCM equality, MP4 15 s 720×1280/450 AVC frames + stereo AAC, Android decode/phase checks, gate/cancel/retry pass |
| Composer smoke | Auto/30/60 selections keep advancing audio clock and one track; expanded/surface pause/resume, 2/8/12-ball stress, Songs preview, background/no-autoresume and rotation/persisted selection pass |

The rows describe six modes: the camera mode includes its recording assertions. They are not an AndroidJUnit test count. No manual TalkBack, physical camera gesture or physical-device listening PASS is inferred.

## Timing, signal and independent decode

Final camera analysis: 301 callbacks / 223 inference results / 78 busy drops. Analysis 26.211 FPS; inference p50/p95 19.169/38.800 ms. Model CPU; visual Auto/30/60 is not camera FPS or display Hz. Short lifecycle-cycle FPS includes startup and cannot be treated as steady-state throughput.

Live synth during recording: 942 measured blocks, render p95 0.804 ms vs 10.667 ms 512-frame budget; underruns 0, write errors 0, peak 0.441290, RMS 0.059611. Separate rapid native stress: 241 blocks, render p95 3.523 ms, peak 0.680712; underruns 0, write errors 0. AudioTrack blocking writes are waits, not render overruns. Scheduler lead 120833 us derives from platform minimum + reserve; physical gesture-to-speaker latency distribution is NOT MEASURED.

Independent host FFmpeg fully decodes AVC/AAC. Actual video 27.347 FPS, interval p50/p95 34.378/45.267 ms, maximum 126.534 ms, p95 absolute jitter vs 30 FPS 11.934 ms. AAC peak/RMS 0.435089/0.058851. Second native 137-frame-block source render is byte-identical to the encoder input SHA `984c502761ae80ef7383b4f86f4fa5b43553cbaec2ac1e313b49cb1deba41e7c`. Decoded AAC/reference correlations at 1/5/9.5 s: 0.99991293, 0.99985364, 0.99976713; zero-sample lag/range drift in those windows. Decoder output is 677 samples shorter at the end (~14.104 ms). This is disclosed, not rounded into exact duration equality.

Optical origin remains unverified: CameraX Start callback is an estimate, not the absolute first encoded-frame timestamp. Zero muxed PTS and digital correlation do not measure gesture/video alignment. Physical POCO start/end/drift and audible quality remain pending. No before/after physical latency or universal performance gain is claimed.

## Failures corrected, limits retained

Native smoke exposed MPImage close recycling its backing bitmap; input ownership was corrected to session lifetime and successful camera/lifecycle proof was rerun. Initial UI test queried accessibility before the current tree was ready; traversal/readiness was corrected and all four final cases pass. Initial compile/lint issues were corrected, not waived. Failure logs remain outside DELTA.

NOT RUN: physical hand images, front/rear physical handedness/crossing/occlusion, owner speaker/headphone listening, live UI and all permission/error variants on physical hardware, external share/SAF interaction, full native-language proofing, API29/vendor matrix and 16KB-kernel runtime tests. Composer long MP4 60/120 s and historical 03C jank/crackle owner gates remain open. Preserved catalog counts are covered by JVM tests and source-protection; this phase does not claim a new exhaustive 19-pattern optical rendering matrix.

Artifacts are outside DELTA under `handover/phase_06_r1/evidence_optional/`, indexed by OPTIONAL_EVIDENCE_INDEX.csv. Private databases remain under .local and are excluded from evidence/delivery. Owner gate PENDING. STOP — AWAIT OWNER REVIEW.
