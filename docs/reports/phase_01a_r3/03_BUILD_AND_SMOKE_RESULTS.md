# Phase 01A-R3 — Executed build and native smoke

12 November 2026, Asia/Jakarta. **Technical build/JVM/native smoke PASS; owner UAT PENDING.** Exact logs, native PNG/XML and result JSON are delivered. This is not an aesthetic/listening or all-device acceptance claim.

## Build and signing

Retained toolchain: JDK 17.0.20+8, wrapper Gradle 8.14.3, AGP 8.13.2, Kotlin/Compose compiler 2.3.21, KSP 2.3.10, compile/target SDK 36, build tools 36.0.0, minSdk 29. No dependency upgrade. Debug ID `com.kineticmusic.pendulum.debug`; versionName `0.1.0-01A-R3`; unchanged versionCode/schema/signing key. No release build or publication.

Actual executed commands:

```powershell
.\gradlew.bat :music:test :app:assembleDebug :app:lintDebug
.\gradlew.bat :app:assembleDebug :app:lintDebug :music:test --rerun-tasks
.\gradlew.bat -I docs\reports\phase_01a_r3\runtime_inventory.init.gradle :app:r3RuntimeInventory
adb install -r app\build\outputs\apk\debug\app-debug.apk
adb shell am start -W -n com.kineticmusic.pendulum.debug/com.kineticmusic.pendulum.MainActivity
& "$env:ANDROID_HOME\build-tools\36.0.0\apksigner.bat" verify --print-certs app\build\outputs\apk\debug\app-debug.apk
py -3 docs\reports\phase_01a_r3\run_native_smoke.py
py -3 docs\reports\phase_01a_r3\layout_and_final_smoke.py
py -3 docs\reports\phase_01a_r3\validate_content.py
py -3 docs\reports\phase_01a_r3\package_delta.py
py -3 docs\reports\phase_01a_r3\package_delta.py --verify
```

| Check | Actual result | Evidence |
|---|---|---|
| Initial compile/build/lint | Exit 0; BUILD SUCCESSFUL, 11 s | `BUILD_INITIAL.log` |
| Full rebuild and actual JVM rerun | Exit 0; 53 tasks executed, 21 s | `BUILD_VERIFIED.log`, two copied `evidence/TEST-*.xml` |
| Dialog-title/complete-notice build | Exit 0; BUILD SUCCESSFUL, 9 s | `BUILD_FINAL.log` |
| Final notice-attribution wording build | Exit 0; BUILD SUCCESSFUL, 8 s | `BUILD_HANDOVER.log` |
| Existing music tests | **7 executed, 0 failure/error/skipped**: 3 timeline/transport/PCM tests and 4 R2 live/legacy/voice tests | `evidence/TEST-*.xml`; not merely compiled |
| Lint | **0 errors, 24 warnings**, no suppression or MissingTranslation error | `evidence/LINT_RESULTS.txt` |
| Install and launch | Update installs returned Success; initial cold launch Status ok, 763 ms; final install/Home/notices smoke PASS | `INSTALL_FINAL.log`, `INSTALL_HANDOVER.log`, `evidence/HANDOVER_INSTALL_SMOKE.json`, ADB transcript |
| APK signature | Verification exit 0, existing Android Debug certificate SHA-256 `3fccc7d6cdf548cb3338f66d8b637438da565cb9e256fd002be91e9c61af3ba7` | `evidence/APK_SIGNATURE.txt` |

Lint warnings: 7 unused preserved resources, 6 pinned dependency suggestions, 5 configuration screen-size guidance, and one each locale attribute/API guidance, AGP update, modifier parameter ordering, backup extraction metadata, provisional launcher shape and programmatic View constructor. They are recorded rather than hidden; no new toolchain/dependency versions were introduced.

The Windows `python` app-execution alias was unavailable; all successful helper invocations used the existing `py -3` launcher (Python 3.13.15). A first console-only print hit cp1252 on a decorative arrow; UTF-8/ASCII-safe output corrected the harness. Neither event was an app failure. No package install was needed for Pillow or the existing emulator gRPC helper dependencies.

## Actual emulator journeys

Existing AVD `Kinetic_Phase_01A_API36`, API 36/google_apis x86_64, software GL, retained app data. Read-only environment details are captured separately. No wipe, uninstall, clear-data, volume change or AVD configuration edit. Density override 320; normal 786×1704 pixels = 393×852 dp. Matrix also uses 720×1560 = 360×780 dp and font scales 1.0/1.3. Final state is English/Home, 393dp, font 1.0, playback paused.

The main native suite [log](NATIVE_SMOKE_RUN.log) records **20 PASS checks**, with structured [results](evidence/NATIVE_SMOKE_RESULTS.json): Home, Templates, actual playback, expanded mode retaining playback/hiding tabs, Back restoring controls, sound selection, real save/library row, sound/volume reopen, rename, cancelled delete, German and Japanese recreation retaining composition, onboarding replay return, Android sharesheet launch, visibly draft privacy, packaged licenses, real R3 version, dirty Keep editing, process-restart reopen and byte-identical preservation of the three prior Room rows.

Final focused suite [log](FINAL_SMOKE_RUN.log) and [results](evidence/FINAL_SMOKE_RESULTS.json): corrected Save/Rename/Delete/unsaved dialog screenshots; actual confirmed deletion of the **disposable `R3_Delete_Smoke`** row; complete packaged-notice route; **18 real layout captures** (Home, Settings, language picker, composer, expanded composer, dialog × 360/font1.0, 360/font1.3, 393/font1.3); native expanded playback audio capture; controls restoration and background pause; retained R3 volume/timbre and all original Room rows.

`R3_Premium_UX_Reviewed` remains as a named review melody (Kalimba, masterVolume 71). The three baseline R1/R2 tuples remain identical, including their IDs, dates and composition JSON. Consistent DB/WAL copies used for comparison stay in task-specific TEMP folders; no DB binary is delivered. A separate disposable R3 test row was deleted through the actual confirmation UI. Baseline data was not cleared to force an empty screen; that fresh-profile path remains owner UAT.

Evidence includes at least Home, Templates, populated My Creations, Settings, normal/expanded composer and premium dialog. Screenshots are raw emulator captures, not imagegen mockups. A derived review grid is supplementary and labelled accordingly. The 360/font1.3 composer, dialog and Settings screenshots were visually inspected; controls and lower form content scroll. Full TalkBack, all locale/width combinations and fresh-profile empty-state interaction are not claimed.

After the matrix/audio suite, the license introduction was corrected to describe official Maven metadata accurately. [APK content comparison](evidence/APK_FINAL_CONTENT_COMPARISON.json) proves **the only changed APK entry is `assets/information/open_source_notices.txt`; all DEX, resources and artwork remain identical**. The resulting exact handover APK was rebuilt, reinstalled, started and its updated notices opened/captured. No new UI or audio code followed the matrix test.

## Actual signal and limits

`capture_emulator_audio.py` captures only the emulator's generated output through the SDK emulator-controller gRPC; no host microphone or host audio is recorded. It reuses existing host-side tooling and adds no app/backend dependency. This is **test evidence**, not a user-facing WAV export feature.

Expanded-player output: **6.007770833 s**, 48 kHz stereo PCM16, **RMS −12.5296 dBFS**, **peak −2.6683 dBFS**, **0 full-scale samples**. [WAV](evidence/expanded_native_audio.wav) and [measurements](evidence/expanded_native_audio.json), SHA-256 `9c10a32d48ea12e09d669c602407164d6f6f21e9f5615653efd30e367911e0dd`. This verifies non-silent output while expanded; it does not certify listening comfort, hardware latency, transition phase continuity at sample granularity, zero underruns on all devices or a 10-minute soak. Audio/timeline code is unchanged from R2; existing seven music regressions passed at this source.

Content validation additionally checks all new locale keys/format placeholders, WebP magic/dimensions/bytes/hashes, 101 license records, image/XML validity, actual matrix dimensions, mandatory screenshots, result JSON, copied JVM results and captured PCM metrics. Packaging validates the complete protected baseline, exact changed-files-only membership and relative safe ZIP paths, CRC and disk/SHA equality. Container hashes are recorded separately in `handover/phase_01a_r3/DELIVERY_INTEGRITY.json`.

No instrumentation tests were compiled/executed, and lint's AndroidTest analysis is not execution. Physical-device/older-API UAT, native-speaker approval, legal publication, TalkBack and performance/listening soak remain pending. **Overall phase: PARTIAL until owner UAT. STOP at the R3 review gate.**
