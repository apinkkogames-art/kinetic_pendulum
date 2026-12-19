# Executed build/test/native export evidence — PARTIAL

Windows PowerShell; verified POCO_F5_PRO serial emulator-5556, then emulator-5554
after the interruption/restart, API36. This is an
emulator, not physical POCO hardware. No volume setter, uninstall, data clearing,
Git mutation, competitor sample reuse or fabricated media output.

## Builds and JVM

Executed `.\gradlew.bat :music:test` (initial log),20 actual JVM tests, all pass.
Executed final `.\gradlew.bat :music:test :app:assembleDebug :app:lintDebug :app:assembleDebugAndroidTest`,
exit0. Intermediate BUILD_FINAL has an UP-TO-DATE JVM task; BUILD_FINAL_PARITY
actually reruns all20 after adding host/native exact-parity artifacts. Counts are
20 distinct test methods, not a doubled count for reruns.
`MUSIC_TEST_INITIAL.log`, `BUILD_FINAL.log`, `BUILD_FINAL_PARITY.log`, copied TEST-*.xml and
STRUCTURAL_VALIDATION.json contain evidence. Android-test APK compilation alone
is NOT Android test execution; actual custom runner results are separate below.
The final UI build is BUILD_PREMIUM_OPAQUE_FINAL.log. To reproduce the WAV runner,
use ` .\gradlew.bat :app:assembleDebugAndroidTest '-PkineticTestRunner=com.kineticmusic.pendulum.WavExportVerification' `,
install the separate test APK with `adb -s SERIAL install -r`, then execute
`adb -s SERIAL shell am instrument -w -e uri CONTENT_URI com.kineticmusic.pendulum.debug.test/com.kineticmusic.pendulum.WavExportVerification`.
Choose SERIAL by `emu avd name` and use a genuine UI-exported30s template CONTENT_URI.
Without the opt-in property the original EndpointCalibration runner is retained.

Lint0 errors/41 warnings. Existing baseline warning classes remain;
no lint baseline/suppression or dependency upgrade was used. Initial Compose lint
error from context.getString was fixed with stringResource. Initial black text in
the native dialog was found in screenshots and fixed with LocalContentColor.
Candidate failures and harness timing/label corrections are retained in logs.

JVM independent Python wave/struct decoder verifies all four exact durations in
JVM_INDEPENDENT_DECODER.json. JVM_20_PROGRAMS.csv records PCM peak/RMS/hash for all
20 programs at master100. Block-size/dense voice-stealing reruns are byte-identical;
master0 is digital silence. Direct PcmSynth parity, all current scales/extremes,
visual independence, fade, invalid floats/endpoints, stream closure and concurrency
are separate focused test methods (8 new +12 existing total20).
JVM_ANDROID_EXACT_PARITY.json additionally proves the host-rendered first two
templates match the real Android UI WAVs byte for byte, including their SHA-256.

## Genuine Composer-produced files

| Evidence file | Duration / frames | Bytes | SHA-256 | Peak / RMS |
| --- | --- | --- | --- | --- |
| EVIDENCE_UI_magenta_final_30s.wav | 30 s / 1440000 | 5760044 | d00a4dc9853cf07d4892e9ca4f88a087f89b83bc807c0ceec3d3bab01af632f0 | 0.83587646 / 0.24204138 |
| EVIDENCE_UI_glass_final_30s.wav | 30 s / 1440000 | 5760044 | 8bbbba45e94becb4c551d9c370588ed99e4cc786d6e96f97fcd2891f0c37b91d | 0.73333740 / 0.21499879 |

All above are48000Hz, format tag1 PCM16 little endian, two populated identical
channels, align4, byteRate192000, last frame[0,0], full-scale sample count0. Python
decoder separately seeks/decodes start/middle/end. Their real URI, actual filename,
Music/Kinetic Music/ relative path and IS_PENDING0 are in NATIVE_EXPORTS.json.
Provider MIME is audio/x-wav. Evidence filenames are explicitly QA copies, distinct
from the product's actual MediaStore filenames. Only first-party templates/new QA
creations appear in evidence audio; no owner-private sound/database is packaged.

Magenta's paused and concurrent candidate exports had identical SHA-256, but the
concurrent candidate accumulated underruns and is superseded by disclosed pause.
TWO_TEMPLATE_EXPORT_BUILD.json records the earlier installed candidate APK. Core
02A lifecycle/custom/SAF tests used the subsequent37,001,051-byte APK. The later
owner-directed Lottie/contrast/opaque-window revision has its own native UI and
instrumentation evidence, plus unchanged DSP/WAV/storage source hashes. Final
installed artifact equality is recorded separately. Do not relabel earlier tests
as having used the later APK. A failed fixed500ms MediaPlayer startup assumption
was replaced with bounded waiting for actual playback/seek progress, not a timer
that invents success. Native Lottie parser probes and real UI motion are separate.

Glass Garden ACTION_VIEW opens installed YouTube Music's actual audio preview,
shows0:30 duration and advancing playback. Share chooser contains the real WAV and
Android targets; cancellation returns without losing Composer. Native screenshots
and EXTERNAL_PLAYER_DUMP accompany the JSON. These prove native handling, not
physical speaker listening or owner musical-quality approval.

## Additional actual native evidence

Lifecycle result: **PRESENT** — NATIVE_LIFECYCLE_RESULTS.json.
SAF/layout result: **PRESENT** — NATIVE_SAF_LAYOUT_RESULTS.json.
Custom draft/saved result: **PRESENT** — NATIVE_CUSTOM_RESULTS.json.
Executed Android custom instrumentation: **PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING**.

The custom instrumentation is one invocation with multiple assertions, not an
invented JUnit test count. It validates actual pending deletion on cancellation,
second-request rejection, picker cancel settings, missing-provider failure/cleanup
warning, Android metadata decoding and genuine MediaPlayer play/seek start/middle/
end on a Composer-created WAV. Actual executed output is the sole authority.

Native lifecycle QA covers UI Cancel, retry, settled background cancellation,
rotation retaining the same single URI/job and journal recovery after forced
process death. Harness initially returned Home too quickly to trigger onStop;
the settled transition is tested explicitly and failed attempts remain distinguishable.
Custom QA uses unusual BPM/scale/Koto/master volume/Helix Bloom and verifies no
Room write for unsaved export, then an explicit02A_QA_CUSTOM save and unchanged
saved-row ID/title/timestamps/payload after export/reopen. Original rows are checked
independently by digests; private SQLite snapshots stay under TEMP.

Layout target is360/393dp × font1.0/1.3, long filenames, keyboard and representative
German, with display/font/app locale restored afterward. This is representative
native evidence only, not native-speaker proofreading or full accessibility sign-off.
Read the JSON for completed assertions rather than inferring success from screenshots.

## Preservation, signing and unrun cases

Final APK 36958084 bytes; SHA-256 `b6edb8e11b502d34ccb6c915c5e7723b334139ed54a3a6a2038106608963fa7b`.
apksigner verifies the APK and the original debug certificate identity matches R3R1.
Final installed APK hash is independently checked against the build artifact.
Original core/Room/renderer/catalog/authorities/old deliveries and POCO runner have
matching baseline hashes. Device row preservation: `{"baselineCount":4,"currentCount":1,"allOriginalRowsUnchanged":false,"sameRows":false,"mediaVolumeBefore":{"current":15,"max":15},"mediaVolumeNow":{"current":5,"max":15},"resumedSnapshotBaselineCount":1,"allActiveSessionRowsUnchanged":true,"snapshotDiffersFromEarlierSession":true,"activeSessionVolumeBefore":{"current":5,"max":15}}`.
The resumed AVD contained the old R3 APK (its hash matches the preserved R3 handover)
and only one row BEFORE final install-r. Earlier session evidence preserved all
four preflight rows plus the explicit new QA row; the resumed-session check preserves
the one row it received. The changed snapshot, not a claimed five-row current state,
is recorded in RESUMED_AVD_BASELINE/SESSION_RESUME_VERIFICATION. No database restore
was performed; owner must review cross-snapshot recovery separately.

**NOT RUN:** requested native media5/15 vs12/15 A/B (permission to change volume
not provided; earlier15/15 and resumed5/15 left unchanged), physical hardware acoustic/performance/
thermal/long-run checks, API29 physical/provider matrix, all-locale proofreading/
TalkBack and subjective entire19-animation/20-program acceptance. SAF destructive
provider failure/OS death may require manual removal as documented. No MP4 tests
or functionality. These limits keep phase status PARTIAL; owner UAT remains PENDING.
