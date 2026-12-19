# Build and native smoke results — PHASE 01A-R1

Technical gates: **PASS**. Owner/device UAT: **PENDING**. Date: 12 November 2026 (Asia/Jakarta). Exact toolchain and algorithm decisions: [ADR](02_ARCHITECTURE_AND_TIMELINE_ADR.md).

## Commands and build results

Executed in PowerShell from `D:\PROJECT\KINETIC_PENDULUM`:

```powershell
.\gradlew.bat :app:assembleDebug :app:lintDebug :music:test --console plain
.\gradlew.bat :app:assembleDebug :app:lintDebug --console plain
adb -s emulator-5556 install -r app\build\outputs\apk\debug\app-debug.apk
adb -s emulator-5556 shell am start -W -n com.kineticmusic.pendulum.debug/com.kineticmusic.pendulum.MainActivity
```

[BUILD_VERIFIED.log](BUILD_VERIFIED.log): engine revision plus JVM tests, exit **0**. [BUILD_FINAL_SAMPLE_POSITION.log](BUILD_FINAL_SAMPLE_POSITION.log): final Android source/UI and exact-frame resume correction, exit **0**, BUILD SUCCESSFUL. Final install Success and cold launch Status ok were actually observed. [Lint](evidence/LINT_RESULTS.txt): **0 errors / 15 warnings**, with no baseline/suppression hiding translation errors. [JVM XML](evidence/JVM_RESULTS.xml): **3 tests executed, 0 failures, 0 errors, 0 skips**. They verify ordering/adjacent boundaries, injected monotonic pause/resume/reset and exact PCM equivalence across different block sizes/resume with distinct timbres. Pure music source did not change after this successful execution.

Initial build failed because Compose and domain both expose `Composition`; an explicit domain import fixed it. The first optional lint run found 34 missing translations; catalogs were completed and plural categories corrected. SDK XML-version and unstripped dependency `.so` notices did not block the debug build. No test is called PASS merely because it compiled. No instrumentation suite was authored or run.

## Emulator and actual interactions

SDK image: API 36 google_apis x86_64. Emulator **37.1.11.0**, WHPX/software GL, phase-created `Kinetic_Phase_01A_API36`, 4096 MB and 4 virtual cores. 360dp is 720×1600 at density 320; 393dp is 786×1704 at density 320. Font scales 1.0 and 1.3. No physical device was attached.

The initial pre-existing DreamCompanion AVD showed Process system/System UI ANRs and intermittent UI Automator exit 137, without an app Java crash. Its size/density/font overrides were restored before stopping it. The phase AVD was created separately; no existing AVD config or user database was wiped. Early system-dialog captures are explicitly labeled in evidence and are not counted as successful app screens.

| Check executed | Result / exact observation | Evidence |
|---|---|---|
| First run, 3 onboarding steps, completion | PASS; Hear/Shape/Share, Continue/Get started, Home; completion survives restart. Replay also executed at 393dp/1.3 | onboarding_*_360; delivery_onboarding_*_393_font13 |
| Native Home and Create | PASS; original R1 atmosphere and project art, real navigation into Composer | home_360; delivery_home_393; delivery_home_393_font13 |
| Moving GL | PASS; RGB scene crop differs between actual Play frames; it is an EGL-backed view | delivery_play_a/b_360; SCENE_AND_TRANSPORT_RESULTS.json |
| Pause/Resume/Reset | PASS; paused scene crop byte-identical, Resume visible; Reset clears virtual position. Background/return stays paused | delivery_pause_a/b_360; delivery_background_paused_360 |
| Real audio output | PASS for generated output signal: approximately 5 s of final emulator PCM, 48 kHz stereo capture; exact duration/peak/RMS are in JSON. Human audibility/quality acceptance PENDING | emulator_output.wav; AUDIO_CAPTURE_RESULTS.json; APP_LOGCAT.txt |
| Controls | PASS; committed balls 8→10, BPM 84→119, delta 16→30, A→C, minor pentatonic→major, Neon Pluck→Crystal Bell, intensity 70→91; immutable values drive renderer/audio/save | composer_controls_edited_360; composer_key_scale_delta_360; ROOM_PERSISTENCE_RESULTS.json |
| Room Save/Reopen/Update | PASS; exact playable fields read independently from SQLite after force-stop, stable UUID/createdAt and later updatedAt; reopened in native UI | ROOM_PERSISTENCE_RESULTS.json; delivery_room_reopened_after_restart_393 |
| Save as new / Rename / Delete | PASS; separate original/copy coexisted, copy renamed, cancel retained it, confirm removed it, original retained | delivery_creations_two_360; delivery_delete_confirmation_360; delivery_creations_after_delete_360 |
| Four bundled templates | PASS; each opened, showed expected ball count, played, paused, discarded without mutating bundled data | TEMPLATE_RESULTS.json; template_*.png |
| Offline | PASS; svc wifi/data disabled on isolated emulator, force-stop/cold launch, saved creation reopened and Play succeeded. Bundled Magenta Current also played/reset offline; a final Room save succeeded offline and its exact fields were reread after stopping the app. Merged manifest has no INTERNET permission | offline_saved_reopen_play; delivery_offline_template_reset_393; final_offline_room_save; ROOM_PERSISTENCE_RESULTS.json |
| Seven candidate locale selections | PASS for picker recreation and retained dirty editor; all candidate catalogs remain UNVERIFIED_TRANSLATION | LOCALE_RESULTS.json; language_*_360_font13; delivery_dirty_german_font13; delivery_dirty_before/after_locale |
| Follow system / framework app locale | PASS; empty framework list restored; direct `cmd locale set-app-locales` de-DE propagated to app/picker, returning to System default cleared it | delivery_system_locale_german_393; ADB command output |
| Back / dirty changes / replay | PASS for Keep editing, Discard, leaving a saved creation, settings return, onboarding replay return; edited state survived locale recreation. Dirty-exit Save branch remains an owner checklist item | native XML/screens and executed ADB helper interactions |
| 360/393dp, large text samples | PASS for executed navigation/reachable controls and inspected sample captures; not a complete translated screen/TalkBack certification | Native PNG/XML files |
| Debug APK | PASS: CRC and apksigner exit 0; Android Debug certificate | APK_SIGNATURE.txt; packaging verification |

`native_smoke.py` is a small reusable ADB helper, not a diagnostic app. Commands were invoked from PowerShell Python snippets using this helper. Harness corrections: PowerShell UTF-8 piping was enabled for non-ASCII literals, evidence XML declarations normalized from `utf8` to standards-compliant `utf-8`, and RGB rather than RGBA differences used for actual pixel comparison. A Save-as-new test initially tapped a non-toggleable label and therefore performed the explicitly selected update; the test-only title was restored, the entire checkbox row was made toggleable/accessibly labeled, rebuilt and the separate-ID journey then passed. These failed attempts are not counted as passed product checks.

## Audio capture and limitations

[Capture helper](capture_emulator_audio.py) uses the installed SDK's official emulator_controller.proto and its authenticated local output stream. Host-only grpcio/grpcio-tools 1.85.1 were installed under TEMP; no dependencies/stubs/tokens enter the APK/DELTA. Credentials remain in memory. No microphone/host audio is recorded. The captured WAV is evidence, not a product export feature.

Earlier versions produced 2 then 5 reported underruns while UI automation/compilation shared the emulator host. Final code uses full 200 ms priming and indexed per-sample voice access; no underrun notice appears in the final short transport/template captures. There is no long-session or physical-device no-dropout claim. Acoustic arrival latency, click quality, focus loss from another real app, headset disconnect, thermal/memory/performance, API 29–32 locale runtime, unsupported-region fallback matrix, full process-death dirty recovery, TalkBack and native proofreading are **NOT RUN**. Normal force-stop/restart of saved Room data and activity recreation on locale switching **were** run.

## Packaging reproduction

After reports and separate APK are in place:

```powershell
py -3.13 docs\reports\phase_01a_r1\package_delta.py
py -3.13 docs\reports\phase_01a_r1\package_delta.py --verify
```

The verifier checks all 262 protected baseline hashes; exact image copies; complete locale keys/format placeholders; safe/unique ZIP members; CRC; exact manifest membership including one manifest without its own hash row; per-file SHA/bytes; new-file disk delta; separate APK digest and APK CRC. Container digest/size and final ADD count are emitted after closure and recorded outside ZIP in handover/phase_01a_r1/DELIVERY_INTEGRITY.json. No APK/cache/history/competitor/signing-secret payload enters DELTA.

Owner outcomes remain [PENDING](04_OWNER_EMULATOR_UAT_CHECKLIST.md). **STOP at 01A-R1.**
