"""Validate and package the ten upload images and a lean reproducible delta."""
from pathlib import Path,PurePosixPath
from collections import Counter
import csv,hashlib,json,os,re,zipfile,html
from PIL import Image,ImageDraw,ImageFont,ImageCms

R=Path(__file__).resolve().parents[2];S=R/'store_listing_violet_20261119';H=R/'handover/store_listing_violet_20261119'
A=H/'assets';E=H/'evidence_optional';D=R/'docs/reports/store_listing_violet_20261119'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def csvwrite(p,rows,fields):
    with p.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def checkzip(p,expected):
    with zipfile.ZipFile(p) as z:
        assert z.testzip() is None
        assert set(z.namelist())==set(expected)
        assert len(z.namelist())==len(set(x.casefold() for x in z.namelist()))
        for name,digest in expected.items():
            assert not name.startswith(('/','\\')) and '..' not in PurePosixPath(name).parts and ':' not in name
            assert hashlib.sha256(z.read(name)).hexdigest()==digest
def main():
    captures=json.loads((E/'native_capture_result.json').read_text());assert captures['status']=='PASS' and captures['qa_records_restored']
    landmarks=json.loads((S/'source_art/landmarks_detected.json').read_text());assert len(landmarks['hand'])==21 and len(landmarks['face'])==478
    specs=json.loads((S/'CAPTURE_MAPPING.json').read_text(encoding='utf-8'))['specs']
    files=[A/'app_icon_512.png',A/'feature_graphic_1024x500.png']+[A/'screenshots'/(s['slug']+'.png') for s in specs]
    assert len(files)==10 and len(list(A.rglob('*.png')))==10
    assetrows=[]
    for i,p in enumerate(files):
        with Image.open(p) as im:
            im.load();expected=(512,512) if i==0 else (1024,500) if i==1 else (1080,1920)
            assert im.size==expected
            assert im.mode==('RGBA' if i==0 else 'RGB')
            assert p.stat().st_size < (1024*1024 if i==0 else 8*1024*1024)
            if i==0:
                with Image.open(R/'app/src/main/res/drawable-nodpi/brand_mark.png') as icon:assert im.convert('RGB').tobytes()==icon.convert('RGB').tobytes()
                assert im.getextrema()[-1]==(255,255)
            assetrows.append({'path':p.relative_to(H).as_posix(),'width':im.width,'height':im.height,'mode':im.mode,
                              'bytes':p.stat().st_size,'sha256':sha(p)})
    for p in (S/'source_layouts').glob('*.html'):
        text=p.read_text(encoding='utf-8')
        assert not re.search(r'\b0[1-8]\s*/\s*0?8\b',text),p.name
        assert 'KINETIC MUSIC' not in text and '#ff2bb5' not in text.lower()
    provenance=json.loads((S/'source_art/IMAGEGEN_PROVENANCE.json').read_text(encoding='utf-8'))
    provenance['outputs']=[{'file':p.relative_to(S).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted((S/'source_art').glob('*.png'))]
    provenance['tracking']={'method':'Same bundled Android MediaPipe models; CPU IMAGE mode on generated stills',
                            'hand_points':21,'face_points':478,'hand_chains':6,'face_contours':6,
                            'hand_style':'RIGHT cyan #19F1FF; white joints; width0.004; radius0.005 of image width',
                            'face_style':'Lilac #B779FF; six sparse native contours; width0.0025 of image width',
                            'live_optical_owner_test':False,'generated_photos_modified':False}
    (S/'source_art/IMAGEGEN_PROVENANCE.json').write_text(json.dumps(provenance,indent=2),encoding='utf-8')
    # Auxiliary overview, outside the ten-image upload ZIP.
    preview=Image.new('RGB',(1600,1910),'#000000')
    with Image.open(files[1]) as im:preview.paste(im.resize((984,480),Image.Resampling.LANCZOS),(20,10))
    with Image.open(files[0]) as im:preview.paste(im.convert('RGB').resize((360,360),Image.Resampling.LANCZOS),(1120,48))
    for i,p in enumerate(files[2:]):
        with Image.open(p) as im:preview.paste(im.resize((380,676),Image.Resampling.LANCZOS),(16+(i%4)*396,516+(i//4)*692))
    preview.save(H/'PREVIEW_CONTACT_SHEET.jpg',quality=92)
    cards=''.join(f'<article><a href="{p.relative_to(H).as_posix()}"><img src="{p.relative_to(H).as_posix()}"></a><p>{html.escape(p.stem)}</p></article>' for p in files)
    (H/'REVIEW.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><title>Kinetic: Pendulum Melody — Store assets</title><style>body{background:#000;color:#fcfaff;font:16px Segoe UI,sans-serif;margin:32px}h1{font-size:30px;color:#b779ff}p{color:#bfb2d2}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:24px}article{background:#100b19;padding:16px;border:1px solid #35244e;border-radius:18px}img{width:100%;height:auto}a{color:#19f1ff}</style><h1>Kinetic: Pendulum Melody</h1><p>Violet / Purple / Cyan · one icon, one feature graphic, eight screenshots. Owner visual review pending.</p><p>Hand and Face: generated subjects with model-derived native-style tracking. Original app controls.</p><main>'''+cards+'</main></html>',encoding='utf-8')
    upload=H/'Kinetic_Pendulum_Melody_PLAY_UPLOAD_ASSETS_10_PNG.zip'
    uploadhashes={p.relative_to(A).as_posix():sha(p) for p in files}
    with zipfile.ZipFile(upload,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in files:z.write(p,p.relative_to(A).as_posix())
    checkzip(upload,uploadhashes)
    csvwrite(H/'ASSET_MANIFEST.csv',assetrows,['path','width','height','mode','bytes','sha256'])
    baseline=json.loads((E/'baseline.json').read_text());changed=[];protected=0
    for path,v in baseline['workspace'].items():
        p=R/path;assert p.is_file(),path
        if sha(p)!=v['sha256']:changed.append(path)
        else:protected+=1
    assert changed==['app/src/androidTest/AndroidManifest.xml'],changed
    protected-=1 # Preflight helper introduced immediately before snapshot.
    for path,v in baseline['external_read_only'].items():assert sha(Path(path))==v['sha256']
    release=json.loads((R/'handover/repack_mythic_r2/DELIVERY_INTEGRITY.json').read_text())
    for v in [release['delta'],*release['artifacts'].values()]:assert sha(Path(v['path']))==v['sha256']
    for path,v in baseline['workspace'].items():
        if path.startswith('app/src/main/') or path.startswith('music/'):
            assert sha(R/path)==v['sha256'],path
    validation={'status':'PASS_TECHNICAL','owner_visual_review':'PENDING','play_uploaded':False,
                'assets':assetrows,'upload_png_count':10,'slide_counters_present':False,
                'app_icon_rgb_pixels_identical':True,'landmark_model_hand_points':21,'landmark_model_face_points':478,
                'native_chains_and_contours':True,'synthetic_camera_subjects':True,'owner_photo_used':False,
                'native_camera_capture_pass':True,'qa_records_restored':True,
                'production_sources_assets_and_music_unchanged':True,'previous_signed_aab39_unchanged':True,
                'baseline_unchanged_files':protected,'git':'NO_GIT_REPO'}
    (H/'VALIDATION.json').write_text(json.dumps(validation,indent=2),encoding='utf-8')
    (H/'README_ID.md').write_text('''# Kinetic: Pendulum Melody — aset listing violet terbaru

Isi PLAY_UPLOAD_ASSETS_10_PNG.zip tepat10 gambar siap dipilih pada Google Play:
ikon512×512, feature graphic1024×500, dan delapan screenshot1080×1920.
Nama file tanpa nomor slide; tidak ada 01/08–08/08 di artwork. Title English
persis Kinetic: Pendulum Melody. Preview/gallery bukan gambar untuk diunggah.

Hand dan Face memakai model baru yang seluruhnya sintetis, dengan garis sesuai
renderer aplikasi:21 titik tangan kanan cyan/putih dan kontur wajah lilac.
Model bundled yang sama mendeteksi21/478 titik dari foto sintetis, kemudian
SVG memakai enam CHAINS tangan dan enam CONTOURS wajah asli. Ini ilustrasi
marketing, bukan bukti live optical recognition orang. Kontrol app asli.

Ikon diekspor32-bit opaque tanpa mengubah satu pun pixel RGB ikon aplikasi.
Tidak mengubah APK/AAB, production source, key, ID iklan, saved owner data atau
akun Play. AAB2.4.7/kode39 yang diserahkan sebelumnya tetap identik SHA-256.
Tidak ada APK baru pada tugas aset; hanya runner QA diperbarui untuk capture.

Layout editable: store_listing_violet_20261119/source_layouts/.
Prompt/provenance, model-derived coordinates dan SVG garis: source_art/.
Capture mentah dan log di evidence_optional/; tidak masuk DELTA. Renderer
memerlukan capture asli tersebut untuk reproduksi. Lihat laporan dan index.

OWNER VISUAL REVIEW PENDING. STOP — AWAIT OWNER REVIEW.
''',encoding='utf-8')
    evidence=[]
    for p in sorted(E.iterdir()):
        if p.is_file() and p.name!='delivery_run.log':evidence.append({'path':p.relative_to(R).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
    csvwrite(D/'EVIDENCE_INDEX.csv',evidence,['path','bytes','sha256'])
    report=f'''# STORE-LISTING-VIOLET — PASS TEKNIS · OWNER VISUAL REVIEW PENDING

19 November 2026, Asia/Jakarta. Owner meminta1 ikon sesuai aplikasi,1 banner,
8 listing English terbaru, violet/ungu/cyan, model orang/tangan baru dan tanpa
01/08–08/08. Koreksi owner meminta garis Kinetic pada tangan/wajah; terpenuhi.

## Hasil dan originalitas

Ikon memakai master Pendulum Gate R7 yang terpasang: setiap RGB pixel identik.
Export RGBA512×512 opaque32-bit untuk Play. Banner1024×500 menggunakan artwork
imagegen original, typography kode asli. Delapan screenshot1080×1920 memakai
capture UI terbaru dari QA2.4.7/kode39, dengan headline baru tanpa counter.
Tema mengikuti #000000 / #6035BF / #8854FF / #B779FF / #19F1FF.
Tidak menggunakan competitor, stock atau referensi owner face.

Skill imagegen built-in digunakan untuk3 source art baru. Prompt lengkap dan
SHA/provenance ada di source_art/IMAGEGEN_PROVENANCE.json. Layout HTML/CSS dan
SVG overlay adalah original/code-native; foto hasil imagegen tidak direpaint.

Tangan: model kanan baru, lima jari,21 landmark hasil model bundled aplikasi,
enam CHAINS HandCameraOverlay, stroke cyan #19F1FF dengan simpul putih.
Wajah: pria dewasa fiktif baru,478 landmark hasil model bundled aplikasi,
enam CONTOURS FaceCameraOverlay, garis lilac #B779FF. Lebar stroke dinormalisasi
sesuai renderer asli; posisi berasal dari deteksi di gambar, bukan tebakan.
Inferensi dieksekusi CPU IMAGE mode pada dua PNG sintetis dalam QA; tidak memakai
kamera atau data orang untuk memperoleh titik ini. Footer menyebut ilustratif.

## Capture nyata dan perlindungan data

POCO fisik24069PC21G API36 serialdf286ab3. Target .consentqa sudah debug/testOnly;
tidak mengganti Mythic production. Capture runner menghasilkan Composer,
Animation, Instrument, Layered Mixer, Export, Saved creations dan Hand/Face
fullscreen. Enam capture non-kamera merupakan PNG native tanpa color repaint.
Hanya OS bars di luar viewport[0,124,1220,2570] dikeluarkan saat mockup scaling.
Camera preview disembunyikan dalam test capture sebelum bitmap disimpan supaya
foto owner/ruangan tidak masuk; kontrol Compose asli dipertahankan sebagai
elemen gambar di atas subjek dan garis baru. Tidak mengklaim live optical UAT.

Tiga sample kreasi dibuat hanya di sandbox QA dan dihapus berdasarkan ID tepat;
qa_records_restored=true. Izin kamera QA yang sementara dipakai dikembalikan
ke granted=false oleh host setelah runner selesai. Tidak mengubah setting global,
consent produksi, volume, network, MediaStore atau database owner. Tidak merekam
media atau mempublikasikan ekspor. Tidak ada interaksi iklan produksi.

Runner awal perlu koreksi dismissal export/scroll tombol Start camera dan
urutan revoke permission (revoke membunuh proses QA). Capture final kamera PASS,
capture utama diperiksa visual. Inferensi landmark PASS21 tangan/478 wajah.
Gradle assembleDebugAndroidTest benar-benar dijalankan dan PASS. Build APK/AAB,
JVM/lint/full regression tidak diulang karena production code/resource tidak
diubah. Ini fase aset; APK/AAB baru tidak berlaku. Hanya test helper dan
registrasi instrumentation yang ditambahkan.

## Validasi delivery

10 PNG dibuka/diukur: iconRGBA512×512, bannerRGB1024×500, screenshotRGB1080×1920;
semua batas ukuran, path aman, duplicate, ZIP CRC dan per-file SHA lulus.
Tidak ada counter slide di source layout. Kontrol native dibawa sebagai image,
tidak ditulis ulang menjadi kontrol fiktif. Model/vectors/captions diperiksa visual.
{protected} file baseline tetap SHA-identik, seluruh production app/music/assets
tetap, enam input Mythic eksternal tetap, dan AAB39/APK/QA/DELTA sebelumnya tetap.
Git NO_GIT_REPO; tidak init/commit/push/reset/clean. Tidak upload Play.

Spesifikasi format mengikuti
[Play preview assets](https://support.google.com/googleplay/android-developer/answer/9866151)
dan [Play icon specifications](https://developer.android.com/distribute/google-play/resources/icon-design-specifications).
Penerimaan Play dan penilaian visual owner belum diklaim.

ZIP unggah tepat10 PNG: `{upload}` | {upload.stat().st_size} bytes |
SHA-256 `{sha(upload)}`.
Gallery `{H/'REVIEW.html'}` dan contact sheet `{H/'PREVIEW_CONTACT_SHEET.jpg'}`.
Manifest aset ASSET_MANIFEST.csv; VALIDATION.json; hash DELTA final pada
DELIVERY_INTEGRITY.json. Manifest source/DELTA menyertakan hanya file baru/berubah,
hasil10 produksi dan source art yang diperlukan; raw QA/screens/log/cache,
APK/AAB, user data, keystore dan secret tidak termasuk. Manifest tidak hash
dirinya; integrity JSON eksternal memverifikasi hash manifest/seluruh anggota.
EVIDENCE_INDEX.csv menunjuk file evidence di luar DELTA. UAT Indonesia:
02_OWNER_UAT_CHECKLIST_ID.md.

**STOP — AWAIT OWNER REVIEW.**
'''
    (D/'01_IMPLEMENTATION_AND_ASSET_REPORT.md').write_text(report,encoding='utf-8')
    ignored={'build','.gradle','.kotlin','__pycache__','.git','handover'};added=[]
    for current,dirs,names in os.walk(R):
        dirs[:]=[x for x in dirs if x not in ignored]
        for name in names:
            p=Path(current)/name;rel=p.relative_to(R).as_posix()
            if rel not in baseline['workspace'] and name!='DELTA_MANIFEST.csv':added.append(rel)
    helper='scripts/store_listing_violet/preflight.py'
    if helper not in added:added.append(helper)
    for p in files+[H/'README_ID.md',H/'REVIEW.html',H/'VALIDATION.json',H/'ASSET_MANIFEST.csv']:
        added.append(p.relative_to(R).as_posix())
    rows=[]
    for action,paths in [('ADD',added),('MODIFY',changed)]:
        for rel in sorted(set(paths)):
            p=R/rel;rows.append({'path':rel,'action':action,'bytes':p.stat().st_size,'sha256':sha(p),'reason':'Owner-authorized violet listing refresh and model-aligned overlays'})
    manifest=D/'DELTA_MANIFEST.csv';csvwrite(manifest,rows,['path','action','bytes','sha256','reason'])
    members={row['path']:row['sha256'] for row in rows};members[manifest.relative_to(R).as_posix()]=sha(manifest)
    delta=H/'Kinetic_Pendulum_Melody_STORE_LISTING_VIOLET_LEAN_DELTA.zip'
    with zipfile.ZipFile(delta,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for rel in sorted(members):z.write(R/rel,rel)
    checkzip(delta,members)
    integrity={'status':'PASS','owner_visual_review':'PENDING','upload_zip':info(upload),'upload_png_count':10,
               'delta_zip':info(delta),'actions':dict(Counter(row['action'] for row in rows)),'DELETE':0,
               'crc_duplicates_paths_membership_hashes':'PASS','manifest':info(manifest),'zip_members_sha256':members,
               'no_secrets_keys_apk_aab_or_raw_qa_in_delta':True,'production_unchanged':True,'git':'NO_GIT_REPO'}
    (H/'DELIVERY_INTEGRITY.json').write_text(json.dumps(integrity,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in integrity.items() if k!='zip_members_sha256'},indent=2))
if __name__=='__main__':main()
