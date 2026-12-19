# PHASE 01A-R2 — executed build and native smoke

12 November 2026, Asia/Jakarta. **Automated build/JVM/native smoke PASS; owner UAT PENDING.** See actual logs and scripts, not historical/browser assets.

## Tools and commands

Unchanged baseline: Microsoft JDK 17.0.20+8, Gradle 8.14.3 wrapper, AGP 8.13.2, Kotlin/Compose compiler 2.3.21, KSP 2.3.10. SDK compile/target 36, build tools 36.0.0, minSdk 29. Same debug application ID `com.kineticmusic.pendulum.debug`, Room database/schema 1, DataStore keys and debug signer. No upgrade, uninstall, clear-data, Git operation or destructive migration.

Actual final wrapper command:

```powershell
.\gradlew.bat :music:test :app:assembleDebug :app:lintDebug
```

[BUILD_HANDOVER.log](BUILD_HANDOVER.log): **exit 0**, BUILD SUCCESSFUL in 13s. Seven JVM tests executed at this final music revision: **0 failures, 0 errors, 0 skipped**. Both result XML files are copied under evidence. The three R1 tests remain unchanged and green: adjacent-window/tie ordering, transport pause/resume/reset, exact block/resume PCM and distinct finite non-silent voices. Four focused R2 tests cover continuous phase/half-open windows and matching fixed timeline, legacy field decoding plus all-root/scale register membership, rapid live PCM/rewind safety, and four 12-second template level/program checks. No post-handover source change follows this build.

Lint: **0 errors, 21 warnings**, [full text](evidence/LINT_RESULTS.txt). Warnings are pinned dependency update suggestions, API-33 locale attribute, screen-height sizing guidance (including two new sheet/dialog sites), backup metadata, unused preserved legacy labels/helper strings, launcher shape and programmatic GL view tooling constructor. No suppression or toolchain upgrade was used. MissingTranslation is absent.

Actual install/start/signature operations:

```powershell
adb install -r app\build\outputs\apk\debug\app-debug.apk
adb shell am start -W -n com.kineticmusic.pendulum.debug/com.kineticmusic.pendulum.MainActivity
& "$env:ANDROID_HOME\build-tools\36.0.0\apksigner.bat" verify --print-certs app\build\outputs\apk\debug\app-debug.apk
```

Install returned Success; final cold startup returned Status ok, about 755 ms. APK signature verification exit 0. [Signature evidence](evidence/APK_SIGNATURE.txt). Same Android Debug certificate as R1. APK CRC and equality to the separately copied handover APK are checked by the packager.

## Emulator and actual native evidence

Existing AVD `Kinetic_Phase_01A_API36`, emulator 37.1.11.0, API 36 google_apis x86_64, fingerprint `google/sdk_gphone64_x86_64/emu64xa:16/BE2A.250530.026.F3/13894323:userdebug/dev-keys`, SwiftShader software GL. Existing AVD data was retained. The initial process disappeared and a 2 GB boot showed a **System UI ANR**, captured as diagnostic evidence. Restarted the same AVD using runtime `-memory 4096 -no-window -no-snapshot-load -gpu swiftshader -grpc 8554`; no AVD config edit or wipe. Final measured native run used 4 GB (reported MemTotal ~4,013,816 kB). Local emulator gRPC had no token property on this launch; the helper supports either the prior token or local connection. No credentials are logged or bundled.

Matrix uses density 320 (2 px/dp): **720×1560 px = 360×780 dp**, **786×1704 px = 393×852 dp**. Font scale 1.0/1.3. All sixteen Composer/Sound/Root/Scale matrix PNG dimensions are checked in [scene/layout validation](evidence/SCENE_AND_LAYOUT_VALIDATION.json). Native Home captures include both widths and font scales; onboarding Hear/Shape/Share are captured at 393dp. Codex visually reviewed Composer/selector at 360/1.3 and German/Japanese states. Full accessibility/native-speaker approval remains pending.

| Executed journey | Result and evidence |
|---|---|
| Slow held Balls/BPM/Delta while playing | PASS. Six unmodified PNGs captured 1.3/2.6 s into four-second ADB swipe processes, before release; 20 s native video. Final trace: **72 applied snapshots, 3 commits, 0 new AudioTrack starts during gestures**. [Results](evidence/LIVE_DRAG_RESULTS.json), [trace](evidence/LIVE_TRACE.txt), [video](evidence/live_drag_393.mp4). |
| Rapid drag, pause and background | PASS. Eight 180 ms BPM sweeps, paused Balls edit, Resume and Home/background/return. No error/underrun notice in final run; background returns paused. Two frozen scene crops are pixel-identical. [Final script/log](FINAL_NATIVE_RUN.log), [results](evidence/FINAL_NATIVE_RESULTS.json). |
| Four actual sounds/templates | PASS for generated signal/selection. Default Piano, Glass Garden/Music Box, Violet Cascade/Kalimba, Cyan Constellation/Warm Glass all played and were captured through emulator output. Listening acceptance PENDING. |
| Root/Scale/Sound UI | PASS for native selection and matrix captures; C major + Kalimba persisted in R2 test composition. Bottom sheets scroll and dismiss; final matrices capture actual controls. |
| Control bounds | PASS for native Balls2/12 during playback, Master0 readout and Glow10/100. [Results](evidence/BOUND_CONTROL_RESULTS.json) and named bound screenshots. |
| Save/Reopen and R1 compatibility | PASS. Reopened original `Precision_01A` (10 balls,119 BPM,delta30,Crystal Bell); actual playback and alias selector captured. New R2 row saved/reopened and later updated; ID and createdAt retained, updatedAt advanced. **Both original rows remain byte-for-byte identical as SQL field tuples**, total now three with one R2 test row. [Storage results](evidence/STORAGE_LOCALE_RESULTS.json). |
| Locale/draft/onboarding | PASS for German/Japanese activity recreation preserving dirty R2 title/parameters, return to English, Save, replay all three onboarding pages and return to prior route. Completed onboarding still skipped on cold launch. [Screenshots](evidence/), [script](storage_locale_smoke.py). |
| Data/environment restoration | No data/volume wipe/change. Final state: English, font1.0,786×1704,density320, Home, playback stopped. One named R2 test creation remains for owner review. |

Exact ADB interactions are reproduced in [native helpers](native_smoke.py), [final native run](final_native_evidence.py), [held-drag helper](live_drag_smoke.py), [layout helper](layout_smoke.py), [storage/locale helper](storage_locale_smoke.py) and [ADB transcript](evidence/ADB_COMMANDS.log). The transcript begins after initial harness setup; earlier install/start commands are recorded above and in run logs.

## Captured output and objective levels

Offline targets were set before acceptance: 12 s template RMS −26..−8 dBFS, peak below −0.7 dBFS, finite and no full-scale samples. Final offline RMS: Piano −12.37, Music Box −13.44, Kalimba −11.77, Warm Glass −9.28 dBFS; clipping count zero for all. [Measured CSV](evidence/OFFLINE_PCM_MEASUREMENTS.csv).

Final actual native capture via official SDK emulator controller output, 48 kHz stereo PCM16, no host microphone/audio capture:

| Program / settings | Seconds | RMS dBFS | Peak dBFS | Full-scale samples |
|---|---:|---:|---:|---:|
| Default Piano /84/A minor pentatonic/8 | 12.000 | −12.30 | −1.96 | 0 |
| Music Box /64/C major/6 | 12.010 | −13.30 | −3.54 | 0 |
| Kalimba /112/D natural minor/10 | 8.002 | −11.80 | −2.09 | 0 |
| Warm Glass /96/G minor pentatonic/12 | 8.008 | −9.04 | −1.25 | 0 |

Individual `native_*.json` contain raw bytes, packets, peak/RMS and SHA-256; matching WAVs are supplied under evidence. The longest exact-zero stereo frame run is at most **0.042 ms**, a limited silence proxy rather than dropout/listening certification. Native capture starts after playback begins and is not claimed bit-identical between runs; fixed-composition JVM rendering is deterministic. `capture_emulator_audio.py` plus the final run script reproduce the capture procedure. Video is visual-only, not muxed audio export. Neither evidence artifact adds a user-facing export feature.

## Corrections and explicit limits

Iteration logs remain. The improved voice-steal implementation initially broke exact R1 resume replay; expiring voices during reconstruction fixed it. An all-root pitch bound test caught two low-register edge notes; octave lifting fixed them. The 100 ms audio candidate showed underruns during UI automation; final buffer is 200 ms and trail rendering uses four continuous line bands instead of sixteen disc draws per ball. Final short drag/template run has no displayed underruns or AudioRuntime failure; it does not prove all-device dropout freedom.

Harness corrections: main DB without its WAL initially lacked tables; a consistent DB/WAL copy recovered original rows, without changing data. First screenrecord used odd width393, rejected by AVC; final width392 succeeds. An initial matrix height mistakenly doubled the target; all sixteen captures were replaced with exact target sizes. Locale screenshots were initially taken before route idle; the helper now waits for UI hierarchy before pixels, and the German/Japanese Composer images were refreshed. Importing an unguarded smoke helper attempted a missing Back on Home; it was guarded before reuse. None of these attempts is counted as a successful native result.

**NOT RUN / not certified:** physical device and subjective headphone/speaker listening, acoustic/Bluetooth latency, long-session thermal/CPU/rollover soak, real incoming focus/headset interruption, TalkBack gestures, full simultaneous multi-touch/scroll matrix, process-death unsaved recovery, API29–32 locale runtime and seven-language native proofreading. No Android instrumentation APK/tests were compiled or executed; lint's AndroidTest analysis is not instrumentation execution. No release build, export, ads/camera/ML or competitor runtime parity audition was attempted.

Final source/artifact integrity is independent of a concurrently changed reference folder: one inventoried competitor ZIP is missing and forty JPEG references appeared outside R2 operations. None is restored, deleted or bundled by R2. See [external-reference record](CONCURRENT_REFERENCE_CHANGES.json). The owner subsequently confirmed that this reference replacement was theirs and instructed preserving it. The other 443 unchanged baseline files and 15 authorized source/resource modifications are checked; R2 preservation passes with the documented owner-authorized reference exception. This follow-up changes documentation/package metadata only; no Android build or emulator test was rerun and the APK remains byte-identical.

**Owner UAT remains PENDING. Stop at R2.**
