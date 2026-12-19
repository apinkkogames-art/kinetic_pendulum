# Build, tests and actual native MP4 evidence

PHASE02B TECHNICAL PASS · OWNER UAT PENDING · 13 November2026 Asia/Jakarta.

## Environment and executed commands

POCO_F5_PRO / emulator-5554 / API36 / sdk_gphone64_x86_64 (emulator).
JDK17.0.20.8, Gradle8.14.3 wrapper, AGP8.13.2, Kotlin2.3.21, KSP2.3.10;
compile/target36, min29, build tools36.0.0. See evidence/ENVIRONMENT.json.

```powershell
$env:ANDROID_HOME = "$env:LOCALAPPDATA\Android\Sdk"
.\gradlew.bat :music:test :app:assembleDebug :app:lintDebug :app:assembleDebugAndroidTest '-PkineticTestRunner=com.kineticmusic.pendulum.Mp4ExportVerification' --console=plain
adb -s emulator-5554 install -r handover/phase_02b/Kinetic_Music_Pendulum_02B_MP4_Export_debug.apk
adb -s emulator-5554 install -r app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk
adb -s emulator-5554 shell am instrument -w -e mode full com.kineticmusic.pendulum.debug.test/com.kineticmusic.pendulum.Mp4ExportVerification
py -3 docs/reports/phase_02b/collect_native_evidence.py
py -3 docs/reports/phase_02b/inspect_mp4_host.py
py -3 docs/reports/phase_02b/native_ui_qa.py
py -3 docs/reports/phase_02b/native_final_ui.py
py -3 docs/reports/phase_02b/native_final_ui.py --finish-lifecycle
adb -s emulator-5554 shell am instrument -w -e mode ui_verify -e uri content://media/external_primary/video/media/139 -e bpm 125 com.kineticmusic.pendulum.debug.test/com.kineticmusic.pendulum.Mp4ExportVerification
adb -s emulator-5554 shell am instrument -w -e mode saved com.kineticmusic.pendulum.debug.test/com.kineticmusic.pendulum.Mp4ExportVerification
adb -s emulator-5554 shell am instrument -w -e mode recovery_prepare com.kineticmusic.pendulum.debug.test/com.kineticmusic.pendulum.Mp4ExportVerification
adb -s emulator-5554 shell am force-stop com.kineticmusic.pendulum.debug
adb -s emulator-5554 shell am start -W -n com.kineticmusic.pendulum.debug/com.kineticmusic.pendulum.MainActivity
adb -s emulator-5554 shell am instrument -w -e mode recovery_verify com.kineticmusic.pendulum.debug.test/com.kineticmusic.pendulum.Mp4ExportVerification
py -3 docs/reports/phase_02b/check_owner_data.py final
py -3 docs/reports/phase_02b/validate_scope.py
```

Successful build logs: BUILD_RENDER, BUILD_PRIMING_FIX, BUILD_FINAL (test/build/lint),
BUILD_DELIVERY (final header build/lint), BUILD_QA_FINAL (auxiliary test APK), all exit0.
The 22-render suite used the engine-equivalent APK immediately before a one-line
header-label correction. The delivered APK then produced the complete15s UI export,
decoded snapshot/sync verification, saved-composition export and final lifecycle QA.
The 24 JVM checks actually executed before later up-to-date task results. Test XMLs
are copied into evidence. Lint XML records 0 errors/46 warnings.
No tests were removed, disabled or weakened. Custom Instrumentation pass/fail comes
from its JSON assertions; shell exit0 alone is insufficient because am instrument
may also exit0 for a failed assertion.

Retained failed logs are authentic: initial PowerShell argument quoting/resource
encoding and a copied BOM prevented early builds; an auxiliary QA import was fixed.
The first actual decoded sync test failed at52.6ms and triggered the priming fix.
The final UI script initially queried pending rows as shell (which omits app-pending
rows); that test assertion failed. It was corrected to read the app's own journal,
and the remaining lifecycle was executed with --finish-lifecycle, including a
landscape bitmap-dimension assertion. The final result JSON is PASS, not inferred.

## Measured output and reproducible methods

Primary machine artifact: [MP4_VALIDATION.json](evidence/MP4_VALIDATION.json).
22 successful renders include all19 patterns; full durations are listed in the
implementation report. Native AVC encoder `c2.android.avc.encoder`, AAC encoder
`c2.android.aac.encoder`, configured video target3500000/VBR mode1 and AAC192000.
Actual extracted AVC profile65536 (constrained baseline), level4096; AAC profile2/LC.
Video firstPTS0 and lastPTS D×1e6−33334, frames D×30. Maximum video cadence error0µs
in MediaExtractor; the host stts table independently confirms cadence within2µs.
AAC firstPTS0; packet counts/lastPTS/duration are recorded per artifact. Most clips
have21.3ms AAC end packetization, while120s has exactly120s metadata. Verification
permits80ms metadata deviation; it does not call all outputs mathematically exact.

MediaMetadataRetriever decodes start/middle/last frames and asserts nonempty, distinct
pixels/hashes. RGB sums, sampled colored pixels and corner RGB are recorded, and all
eight palettes are exercised. [19-pattern contact sheet](evidence/NATIVE_19_PATTERN_FRAMES.jpg)
comes from the actual videos, not standalone preview artwork. True-black GL clear
can decode near black because of AVC quantization. Shared geometry/palette source
and normalized draw-body equality are separately checked.

Five 15/30-second files plus final-APK UI15s are AAC-decoded and correlated with the
original PCM around PhaseSnapshot crossings near start/middle/end. Video decoded
orb neighborhoods at those predicted phases are checked. Across measured points:
audio sample lag [0], drift range0µs, maximum combined error16000.000µs,
minimum correlation0.99918606; tolerance33334µs. This establishes measured sync
for these cases, not acoustic listening quality, subframe perceptual certainty or
60/120-second decoded drift. Actual decoded master-zero peak is0, with both tracks
present. The final unsaved UI BPM125 file passes the same comparison after restart.

Independent host stdlib parser checks moov/mdat, stsd codecs, tkhd dimensions,
mdhd timescale/duration, stsz sample count and stts cadence for seven delivered files.
HOST_ISO_BMFF_VALIDATION.json records the measurements. No FFmpeg was used or needed.
Six full MP4s are separate handover evidence, with EXTERNAL_EVIDENCE_INDEX.json
hashes; development_3s.mp4 is the small in-DELTA reproduction artifact.

## Functional assertions actually executed

NATIVE_FINAL_FULL.log: real 15/30/60/120 MediaStore exports; separate c2 tracks,
decoded motion19 patterns/eight palettes, master0, representative seven programs,
one global gate, immutable snapshot rejection, native MediaPlayer prepared/advancing,
late Cancel preserves success, pending cancellation cleanup and retry settings,
WAV15s SHA equivalence, finalization-cancel/resource-release/retry.

NATIVE_UI_RESULTS.json: native unsaved edit, MP4 Play/Share, WAV discoverability,
all four setup/progress/success layouts, Cancel/Try again, Home cancellation,
WAV Play/Share regression. FINAL_UI_RESULTS.json repeats final-APK screenshots and
15s output, proves installed SHA, long filenames, actual landscape rotation with
the same pending URI, and subsequent cancellation/retry. External viewer hierarchy
packages are Photos for MP4, YouTube Music for WAV, and Android intentresolver for
Share. No recipient/send action was taken. Original display/density/font/rotation
settings were restored.

saved_snapshot.json: read existing saved composition without changing it, complete
MP415s; invalid-FD initialization failure unwinds resources and next render succeeds;
WAV Cancel/Retry and reverse WAV→MP4 gate rejection pass. recovery_prepare/verify:
only a new owned pending row is journaled, process stopped, app relaunched, stale
row absent and journal cleared. Previously published UI file is still readable and
host-copied with the same SHA after recovery. OWNER_DATA_FINAL.json proves all three
active baseline rows and schema1 unchanged. Current system media volume remained5;
no A/B slider experiment was run or claimed.

## Limits / not run

Physical phone, API29 AVD/hardware, vendor encoder delay coverage, long thermal/soak,
full TalkBack/all-locale owner review and manual listening remain NOT RUN/PENDING.
60/120-second files completed, extracted, frame-decoded and playback-start checked;
their PCM correlation drift was not run. All20 programs pass JVM checks; seven are
represented by full native MP4 cases, not a claim of all20 native perceptual review.
No unsupported-codec emulator was available. InvalidFD and cancellation faults were
executed, not an exhaustive storage-full/provider-disconnect fault matrix. A memory
sample and repeated successful release/retry establish a smoke observation, not a
memory-leak/thermal certification. Video SAF/1080p remain optional P1, not enabled.

Final technical gate PASS applies to tested P0 behavior; **OWNER UAT PENDING**.
