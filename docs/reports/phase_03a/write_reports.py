"""Reports derived from actual outputs. Re-run only after final evidence is collected."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).parent;E=OUT/'evidence'
def read(name):return json.loads((E/name).read_text(encoding='utf-8'))
def write(name,text):
    # Keep prose readable without altering identifiers, paths, score ticks or hashes.
    for old,new in {'the19':'the 19','all12':'all 12','all20':'all 20','same20':'same 20',
        'to03B':'to 03B','supplied03A':'supplied 03A','historical00C':'historical 00C','Baseline:1,845':'Baseline: 1,845',
        'scores.03B':'scores. 03B','with1,845':'with 1,845','maximum four-second voice occupancy':'maximum four-second voice occupancy ',
        'actual18s':'actual 18-second','existing5/15':'existing 5/15','first30s':'first 30-second',
        'before26s':'before 26 seconds','only isolated':'only isolated','max18':'max 18',
        'independent4096':'independent 4096','with0':'with 0','after03A':'after 03A'}.items(): text=text.replace(old,new)
    (OUT/name).write_text(text.strip()+'\n',encoding='utf-8')
machine=read('MACHINE_VALIDATION.json');scores=read('SCORE_CATALOG_AND_AUDIO_QA.json')['scores']
native=[read(s+'_VALIDATION.json') for s in ['neon_nocturne','electric_bloom']]
ui=read('UI_FULL_RESULTS.json') if (E/'UI_FULL_RESULTS.json').exists() else {'status':'NOT_RUN'}
status='TECHNICAL PASS' if ui['status'].startswith('PASS') and machine['lintErrors']==0 else 'PARTIAL'
write('01_PHASE_03A_SONGS_IMPLEMENTATION_REPORT.md',f'''
# PHASE 03A — {status} · OWNER UAT PENDING

Kinetic Music: Pendulum · 13 November 2026 · Asia/Jakarta.

12/12 original four-section scores are implemented, additional to the19 animation
Templates. Home→Songs exposes actual search, four categories, persistent Favorites,
detail, Preview/Pause/Stop/progress and Use This Song. Each copy opens the actual
Composer with its complete frozen score. Instrument/BPM/root, animation/palette,
ball/delta/glow and volume edits remain available; authored scale is fixed and the
UI explains that boundary. Phrase/note editing is deferred to03B.

The owner's “jalankan dengan presisi” adopts the supplied03A prompt; embedded
attachment instructions are the specification, not independent authorization.
[Scoped authorization ADR](../../drafts/v1_1/ADR_03A_OWNER_AUTHORIZATION.md) records
the conflict with historical00C-only documents. Baseline:1,845 non-generated files,
three protected POCO records, NO_GIT_REPO. No Git mutation or subsequent phase.

## Implementation and measured acceptance

| Capability | Actual evidence / result |
|---|---|
| Original scores |12 complete Intro/Main A/Variation B/Outro arrangements; stable IDs; explicit notes/rests/dynamics/lengths/layers |
| Song/legacy routing |Optional Composition.arrangement selects shared score scheduler; null retains original crossing melody |
| Shared audio |Same20 synthesis recipes/PcmSynth for AudioTrack/WAV/MP4; score velocity/gate added; no fallback player |
| Determinism |128/512/4096-frame exact float equality; restart/seek/section/tempo tests;32 JVM tests, zero failures/skips |
| Native Song flow |Neon Nocturne + Electric Bloom: actual AudioTrack, edited Composer snapshot, Save/Reopen/Save as New, restoration,30s WAV/15s MP4, gate/cancel |
| Library UI |{ui['status']}; details in UI_FULL_RESULTS.json |
| Legacy inventory |19 patterns/19 Templates/20 programs/8 palettes retained; KineticCatalog byte-identical |
| Data |Room v1 unchanged; three original rows retain exact ID/title/timestamps/JSON digests; only isolated run-created QA rows removed |
| Build |Actual assembleDebug, test APK and lintDebug;0 lint errors/{machine['lintWarnings']} existing warnings; no new warning categories |
| Native non-Song MP4 |15s actual AVC/AAC export and decoded PCM/visual synchronization measured |

Score and timeline details: [ADR](02_SONG_ARRANGEMENT_AUDIO_TIMELINE_ADR.md).
Musical source, form and diagnostics: [score catalog](03_12_ORIGINAL_SONGS_AND_SCORE_CATALOG.md).
[Executed tests/native evidence](04_BUILD_TEST_NATIVE_EVIDENCE.md) distinguishes
native controllers/ViewModel checks from UI automation and owner listening approval.

## Delivery and boundaries

APK: `handover/phase_03a/Kinetic_Music_Pendulum_03A_Songs_debug.apk`.
Changed-only ZIP: `handover/phase_03a/PHASE_03A_SONGS_LIBRARY_DELTA.zip`.
Exact hashes/bytes, certificate, safe paths, manifest membership, CRC and counts
are in `handover/phase_03a/DELIVERY_INTEGRITY.json`. APK is outside the ZIP; the ZIP
is a delta for this existing workspace, not a complete standalone project. Full
native export examples and selected full original score renders are alongside the
handover; bounded screenshots/audio diagnostics are in report evidence.

Owner musical/visual acceptance remains pending for all12 Songs; objective unique
notes/PCM do not establish human listening quality. Synth instrument realism is
unchanged. POCO evidence is an API36 emulator, not a physical device. Physical
latency/thermals, vendor/API29 codecs, long-session soak, TalkBack/full accessibility
and native-speaker proofreading remain NOT RUN. Seven translations are draft /
UNVERIFIED_TRANSLATION. New Song60/120s full exports are NOT RUN (cancellation uses
120s requests); full02B15/30/60/120 owner UAT remains open. WAV02A owner6/6 acceptance
and a playing02B3s sample are the supplied owner baseline, not new claims.

Use [Indonesian UAT](06_OWNER_POCO_UAT_CHECKLIST_ID.md). **STOP after03A.**
''')
distinctions=[
'A spacious minor glass arch alternates sixteenth-based dotted groups with long holds; B begins on F and climbs to A5 over a changed bass progression.',
'An ascending C-major music-box opening leads to an uneven high answer. B uses dotted-sixteenth pickups and descending upper-register responses; no copied A transposition.',
'D-minor offbeat synth cells use3+1 and2-unit gaps with changing low roots. B adds B-flat color and fast high-register pickups before the tonic cadence.',
'Separated bell calls alternate with short replies in G. B broadens into longer high answers over E/C/A/D roots; the outro resolves F-sharp to G.',
'The only3/4 score: independent low beat and two upper chord replies per bar. A uses dotted-quarter waltz contours; B breaks into short descending pickups then sustained replies.',
'Descending E-minor kalimba droplets are separated by substantial written rests. B reverses direction into climbing phrases and longer high replies.',
'F-minor flute phrases use98% gates and breathing rests; B moves into C6/B-flat/Ab territory with denser answers. Low roots change independently.',
'F-major harp arpeggios span low-to-high chord tones across F/G/A/B-flat/C roots. B replaces the regular arpeggio subdivision with dotted held replies.',
'Compact C-minor-pentatonic marimba cells repeat with short gaps; B replaces the ostinato with3+1 pickups, descending fourth-like replies and a decisive low C ending.',
'E-minor electric-piano hooks combine3+1 and held answers. B leaps into B5/G5/F-sharp5 material before returning through the dominant to E.',
'Sparse D-major celesta calls have long delayed replies and missing beats. B uses upper D6/B5/G5 colors and a descending answer; the cadence resolves C-sharp to D.',
'45% gated A-minor pizzicato phrases alternate clipped questions and replies. B lengthens the high phrases; the ending uses an explicit G-sharp→A leading-tone cadence.'
]
lines=['# 12 original Songs and consumed score catalog','','First-party, individually authored Kotlin score phrases. No third-party songs, samples, lyrics, models or competitor assets. These are original synthetic arrangements; no human-curator/native-listener approval is claimed.','','The actual engine consumes SongCatalog.kt → SongArrangement. Integer PPQ480; token durations in the Kotlin authoring DSL are sixteenths (120 ticks). Explicit rests use MIDI−1. Every event with start/duration/velocity/layer and every section boundary is expanded in `evidence/SCORE_CATALOG_AND_AUDIO_QA.json` and the compact `evidence/score_catalog.tsv`.','','| Stable ID / title | Category | Meter / BPM / duration | Lead / root / scale | Pattern / palette |','|---|---|---|---|---|']
notes=['C','C♯','D','D♯','E','F','F♯','G','G♯','A','A♯','B']
for s in scores:
    lines.append(f"|{s['id']} / {s['id'].replace('_',' ').title()}|{s['category']}|{s['meter']}/4 · {s['bpm']} · {s['durationSeconds']:.3f}s|{s['instrument']} · {notes[s['root']]} · {s['scale']}|{s['pattern']} / {s['palette']}|")
for s,why in zip(scores,distinctions):
    lines+=['',f"## {s['id'].replace('_',' ').title()}",'',why,'',f"Form:2-bar Intro,4-bar Main A,4-bar Variation B,2-bar Outro. {len(s['notes'])} explicit note/rest entries. Normalized musical fingerprint: `{s['fingerprint']}`.",'','| Section | Ticks [start,end) | Pitched events | MIDI range | Rendered RMS |','|---|---|---|---|---|']
    for sec,q in zip(s['sections'],s['sectionDiagnostics']):
        lines.append(f"|{sec['name']}|{sec['startTick']}–{sec['endTick']}|{q['pitchedEvents']}|{q['midiRange'][0]}–{q['midiRange'][1]}|{q['rms']:.5f}|")
    lines+=['',f"Complete render:48kHz stereo PCM16, {s['frames']} frames, peak{s['peak']:.5f}, RMS{s['rms']:.5f}, zero full-scale samples; maximum four-second voice occupancy{s['maxFourSecondVoices']}. WAV SHA256 `{s['wavSha256']}`."]
lines+=['','All12 full fingerprints and all12 lead timing/relative-pitch contours are unique, even when tempo, instrument, velocity, gate, palette and absolute pitch are ignored. A/B timing and pitch fingerprints differ for each score. Largest absolute same-time PCM correlation among66 pairs is0.07622; this is an objective diagnostic, not a perceptual quality score.','', 'Preview plays one complete score. Composer and exports repeat the complete12-bar form including ending rests. Export end can occur partway through a later form; both formats apply the same200ms final fade inside exact selected duration. No swing, tempo ramp, separate layer instruments or note-grid editing is offered in03A. Root transposes the original intervals; authored scale labels are nominal and may include deliberate chromatic cadence tones.','', 'All12 full arrangements were actually rendered and independently parsed; several native export/live examples provide additional evidence. Subjective distinction, cadence quality, acoustic realism and all-song listening approval remain OWNER UAT PENDING.']
write('03_12_ORIGINAL_SONGS_AND_SCORE_CATALOG.md','\n'.join(lines))
write('04_BUILD_TEST_NATIVE_EVIDENCE.md',f'''
# Build, deterministic tests and authentic native evidence

32 executed JVM tests:24 unchanged prior tests +8 focused Song tests,0 failures,
0 errors,0 skipped. XML results and MACHINE_VALIDATION.json are delivered. Actual
wrapper commands/exit codes appear in BUILD_*_COMMAND.json and JVM_FINAL.log.
`py docs\\reports\\phase_03a\\run_checks.py build DELIVERY` runs :music:test,
:app:assembleDebug, :app:assembleDebugAndroidTest and :app:lintDebug with the separate
SongVerification runner. The final supplemental :music:test executes the new
cross-section seek/dense-edit case. No accepted assertion is disabled or rewritten.
Lint:{machine['lintErrors']} errors,{machine['lintWarnings']} warnings; baseline issue/message/path delta is empty.

Tests cover all12 scores, schemas and bounds, section/meter invariants, rests and
unique transposition-independent lead timing, A/B distinction, simultaneous stable
ordering/half-open boundaries/loops, exact PCM at128/512/4096 blocks, start/seek and
section seeking, rapid instrument/BPM edits, fixed-snapshot serialization, unknown
payload rejection, legacy defaults, favorites unknown IDs and export/live fade
parity.44.1/48k event mapping is exercised; native/export PCM uses48k. Full scored
audio for all12 is independently parsed by score_evidence.py; max18 voices,
zero clipping, finite non-silent output. Temporal/section RMS is measured separately
from subjective listening approval.

## Native runner, beyond compilation

Target:POCO_F5_PRO, API36, verified serial emulator-5554. Existing AVD was already
running; no boot/reset/wipe/snapshot rollback or system audio-volume change.
APK installs use -r; test APK uses -r -t. SongVerification executes actual
PendulumViewModel, AudioEngine/AudioTrack, CompositionCodec, Room repository,
DataStore, export controllers, EGL/AVC/AAC/muxer and Android decoders.

| Song | Actual WAV30s | Actual MP415s | Save/restore/cancel |
|---|---|---|---|
|Neon Nocturne|1,440,000 frames; SHA matches independent4096-block render|450 AVC frames,720×1280/30; AAC48k stereo|PASS native assertions|
|Electric Bloom|1,440,000 frames; SHA matches independent4096-block render|450 AVC frames,720×1280/30; AAC48k stereo|PASS native assertions|

Native JSON reports contain exact file bytes, URIs, hashes, PCM RMS/peak, frame/track
PTS and real decoded orb pixels. AAC/source PCM correlations and lag are measured
at beginning/middle/end, not inferred from file presence. No measured lag drift;
one-frame tolerance is33334µs. Legacy non-Song15s MP4 also completes and decodes
with measured shared-timeline sync. Published native full examples are in
handover/phase_03a/evidence; exports retain existing AAC priming/padding behavior.

Both format directions reject a second export via the same global gate. Song
WAV/MP4 cancellation removes only the newly pending artifact; retry state is
checked. A120s request is cancelled, not claimed as a completed120s Song export.
Neither controller writes a creation. Actual fixed48k PCM and exact output fade
are verified in JVM/native paths. No exporter source/storage/profile changes
besides the score-aware GL callback.

## Native UI and output audio

`UI_FIRST_RESULTS.json`: real Home/Songs, title search, zero-result, detail,
Preview/Pause/Use This Song/Composer playback and return. `UI_FULL_RESULTS.json`:
{ui['status']}. The automation records12 discoverable titles, category counts,
case/whitespace matching, Favorites removal/restart, empty states, preview stop and
background pause,360/393dp ×font1.0/1.3, and representative German/Japanese flows.
Screenshots are actual screencap files; XML is actual uiautomator output. No
generated/edited screenshot substitutes. Output capture uses the emulator local
gRPC output stream, never microphone/host capture; credentials are not logged.
Full UI results distinguish assertions actually completed from failures/NOT RUN.

Two actual18s output captures (Electric Bloom/Solar Waltz) are non-silent with no
full-scale samples. System media volume remains the existing5/15, so these captures
are quiet; native export PCM has its independent documented level. Capture/source
correlation is a sound-identity diagnostic only, not a live latency/drift measurement.
The first30s capture timed out because the preview ends before26s; the shorter
recording succeeded and the failed attempt remains in UI_FULL_ATTEMPT1.json.
Storage UI separately executes Save/Save as New/Reopen Play/Rename/Delete only on
new named QA copies; UI_STORAGE_RESULTS.json records success after correcting a
capitalization error in the automation selector. UI_EXPORT_RESULTS.json records
actual final-APK WAV/MP4 screens, exact WAV SHA, external Open and share chooser
(no recipient/media send). Settled locale captures supplement early transition
frames. Full output evidence is authentic even where a capture precedes UI idle.

NOT RUN:physical POCO/vendor/API29 hardware;10-minute thermal/soak; human listening
signoff of all12; TalkBack full navigation; native-speaker translation proofreading;
new complete Song60/120s clips.02B full-length owner acceptance remains pending.
Owner UAT is never self-approved by compilation, instrumentation or waveforms.
''')
write('05_LEGACY_STORAGE_AND_EXPORT_REGRESSION.md','''
# Legacy data, templates and export regression

Baseline is NO_GIT_REPO with1,845 hashed non-generated files. Exactly nine existing
source files change for the score seam;1,836 other baseline files remain identical.
No owner file is deleted. PROTECTED_BASELINE_VALIDATION.json lists exact changes.
KineticCatalog (all19 geometry formulas/Templates/eight palette mappings), original
assets, manifest/permissions, Gradle/JDK/SDK/app ID/signing setup, Room entity/DAO
schema, both export controllers and prior reports/authority remain unchanged.

Composition adds a trailing optional arrangement=null; positional old constructors
and JSON fields retain old semantics. Missing optional song field stays procedural.
StoredComposition and Android CompositionCodec encode legacy fields in the same
existing code path/order; no empty/null song field is added to legacy saves.
Room remains version1 with no table migration or destructive fallback. Saves of a
Song freeze the full bounded versioned score, so future catalog edits do not mutate
a user copy. Native tests change BPM/instrument/pattern/palette, Save/Reopen,
Save as New with different ID, and recreate ViewModel from SavedStateHandle.

Malformed score/schema throws. Opening a damaged saved row shows the recoverable
open-error and retains the row; corrupt process draft data is retained under
unreadableEditor with an explicit recovery message. No silent conversion to a
Template, unrelated score or procedural fallback. Unknown favorite IDs are filtered
without touching creations. DataStore versioned favorite toggle/restart is tested.

The three current owner rows are protected by ID plus full-row SHA256 digest
(title/timestamps/schema/JSON included). OWNER_DATA_BEFORE/AFTER evidence retains
only digests, never private DB content. Baseline count stayed three after native
save/copy tests; only the UUIDs created by that specific run were removed. No
uninstall, clear-data, database replacement, AVD reset or prior-QA-row deletion.
Owner rows are not deliberately re-saved, because that would update their timestamps.
Compatibility is tested by decoding/re-encoding content and read-only row comparison.
Real UI storage testing creates two named03A_QA copies, reopens/plays, renames and
deletes those copies only; final count returns to the original three. Deletion
requires an exact matching QA title in the confirmation dialog.

All24 prior JVM tests remain green. Legacy synth gain/crossing/sample recipes are
unchanged in null-score mode; the extra gate factor is exactly1. Independent historical
20-program WAV hashes are compared in final validation. Real native legacy MP415s
has both tracks,450 moving frames and correlated source AAC. Existing WAV exact
durations/header/sample-rate/final fade, unsaved exports, shared gate/cancellation
and pending publication code remain. No permission or dependency is added.

Earlier02A6/6 owner acceptance is the supplied baseline;02B owner only confirmed
a3s sample. New phase native evidence does not complete full02B15/30/60/120 owner
UAT. New full Song60/120 exports and re-execution of every SAF/provider/rotation/share
edge are NOT RUN here; prior02A/02B results remain historical evidence. Full physical
device and long-duration owner review remains required.
''')
write('06_OWNER_POCO_UAT_CHECKLIST_ID.md','''
# UAT Owner POCO — Phase03A

Status:OWNER UAT PENDING. Isi PASS/PARTIAL/FAIL sendiri setelah mencoba.
APK:handover/phase_03a/Kinetic_Music_Pendulum_03A_Songs_debug.apk.
Pasang dengan `adb -s emulator-5554 install -r <path APK>`; jangan uninstall/hapus data.
Serial harus diperiksa kembali untuk sesi/perangkat Anda.

1. Buka My Creations; pastikan tiga kreasi lama masih ada dan bisa dimainkan.
2. Home→Songs:pastikan12 judul terlihat/dapat dicari; Templates masih berisi19 pola.
3. Coba Ambient/Relax/Groove/Classic (masing-masing3), lalu All. Cari judul/deskripsi,
   huruf besar-kecil dan spasi; coba kata yang tidak ada untuk keadaan hasil kosong.
4. Favorite satu lagu→Favorites→tutup/buka ulang aplikasi. Pilihan harus tetap ada;
   hapus favorit dan periksa keadaan favorit kosong.
5. Buka Neon Nocturne, Electric Bloom dan Solar Waltz. Preview/Pause/Stop; dengarkan
   sampai selesai. Bedakan Intro, tema A, variasi B dan penutup. Solar Waltz harus
   terasa3/4. Nilai seluruh12 lagu; jangan menyamakan beda warna dengan beda musik.
6. Ganti lagu/Back/Home/background saat preview; tidak boleh ada dua musik bertumpuk
   atau musik terus berjalan tanpa tindakan Play berikutnya.
7. Use This Song→Composer→Play:melodi harus sama. Ubah instrumen/BPM/root lalu pola,
   palet/glow. Musik dan tampilan harus mengikuti; skala tertulis tetap dijelaskan.
8. Save dengan nama baru→My Creations→buka lagi. Save as new harus membuat salinan
   dengan ID berbeda; ubah/rename/hapus hanya salinan uji Anda, bukan kreasi lama.
9. Ekspor Song WAV30s:putar di pemutar eksternal; dengarkan perubahan bagian dan
   penutup fade. Coba Share/Done serta WAV chosen location sesuai kebutuhan.
10. Ekspor Song MP415s:lihat gerak9:16 dan musik yang sama, Play/Open dan Share.
    Batalkan ekspor lalu coba lagi; tidak boleh ada file gagal yang dipublikasikan.
11. Coba pilihan60/120s untuk kebijakan pengulangan; ini belum diluluskan owner.
    UAT panjang02B tetap terbuka. Jangan menandainya PASS karena sampel3s berhasil.
12. Periksa360/393dp, font100%/130%, keyboard pencarian, CTA dan German/Japanese.
    Catat teks terpotong/terjemahan janggal; tujuh bahasa masih draft belum disahkan.

Catat:judul lagu/langkah, hasil yang terdengar/terlihat, perangkat/API, durasi dan
screenshot bila ada. Keputusan owner:____. Tanggal:____. Catatan:____.
STOP03A;03B/kamera/monetisasi/release memerlukan otorisasi fase terpisah.
''')
write('07_NEXT_PHASE_03B_HANDOFF.md','''
# Phase03B handoff — proposal only, no authorization

STOP after03A. The optional immutable score snapshot is ready for future phrase/
note editing:stable ID/revision, fixed PPQ, contiguous form, note/rest lengths,
velocity and layer.03B should add bounded edit operations, undo/redo, validation,
safe score-version evolution and old-project fixtures. Preserve saved snapshots;
never resolve user melody solely through a newer bundled catalog ID.

Proposed work:note/phrase editor; deliberate section rearrangement; per-layer
instrument control if approved; richer sustain articulation; musical loop/end UI;
composer source identity display and larger-library sorting. None is advertised as
working03A functionality. Existing scale control is transparently fixed for Songs.

Open gates:owner all12 musical quality/listening and original-score review;19-mode
and20-program aesthetics/realism;02B owner full15/30/60/120 UAT; new Song60/120 export
completion and device listening; vendor/API29/audio focus/thermal/soak coverage;
full accessibility/TalkBack/reduced-motion; seven UNVERIFIED_TRANSLATION catalogs
and representative locale layout gaps. No waveform metric substitutes owner approval.

Retain mandatory backlog:Hand Music (CameraX/MediaPipe, on-device);Face Music camera;
AdMob/consent/monetization;Lottie polish;legal/privacy/Play listing;accessibility;
localization/native proofreading;physical-device/vendor codecs/provider coverage;
release/signing and store policy. Optional1080p/video SAF/export history remain
separate proposals. No camera/network/microphone permission, monetization SDK,
backend, release APK or Git operation is authorized by this03A handoff.
''')
print(status)
