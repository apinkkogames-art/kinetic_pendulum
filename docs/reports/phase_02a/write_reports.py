"""Write honest handover reports from executed evidence, never from build assumptions."""
from pathlib import Path
import json

OUT=Path(__file__).parent;E=OUT/'evidence'
def load(name):
    p=E/name
    return json.loads(p.read_text(encoding='utf8')) if p.exists() else None
def md(name,text):(OUT/name).write_text(text.strip()+'\n',encoding='utf8')
def main():
    structural=load('STRUCTURAL_VALIDATION.json');assert structural
    exports=load('NATIVE_EXPORTS.json') or []
    lifecycle=load('NATIVE_LIFECYCLE_RESULTS.json')
    saf=load('NATIVE_SAF_LAYOUT_RESULTS.json');custom=load('NATIVE_CUSTOM_RESULTS.json')
    instrumentation=load('ANDROID_INSTRUMENTATION_RESULTS.json')
    premium=load('PREMIUM_UI_RESULTS.json')
    preservation=load('DEVICE_PRESERVATION.json')
    apk=structural['apk']
    matrix='\n'.join(f"| {x['file']} | {x['durationSeconds']:g} s / {x['frames']} | {x['bytes']} | {x['sha256']} | {x['peak']:.8f} / {x['rms']:.8f} |" for x in exports)
    native_status={
       'two_template_native_exports':len(exports)==2,
       'lifecycle':bool(lifecycle),'saf_layout':bool(saf),'custom_draft_saved':bool(custom),
       'instrumentation':bool(instrumentation and instrumentation.get('status')=='PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING'),
       'ownerDirectedPremiumMotionUi':bool(premium)}
    md('01_PHASE_02A_WAV_EXPORT_IMPLEMENTATION_REPORT.md',f'''
# PHASE 02A — PARTIAL · OWNER UAT PENDING

Kinetic Music: Pendulum · 12–13 November2026 · Asia/Jakarta. Delivery13 November2026.

Implemented real native offline WAV export, not microphone/system-audio recording.
Composer Export opens filename, duration, format and size review; real render progress,
Cancel, verified result, Play/Open, Share, Done and Export another follow. Default
MediaStore.Audio output is `Music/Kinetic Music/`. A secondary system CreateDocument
route uses the same renderer. MP4 is absent; no enabled unfinished-format action.
Latest owner steering adds original imagegen artwork, actual native Lottie loading/
result motion, white text/CTA contrast and responsive result actions; see
[premium motion/art report](07_PREMIUM_UI_ASSETS_AND_REVIEW.md). Imagegen makes the
raster art; authored Lottie keyframes animate it. All artwork is bundled offline.

## Authorization, baseline and preservation

The owner's current “Jalankan dengan presisi” adopts the specifically supplied 02A
prompt as scope, not as independent authority. [Scoped authorization ADR](../../drafts/v1_1/ADR_02A_OWNER_AUTHORIZATION.md)
preserves historic 00C-only wording and earlier pending UAT. Exact prompt retained.
Pre-edit baseline: **1,327 files**, latest integrated R3R1 APK/source/report/delta;
`NO_GIT_REPO`, no HEAD and no init/commit/push/reset/clean/branch mutation.

Seven baseline files are intentionally modified: app debug versionName/optional
QA runner selector/Lottie dependency,
application singleton, MainActivity foreground cancellation, ViewModel coordination,
Composer export/covered GL lifecycle/shared content colors, shared CTA contrast,
and append-only open-source notices for Lottie. New renderer, controller, native export
UI, resources, focused tests, scoped ADRs/reports and QA scripts are additions.
All original DSP, event timeline, 19 patterns/templates, 20 programs, eight palettes,
AudioEngine, GL renderer, Room entity/codec/schema1, old reports, authorities,
references, artwork and POCO runner remain byte-identical. Full baseline comparison
is enforced by the packager, not inferred from a successful build.

## Supported behavior and contracts

- 15/30/60/120 seconds exactly; default30. 48,000 Hz, signed PCM16 little endian,
  two identical channels (dual mono), fixed44-byte RIFF/WAVE header.
- One immutable current Composition snapshot at confirmation, including unsaved
  edits. No implicit Save/Room write; filename changes do not rename a composition.
- Shared original PcmSynth/PhaseSnapshot, independent export voice state, bounded
  blocks, deterministic bytes across reruns/block sizes, existing master volume,
  intentional opening interval, final200 ms fade inside the requested duration.
- One app-wide export, no queue. Foreground only; background cancels; rotation
  retains the job; persisted pending MediaStore entries recover after process death.
- Explicit pause policy: export pauses live playback at its position. Resume is a
  deliberate Composer action afterward. Covered GL is detached while the opaque
  dialog is shown; a new surface reads the same engine phase afterward. See
  [resource policy ADR](../../drafts/v1_1/ADR_02A_FOREGROUND_EXPORT_RESOURCE_POLICY.md) and
  [owner motion revision ADR](../../drafts/v1_1/ADR_02A_PREMIUM_EXPORT_MOTION_REVISION.md).

Concurrent playback candidate produced correct bytes but many emulator underruns;
it was rejected as the final behavior. Final tests verify the transparent pause
policy. No claim of smooth concurrent live synthesis or background export.

## Executed validation and gate

JVM: **20 tests,0 failures/errors/skips** (12 existing +8 focused new tests).
Final Windows wrapper build/test/lint and Android-test APK build exit0; lint
**0 errors / {structural['lint']['Warning']} warnings**. New resource catalogs contain42
keys across English and seven draft locales; translations are UNVERIFIED_TRANSLATION.

Native evidence presence (absence means NOT RUN, never PASS):
```json
{json.dumps(native_status,indent=2)}
```

Native POCO serial was emulator-5556, then verified emulator-5554 after restart;
both identified POCO_F5_PRO / API36. UI-produced
Magenta Current and Glass Garden WAVs independently parse and have identical left/
right channels, no full-scale samples and exact30-second duration. Glass Garden
opens and plays in the installed external YouTube Music audio preview. Share opens
the chooser; no message/file was sent. See [executed evidence](04_BUILD_TEST_AND_NATIVE_EXPORT_EVIDENCE.md).

**PARTIAL** is deliberate: the requested native media-volume5/15 versus12/15 A/B
was NOT RUN because changing system volume requires explicit owner permission.
Preflight level was15/15 and resumed snapshot level5/15; neither was modified.
Pure JVM determinism and complete
absence of AudioManager in export prove architectural independence; they are not
misrepresented as that unexecuted native A/B. Physical-device listening/performance,
API29 hardware/provider coverage, full TalkBack/all-locale UAT and owner R3R1
19-mode/instrument visual/listening acceptance remain pending. SAF cloud/provider
deletion and abrupt process-death limitations are documented separately.
After the interruption, POCO loaded an older snapshot: one row and an older APK,
versus five rows at the end of the previous session. RESUMED_AVD_BASELINE.json
records this BEFORE reinstalling the final APK. Earlier checks prove all four
original rows unchanged through that session; resumed checks preserve the one row
present in the older snapshot. No database restore/wipe/migration was performed.
Cross-snapshot owner-data acceptance remains pending; the earlier preservation
PASS does not establish current five-row presence.

## Delivery

Debug APK: `D:\\PROJECT\\KINETIC_PENDULUM\\handover\\phase_02a\\Kinetic_Music_Pendulum_02A_WAV_Export_debug.apk`
— {apk['bytes']} bytes, SHA-256 `{apk['sha256']}`. Original release applicationId and
debug certificate retained; no release signing. DELTA and its closed-container
hash/counts are in `handover/phase_02a/DELIVERY_INTEGRITY.json` outside the archive.
Manifest contains all payload files; its own hash row is omitted to avoid recursion,
as in prior phases. CRC, unique safe paths, exact membership, bytes/SHA and baseline
preservation are rechecked after packaging. APK is delivered separately from DELTA.

Read [Indonesian owner checklist](05_OWNER_POCO_UAT_CHECKLIST_ID.md). No owner
acceptance is inferred from engineering evidence. **STOP: PHASE 02B/MP4 and Git
mutations await separate owner review/authorization.**
''')
    md('02_OFFLINE_AUDIO_RENDER_AND_WAV_FORMAT_ADR.md','''
# ADR 02A — one DSP, sample frames and WAV encoding

Implemented within scoped02A; owner UAT PENDING. Original Music.kt,
InstrumentPrograms.kt and AudioEngine remain unchanged.

`OfflinePcmRenderer.render(composition, seconds, cancellation, progress, sink)`
creates one independent PcmSynth at48kHz and retains it through all blocks. The
existing PhaseSnapshot crossing scheduler, register/motif mapping, voice stealing,
original instrument bank and master-volume behavior are reused. No second scheduler,
instrument implementation, Android dependency, AudioTrack, wall clock or network.
Bank tables are shared read-only; export voice state is private.

Production blocks are1024 mono float frames, converted to reusable interleaved
PCM16 byte buffers. Tests also exercise256/4096/8191 frames; the final partial block
is bounded. Memory does not grow with requested duration. Existing fixed-size
instrument tables/voices remain bounded; no120-second PCM allocation exists in
production. Tests may buffer short outputs to compare them.

`WavFormat` fixes48000Hz, two channels,16 bits, format tag1, blockAlign4 and
byteRate192000. Long arithmetic uses validated15/30/60/120 durations and checked
multiplication, then guards RIFF32-bit sizes. Exact total frames = seconds×48000.

| Seconds | Frames | Data bytes | Total bytes |
| --- | --- | --- | --- |
|15|720000|2880000|2880044|
|30|1440000|5760000|5760044|
|60|2880000|11520000|11520044|
|120|5760000|23040000|23040044|

Standard44-byte header: RIFF size=fileBytes−8, WAVE, fmt size16, PCM tag1,
channels2, sampleRate48000, byteRate192000, align4, bits16, data size=frames×4.
It is correct before the first payload byte; forward-only providers need no seek.

Each finite mono sample is clamped to[−1,1], mapped with32768 for negative values
and32767 for nonnegative values, rounded to signed16 bits and written little endian
twice (left/right). NaN/Infinity or out-of-range synth output fails the export;
it is not silently normalized. No dither. Measurements are over quantized PCM.
The current synth limiter keeps master100 below full scale; master0 is digital
silence. Export never reads Android media volume, route or playback head.

For the last9600 frames (200ms), a deterministic linear factor decreases from1
to0 inclusive; final stereo frame is digital zero. Fade is inside total duration,
not an added tail. Existing voices carry across all block boundaries until that
bounded final fade. First notes retain the original intentional opening interval.

Musical fields: balls/BPM/delta/root/scale/timbre/register/motif/masterVolume.
Pattern/palette/intensity are visual and leave PCM unchanged, verified by tests.
Titles and random collision suffixes are filenames only; WAV contains no variable
metadata. Result includes frames, PCM bytes, rate/channels, peak/RMS, total bytes
and SHA-256. Same snapshot/profile/engine yields identical bytes across block sizes.

`OfflineWavRenderer` owns/closes its OutputStream on success, error and cancellation.
PCM sink consumes buffers synchronously; it must copy if retaining data. Progress
counts frames only after sink.write succeeds; total100% means payload rendered,
while Saving separately verifies persistence/publication. Cooperative token checks
occur between blocks, through provider verification and before publication.

Focused JVM tests verify all20 programs, all scales/extreme controls, exact header/
durations, repeated/block-identical SHA, negative endpoints/nonfinite rejection,
dual mono, master0/non-silence, visual separation, direct live-synth parity from
frame0, fade, closure on cancel/write failure, and the concurrent export gate.
Independent Python wave/struct decoding checks duration/header/PCM separately.

MP4 may consume the same headerless PCM16 sink and frame-derived timestamps.
No MediaCodec/EGL export, video renderer, muxer or MP4 UI is implemented here.
''')
    md('03_STORAGE_LIFECYCLE_AND_CANCELLATION.md','''
# Storage, ownership, lifecycle and cancellation

Application-owned WavExportController provides one ExportGate and one IO scope.
MainActivity/ViewModel/Compose recreation attaches to the same StateFlow/job.
No UI-thread synthesis/storage verification, Room write, worker-per-block or queue.
Filename validation disables invalid/blank/overlong names. Sanitized proposed title
+ random collision suffix + `.wav` avoids overwriting; actual provider display name
is queried and shown. No broad storage/microphone/network/notification permission
or always-running service is added. minSdk29/toolchain remain pinned.

## Primary MediaStore transaction

Insert a NEW owned MediaStore.Audio row on external_primary with MIME audio/wav,
RELATIVE_PATH Music/Kinetic Music/ and IS_PENDING1. Persist its content URI in a
durable SharedPreferences set on IO before streaming. Open via ContentResolver,
write the correct header and bounded PCM blocks, flush and close, then reopen to
compare all header bytes, total bytes and streaming SHA-256. Read actual filename/
relative path. A compare-and-set commit boundary accepts either cancellation or
publication; a tap arriving after publication commits does not undo a finished file.
Clear pending, query IS_PENDING0, then show Success. POCO MediaStore normalizes MIME
to audio/x-wav; real external playback/chooser accept it. User-facing format is WAV.

Cancellation/failure closes the stream and deletes only the URI inserted by this
request. No previous export is overwritten/deleted. Cleanup failure is reported and
the pending journal entry retained for recovery. Multiple failed entries cannot
overwrite one another in the set. A journal-clear failure after success is safe:
recovery sees a published row and never deletes it.

On initialization, only journaled MediaStore URIs whose IS_PENDING is1 AND
OWNER_PACKAGE_NAME equals this package are deleted. Published rows are preserved.
The narrow OS-death window between insert and durable journal commit can leave an
untracked pending row until platform expiry; do not claim arbitrary crash-atomicity.
Actual process-death QA after journal persistence is separate evidence.

## Lifecycle/transport

State: Ready → Picking(optional) → Rendering → Saving → Success, Error or Cancelled.
Frames determine progress, not a timer. Finalized metadata remain in memory until
Done/Export another. No export history/Room schema change is introduced.

Foreground-only: Activity.onStop cancels unless isChangingConfigurations. Actual
rotation keeps the same pending URI/job; no duplicate work or automatic restart.
An extremely brief Home/return can abort the Android stop transition; lifecycle QA
waits for the settled Home transition. Cancelled UI explains actual background stop.
OS process death cannot execute finally; next controller initialization recovers
owned pending media and reports interruption. No background-continuation promise.

The pause policy is disclosed before confirmation. After acquiring the gate,
ViewModel invokes existing AudioEngine.pause, retaining position and composition.
User taps Resume afterward. Cancellation/error also leaves playback deliberately
paused; no silent reset/restart. The covered GL surface is detached during the
final opaque export dialog and recreated on dismissal at the same engine phase.
Source renderer/music phase are unchanged. This addresses static text disappearing
on later animated frames of the translucent-window candidate; see the motion ADR.

## Secondary system document route

ActivityResultContracts.CreateDocument(audio/wav) proposes a unique name. Snapshot
is frozen when this route is confirmed, before the picker. Picker cancellation
returns to the same name/duration; it renders nothing and releases the gate.
Returned URI uses the SAME renderer/header/checksum verification. Success shows
actual filename and chosen-document category; no false Music-folder claim.
System ACTION_CREATE_DOCUMENT resolves name collisions rather than overwriting.

SAF has no MediaStore-style atomic pending flag: selected documents may be visible
while writing. Cooperative cancellation/error calls DocumentsContract.deleteDocument
on only the newly created returned URI. If the provider cannot delete, UI explicitly
warns about the incomplete selected file and never shows Success. Abrupt OS death
while streaming SAF can leave an incomplete document, requiring manual removal.
No universal cloud-provider/offline/delete guarantee is claimed. A picker result
arriving after process death without its snapshot is cleaned/cancelled, never
rendered using a default composition. This last orphan-result safeguard is a final
scoped fix; separate from the earlier two-template candidate evidence.

## Open/share and sources

ACTION_VIEW and ACTION_SEND use the final content URI, audio/wav MIME, ClipData,
EXTRA_STREAM for Send and FLAG_GRANT_READ_URI_PERMISSION. Missing player/security
errors show resource-backed actionable messages. No file:// URI or private-cache
file is called an export. Share chooser is tested by opening then cancelling;
no recipient/message is sent.

Implementation references checked: [Android shared media](https://developer.android.com/training/data-storage/shared/media)
and [system document creation](https://developer.android.com/training/data-storage/shared/documents-files).
The former documents owned media/pending publication without broad storage access;
the latter explains user-selected document access and collision behavior.
''')
    md('04_BUILD_TEST_AND_NATIVE_EXPORT_EVIDENCE.md',f'''
# Executed build/test/native export evidence — PARTIAL

Windows PowerShell; verified POCO_F5_PRO serial emulator-5556, then emulator-5554
after the interruption/restart, API36. This is an
emulator, not physical POCO hardware. No volume setter, uninstall, data clearing,
Git mutation, competitor sample reuse or fabricated media output.

## Builds and JVM

Executed `.\\gradlew.bat :music:test` (initial log),20 actual JVM tests, all pass.
Executed final `.\\gradlew.bat :music:test :app:assembleDebug :app:lintDebug :app:assembleDebugAndroidTest`,
exit0. Intermediate BUILD_FINAL has an UP-TO-DATE JVM task; BUILD_FINAL_PARITY
actually reruns all20 after adding host/native exact-parity artifacts. Counts are
20 distinct test methods, not a doubled count for reruns.
`MUSIC_TEST_INITIAL.log`, `BUILD_FINAL.log`, `BUILD_FINAL_PARITY.log`, copied TEST-*.xml and
STRUCTURAL_VALIDATION.json contain evidence. Android-test APK compilation alone
is NOT Android test execution; actual custom runner results are separate below.
The final UI build is BUILD_PREMIUM_OPAQUE_FINAL.log. To reproduce the WAV runner,
use ` .\\gradlew.bat :app:assembleDebugAndroidTest '-PkineticTestRunner=com.kineticmusic.pendulum.WavExportVerification' `,
install the separate test APK with `adb -s SERIAL install -r`, then execute
`adb -s SERIAL shell am instrument -w -e uri CONTENT_URI com.kineticmusic.pendulum.debug.test/com.kineticmusic.pendulum.WavExportVerification`.
Choose SERIAL by `emu avd name` and use a genuine UI-exported30s template CONTENT_URI.
Without the opt-in property the original EndpointCalibration runner is retained.

Lint0 errors/{structural['lint']['Warning']} warnings. Existing baseline warning classes remain;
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
{matrix}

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

Lifecycle result: **{'PRESENT' if lifecycle else 'NOT RUN / NO RESULT'}** — NATIVE_LIFECYCLE_RESULTS.json.
SAF/layout result: **{'PRESENT' if saf else 'NOT RUN / NO RESULT'}** — NATIVE_SAF_LAYOUT_RESULTS.json.
Custom draft/saved result: **{'PRESENT' if custom else 'NOT RUN / NO RESULT'}** — NATIVE_CUSTOM_RESULTS.json.
Executed Android custom instrumentation: **{instrumentation.get('status') if instrumentation else 'NOT RUN / NO RESULT'}**.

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

Final APK {apk['bytes']} bytes; SHA-256 `{apk['sha256']}`.
apksigner verifies the APK and the original debug certificate identity matches R3R1.
Final installed APK hash is independently checked against the build artifact.
Original core/Room/renderer/catalog/authorities/old deliveries and POCO runner have
matching baseline hashes. Device row preservation: `{json.dumps(preservation,separators=(',',':'))}`.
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
''')
    md('05_OWNER_POCO_UAT_CHECKLIST_ID.md','''
# UAT owner PHASE02A — PENDING

1. Instal sebagai pembaruan tanpa menghapus data. Dari PowerShell proyek:
   `powershell -ExecutionPolicy Bypass -File .\\RUN_POCO_F5_PRO_KINETIC.ps1 -ApkPath 'D:\\PROJECT\\KINETIC_PENDULUM\\handover\\phase_02a\\Kinetic_Music_Pendulum_02A_WAV_Export_debug.apk'`.
   Periksa AVD dengan `adb -s SERIAL emu avd name`. Jangan uninstall/clear data.
2. Buka kreasi lama dan periksa parameter/nama tetap benar. Entri baru
   `02A_QA_CUSTOM`, bila ada, adalah kreasi pengujian yang sengaja disimpan;
   empat baris awal harus tetap utuh. Riwayat penerimaan R3R1 belum otomatis PASS.
3. Templates → Magenta Current/Piano, lalu Glass Garden/Music Box → Export.
   Pilih30s, cek nama/format/lokasi. Export WAV harus menghasilkan file di
   Music/Kinetic Music/. Playback dijeda; posisi disimpan dan tombol Resume
   melanjutkan setelah selesai. Save Composition terpisah dari Export Audio.
4. Uji15/30/60/120s. Ukuran tepat:2.880.044 /5.760.044 /11.520.044 /23.040.044
   byte. Format48kHz, PCM16, dua kanal identik (bukan panning stereo).
   Play/Open, seek awal/tengah/akhir, Share lalu batalkan dan kembali ke Composer.
5. Ubah BPM/Scale/Instrument/volume/Animation hingga19 pilihan; ekspor draft
   tanpa Save harus tidak menambah My Creations. Simpan secara eksplisit, ekspor
   lagi dan pastikan kreasi tersimpan tidak berubah. Tes hasil di telinga Anda.
6. Mulai120s lalu Cancel; tidak boleh ada WAV rusak yang dipublikasikan. Retry
   harus berhasil. Keluar ke Home sampai aplikasi benar-benar berhenti di depan,
   lalu kembali: ekspor harus dibatalkan dengan pesan jelas. Rotasi selama ekspor
   tidak boleh membuat pekerjaan kedua. Tidak ada janji ekspor di background.
7. Save to chosen location → batalkan picker (nama/durasi tetap), lalu pilih
   Downloads dan simpan. Provider tertentu bisa menolak cleanup; jika ada pesan
   file tidak lengkap, hapus file ekspor yang baru itu secara manual di lokasi
   pilihan. Jangan menghapus file lama. Default MediaStore adalah jalur utama.
8. Periksa360/393dp, font1.0/1.3, nama panjang, keyboard dan bahasa Anda. Semua
   terjemahan baru selain sumber Inggris masih UNVERIFIED_TRANSLATION. Periksa
   animasi Lottie loading/hasil dan teks putih saat animasi berjalan lama; artwork
   tidak boleh menutup teks. Progres tetap berasal dari render nyata.
   expanded player, Play/Pause/Reset, slider, Save/Open, Settings dan palette lama.
9. Agen tidak mengubah volume sistem (awal15/15; snapshot yang dimuat ulang5/15).
   Setelah sesi terputus, AVD kembali ke snapshot lama berisi1kreasi, dibanding5
   pada akhir sesi sebelumnya. Database snapshot itu dipertahankan; pemulihan
   lintas-snapshot belum dilakukan. Periksa laporan SESSION_RESUME_VERIFICATION.
   Bila owner mengizinkan dan
   ingin menutup kasus A/B, lakukan sendiri lewat UI Android: ekspor snapshot
   identik pada5/15 lalu12/15; byte/SHA-256 WAV harus sama. Jangan menyamakan
   volume dengar speaker dengan master volume pada file. Kualitas fisik, seluruh
   katalog, TalkBack, bahasa dan performa tetap perlu penerimaan owner.

Laporkan PASS/PARTIAL/FAIL beserta langkah/konfigurasi dan nama file. Hasil teknik
bukan penerimaan owner. Tidak ada MP4, kamera, iklan, rilis atau fase02B otomatis.
''')
    md('06_NEXT_PHASE_MP4_HANDOFF.md','''
# MP4 handoff — proposal only, no next-phase authorization

02A delivers a reusable platform-independent OfflinePcmRenderer, not MP4 export.
Its synchronous sink receives bounded PCM16 LE interleaved stereo bytes (identical
left/right), total sample frames and actual progress. OfflineWavRenderer adds only
the correct WAV header, stream ownership and SHA-256. Composition is immutable;
one original PcmSynth retains state across blocks from frame0. A future AAC path
can consume the headerless PCM sink with timestamps derived from frame count,
e.g. writtenFrames×1,000,000/48,000; buffers must be consumed/copied synchronously.

Retain one global export gate and exact immutable snapshot/profile ownership for
future video. Decide AAC input format/encoder delay, output end/fade, video frame
timestamps, offscreen GL/context lifetime, muxer track start/finish, duration/sync,
pending cleanup and Android lifecycle by a separately authorized MP4 ADR/tests.
Do not feed RIFF header bytes to AAC or pretend duplicated mono is spatial stereo.

No MediaCodec, EGL video export, MediaMuxer, MP4 format button or captured-frame
pipeline exists in02A. Current player GL render and existing sample-frame DSP were
preserved. Existing 9:16 requirement remains backlog, not an engineering claim.

Before a next phase, review02A PARTIAL limitations and owner UAT, native-volume A/B
permission/case, real hardware throughput/audio, arbitrary SAF providers and full
localization/accessibility. Entire19-mode/music subjective review remains a separate
open R3R1 gate; no automatic sign-off. Songs growth, Hand Music, Face Music, AdMob,
Lottie/motion polish, legal/Play release and signing remain mandatory future backlog.

STOP at owner review. No automatic PHASE02B, Git init/commit/push or release build.
''')
    print(json.dumps({'reports':6,'nativeEvidence':native_status,'status':'PARTIAL','ownerUat':'PENDING'}))
if __name__=='__main__':main()
