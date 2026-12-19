"""R7 lean source-only delivery, verified member hashes and external evidence index."""
from pathlib import Path, PurePosixPath
import csv, hashlib, json, zipfile, collections
from baseline import ROOT as R, EVIDENCE as E, digest

H=E.parent
validation=json.loads((H/'R7_VALIDATION.json').read_text(encoding='utf-8'))
native=json.loads((E/'native_visual/result.json').read_text(encoding='utf-8'))
assert native['status'].startswith('PASS')
crop=json.loads((E/'renderer_crop_comparison.json').read_text())
assert crop['pixel_equivalent']
protected=json.loads((E/'protected_source_hashes.json').read_text())
apk=H/'Kinetic_ARKHDEV_R7_VIOLET_UI_DEMO_QA.apk'
assert digest(apk)==validation['apk']['sha256']

def write(name,body): (H/name).write_text(body,encoding='utf-8')

write('R7_PROTECTED_19_MOTIONS_EVIDENCE.md', '''# Proteksi 19 motion — R7

Status: PASS pemeriksaan sumber dan satu pembanding pixel native; OWNER UAT PENDING.

21 berkas musik/renderer/KineticConfiguration di bawah sama SHA-256 sebelum dan
sesudah. KineticCatalog mempertahankan 19 motion/19 templates/20 program/8 palet.
Semua sumber audio, CameraX/MediaPipe, mux/export, Room/DataStore, MainActivity,
R6 guard/preload/Save/Share, Gradle/Firebase/manifest produksi/strings dan AAB
lama di luar allowlist visual juga tetap. Total baseline tidak berubah: **'''+str(validation['unchanged_baseline_files'])+'''**
berkas; original read-only: **'''+str(validation['unchanged_original_files'])+'''** berkas yang dipantau; empat
berkas delivery closed-test juga sama. Ini batas inventaris yang benar-benar
dihash, bukan klaim seluruh disk diperiksa.

Area canvas pada dua screenshot default baru/paused, komposisi default sama,
POCO 24069PC21G/API36/resolusi1220×2712/density480: crop
`(0,580)-(1220,1600)`, **1.244.400 pixel RGB identik**, termasuk geometri berwarna
yang terlihat. Perbandingan tidak mencakup semua pola/waktu/frame; bukti untuk
19 pola lengkap adalah sumber dan palet yang identik serta isolasi callsite.
Tidak mengklaim benchmark FPS, determinisme semua screenshot timeline, atau
audio listening UAT dari perbandingan ini.

`KineticPreview` masih mengambil warna dari ColorPalette.rgb dan posisi dari
PatternGeometry. Tidak ada filter pada preview preset/palet atau AndroidView
PendulumSurface. Tidak ada import token UI dari direktori GL. Accent yang berubah
hanya digunakan kontrol/border/text UI; pose/canvas tidak menggunakannya.

Pengecualian visual yang diotorisasi: tinta layer note dalam ArrangementScreen
(UI editor, tidak mengubah note/layer/score), frame selector UI shared, artwork
dekoratif native, dan ikon baru atas instruksi lanjutan. Tidak ada pengecualian
renderer/preset/composition yang diubah. Database privat tidak dibaca untuk
membuat klaim hash; tidak ada save/update/delete owner, uninstall atau clear.

| Path relatif | SHA-256 sebelum = sesudah |
|---|---|
'''+''.join('| `'+row['path']+'` | `'+row['sha256_after']+'` |\n' for row in protected))

write('R7_OWNER_HANDOVER_ID.md',f'''# R7 — PASS TEKNIS · OWNER UAT PENDING

19 November 2026, Asia/Jakarta. UI violet/ungu berasal dari Face Music produksi
#8854FF/#B779FF. Loading awal, bar loading, dua Lottie, kedua background Home,
chrome Composer, cards/nav/dialogs/slider/Hand/Face/Settings dan route lain
memakai sistem warna bersama. Bitmap dekoratif diwarnai saat draw memakai
filter native: sumber/dimensi/alpha/komposisi tetap, bukan diregenerasi. Lottie
stroke vector diubah langsung; keyframes/transform/timing tetap.

Sesuai instruksi lanjutan owner, ikon **Pendulum Gate** adalah desain SVG
first-party baru: rangka violet/ungu, pivot/rod dan bob cyan, dengan jejak ayun.
Launcher 5 density/round, adaptive foreground, themed monochrome, logo UI dan
PNG512 sudah konsisten. Preview di `icon/`; core adaptive30,607dp dalam safe33dp.
Feature graphic/listing screenshot/teks lama tidak disentuh. Tidak ada AAB baru.

## Yang benar-benar dijalankan

- POCO fisik Xiaomi model24069PC21G / serialdf286ab3 / API36, USB ADB.
  Resolusi1220×2712, density480, font sistem1,0; bukan emulator.
- `gradlew.bat :app:assembleDebug :app:assembleDebugAndroidTest
  -PkineticClosedTestDemoAds=true --console=plain`: BUILD SUCCESSFUL.
  Build runner terakhir juga berhasil; warning deprecated SDK lama tetap.
- APK debug testOnly, packagecom.arkhdev.kineticpendulum, code3/name0.1.1-closed
  melalui flag closed-test yang sudah ada; tidak mengubah Gradle/versioning.
  Sertifikat debug sama R6; apksigner verify berhasil. DEX memuat tiga unit
  demo resmi dan tidak memuat tiga unit produksi; App ID owner tetap.
- Pembaruan POCO `install -r -t` berhasil. R6 debug sempat dipasang
  `-r -d -t` untuk pembanding lalu R7 dipasang kembali. firstInstallTime
  17 November2026 tetap; tidak ada uninstall/clear atau perubahan setting global.
- Capture sebelum/sesudah enam layar asli, startup asli, Play/Pause/Reset,
  save popup dibuka lalu dibatalkan, serta kembali Home. Komposisi default QA
  tidak disimpan. Native runner: 360/393dp × font1,0/1,3, 24 capture layar;
  2 Lottie native parse + 2 render capture. Total26 capture runner final.
  PASS berarti berhasil render/capture, bukan owner visual acceptance.
- Area canvas default1.244.400 pixel identik. 21 sumber musik/renderer/preview
  sama; {validation['unchanged_baseline_files']} baseline lain tetap;
  {validation['unchanged_original_files']} file original read-only dipantau tetap;
  empat file closed-test lama tetap. Rincian hashes di laporan proteksi.
- XML/JSON/embedded bitmap valid; struktur Lottie dibandingkan APK R6;
  kontras teks utama ≥4,709:1 dan batas kontrol ≥3,116:1 pada pasangan teruji.
  ZIP/manifest/CRC/per-file hash diperiksa oleh script delivery.

## Batas yang tetap harus dinyatakan

Tidak menjalankan ulang227 tes, full lint, benchmark FPS, optical gesture,
recording pipeline, Save/Reopen database, WAV/MP4 panjang, speaker listening,
first-ever install, iklan produksi, audit seluruh nested popup runtime atau
proofing seluruh bahasa. Inventaris sumber route lengkap; beberapa kondisi
error/disabled/export/camera tetap memerlukan UAT visual owner. Bitmap sumber
Home tidak ditulis ulang: hasil APK ungu dibuktikan oleh filter dan capture.
Tidak menyatakan semua19 scene sudah pixel-diff pada semua waktu; satu crop
default identik dan semua sumber/palet terkait identik. Tidak membaca database
atau preferensi privat owner; preservasi data berdasarkan tidak adanya operasi
mutasi/migrasi serta source unchanged, bukan hash DB.

Runner awal mempunyai masalah sequencing popup/IME; bukti failure/interrupt
disimpan terpisah. Setelah Cancel eksplisit dan penantian dialog, runner final
PASS keempat kasus. Perubahan itu hanya test APK. Tidak ada konfirmasi Save
atau file kreasi QA yang dibuat. Satu App Open demo terlihat setelah cold launch
terakhir; Back SDK mengembalikan aplikasi ke Home tanpa klik creative/CTA.
Tidak mengklaim audit perilaku ads.

## Hasil delivery

APK: `{apk}` | **{apk.stat().st_size:,} bytes**
SHA-256: `{digest(apk)}`.

Lean DELTA: `Kinetic_ARKHDEV_R7_VIOLET_UI_LEAN_DELTA.zip`; exact bytes/hash,
CRC/membership dan manifest digest di `DELIVERY_INTEGRITY.json` (di luar ZIP
agar tidak menimbulkan referensi hash sirkular). Manifest memuat payload
changed/new saja. Tidak ada DELETE. APK/test APK/AAB/evidence/cache/keys/Firebase
JSON/database tidak ada dalam DELTA.

Evidence asli: `evidence_optional/`, termasuk `R7_before_after_contact.png`,
`R7_native_layout_contact.png`, `R7_lottie_native_contact.png`, screenshot
startup dan26 capture native; diindeks oleh `R7_EVIDENCE_INDEX.json`.
Ikon512: `icon/Kinetic_ARKHDEV_PLAY_ICON_512.png`. Checklist:
`R7_OWNER_UAT_CHECKLIST_ID.md`. Paket memuat sumber SVG dan hasil ikon produksi.

Git **NO_GIT_REPO**; tidak init/commit/push/reset/clean. Keystore tidak dibuka,
tidak ada signing produksi/Play/AdMob/Firebase dashboard atau upload. App
privacy_screen_filter dan aplikasi lama tidak dioperasikan.

**STOP — AWAIT OWNER REVIEW.**
''')

source_new=['app/src/main/java/com/kineticmusic/pendulum/ui/StudioArtwork.kt',
            'app/src/androidTest/java/com/kineticmusic/pendulum/R7VisualVerification.kt']
paths=set(validation['changed_baseline_files']+source_new)
paths.update(p.relative_to(R).as_posix() for p in (R/'scripts/arkhdev_r7').glob('*.py'))
paths.update(p.relative_to(R).as_posix() for p in H.glob('R7_*.md'))
paths.add((H/'R7_VALIDATION.json').relative_to(R).as_posix())
paths.add((H/'icon/Kinetic_ARKHDEV_PLAY_ICON_512.png').relative_to(R).as_posix())
changed_report=H/'R7_CHANGED_FILES.md'
paths.add(changed_report.relative_to(R).as_posix())
before=json.loads((E/'source_before.json').read_text())['current']
def action(path): return 'MODIFY' if path in before else 'ADD'
def reason(path):
    if path.startswith('scripts/'): return 'Reproducible R7 preview/validation/packaging helper'
    if '/androidTest/' in path: return 'Narrow R7 layout/Lottie runner; not production behavior'
    if path.startswith('handover/'): return 'R7 handover, verification or owner-requested icon512'
    if '/mipmap-' in path or 'launcher' in path or 'brand' in path or 'kinetic_music_mark' in path: return 'Owner-authorized new violet/cyan pendulum icon'
    if '/raw/' in path: return 'Two decorative stroke colors only; animation data preserved'
    return 'UI-only Face Music violet palette/art filter; no renderer or functional change'
counts=collections.Counter(action(p) for p in paths)
write(changed_report.name,'# Changed/new files R7\n\n'+
      f"Payload: ADD {counts['ADD']}, MODIFY {counts['MODIFY']}, DELETE 0. No removals.\n\n"+
      '| Relative path | Action | Reason |\n|---|---|---|\n'+
      ''.join(f'| `{p}` | {action(p)} | {reason(p)} |\n' for p in sorted(paths))+
      '\nSizes/SHA-256: `DELTA_MANIFEST.csv`. The manifest is metadata, included once in ZIP; its own hash is stored in external DELIVERY_INTEGRITY.json to avoid self-hashing. No unchanged source trees or evidence included.\n')
manifest=H/'DELTA_MANIFEST.csv'
with manifest.open('w',encoding='utf-8',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=['path','action','sha256','bytes','reason']);writer.writeheader()
    for path in sorted(paths):
        file=R/path;assert file.is_file(),path
        writer.writerow({'path':path,'action':action(path),'sha256':digest(file),'bytes':file.stat().st_size,'reason':reason(path)})
archive=H/'Kinetic_ARKHDEV_R7_VIOLET_UI_LEAN_DELTA.zip'
manifest_path=manifest.relative_to(R).as_posix()
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for path in sorted(paths|{manifest_path}): z.write(R/path,path)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    names=z.namelist();assert len(names)==len(set(names))
    assert set(names)==paths|{manifest_path}
    for name in names:
        pure=PurePosixPath(name)
        assert not pure.is_absolute() and '..' not in pure.parts and ':' not in name and '\\' not in name
        assert hashlib.sha256(z.read(name)).hexdigest()==digest(R/name),name
    for row in csv.DictReader(manifest.open(encoding='utf-8')):
        assert digest(R/row['path'])==row['sha256'] and (R/row['path']).stat().st_size==int(row['bytes'])
integrity={'status':'PASS','zip':str(archive),'bytes':archive.stat().st_size,'sha256':digest(archive),
    'apk':validation['apk'],'actions':dict(counts)|{'DELETE':0},'crc':True,'duplicate_paths':False,
    'unsafe_paths':False,'membership_and_file_hashes':True,'manifest':{'path':manifest_path,'sha256':digest(manifest)},
    'manifest_self_entry':'Metadata included once; self hash external to prevent circularity',
    'evidence_in_delta':False,'protected_source_verification':True,'owner_uat':'PENDING'}
(H/'DELIVERY_INTEGRITY.json').write_text(json.dumps(integrity,indent=2),encoding='utf-8')
evidence=[]
for base in (E,H/'icon'):
    for file in base.rglob('*'):
        if file.is_file() and not any(p.startswith('chrome_') for p in file.relative_to(base).parts):
            evidence.append({'path':file.relative_to(R).as_posix(),'bytes':file.stat().st_size,'sha256':digest(file)})
(H/'R7_EVIDENCE_INDEX.json').write_text(json.dumps(evidence,indent=2),encoding='utf-8')
print(json.dumps(integrity,indent=2))
