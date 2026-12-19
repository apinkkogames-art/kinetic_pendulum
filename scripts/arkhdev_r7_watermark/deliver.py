"""Scoped R7 watermark preservation, compiled identity checks and lean DELTA."""
from pathlib import Path, PurePosixPath
import csv, hashlib, json, os, subprocess, zipfile

R=Path(__file__).resolve().parents[2]
H=R/'handover/arkhdev_r7_watermark';E=H/'evidence_optional'
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(name,body): (H/name).write_text(body,encoding='utf-8')
before=json.loads((E/'source_before.json').read_text(encoding='utf-8'))
modified={
    'app/src/main/java/com/kineticmusic/pendulum/video/ExportSignature.kt',
    'app/src/androidTest/AndroidManifest.xml',
    'app/src/androidTest/java/com/kineticmusic/pendulum/HandR3Verification.kt'}
changed=set()
for path,row in before.items():
    assert (R/path).is_file(),'Missing baseline '+path
    if sha(R/path)!=row['sha256']:changed.add(path)
assert changed==modified, changed^modified
signature_path='app/src/main/java/com/kineticmusic/pendulum/video/ExportSignature.kt'
original=Path('D:/PROJECT/KINETIC_PENDULUM')/signature_path
assert sha(original)==before[signature_path]['sha256']
old=original.read_text(encoding='utf-8');new=(R/signature_path).read_text(encoding='utf-8')
marker='/** Tiny immutable Canvas signature'
assert old.split(marker)[1]==new.split(marker)[1], 'GL texture/blend wrapper changed'
assert old.split('    fun bounds(')[1].split('    fun draw(')[0]==new.split('    fun bounds(')[1].split('    fun draw(')[0]
assert 'canvas.drawText("Kinetic Music"' in new and 'FF2BB5' not in new and 'KINETIC MUSIC' not in new
native=json.loads((E/'native/result.json').read_text(encoding='utf-8'))
assert native['status'].startswith('PASS') and len(native['canvas_profiles'])==16 and len(native['encoded_frames'])==3
apk=H/'Kinetic_ARKHDEV_R7_WATERMARK_DEMO_QA.apk'
old_apk=R/'handover/arkhdev_r7_violet_ui/Kinetic_ARKHDEV_R7_VIOLET_UI_DEMO_QA.apk'
cfg=(R/'app/build/generated/source/buildConfig/debug/com/kineticmusic/pendulum/BuildConfig.java').read_text()
assert 'ADMOB_DEMO_ONLY = true' in cfg and 'VERSION_CODE = 3' in cfg
assert 'APPLICATION_ID = "com.arkhdev.kineticpendulum"' in cfg
with zipfile.ZipFile(apk) as z:
    assert z.testzip() is None
    dex=b''.join(z.read(n) for n in z.namelist() if n.endswith('.dex'))
    assert all(('ca-app-pub-3940256099942544/'+x).encode() in dex for x in ('9257395921','1033173712','2247696110'))
    assert not any(('ca-app-pub-2977279147214946/'+x).encode() in dex for x in ('2201231191','4288338489','9477085987'))
aapt=Path(os.environ['ANDROID_HOME'])/'build-tools/36.0.0/aapt2.exe'
def badging(p):return subprocess.check_output([str(aapt),'dump','badging',str(p)]).decode('utf-8')
def identity(body):return sorted(s for s in body.splitlines() if s.startswith(('package:','uses-permission:','sdkVersion:','targetSdkVersion:','application-debuggable')))
assert identity(badging(apk))==identity(badging(old_apk))
protected=[{'path':p,'sha256':row['sha256']} for p,row in before.items()
           if '/gl/' in p or p.startswith('music/src/main/') or p.endswith('ui/KineticConfiguration.kt')]
summary={'status':'PASS_TARGETED_NATIVE_AND_SOURCE','owner_uat':'PENDING',
    'modified_baseline_files':sorted(modified),'unchanged_baseline_files':len(before)-len(modified),
    'protected_music_renderer_files':protected,'gl_signature_wrapper_and_bounds_unchanged':True,
    'shared_callsites':['video/NativeMp4Renderer.kt','hand/HandCameraOverlay.kt','face/FaceCameraOverlay.kt'],
    'canvas_cases':16,'decoded_mp4_frames':3,'video_samples':native['video_samples'],
    'actual_duration_us':native['duration_us'],'video_encoder':native['encoder'],
    'identity_permissions_demo_isolation':'PASS','old_r7_delivery_unchanged':True,
    'apk':{'path':str(apk),'bytes':apk.stat().st_size,'sha256':sha(apk)}}
write('R7_WATERMARK_VALIDATION.json',json.dumps(summary,indent=2))
write('R7_WATERMARK_SCOPED_ADR.md','''# R7 WATERMARK — keputusan scope perbaikan

19 November 2026, Asia/Jakarta. Owner menyatakan watermark belum diganti menjadi
tulisan Kinetic Music dengan warna violet/ungu/cyan. Ini otorisasi langsung
untuk watermark video, sebagai perbaikan R7; bukan fase fitur baru.

Watermark berada di ExportSignature terpisah, bukan token UI Compose. Baseline
native APK R7 benar-benar masih menampilkan KINETIC MUSIC putih dengan orbit
magenta/cyan. Caption baru persis **Kinetic Music**, warna lilac-violet→cyan,
serta ikon Pendulum Gate yang sama identitasnya dengan ikon R7. Plate gelap
sedikit lebih pekat untuk keterbacaan pada kamera terang. Tiga bar aksen memakai
#8854FF/#B779FF/#19F1FF. Path dan shader disiapkan sekali per instance.

Instruksi ini memperluas batas R7 sebelumnya yang melindungi tampilan output
media: hanya dekorasi watermark boleh berubah. Batas/posisi/ukuran watermark,
texture/shader GL upload dan blend wrapper, scene 19 motion/palet, musik,
encoder/resolusi/FPS/timing, HUD/landmark/camera transforms/recognition,
Save/Share, ads/identity/Gradle/signing/schema tetap.

Shared component ini dipakai NativeMp4Renderer, HandCameraOverlay dan
FaceCameraOverlay; callsite tidak diubah. File media lama tidak diubah.
Tidak ada database/prefs privat dibaca, kreasi disimpan/dihapus, MediaStore
publishing, pengaturan global, uninstall/clear, AAB baru atau upload.

Test signature HandR3 yang sebelumnya mewajibkan magenta/teks putih diselaraskan
dengan violet/cyan. Native runner baru menguji Canvas dan MP4 Composer 3 detik
di folder QA miliknya sendiri. Kamera Hand/Face tidak direkam ulang.
''')
write('R7_WATERMARK_UAT_ID.md','''# UAT owner — R7 watermark

OWNER UAT PENDING. APK demo pembaruan sudah dipasang di POCO melalui install -r -t.

- [ ] Lihat preview sebelum/sesudah: tulisan baru persis “Kinetic Music”, ikon
  Pendulum Gate, serta violet/ungu/cyan tanpa aksen magenta di watermark.
- [ ] Buat MP4 Composer QA baru. Watermark terbaca di pojok yang sama; warna
  pendulum/trail tetap seperti sebelumnya. Periksa play/pause/audio hasil.
- [ ] Rekam Hand dan Face QA baru: watermark baru, posisi tegak/tidak terbalik,
  teks terbaca pada background terang/gelap; preview kamera/HUD tetap normal.
- [ ] Periksa Save/Share pada rekaman QA baru. Media lama tetap memakai
  watermark lama karena tidak diedit ulang oleh pembaruan aplikasi.
- [ ] Pastikan kreasi lama tetap ada. Tidak perlu mengubah kreasi owner untuk
  tes; pilih nama QA yang jelas jika membuat media baru.

Balas PASS atau PARTIAL/FAIL beserta modul/masalah. Tidak ada rilis/upload/AAB.
''')
write('R7_WATERMARK_OWNER_HANDOVER_ID.md',f'''# R7 WATERMARK — PASS TEKNIS · OWNER UAT PENDING

Watermark sekarang bertuliskan **Kinetic Music**, dengan gradasi lilac/violet
ke cyan dan ikon pendulum R7 baru. ExportSignature dipakai bersama oleh MP4
Composer dan overlay rekaman Hand/Face. Perubahan berlaku untuk media baru.
Tidak menyunting rekaman lama atau melakukan perubahan musik/scene.

## Pemeriksaan yang benar-benar dijalankan

- POCO fisik model24069PC21G, serialdf286ab3, API36, USB ADB; bukan emulator.
- Capture native sebelum dari APK R7 terpasang: violet0/cyan1585/magenta1505.
  Capture sesudah: violet11574/cyan3726/magenta0, menurut classifier pixel QA.
  Ini jumlah pixel pada badge1024×224, bukan benchmark persepsi warna.
- Canvas native16 kombinasi:720×1280,1080×1920,1280×720,1080×1080; kedua pojok;
  background putih/hitam. Warna baru hadir, magenta0, semua pixel di luar
  bounds watermark tetap. Tidak ada screen layout atau kontrol dp yang diubah.
- MP4 nyata melalui NativeMp4Renderer, encoder **{native['encoder']}**:
  720×1280/30fps,90 sample video,{native['audio_packets']} packet AAC,
  durasi container{native['duration_us']/1e6:.3f}s. Tiga frame hasil decode
  (awal/tengah/akhir) menunjukkan violet/cyan dan magenta0 di ROI watermark.
  Preview dan video QA asli di evidence_optional/native/.
- `gradlew.bat :app:assembleDebug :app:assembleDebugAndroidTest
  -PkineticClosedTestDemoAds=true --console=plain`: BUILD SUCCESSFUL.
  Native runner R7WatermarkVerification PASS. Compile test helper awal sempat
  gagal karena import RenderCancellation belum ada; diperbaiki dan build final
  serta tes native berhasil. Full HandR3/camera suite, lint,227 tes dan ekspor
  panjang tidak dijalankan ulang; perubahan test HandR3 sudah dikompilasi.
- APK DEMO debug sama package/version3/0.1.1-closed/permissions/sdk dan
  sertifikat debug R7. apksigner verify PASS. Tiga unit resmi demo hadir dalam
  DEX; unit produksi tidak ada. Install -r -t dan launch POCO berhasil.
- {len(before)-len(modified)} file baseline tetap SHA-256; hanya1 file produksi
  dan2 file test baseline berubah. Semua21 file musik/renderer/preview yang
  dipantau tetap. Bounds dan seluruh class GlExportSignature identik dengan
  source baseline, yang dicocokkan dengan original read-only. Camera overlays,
  NativeMp4Renderer, audio/storage/ads/Gradle/strings/icon R7 tetap.
  Seluruh delivery R7 sebelumnya dalam inventaris juga tetap.

## Batas dan preservasi

Hand/Face memakai komponen sama, tetapi jalur rekaman kamera/mirror/Save/Share
tidak dites ulang secara fisik dalam perbaikan ini. Tetap perlu owner UAT.
Tidak mengklaim owner acceptance, speaker listening atau pixel equivalence
semua19 scene dari tes watermark. Tidak membaca/mengubah database/prefs privat,
tidak uninstall/clear/reset device atau menyimpan kreasi owner. QA memakai
file baru milik runner, tanpa publikasi MediaStore. Font/global settings tidak
diubah. WAV tidak mempunyai watermark video dan tidak diubah.

## Delivery

APK: `{apk}` | {apk.stat().st_size:,} bytes
SHA-256: `{sha(apk)}`.

DELTA: `Kinetic_ARKHDEV_R7_WATERMARK_LEAN_DELTA.zip`, changed/new saja;
APK/MP4/PNG QA/log/cache/AAB/keys/Firebase JSON/database tidak di dalam ZIP.
Jumlah/bytes/hash/CRC/membership: `DELIVERY_INTEGRITY.json`.
Manifest: `DELTA_MANIFEST.csv`. Tidak ada DELETE.
Evidence di luar DELTA: `evidence_optional/`, index `EVIDENCE_INDEX.json`.
Preview: `evidence_optional/R7_WATERMARK_BEFORE_AFTER.png`.
Checklist: `R7_WATERMARK_UAT_ID.md`.

Git NO_GIT_REPO; tidak init/commit/push/reset/clean. Tidak membuka keystore,
membuat AAB, upload Play atau tindakan dashboard. Original workspace read-only.

**STOP — AWAIT OWNER REVIEW.**
''')
paths=set(modified)|{
    'app/src/androidTest/java/com/kineticmusic/pendulum/R7WatermarkVerification.kt',
    'scripts/arkhdev_r7_watermark/deliver.py'}
paths.update(p.relative_to(R).as_posix() for p in H.glob('R7_*.md'))
paths.add((H/'R7_WATERMARK_VALIDATION.json').relative_to(R).as_posix())
counts={'ADD':len(paths-modified),'MODIFY':len(modified),'DELETE':0}
manifest=H/'DELTA_MANIFEST.csv'
with manifest.open('w',encoding='utf-8',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=['path','action','bytes','sha256','reason']);writer.writeheader()
    for path in sorted(paths):
        writer.writerow({'path':path,'action':'MODIFY' if path in modified else 'ADD','bytes':(R/path).stat().st_size,
                         'sha256':sha(R/path),'reason':'Scoped watermark decoration' if path==signature_path else 'R7 watermark verification/handover'})
manifest_path=manifest.relative_to(R).as_posix()
archive=H/'Kinetic_ARKHDEV_R7_WATERMARK_LEAN_DELTA.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for path in sorted(paths|{manifest_path}):z.write(R/path,path)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    names=z.namelist();assert len(names)==len(set(names)) and set(names)==paths|{manifest_path}
    for name in names:
        pure=PurePosixPath(name);assert not pure.is_absolute() and '..' not in pure.parts and ':' not in name and '\\' not in name
        assert hashlib.sha256(z.read(name)).hexdigest()==sha(R/name)
    for row in csv.DictReader(manifest.open(encoding='utf-8')):
        assert sha(R/row['path'])==row['sha256'] and (R/row['path']).stat().st_size==int(row['bytes'])
integrity={'status':'PASS','apk':summary['apk'],'delta':{'path':str(archive),'bytes':archive.stat().st_size,'sha256':sha(archive)},
    'counts':counts,'crc':True,'duplicate_paths':False,'unsafe_paths':False,'membership_hashes':True,
    'manifest_sha256':sha(manifest),'manifest_self_hash':'External integrity metadata avoids circular self-hashing',
    'protected_baseline_files':len(before)-len(modified),'owner_uat':'PENDING'}
write('DELIVERY_INTEGRITY.json',json.dumps(integrity,indent=2))
evidence=[{'path':p.relative_to(R).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in E.rglob('*') if p.is_file()]
write('EVIDENCE_INDEX.json',json.dumps(evidence,indent=2))
print(json.dumps(integrity,indent=2))
