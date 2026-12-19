# Executed build, native and regression evidence

13 November 2026 · POCO_F5_PRO / emulator-5554 / Android API36 x86_64 emulator.
Existing JDK17/Gradle8.14.3/AGP8.13.2/Kotlin2.3.21 toolchain retained; no upgrade.

```powershell
.\gradlew.bat :music:test :app:assembleDebug :app:assembleDebugAndroidTest :app:lintDebug '-PkineticTestRunner=com.kineticmusic.pendulum.EditorVerification' --console=plain
py -3 -X utf8 docs/reports/phase_03b_r1/polish_evidence.py
py -3 -X utf8 docs/reports/phase_03b_r1/delivery_qa.py
py -3 -X utf8 docs/reports/phase_03b_r1/storage_ui.py
py -3 -X utf8 docs/reports/phase_03b_r1/restore_device.py
```

Final build log:BUILD_HERO_FILTER_FINAL.log, BUILD SUCCESSFUL, exit0. This final
UI-only correction reuses the previously executed 38 JVM test results. The detached
delivery_qa.py runner sequentially rechecks the installed final APK; per-stage logs
and completion SHA are in DELIVERY_QA_FINAL.log and DELIVERY_QA_COMPLETE.json.
MACHINE_VALIDATION.json and seven copied JUnit XML files show 38 executed tests,
0 failures,0 errors,0 skips. Six new tests cover exact40-step history/branching,
failed edits, notes/rests/timing/dynamics, phrase paste/undo, serialization and edited
PCM distinctness/block equality. All 32 historical tests remain green.

Lint:0 errors/69 warnings.
Categories:{"UnusedAttribute": 1, "AndroidGradlePluginVersion": 1, "GradleDependency": 6, "ConfigurationScreenWidthHeight": 6, "ModifierParameter": 3, "PluralsCandidate": 2, "DataExtractionRules": 1, "UnusedResources": 39, "IconLauncherShape": 1, "ViewConstructor": 1, "UseKtx": 8}. Historical unused
assets/strings remain intentionally preserved. No lint baseline/global error
disable was introduced. New editor strings use an explicit scoped English fallback
with MissingTranslation annotation; no translation or proofreading is fabricated.

Native EditorVerification uses actual VM, AudioTrack, Room, DataStore-backed app,
production WAV/MP4 controllers, EGL/AVC/AAC/muxer and Android decoder. Status:
PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING. It saves/copies only new UUIDs and removes those two isolated
QA records. Source catalog and existing records are not modified. Source WAV SHA:
`f922de1aafd5e1823dc5b631ad3eaae870a9db290ae6d35a6395d97d6377b15d`; edited WAV SHA:`74029482b76cfdf011fbef30ddb5ead0bf54e76f7f663b96b4c664461d853278`.
Native MP4 contains 450 AVC frames, 720×1280/30fps and stereo 48kHz AAC; decoded
comparison samples start/middle/end against the edited score. Full values, exact
lag/correlation and files are in VALIDATION.json and edited_30s.wav/edited_15s.mp4.
The shared gate rejects overlapping jobs; video120s cancellation is tested, not
reported as completed120s export. Native legacy runner:PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING.

Catalog regression:geometry.csv/templates.csv/palettes.csv/program_measurements.csv
are byte-identical to prior first-party evidence, including all 20 PCM SHA values.
ENGINE_BASELINE_PRESERVATION.json verifies 16 unchanged protected source files;
Room v1 schema and codec remain unchanged. OWNER_DATA_FINAL.json records per-row
digest preservation. No uninstall/clear-data/wipe/database replacement was used.
UI storage check:PASS_EXECUTED_UI_STORAGE_OWNER_UAT_PENDING. This actually restarts the app after Save,
reopens and auditions the saved score, creates a new unique copy through the native
Save dialog, checks exact persisted score/settings, then removes only its own rows.

Layout:4/4 width/font combinations completed; LAYOUT_RESULTS.json lists
actual assertions. Before/after frames use matched480dp default viewport; matrix
frames use360/393dp and1.0/1.3. Export UI:PASS_EXECUTED_UI_ASSERTIONS_OWNER_UAT_PENDING. TalkBack:
PARTIAL; the final check uses single adb-injected taps while the service
is bound, checks principal labels and native actions, and does not certify
TalkBack explore-by-touch/double-tap gestures, speech or complete accessibility.
Manual speech/gesture UAT remains NOT RUN. Keyboard/landscape captures are actual frames;
inspect viewport evidence before inferring broad landscape/editor coverage.
Final observed service-on input results: Audition=True,
Pause=False, Save dialog=True.
Pause activation remains unconfirmed in this limited automated check; normal
Composer/editor pause was verified separately. Do not treat this as full accessibility PASS.
Initial TalkBack gesture attempts were occluded by Android Accessibility Suite's
notification permission dialog. The final retry temporarily suppressed that prompt
without granting notifications and restored the exact original permission flags.
Its observed actions and restoration checks are in TALKBACK_RESULTS.json; initial
PARTIAL records/logs are retained separately, not relabelled as passing evidence.
Earlier repeated injected taps are not treated as real TalkBack double-tap proof.
The 360dp/1.0 case completed in two recorded parts after a dialog-dismissal timing
retry in automation. Its editor assertions/frames precede the retained retry log;
Settings/language/library frames were completed by resume_layout_case.py. Remaining
cases use explicit dialog-state waits. LAYOUT_RESULTS.json records this distinction.
FINAL_DEVICE_RESTORE.json verifies the original1440×3200/density480, font1.0,
free rotation, original TalkBack service settings and StickyKeys=1 are restored.
owner_ready_home.png is the final native screen left ready for owner review.
Integrity collection found7 helper-command lines appended to the historical03A
ADB log. Its complete original59293-byte prefix matched the baseline SHA exactly;
only the464-byte phase append was recovered into this phase's evidence and the
historical file restored byte-for-byte. HISTORICAL_LOG_RESTORATION.json and
PROTECTED_BASELINE_VALIDATION.json record the recovery and final preservation.

Earlier failed selectors, oversized trials, a Composer image-measurement regression
and rejected warm palette attempts are retained as clearly separate logs/trials.
They are not final PASS evidence. No physical-device owner UAT, full hardware-key
exercise, unsaved-draft process-kill restore or long02B owner acceptance is asserted.
