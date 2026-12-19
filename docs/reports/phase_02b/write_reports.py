from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[3];REPORT=Path(__file__).parent;OUT=REPORT/'evidence'
def read(name):return json.loads((OUT/name).read_text(encoding='utf8'))
native=read('MP4_VALIDATION.json');scope=read('SCOPE_AND_BUILD_VALIDATION.json');ui=read('NATIVE_UI_RESULTS.json');finalui=read('FINAL_UI_RESULTS.json')
assert all(x['status']=='PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING' for x in [native,ui,finalui,read('ui_verify.json'),read('saved_snapshot.json'),read('recovery_verify.json')])
assert read('HOST_ISO_BMFF_VALIDATION.json')['status']=='PASS' and read('OWNER_DATA_FINAL.json')['unchanged']
apk=ROOT/'handover/phase_02b/Kinetic_Music_Pendulum_02B_MP4_Export_debug.apk';sha=hashlib.sha256(apk.read_bytes()).hexdigest()
assert sha==finalui['installedApkSha256']==scope['installedApkMatchesDeliveredSha256']
points=[p for r in native['renders'] if 'sync' in r for p in r['sync']['points']]+read('ui_verify.json')['sync']['points']
maxerror=max(p['combinedAvErrorUs'] for p in points);lags=sorted({p['audioLagSamples'] for p in points})
drift=max([r['sync']['measuredLagRangeDriftUs'] for r in native['renders'] if 'sync' in r]+[read('ui_verify.json')['sync']['measuredLagRangeDriftUs']])
mincorr=min(p['correlation'] for p in points)
rows=[]
for r in native['renders']:
    if not r['label'].startswith('production_'):continue
    v=next(t for t in r['tracks'] if t['mime']=='video/avc');a=next(t for t in r['tracks'] if t['mime']=='audio/mp4a-latm')
    rows.append(f"| {r['composition']['pattern']} / {r['composition']['timbre']} | {r['selectedSeconds']} | {v['samples']} | {v['durationUs']/1e6:.6f} | {a['samples']} | {a['durationUs']/1e6:.6f} | {r['bytes']} |")
table='\n'.join(rows)
report=f'''# PHASE 02B — TECHNICAL PASS · OWNER UAT PENDING

Kinetic Music: Pendulum · 13 November 2026 · Asia/Jakarta.

Native MP4 export is implemented and executed. Composer Export now offers Audio
(WAV) and Video (MP4); MP4 setup, deterministic offline moving GL plus musical AAC,
real progress, Cancel/Try again, verified MediaStore publication, Play/Open, Share,
Done and Export another work. The fixed P0 quality is portrait 720×1280, 30fps AVC
with 48kHz two-channel AAC-LC. 15/30/60/120-second exports all completed on the AVD.
The accepted WAV journey and chosen-location option remain available.

## Authorization and baseline

The explicit owner request adopts the supplied 02B specification. See
[scoped authorization ADR](../../drafts/v1_1/ADR_02B_OWNER_AUTHORIZATION.md).
Old 00C-only authority/README text is historical; it was preserved, not silently
rewritten. The supplied owner status records accepted 02A 6/6 UAT, superseding the
older report's pending status for that phase only. All 19-mode owner visual review
remains open. Source matches the 02A handoff. Baseline: 1,609 non-generated files,
NO_GIT_REPO, no HEAD, no init/commit/push/reset/clean.

Nine existing files change within the explicit integration scope. Added source is
the shared GL scene, EGL/AVC/AAC/muxer pipeline, video controller/inspection, native
video UI/choice, rational timestamp utility, focused tests and eight 18-key locale
catalogs. Manifest lists exact changed/new files and hashes. Original Music.kt,
InstrumentPrograms, geometry/template/palette catalog, AudioEngine, Room/storage,
schema, manifest/permissions, SDK/build dependencies, original artwork, old reports,
authorities and POCO runner retain baseline hashes. The PCM rendering loop is
unchanged; a frame-count wrapper supports the development render without changing
WAV duration validation or bytes. Live drawing-body comparison passes after timeline
injection and newline normalization.

## Engine and data safety

One frozen current Composition, including unsaved edits, drives PhaseSnapshot and
the existing PCM synth from t=0. EGL renders the same rod/trail/glow/ball geometry
used by Composer, with explicit frame-index PTS. Headerless PCM feeds AAC with
sample-index PTS. Both output formats must exist before MediaMuxer starts. Buffers
and encoder draining are bounded; all GPU/codec/FD resources are owned by the worker.
See [architecture ADR](02_EGL_AVC_AAC_MUXER_ARCHITECTURE_ADR.md).

App-owned WAV and MP4 controllers share one injected gate with no queue. Foreground
only: playback pauses at its position, no automatic resume, recreation retains the
job, background cancels. New pending Video rows are journaled, independently verified
and then published. Cancellation removes only the request's incomplete artifact;
late cancellation preserves committed success. Process restart cleans only owned
pending journal entries. [Storage/cancel details](03_VIDEO_STORAGE_LIFECYCLE_AND_CANCEL.md).

## Executed technical acceptance

- 24 JVM tests: 20 existing plus 4 focused, zero failures/errors/skips. Native custom
  Instrumentation assertions actually executed, beyond compiling the test APK.
- Wrapper assembleDebug, test, lintDebug and test-APK build exit 0. Lint 0 errors,
  {scope['lint']['warnings']} warnings; pinned tools/dependencies unchanged.
- 22 successful measured engine renders include seven full production exports,
  all 19 patterns, all eight palettes, seven representative programs, digital-zero
  master and post-finalization-cancel retry. Separate final-APK UI export and saved
  composition export also pass. Master-zero AAC decodes to peak PCM16=0.
- Actual MediaExtractor track/frame tables, Android decoder frames, MediaPlayer,
  external Photos/YouTube Music viewers and real sharesheets were checked. The
  independent host ISO-BMFF parser passes seven delivered files. No media was sent
  to another person. [Full evidence](04_BUILD_TEST_NATIVE_MP4_EVIDENCE.md).
- AAC priming initially failed sync (52.6ms); corrected and remeasured. Audio lag
  samples across measured points: {lags}. Maximum combined A/V error
  **{maxerror/1000:.6f}ms** against a 33.334ms tolerance; measured lag-range drift
  **{drift}µs**, minimum correlation **{mincorr:.8f}**. These measurements cover five
  15/30-second profiles plus the final 15-second UI draft. 60/120-second frame,
  duration and playback checks pass; decoded sync correlation for those long clips
  was NOT RUN. No claim of sample-perfect AAC or universal codec delay.
- Final installed APK SHA matches the handover. Actual unsaved BPM125 output
  matches expected decoded PCM; a saved snapshot exports without a DB write.
  WAV full15s SHA matches its deterministic renderer; WAV Cancel/Retry and both
  directions of the global gate pass. UI Play/Share WAV remains working.
- Native setup/progress/success screenshots cover 360dp/393dp × font1.0/1.3,
  long filename, Cancel and reachable result actions. Final header is Video (MP4).
  Actual landscape rotation retains the same pending URI; Home cancels. An owned
  pending row is removed after process stop/restart, and published output survives.
- Active owner baseline **three rows** and schema1 are unchanged by final per-row
  digests. This preserves the current AVD, not an assertion about older snapshots.
  No Room/DataStore wipe, destructive migration or system volume change occurred.

## Measured full exports

All rows: 720×1280, AVC video, AAC-LC 48000Hz/two channels, two tracks.

| Pattern / instrument | Selected s | Video frames | Video duration s | AAC packets | AAC duration s | Bytes |
|---|---:|---:|---:|---:|---:|---:|
{table}

## Delivery and limits

APK: `handover/phase_02b/Kinetic_Music_Pendulum_02B_MP4_Export_debug.apk`
({apk.stat().st_size} bytes, SHA-256 `{sha}`). Original debug application ID
`com.kineticmusic.pendulum.debug` and certificate retained. DELTA and exact changed
file counts, closed-container SHA/size and separate evidence hashes are recorded in
`handover/phase_02b/DELIVERY_INTEGRITY.json`, outside the ZIP to avoid recursion.
APK is separate from DELTA; six full first-party sample MP4s are separate in the
handover evidence directory. Large60/120 samples remain on the AVD; exact hashes
and native identifiers are in MP4_VALIDATION.json. A small3s reproduction clip,
decoded frames, UI screenshots, reports, source and authentic logs are in DELTA.

Evidence is API36 POCO_F5_PRO **emulator**, not physical POCO hardware. API29/vendor
hardware, physical listening/thermals, full 19-mode owner aesthetics, full TalkBack,
native-speaker localization and long-session soak remain NOT RUN/OWNER PENDING.
1080p and video SAF are optional P1 and absent. Seven draft locales are marked
UNVERIFIED_TRANSLATION. This does not self-approve owner UAT or universal codecs.

Use [Indonesian UAT checklist](05_OWNER_POCO_UAT_CHECKLIST_ID.md).
**STOP after PHASE 02B. No next phase or Git mutation is authorized.**
'''
(REPORT/'01_PHASE_02B_MP4_EXPORT_IMPLEMENTATION_REPORT.md').write_text(report,encoding='utf8')
evidence=f'''# Build, tests and actual native MP4 evidence

PHASE02B TECHNICAL PASS · OWNER UAT PENDING · 13 November2026 Asia/Jakarta.

## Environment and executed commands

POCO_F5_PRO / emulator-5554 / API36 / sdk_gphone64_x86_64 (emulator).
JDK17.0.20.8, Gradle8.14.3 wrapper, AGP8.13.2, Kotlin2.3.21, KSP2.3.10;
compile/target36, min29, build tools36.0.0. See evidence/ENVIRONMENT.json.

```powershell
$env:ANDROID_HOME = "$env:LOCALAPPDATA\\Android\\Sdk"
.\\gradlew.bat :music:test :app:assembleDebug :app:lintDebug :app:assembleDebugAndroidTest '-PkineticTestRunner=com.kineticmusic.pendulum.Mp4ExportVerification' --console=plain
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
are copied into evidence. Lint XML records 0 errors/{scope['lint']['warnings']} warnings.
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
audio sample lag {lags}, drift range{drift}µs, maximum combined error{maxerror:.3f}µs,
minimum correlation{mincorr:.8f}; tolerance33334µs. This establishes measured sync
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
'''
(REPORT/'04_BUILD_TEST_NATIVE_MP4_EVIDENCE.md').write_text(evidence,encoding='utf8')
print('Reports written; max AV error us',maxerror,'min correlation',mincorr)
