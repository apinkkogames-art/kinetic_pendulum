"""Build truthful handover documents from executed evidence, with pending scopes explicit."""
from pathlib import Path
import json,csv,hashlib,shutil
OUT=Path(__file__).parent;ROOT=OUT.resolve().parents[2];E=OUT/'evidence'
def read(name,default=None):
    p=E/name
    return json.loads(p.read_text(encoding='utf8')) if p.exists() else default
def write(name,text):(OUT/name).write_text(text.strip()+'\n',encoding='utf8')
def table(headers,rows):return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |',*['| '+' | '.join(map(str,r))+' |' for r in rows]])
def main():
    native=read('NATIVE_CATALOG_RESULTS.json',[]);programs=read('NATIVE_PROGRAM_RESULTS.json',[])
    storage=read('NATIVE_STORAGE_LAYOUT_RESULTS.json',{});preserved=read('ROW_PRESERVATION.json',{})
    build=read('BUILD_TEST_SUMMARY.json',{});baseline=json.loads((OUT/'BASELINE_INVENTORY.json').read_text())
    instrument=list(csv.DictReader((E/'program_measurements.csv').open()))
    geometries=list(csv.DictReader((E/'geometry.csv').open()))
    seeds=list(csv.DictReader((E/'templates.csv').open()))
    palette=list(csv.DictReader((E/'palettes.csv').open()))
    apk=ROOT/'app/build/outputs/apk/debug/app-debug.apk';apksha=hashlib.sha256(apk.read_bytes()).hexdigest()
    tests=sum(x['tests'] for x in build.get('jvm',[]));lint=build.get('lintSeverities',{})
    write('04_19_ANIMATION_GEOMETRY_REGISTRY.md',f'''
# 19 real animation geometries

**Implemented 19/19; native default selection/frame verified {len(native)}/19.** Native captures are actual GL runtime pixels, never mockups. First four defaults have separate motion clips. Additional original modes have native motion clips as listed in `evidence/NATIVE_CATALOG_RESULTS.json`. `MODES_NATIVE_CONTACT_SHEET.jpg` resizes actual frames; full-resolution originals/XML remain alongside it. No hardware FPS is inferred.

Canonical pure Kotlin: `music/.../KineticCatalog.kt`, `PatternGeometry.position`. Every path is a function of the **same consumed-sample phase** used by note crossings. No frame-count or independent animation clocks. GL guide paths, trails and balls use the registry; Compose card/creation/chooser previews use it with a representative phase. Viewport projection uses the shorter edge, same normalized coordinate system and bounded reusable GL vertex buffer. Palette choice never changes positions or pitch. Non-pendulum paths are kinetic animations, not literal gravity simulation.

{table(['Native preset','Pattern','Actual runtime frame','Motion proof'],[(n['title'],n['expectedPattern'],n['nativeFrame'],n.get('motion') or 'frame + analytic motion test') for n in native])}

Numerical checks: 19 × 2/8/12 balls × 241 phases; every coordinate finite and inside ±0.90. Minimum pairwise sampled trajectory RMS distance **{(E/'geometry_min_pair_distance.txt').read_text()}**, threshold >0.06; every mode has nonzero travel. Full 57-row bounds/travel table: `evidence/geometry.csv`. Coordinates leave room for focused glow; screenshots verify representative framing, not a proof of every possible device layout.

Normal and Expanded Player share one GL view and sample transport. Explicit Reset/document loading resets; live pattern choice retains the timeline, preserving musical crossing semantics and preventing visual geometry from triggering duplicate notes. Unknown raw IDs fall back to Pendulum without overwriting the raw saved string. Legacy saves with no pattern remain the classic shared-pivot fan (Pendulum).
''')
    write('05_19_INSTRUMENT_AND_PALETTE_CATALOG.md',f'''
# Instrument and palette catalog

**19 requested first-party modeled families + Warm Glass = 20 patches.** All 20 have separate excitation/spectrum/decay recipes and individually rendered JVM PCM; **{len(programs)}/20** have actual POCO output captures. No downloaded or competitor samples, waveforms, code, OGG, fonts or models are used. Instrument names identify procedural family character, not acoustic sample authenticity or competitor equivalence.

{table(['Program','6s JVM RMS dBFS','Full-scale clips','POCO capture','Per-family listening'],[(r['instrument'],f"{float(r['rmsDbfs']):.2f}",r['clips'],'YES' if any(n['modelIdentity'].upper()==r['instrument'] for n in programs) else 'PENDING','OWNER PENDING') for r in instrument])}

`InstrumentPrograms.kt` owns the 20 recipes: hammer/string partials; electric-piano FM; inharmonic bars/bells/bowls; plucked harmonic ladders, guitar body resonance, koto pitch excursion and sitar buzz; flute attack/breath/vibrato; Tabla membrane/noise and narrow drum register; layered synth and glass resonators. Instruments vary in attack/body/tail, partial ratios, FM, noise, pitch excursion and register. Canonical aliases NEON_PLUCK→Kalimba, CRYSTAL_BELL→Warm Glass remain decodable and serialized with their original enum values until explicitly changed.

The initial analysis found Piano/Harp/Guitar overly similar (highest normalized waveform correlation 0.9903); these were revised. Final spectra/correlation are in `MODEL_SPECTRAL_COMPARISON.json` (maximum about 0.960), not a claim of perceptual acceptance. Every patch has a deterministic original demonstration configuration; audition plays a short program-specific phrase in the current key/scale on the existing worker, joining an active melody. Paused audition stops itself; no second AudioTrack or UI-thread synthesis. Melodic card configurations vary motif, root, scale, register, tempo and delta. Tabla is explicitly disclosed as a tuned membrane/noise model.

**Weaknesses requiring listening review:** acoustic realism remains provisional, particularly Piano, Guitar/Koto/Sitar, Flute and Tabla. Modal bells/wood families may still need register/dynamics/tail refinement. Objective differences do not establish 19 perceptually satisfying families. Owner reported comfortable loudness at Android 12/15 for the running material; individual approval of all 20 is pending.

20-program level tests and 120 low/high tempo × 2/8/12 ball cases exercise finite bounded output, 0/50/100 master and true settled zero. 48 active voices + 16 short steal-release slots; four-second bounded tails; 12ms master ramp; soft output bound ±0.92. Existing voices retain their patch when the selected program changes. No forced Android/Windows volume change or unrelated background song.

## Eight independent palettes

{table(['Stable ID','12-ball RGB assignment'],[(p['id'],p['colors']) for p in palette])}

Palettes apply to balls, rods, paths, trails, highlights, Composer preview and My Creations/library thumbnails. Gradient stops interpolate by index/count; solid multicolor palettes cycle deterministically by index. Colors do not cycle with time, flash, alter physics or change the tune. Ball-count changes rebalance gradient positions; unchanged configurations retain exact mapping. Glow remains separate. Unknown IDs retain their raw payload and use Hyper Magenta fallback. App shell remains exact #000000 with house accents.
''')
    write('06_COMPOSITION_SCHEMA_AND_TEMPLATE_MIGRATION.md',f'''
# Non-destructive composition and template compatibility

Room database/entity/schema remain **version 1**; no migration, destructive fallback, uninstall, clear-data or owner-row rewrite. Existing package/debug suffix and signing identity retained. JSON adds optional `pattern`, `palette`, `register`, `motif`; existing balls/BPM/delta/root/scale/timbre/intensity/schemaVersion/masterVolume remain. Canonical string decoding/encoding is tested in JVM and the actual Android JSONObject adapter. Missing new fields default to Pendulum, Hyper Magenta, register0/motif0; missing R1 volume remains80. Legacy NEON_PLUCK/CRYSTAL_BELL values remain valid.

Unknown future pattern/palette IDs remain stored as their original strings; resolving a renderer fallback does not mutate the composition. This is compatibility for these visual IDs, not a guarantee for arbitrary future schemas or unknown enum families. Existing saved values/title/ID/timestamps are not migrated when built-in defaults change. Editing/update keeps ID/createdAt and changes updatedAt normally; Save as New copies all fields to a new UUID. Built-ins are immutable pure Kotlin seed objects, never Room rows.

Baseline POCO rows: **{preserved.get('oldCount','PENDING')}**. Original row preservation result: **{preserved.get('allOriginalRowsByteIdentical','PENDING')}**. Only irreversible digests enter evidence/DELTA; private DB/WAL copies stay in TEMP. Agent-created QA rows are explicitly named and separate from original owner rows.

Native save/layout evidence: `{json.dumps(storage,ensure_ascii=True)}`. Read `NATIVE_STORAGE_LAYOUT_RESULTS.json` for actual executed results; absence is pending, not PASS.

## 19 built-in configurations

Stable seed IDs were introduced because the previous four-entry list had no separate persisted template-ID field. Original four display resources/titles remain; their prescribed defaults change only for new template opens. Every one of the 19 pattern IDs appears exactly once across these 19 cards; no original card is removed. Category filtering uses real metadata. A template supplies editable defaults rather than locking Animation/Instrument/Color.

{table(['Stable ID','Pattern','Program','Palette','BPM','Root','Scale','Register','Motif'],[(s['id'],s['pattern'],s['instrument'],s['palette'],s['bpm'],s['root'],s['scale'],s['register'],s['motif']) for s in seeds])}
''')
    write('08_OWNER_UAT_CHECKLIST_ID.md','''
# UAT owner — 01A-R3R1 (PENDING)

Gunakan APK final dengan pembaruan **install -r**, bukan uninstall/clear data. Pilih serial POCO_F5_PRO lewat `adb -s SERIAL emu avd name`; serial saat pengujian adalah emulator-5556. AVD lain tidak disentuh.

1. Periksa My Creations lama: nama, ID, nilai dan hasil buka tetap benar. Dua entri bernama R3R1_QA adalah bukti QA baru bila pengujian storage selesai; jangan menghapus kreasi lama.
2. Buka empat template awal: Magenta Current/Pendulum, Glass Garden/Flower, Violet Cascade/Wave, Cyan Constellation/Orbit. Putar dan pastikan geraknya jelas berbeda.
3. Jelajahi 19 template; filter Relax/Groove/Hypnotic/Classic. Buka Visual → Animation, gulir semua 19 pilihan termasuk empat mode tambahan. Pilih mode lain saat musik berjalan.
4. Pilih masing-masing dari delapan Color Palette; perhatikan bola, rod, lintasan, trail dan preview. Glow dan nada harus tetap independen.
5. Sound → Instrument: dengarkan **19 keluarga + Warm Glass** satu per satu lewat Audition, lalu pada melodi aktif. Nilai serangan, body, tail, tuning dan beda karakter; laporkan nama yang masih lemah. Piano/Guitar/Koto/Sitar/Flute/Tabla terutama memerlukan penilaian kualitas.
6. Volume aplikasi 0 harus senyap; uji 50/100, BPM30/180, Balls2/8/12, Delta, Root dan Scale. Pause/Resume/Reset, instrument switch dan background tidak boleh meninggalkan bunyi macet.
7. Audio awal POCO terukur media **5/15**. Owner sudah melaporkan nyaman pada **12/15**. Jika pelan lagi, periksa slider **Media** Android, Windows Volume Mixer untuk proses emulator dan output FxSound ke speaker/headphone yang benar. Agen tidak mengubah volume sistem. Angka PCM bukan pengganti pendengaran Anda.
8. Ubah Animation/Color/Instrument, Save, keluar/buka lagi, periksa semua nilai. Ubah lagi lalu **Save as new**: kreasi pertama harus utuh, salinan mendapat ID baru; template bawaan tetap utuh.
9. Ulangi Expanded Player → Show controls; periksa Save/Back, 360/393dp, font1.0/1.3, Settings, bahasa dan Home/My Creations.
10. Laporkan PASS/PARTIAL/FAIL per bagian, nama instrumen/mode, konfigurasi dan masalah. Konfirmasi kenyamanan suara yang telah diberikan bukan persetujuan seluruh fase.

UAT hardware, seluruh 20 karakter instrumen, TalkBack/keyboard penuh, bahasa oleh penutur asli, FPS/termal/soak dan perangkat Android lain tetap perlu owner. Tidak ada fitur ekspor WAV/MP4, Songs, kamera, iklan atau release di fase ini. Berkas WAV/MP4 di evidence hanya bukti QA.
''')
    write('09_OPEN_ITEMS_AND_NEXT_PHASE.md','''
# Open items — stop at R3R1 owner gate

**No next phase is authorized.** Review the exact native/build feature matrix before proposing corrective scope.

P0/P1 follow-up proposals: full owner listening of all 20 modeled patches, acoustic-family quality refinement where rejected; verify FxSound-to-physical-speaker route on owner hardware; remaining hardware/audio focus/unplug/older-API/thermal/FPS/soak/accessibility coverage; native-speaker review for all eight locales (new controls translated as UNVERIFIED_TRANSLATION, proper names and explanatory copy retained as English drafts); resolve documented lint warnings without unrelated toolchain upgrades. Do not treat signal uniqueness as instrument quality acceptance.

Mandatory future roadmap, explicitly NOT implemented/approved by this phase:

- User-facing WAV audio export.
- MP4 vertical 9:16 export and deterministic A/V validation.
- Complete Songs library with original/licensed musical content.
- Hand Music Camera.
- Face Music Camera: smile/blink/eyes/head movement → music.
- AdMob/consent/privacy review and approved placements.
- Additional Lottie/motion polish.
- Final legal documents, store identity/listing, release signing, licensing and release validation.
- Full localization proofreading and accessibility/hardware performance review.

Any scope beyond the delivered R3R1 needs a new explicit owner request and scoped ADR. No Git commit/init/push/reset/clean was performed or inferred. Original authority/reference/accepted art and historical handovers remain protected.
''')
    print(json.dumps({'reportDrafts':'04/05/06/08/09 written from actual evidence','nativeCatalog':len(native),'nativePrograms':len(programs),'jvmTests':tests,'lint':lint,'builtApkSha256':apksha}))
if __name__=='__main__':main()
