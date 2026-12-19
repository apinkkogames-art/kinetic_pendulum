"""Generate concise Phase 07 handover from executed evidence, without copying private media."""
from pathlib import Path
import json,hashlib,xml.etree.ElementTree as ET
R=Path.cwd();D=R/'docs/reports/phase_07';D.mkdir(parents=True,exist_ok=True)
E=R/'handover/phase_07/evidence_optional';N=E/'native';P=R/'.local/phase_07_private'
def read(p,default=None):return json.loads(p.read_text(encoding='utf-8-sig')) if p.exists() else default
def write(name,s):(D/name).write_text(s.strip()+'\n',encoding='utf-8')
catalog=read(E/'catalog/catalog.json',[]);structure=read(E/'APK_STRUCTURE.json',{})
suites=[ET.parse(p).getroot() for p in (R/'music/build/test-results/test').glob('TEST-*.xml')]
tests={k:sum(int(x.attrib.get(k,0)) for x in suites) for k in ['tests','failures','errors','skipped']}
lint=ET.parse(R/'app/build/reports/lint-results-debug.xml').getroot()
lintcounts={k:sum(x.attrib.get('severity')==k for x in lint.findall('issue')) for k in ['Error','Warning']}
before=read(P/'data_before.json',{});protection=read(E/'DATA_PROTECTION.json',{})
owner=read(N/'owner.json',{});feedback=read(P/'owner_feedback.json',{'finalOptical':'PENDING_OWNER_RETEST'})
native={m:read(N/(m+'.json'),{}) for m in ['core','ui','pipeline15','pipeline30','pipeline60','cycles','owner']}
prompt=(P/'INVOKED_PROMPT.md').read_bytes();promptsha=hashlib.sha256(prompt).hexdigest()

write('01_PHASE_07_FACE_EXPRESSION_DJ_IMPLEMENTATION_REPORT.md',f'''
# PHASE 07 — Face Music Studio / Expression DJ

14 November 2026, Asia/Jakarta. **PARTIAL · OWNER UAT PENDING**.

## Scope and current owner corrections

The owner directly invoked `CODEX_PHASE_07_FACE_MUSIC_EXPRESSION_DJ_10_PRESETS_FINAL.md` (SHA-256 `{promptsha}`). This authorizes Phase 07 only. Current root AGENTS and this scoped decision supersede archived documentation-only execution locks for this task; protected authority/history are retained. No Phase 08 or release/Git operation is authorized.

Latest owner feedback: smile and raised eyebrows work; turning left/right sometimes became silent; Face audio was too quiet. The owner also requested illustrated How to Play and an obvious ready state, then clarified that ready must mean calibration is complete and a smile can actually start music, with the badge in controls only. The final source requires centered calibrated neutrality before neutral STOP, retains actual tracking-loss safety, increases Face-only mastering/default volume, adds six original vector diagrams, learns a stable natural-face calibration window and shows a controls-only check when the calibrated mapper is ready to perform. These changes still need final owner listening/optical confirmation: `{feedback.get('finalOptical','PENDING_OWNER_RETEST')}`.

## Requirement-to-result map

| Prompt | Status | Implemented / executed evidence / remaining gate |
|---|---|---|
| §0 locked product decisions | PARTIAL | Sequenced three-stem music, silent camera entry, ten identities, quantized branches/lift/density/fills; real optical quality and subjective ten-genre acceptance remain owner gates. |
| §1 preflight / authority / current baseline | PASS | Baseline installed APK matches final continuous 06-R3 (`aa6e1b7…97d96a`); ADR 09 inspected; root/history preserved; private file/Room/media baseline; physical df286ab3 verified. |
| §1 protection of three historical creations | PARTIAL | Physical Room baseline has **{before.get('count',0)} rows**, not three. Exact physical rows are compared; no claim that unavailable historical/emulator records were exercised. |
| §1 toolchain / pins / model / signing | PASS | CameraX 1.6.2, Tasks Vision 1.2.3, SDK 36/JDK 17 retained; authentic bundled Face model; certificate continuity/native hashes and permissions inspected. |
| §2.1–2.2 ten complete authored scores | PASS technical / owner pending | `FacePresetScoreCatalog`, separate Face score v1; all locked IDs/BPM/meter/root/progression; 4 authored parts, melody/harmony/bass, three voicing banks, density/lift events and fills. Actual counts/hashes/WAV proof in report 02. |
| §2.3 state / sample clock / ownership | PARTIAL | One existing AudioTrack worker with exclusive Face/Hand/Composer ownership; sample-accurate event scheduler; Intro followed by Main/Variation loops. Safety STOP fades within 100 ms rather than playing a long Outro. Optical camera-to-audio absolute origin is not calibrated. |
| §3 calibration / smile / neutral / gestures | PARTIAL | Time-based dwell, baseline calibration, centered neutral hysteresis, eye rearm/cooldown, stale/lost/STOP safety; JVM fixtures pass. Owner reported an initial turn/quietness defect; final retest status above. |
| §4 real synthesis / snapshots / ledger | PASS technical / owner listening pending | Shared `FaceArrangementRenderer` for live, WAV and AAC; bounded immutable commands, three core stems, existing 20 first-party patches, bounded percussion, 40 voice slots, smoothed controls and output guard. |
| §5.1 CameraX / Face Landmarker / transforms | PARTIAL | Real bundled model loads; front/rear binding, single inference in flight, fresh sparse contours, sensor transforms, no mirrored model input. Physical face handedness/yaw and crop/mirror acceptance remain owner gates. |
| §5.2 physical performance | PARTIAL | Physical 15/30/60 s pipeline plus 180 s optical session and repeated cycles executed; full metrics in report 05. Initial optical enqueue-to-PCM p95 exceeded 250 ms; no acoustic-latency or thermal-stability certification. |
| §6.1 Hub / live / fullscreen / optional copies | PARTIAL | Home route, ten cards, volume, six illustrated controls, hardware-ready check, live/fullscreen Record/Stop, custom copy save/edit/reopen/delete, separate recordings library. End-to-end SAF/provider failure and every lifecycle/error branch are not fully exercised. |
| §6.2 design / locales / accessibility | PARTIAL | Existing true-black/premium surfaces; Face violet; six original vector instruction assets, eight draft locale resource sets, descriptions/touch Fill/STOP, native 360/393 dp × 1.0/1.3 cases. Complete native-language/TalkBack/manual landscape proofing pending. |
| §7 recording / WAV / AAC / watermark | PARTIAL | Real CameraX video with embedded HUD/signature; deterministic musical ledger/audio; actual frame PTS, external decoder/WAV/AAC comparisons, neutral silence, gallery publishing/list/delete of only own QA URI. Real-face contour placement and optical A/V sync still need owner verification. |
| §7 silent/cancel/publication/library privacy | PARTIAL | Never-smiled recording is rejected clearly; no fabricated soundtrack or silently published video. Private staging, decode + destination readback hash before publish, separate Face library, selected-URI delete confirmation, ephemeral ledger. Full storage/SAF/retry/process-death matrix pending. |
| §8 stages A/B/C | PARTIAL | JVM/build/lint/native/device loop executed. Human face/listening remain separate; full historical export and broad final functional regression are not claimed. |
| §9 acceptance | PARTIAL | Mandatory owner optics/listening, ten-preset musical judgement, optical A/V origin, broad regression and compatibility gates remain open. No OWNER UAT PASS inferred from automation. |
| §10 delivery | PASS when integrity validates | Separate debug APK, lean changed/new-only ZIP, manifest, external integrity/evidence index and Indonesian checklist. No APK/raw media/private data in DELTA. |
| §11 official APIs | PASS inspected / version-compiled | Official Face, model cards, CameraX preview/video/effect and MediaMuxer docs consulted; actual pinned APIs compile. Links in reports 04/07. |
| §12 stop boundary | PASS | No successor phase, monetization or release work. STOP — AWAIT OWNER REVIEW. |

## Changes and preservation

New production Face score/state/render modules, isolated camera/overlay/media/store/controller/UI, authentic model/license, original diagram resources and locale strings. Shared AudioEngine adds exclusive Face support while retaining the existing worker and legacy recipes. Home route and debug version updated. The only Hand screen edit hoists an accessibility label into `stringResource` to resolve a pre-existing final-baseline lint error; no Hand gesture, capture or accompaniment mechanic was changed. Exact payload appears in `DELTA_MANIFEST.csv`.

Room schema remains v1; Face custom copies use a separate bounded DataStore field with revision checks. Factory scores are immutable. Existing owner recordings/rows are protected; test cleanup targets only the freshly created QA URI. No uninstall/data clear/AVD reset/OS volume/display change. Debug versionCode 2 / versionName 0.1.0-07; signing continuity verified.

## Executed summary

JVM `{tests}`. Lint `{lintcounts}`. Physical device 24069PC21G / df286ab3 / Android 16 API 36 / arm64-v8a. Detailed per-run conditions and whether each result predates final UI/mastering corrections are in report 05. Raw evidence remains outside DELTA.

**NO_GIT_REPO**; no init/commit/push/reset/clean/checkout. Overall phase remains PARTIAL until unresolved gates close. STOP — AWAIT OWNER REVIEW.
''')

lines=['# Ten first-party Face arrangements — actual score self-check','',
'Schema/revision 1. Separate from SongArrangement/Room. All events are authored deterministic data, not face-frame note triggers. No recorded loops or copyrighted samples. Base banks preserve extended chord pitches; A/B use complete inversion/voicing branches rather than arbitrary pose MIDI.',
'','| ID | BPM / meter | Programs: melody / harmony / bass | Base progression | Note events by stem (four parts) | Rests by stem | Full score seconds |',
'|---|---|---|---|---|---|---|']
for c in catalog:
 notes=[sum(s['notes'][i] for s in c['sections']) for i in range(3)];rests=[sum(s['rests'][i] for s in c['sections']) for i in range(3)]
 lines.append(f"| {c['id']} | {c['bpm']} / {c['meter']}/4 | {' / '.join(c['programs'])} | {c['progression']} | {notes} | {rests} | {c['scoreDurationSeconds']:.3f} |")
lines+=['','Counts use the actual base-bank authored data including density/lift/percussion choices. Harmony rests can be implicit gate gaps; explicit rest events are counted separately. All four parts contain every core stem. Live starts Intro once and alternates Main/Variation; neutral safety fades instead of forcing a long Outro. The score duration counts all four authored parts, not an export-duration promise.','',
'| ID | Normalized melody SHA-256 | Arrangement SHA-256 | 10 s rendered WAV SHA-256 | Peak |', '|---|---|---|---|---|']
for c in catalog:lines.append(f"| {c['id']} | `{c['melodyFingerprint']}` | `{c['arrangementFingerprint']}` | `{c['wavSha256']}` | {c['previewPeak']:.6f} |")
for c in catalog:
 lines+=['',f"## {c['id']} — {c['groove']}",'','| Part | Melody / Harmony / Bass note counts | Explicit rests |','|---|---|---|']
 lines += [f"| {s['part']} | {s['notes']} | {s['rests']} |" for s in c['sections']]
lines+=['','The ten normalized melody and arrangement hashes are distinct and generated by the real JVM renderer/self-check, not hand-entered claims. WAVs and catalog JSON are in `handover/phase_07/evidence_optional/catalog/`, excluded from DELTA. Ten-second excerpts are authoring evidence, not proof that an owner heard/accepted all genres. The house preset includes scored four-pulse TABLA percussion plus syncopated synth bass; Velvet Heart quantizes in 3/4 throughout. Zen and lo-fi retain lower energy ranges.','',
'Extending to preset 11 adds one catalog entry; revision 1 scores/recipes must stay frozen once accepted. Unknown stored schema/revision is rejected without deleting original data. Optional copies freeze validated programs/mix/tempo/transposition/register/gesture configuration and refer to a stable immutable factory revision.']
write('02_TEN_PRESETS_MUSIC_AUTHORING_SCORE_FINGERPRINTS.md','\n'.join(lines))

write('03_FACE_GESTURE_STATE_MACHINE_AND_MUSIC_TIMING_ADR.md','''
# Scoped ADR — Face musical state, owner corrections and timing

14 November 2026. Scope: explicitly authorized Phase 07, including latest owner feedback. Archived 00C execution locks do not block this implementation; protected files remain unchanged.

Calibration requires at least six reliable, relaxed observations across 1.2 s; it stores only session-local numeric baselines. No persisted face mesh or embedding. After owner feedback about perpetual calibration, the final mapper learns a stable window instead of rejecting a natural brow coefficient above 0.35 or jaw above 0.20. Strong smile/jaw, excessive yaw, unstable windows and gaps still prevent false readiness. Brief natural blinks skip a measurement instead of resetting the whole window. Smile/jaw/brow normalize against the learned baseline and remaining range. A progress bar exposes calibration; the check appears only after the mapper can start music and only inside bottom controls. Camera connection alone never earns that check. Uncalibrated smile/jaw/brow/blink cannot start music. Smile start requires 300 ms and at least three samples; Easy/Standard/Precise affect ON threshold 0.48/0.60/0.70. Stable smile generates one MUSIC_START, not one note per frame.

The owner confirmed initial smile and brow behavior, but reported silence during turns. Initial code treated smile <0.28 as neutral regardless of yaw. Turning can reduce the model smile score, so the final neutral rule requires baseline-relative smile <0.16, relaxed jaw/brow, open eyes and head within 12 degrees of calibrated center for 700 ms. Turned visible faces retain the current arrangement. This does not disable true tracking-loss release: 400 ms without a valid result still fades safely. Re-detection or touch STOP requires a neutral reset before another smile. This policy needs final optical owner confirmation; it does not claim to recognize emotion.

Head branch dwell is 250 ms beyond ±20 degrees, with center hysteresis ±12 degrees. Raised brow requires 220 ms and adds scored high-register notes with a 200 ms ramp. Jaw energy is smoothed in event time; meaningful changes are coalesced at ≥100 ms / 0.04 delta. Energy selects real density layers plus brightness/gain. Mouth/brow/intentional closure do not themselves force STOP. Both eyes >0.7 for 650 ms request one fill, cooldown 2.5 s, rearm only after both reopen below 0.35. Ordinary 100–200 ms blinks do nothing; three ordinary blinks are a test, not a musical gesture. Fill also has an accessible touch alternative; gesture toggles are stored in custom copies.

Commands are immutable, nondecreasing, bounded to 18,000 / 15-minute session. No landmark coordinates are in the ledger. The frozen mix includes stable factory ID/revision, tempo, three programs/gains/mutes, key offset/register, max energy, sensitivity/gesture switches and variation intensity. One FaceArrangementRenderer applies the same ledger for AudioTrack, WAV and AAC. Frames are mapped by ceil(us × 48,000 / 1,000,000), ticks by ceil(tick × 48,000 × 60 / (BPM × 480)). Structural changes/fills use the next meter-aware bar; no camera-FPS-driven musical phase or accumulating frame deltas. Intro plays once, then Main/Variation loop; modifiers never restart the anchor. STOP applies a bounded 100 ms release and exact subsequent zero. Authored Outro exists but is not forced on neutral return; safety silence takes precedence over a long ending.

One existing AudioEngine worker owns AudioTrack. Face/Hand/Composer are mutually exclusive; previous Composer state is restored paused. New Face sessions begin with no active voices. Fixed 40 voice slots and precomputed patch/frequency data avoid per-sample allocations; inference/bitmap/JSON remain outside audio rendering. Face-only gain was increased after the owner found the first candidate too quiet; old Composer/Hand synthesis and phone media volume remain unchanged. Full-scale output guard and numerical headroom tests are not subjective distortion acceptance.

JVM tests cover score uniqueness/meter/completeness, calibration, 60 s initial silence, one start under held smile, neutral release, turn-induced smile dips, mouth/brow/eyes, blink/cooldown, lost/stale/out-of-order inputs, manual latch, 10/15/24/30 FPS dwell tolerance, chunk-invariant PCM, quantization, genuine density/lift and snapshot bounds. Sampling can shift recognition by one input interval; shuffled out-of-order observations are rejected, not claimed equivalent to an in-order stream.

Absolute camera-to-speaker and optical A/V alignment are still unvalidated. Live output buffering and hardware clock behavior are measured separately from synthetic scheduler determinism; initial long optical enqueue-to-PCM p95 exceeded the 250 ms objective. Do not label that a solved acoustic gate.
''')

write('04_CAMERA_MEDIAPIPE_RECORDING_AUDIO_ARCHITECTURE.md','''
# Camera / Face / media architecture

Isolated FaceCameraSession reuses the inspected first-party CameraX design without editing Hand camera or recording behavior. CameraX 1.6.2 Preview + KEEP_ONLY_LATEST RGBA ImageAnalysis + VideoCapture, HD then SD negotiation, shared FILL_CENTER viewport. CPU Face Landmarker 1.2.3 LIVE_STREAM, one face, 52 blendshapes and pose matrix enabled. One inference in flight; ImageProxy closes in finally; input is rotated upright without selfie mirroring. Preview/output mirroring is separate. Native model/library assets are bundled, no runtime network or microphone.

Sparse face oval/eyes/brows/lips are projected upright→sensor→effect buffer and expire after 160 ms. OverlayEffect targets preview and video with a bounded two-frame texture queue. Encoder never waits for a landmark; HUD and original ExportSignature are actually drawn into recorded frames. Matrix subject-yaw sign and face/crop/mirror alignment require physical owner UAT. Official blendshape Left/Right refers to the subject. Reference: [Face Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker), [CameraX Preview](https://developer.android.com/media/camera/camerax/preview), [OverlayEffect](https://developer.android.com/reference/androidx/camera/effects/OverlayEffect).

Hardware connection is not fabricated from a button press or bind request. Internal cameraReady is set only after real result/effect completion and cleared on switch/close/failure/background. It is separate from performanceReady. The owner rejected an early Camera ready check during calibration: the final visible check reads Ready / Smile to play only when the calibrated mapper can actually accept a smile. Until then the controls show preparing/calibration/lost status and calibration progress. This state appears in bottom controls, including the fullscreen control cluster, never in the upper camera area. Calibration/Silent/Playing remain distinct. The illustrated guide uses six original native vector diagrams and short localized captions; long instructions are optional.

Explicit Record starts video-only CameraX capture and freezes the initial mix plus session-local musical ledger. Camera timestamp is mapped using the minimum observed analyzer-arrival offset. VideoRecordEvent durations provide a median start-origin estimate and spread. Spread is not an absolute synchronization bound. FaceRecordingMux scans actual AVC PTS/cadence, renders the exact ledger at 48 kHz, encodes AAC-LC, removes known encoder priming, and muxes native AVC/AAC via [MediaMuxer](https://developer.android.com/reference/android/media/MediaMuxer). Frame/track endpoints and decode are verified before publication. Actual output may be 576×1280 on this viewport; no false 720×1280 promise. [CameraX video](https://developer.android.com/media/camera/camerax/video-capture).

WAV is 48 kHz PCM16 stereo with the same mono synth duplicated exactly. Offline chunk size does not affect samples. External decoder compares WAV mono hashes to AAC-input PCM and correlates first/middle/last active windows. Neutral opening is digital zero. A never-smiled silent video is rejected with No musical performance recorded; no silent video or fake soundtrack is published. The ledger remains ephemeral through the current result for WAV export and is discarded on dismissal; no re-editable/biometric history is saved.

Publication stages private MP4, decodes video/AAC, reads destination bytes back for SHA equality, then clears MediaStore IS_PENDING. Gallery path: Movies/Kinetic Music/Face Music/. SAF uses a new user-selected CreateDocument URI and remembers persistable access where supported. Cancel leaves old owner media intact. Compact Face-only lazy thumbnail library supports preview/external open/share/save-copy and selected-URI confirmation before delete. Test deletion targets only the newly published QA URI. Full-storage/provider/retry/permission/background/rotation matrices are not all executed and remain explicit open gates.

Source separation: FaceCameraSession / FaceCameraOverlay → FaceStudioController → FaceGestureMachine / FaceLedger → exclusive AudioEngine + FaceArrangementRenderer. Recording uses FaceRecordingMux / FaceWav / FaceRecordingStore; custom copies use FacePresetStore. Room v1, Composer MP4 720×1280/30 and Hand 06-R3 continuous fingers/export profiles are unchanged. No camera frames or raw face features enter DataStore/Room/telemetry.
''')

rows=['# Executed build / JVM / native evidence','',f'JVM totals: `{tests}`. Android lint: `{lintcounts}`. Debug app/test APK compiled; final build log: `.local/phase_07_private/build_delivery_final.log` (local only). JDK 17.0.20, Gradle 8.14.3, compile/target 36, min 29; pinned dependencies unchanged.','',
'Physical primary only: POCO/Xiaomi 24069PC21G / df286ab3 / Android 16 API 36 / arm64-v8a. No emulator result is substituted. Install uses verified serial and adb install -r.','',
'| Run | Status / actual scope | Video FPS | Inference p50/p95 ms | PCM render p50/p95 ms | Enqueue→PCM p50/p95 ms | Underruns / write errors |','|---|---|---|---|---|---|---|']
for mode,r in native.items():
 a=r.get('audio',{});cam=r.get('camera',{});render=a.get('render',{});queue=a.get('faceEnqueueToPcmRender',{});v=r.get('videoPts',{})
 rows.append(f"| {mode} | {r.get('status','NOT_RUN')} | {v.get('actualFps','—')} | {cam.get('inferenceP50Ms','—')} / {cam.get('inferenceP95Ms','—')} | {render.get('p50Ms','—')} / {render.get('p95Ms','—')} | {queue.get('p50Ms','—')} / {queue.get('p95Ms','—')} | {a.get('underruns','—')} / {a.get('writeErrors','—')} |")
rows+=['',
'The final 15 s pipeline and core store/model assertions run on the delivered APK after the mouth-contrast correction; their hostBuildApkSha256 identifies that build. The 30 s run validates strengthened Face mastering before the final mouth-contrast curve, and the 60 s / initial 20-cycle runs predate later corrections. Four UI size/font cases validate the illustrated guide; the latest 60 s real-owner session validates final calibration/readiness placement before the final mouth contrast adjustment. No additional long or broad reruns were performed after the owner requested efficient delivery. Owner mode uses real human input; its runner PASS means the harness completed and data protection assertions passed, not that the owner accepted gestures or sound. Initial optical feedback explicitly failed turn continuity/quietness, while confirming smile/brows. Read latest owner feedback and scoped ADR.','',
'Synthetic 15/30/60 s recordings include two neutral→active→neutral cycles, true CameraX/encoder and the real Face score renderer. They are not optical gesture UAT. Real face contours may appear when the model sees a face even though musical input is explicitly synthetic. Contour frame counts and output ages are in native JSON. External FFmpeg checks independently decode complete AVC/AAC, verify actual PTS gaps, initial silence, deterministic WAV/AAC-input hash and first/middle/last-window correlation. HUD/signature pixels were inspected in decoded frames. Pixel placement against physical face landmarks and absolute optical synchronization remain owner gates.','',
'Camera negotiated 576×1280 on the full physical viewport in measured runs; actual PTS are near 33.333 ms / 30 FPS. This is camera video, not the independent Composer export profile or Visual preference. No forced Android Hz, GPU, media-volume or display setting. Thermal-service and memory snapshots are external evidence, not a sustained thermal certification. No 120 s final recording soak is claimed.','',
'Failures retained outside DELTA: interrupted compressed-asset cache repaired only for named generated files; initial UI Help nested scrolling crashed and was fixed/retested; initial pipeline runner requested diagnostics while playing and was corrected to pause; one host PowerShell invocation split the unquoted -P property and failed task selection (corrected quoted invocation succeeded). No owner data was used to make QA pass.','',
'Final broad gaps: complete 03C Single/Layered + all 12 Songs/editor save/undo/reopen + 19 animations/templates/20 instruments/8 palettes + Composer WAV30/MP4 15 + Hand optical/fullscreen/export suite are not all re-exercised on the final candidate. JVM legacy tests and protected source/native/model/schema hashes provide regression evidence, not full native UAT. Owner historical long Composer exports remain open. Lower-API/other-ABI runtime, denied permission/permanent denial, every provider/cancel/storage-full path, TalkBack and landscape remain partial.']
write('05_BUILD_JVM_NATIVE_DEVICE_PERFORMANCE.md','\n'.join(rows))

write('06_OWNER_POCO_FACE_UAT_CHECKLIST_ID.md','''
# Checklist UAT pemilik — PHASE 07

Status fase: PARTIAL · OWNER UAT PENDING. Perangkat utama: POCO fisik df286ab3. Jangan uninstall/clear data atau menghapus rekaman lama.

## Uji singkat setelah perbaikan

1. Home → Face Music. Pilih preset. How to Play harus menampilkan **enam gambar** ekspresi/gerakan, bukan hanya paragraf. Periksa teks dan gambar pada font biasa/besar.
2. Start camera: mula-mula “Preparing camera…”, lalu panduan kalibrasi/progress di **area kontrol bawah**, bukan bagian atas kamera. Hadapkan wajah rileks ke tengah sekitar 1–2 detik. **Centang Ready / Smile to play baru muncul setelah kalibrasi selesai dan senyum benar-benar bisa memulai musik**; sekadar video tampil tidak cukup. Tetap netral 5 detik: **WAJIB HENING**.
3. Senyum 10 detik: aransemen lengkap mulai satu kali dan terus berjalan. Pemilik sebelumnya menyatakan senyum dan alis sudah bekerja; pastikan tetap benar setelah revisi.
4. Tetap senyum, kepala kiri → tengah → kanan, masing-masing 4 detik. Harmoni berubah pada batas bar, tanpa mulai ulang atau berhenti karena kepala menoleh. Jika wajah benar-benar hilang/tertutup, aplikasi memang harus meredam demi keamanan. Kembali netral berarti wajah kembali rileks **menghadap tengah**.
5. Tetap aktif, alis naik 3 detik dan mulut terbuka 3 detik. Dengarkan lapisan tinggi, energi/densitas dan kecerahan yang berubah. Tidak boleh terpicu STOP hanya karena gerakan ini.
6. Kedip biasa 3 kali: **tidak boleh ada fill**. Ini hanya tes penolakan kedipan alami, bukan cara bermain. Untuk fill, tutup **kedua mata sengaja sekitar 1 detik**, lalu buka lagi. Satu tahan = satu fill; ada cooldown sekitar 2,5 detik. Tombol Fill adalah alternatif sentuh.
7. Volume Face bawaan sekarang 80 dengan mastering khusus Face lebih kuat. Nilai kenyamanan suara di speaker/headphone pada volume perangkat pilihan Anda. Tidak boleh pecah/berdesis menyakitkan. Codex tidak mengubah volume Android. Preset meditasi/lo-fi memang lebih tenang.
8. Kembali netral di tengah selama 3 detik: musik fade lalu benar-benar hening. STOP, keluar kamera, background dan kehilangan wajah juga harus aman.

## Rekam, simpan dan data

- Rekam 30 detik mulai dari netral. Senyum → variasi kepala/alis/mulut → kembali netral; ulangi dua siklus bila cukup waktu. Fullscreen tetap mempunyai Record/Stop dan indikator kamera siap.
- Stop → Gallery atau lokasi SAF pilihan. Putar ulang: video kamera asli, kontur violet yang mengikuti wajah, HUD dan watermark KINETIC MUSIC harus tertanam dalam file; audio harus mengikuti penampilan, termasuk pembukaan hening.
- Export audio (WAV) harus sesuai musik rekaman. Periksa bunyi awal/tengah/akhir dan sinkronisasi secara konservatif; belum ada klaim sinkronisasi optik dari angka FPS.
- Rekaman tanpa senyum ditolak dengan pesan jelas, tanpa soundtrack buatan. Cancel/Back tidak boleh memublikasikan file rusak.
- My Face recordings tampil ringkas, dapat diputar/Open/Share/Save a copy. Cancel delete tidak menghapus; jika menguji Delete, gunakan hanya rekaman QA baru yang Anda identifikasi, bukan video lama.
- Customize bersifat opsional: ubah nama, tempo/key/register, program/volume/mute stem dan kontrol, Save as custom; tutup/buka ulang aplikasi. Salinan harus tetap ada, factory sepuluh tidak bisa ditimpa/dihapus.
- Coba 10 preset, khususnya groove dance Neon DJ Club, 3/4 Velvet Heart, serta Zen yang tenang. Nilai orisinalitas, musikalitas dan perbedaan tema dengan telinga pemilik; fingerprint tidak menggantikan penilaian ini.
- Pastikan Hand continuous 1–4 tetap otomatis, kepal chord 5, telapak 5 STOP, library rekaman lama, Composer/mixer/Songs/save/export tetap benar. Tiga kreasi historis tidak ditemukan pada Room POCO saat baseline (0 row); cek di perangkat/lokasi asalnya tanpa memindahkan/menghapus data untuk QA.

Catat PASS/PARTIAL/FAIL per butir, preset, langkah bermasalah, arah kepala fisik, apakah tertulis Face unavailable, rute audio dan contoh waktu. Jangan menyamakan build/tes sintetis dengan penerimaan pemilik. STOP — AWAIT OWNER REVIEW.
''')

write('07_PRIVACY_MODEL_LICENSE_ASSET_AND_APP_SIZE.md',f'''
# Privacy, model, provenance and app size

Official unmodified Face Landmarker float16 version 1: 3,758,596 bytes; SHA-256 `64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff`.

[Pinned model](https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task). Official [task documentation](https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker) links model cards: [Face Mesh V2](https://storage.googleapis.com/mediapipe-assets/Model%20Card%20MediaPipe%20Face%20Mesh%20V2.pdf), [Blendshape V2](https://storage.googleapis.com/mediapipe-assets/Model%20Card%20Blendshape%20V2.pdf), [BlazeFace](https://storage.googleapis.com/mediapipe-assets/MediaPipe%20BlazeFace%20Model%20Card%20(Short%20Range).pdf). Each identifies Apache 2.0. Existing full MediaPipe Apache license is retained; new notice ships beside the model. Expected outputs 478 landmarks, 52 blendshapes and 4×4 pose matrix. No fake/runtime-downloaded model.

Only CAMERA is requested for this module; merged APK permissions exclude INTERNET, ACCESS_NETWORK_STATE and RECORD_AUDIO. No login/backend/ads/identity recognition/emotion classifier or face upload. Calibration/landmarks stay session-local; only requested recorded video contains face imagery. Musical commands contain no face mesh, embedding or biometric identifier and are ephemeral. QA material is excluded from DELTA; private Room bytes stay only in .local. Separate custom DataStore contains musical parameters only.

All ten arrangements, synthesis sequencing and six native vector expression diagrams are first-party original work. The existing 20 original instrument recipes, premium surfaces, Lottie/result assets and signature are reused; no competitor APK/assets/music imported. Competitor reference folder was inspected read-only, with no visual copying. No image/model asset besides the authentic Google Face bundle and its notice requires a new external production license.

APK structure measured by `inspect_apk.py`: current bytes {structure.get('apk',{}).get('bytes','pending')}; baseline bytes {structure.get('baselineApk',{}).get('bytes','pending')}; delta {structure.get('deltaBytes','pending')} bytes. Face model compressed contribution {structure.get('faceModel',{}).get('compressedBytes','pending')} bytes. Existing **20 native library entries** and Hand model are byte-identical; no duplicate JNI or ABI removal. Full DEX/resource/model/ABI size grouping is in external APK_STRUCTURE.json. No AAB built: split impact is an estimate, with the model needed in each delivered app split and JNI unchanged.

ELF LOAD alignments ≥16 KB and zipalign -P 16 pass structurally; this is not a runtime guarantee on an untested 16 KB-page device. Signing certificate continuity passes. Runtime testing is on arm64 API 36; API 29–35, other ABIs and release/R8 are untested. Eight locale resources are complete **UNVERIFIED_TRANSLATION** drafts pending native proofreading. Do not claim Play/release readiness.
''')

write('08_COMPATIBILITY_OPEN_ITEMS_AND_PHASE_08_HANDOFF.md',f'''
# Compatibility / open gates — no successor execution

**PARTIAL · OWNER UAT PENDING.** Final optical retest: `{feedback.get('finalOptical','PENDING_OWNER_RETEST')}`. Initial owner feedback confirms smile/brows, but rejects intermittent silence during head turns and low sound level; final source addresses those and adds requested illustrated instructions/readiness feedback. Read scoped timing ADR and latest feedback before further fixes.

Open acceptance items: final head/mirror semantics, neutral release and mouth/fill optical reliability; all ten musical aesthetics; revised loudness/distortion on actual output route; face contour placement in encoded frames; conservative optical A/V origin/drift; <250 ms recognition-to-PCM objective under long active-face load (initial p95 260.485 ms); true thermal/120 s soak; full SAF/provider/storage/error/lifecycle matrix; final broad legacy native export/editor/mixer/Hand regression; lower API/ABI and 16 KB runtime; native translation/TalkBack/landscape proofing. No claims that historical 60/120 s Composer exports or the three absent physical Room records were accepted.

New preset 11 remains an additive catalog operation using frozen revision 1 references, not another gesture mapper/schema. Factory notes remain immutable; old custom versions must never be silently discarded. Composition Room schema and old synth recipes must remain protected. Existing Hand 06-R3 continuous rule stays authoritative; do not restore mandatory downstroke/accompaniment.

Phase 08, AdMob, Play publication, camera expansion, broad refactors and Git operations remain OUT OF SCOPE. This document is a compatibility handoff only, not authorization. Separate debug APK and changed/new-only DELTA are verified by external DELIVERY_INTEGRITY.json. STOP — AWAIT OWNER REVIEW.
''')
print('Wrote 8 reports. JVM',tests,'lint',lintcounts)
