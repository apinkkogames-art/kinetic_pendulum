"""Produce the lean, hash-verified source delta and Indonesian handover."""
from pathlib import Path, PurePosixPath
import csv, hashlib, io, json, os, zipfile
from collections import Counter
import xml.etree.ElementTree as ET

R=Path(__file__).resolve().parents[2];H=R/'handover/repack_mythic';E=H/'evidence_optional'
D=R/'docs/reports/repack_mythic'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def tests(directory):
    totals=Counter()
    paths=list(directory.glob('TEST-*.xml'));assert paths,directory
    for p in paths:
        root=ET.parse(p).getroot()
        for key in ['tests','failures','errors','skipped']:totals[key]+=int(root.get(key,'0'))
    assert totals['failures']==totals['errors']==0
    return dict(totals)
def lint(name):
    p=R/f'app/build/reports/lint-results-{name}.xml';root=ET.parse(p).getroot()
    counts=Counter(x.get('severity') for x in root.findall('issue'))
    assert counts['Error']==counts['Fatal']==0
    return dict(counts)
def main():
    baseline=json.loads((E/'baseline.json').read_text(encoding='utf-8'))
    release=json.loads((H/'AAB_VERIFICATION.json').read_text())
    native=json.loads((H/'NATIVE_QA_VERIFICATION.json').read_text())
    assert release['status']=='TECHNICAL_AAB_PASS'
    assert native['status']=='PASS_EXECUTED_ISOLATED_NATIVE_QA'
    results={'release_app':tests(R/'app/build/test-results/testReleaseUnitTest'),
             'debug_app':tests(R/'app/build/test-results/testDebugUnitTest'),
             'music':tests(R/'music/build/test-results/test'),
             'release_lint':lint('release'),'debug_lint':lint('debug')}
    (H/'TEST_SUMMARY.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    before=baseline['workspace'];changed=[];deleted=[];protected=0
    allowed_fixed={'build.gradle.kts','README.md','app/build.gradle.kts','app/src/main/AndroidManifest.xml',
                   'app/src/androidTest/AndroidManifest.xml','app/src/test/java/com/kineticmusic/pendulum/ads/AdPolicyTest.kt',
                   'app/src/main/java/com/kineticmusic/pendulum/privacy/PrivacyFoundation.kt',
                   'app/src/main/java/com/kineticmusic/pendulum/ui/PrivacySettingsContent.kt'}
    deleted_expected={'app/google-services.json',
                      'app/src/main/java/com/kineticmusic/pendulum/privacy/FirebaseTelemetrySink.kt',
                      'app/src/androidTest/java/com/kineticmusic/pendulum/FirebaseQaVerification.kt'}
    for path,v in before.items():
        p=R/path
        if not p.exists():
            assert path in deleted_expected,path;deleted.append(path)
        elif sha(p)!=v['sha256']:
            assert (path in allowed_fixed or path.startswith('app/src/main/res/') or
                    path.startswith('app/src/main/assets/information/') or path.startswith('app/src/androidTest/java/')),path
            changed.append(path)
        else:protected+=1
    assert set(deleted)==deleted_expected
    for path,v in baseline['external_read_only'].items():assert sha(Path(path))==v['sha256'],path
    excluded={'build','.gradle','.kotlin','__pycache__','.git','handover'}
    added=[]
    for current,dirs,names in os.walk(R):
        dirs[:]=[d for d in dirs if d not in excluded]
        for name in names:
            p=Path(current)/name;rel=p.relative_to(R).as_posix()
            if rel not in before and not rel.endswith('DELTA_MANIFEST.csv'):added.append(rel)
    # Two helpers were introduced immediately before capturing baseline, not owner baseline.
    for rel in ['scripts/repack_mythic/preflight.py','scripts/repack_mythic/InspectSigning.java']:
        if rel in changed:changed.remove(rel)
        if rel not in added:added.append(rel)
    protected-=2
    evidence_rows=[]
    for p in sorted(E.rglob('*')):
        # This script's own stdout log is still being written during packaging.
        if p.is_file() and p.name != 'delivery_run.log':
            evidence_rows.append({'path':p.relative_to(R).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
    with (D/'EVIDENCE_INDEX.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['path','bytes','sha256']);w.writeheader();w.writerows(evidence_rows)
    if 'docs/reports/repack_mythic/EVIDENCE_INDEX.csv' not in added:added.append('docs/reports/repack_mythic/EVIDENCE_INDEX.csv')
    artifacts=release['artifacts'];artifacts['qa_apk']=native['apk']
    for data in artifacts.values():
        p=Path(data['path']);assert p.stat().st_size==data['bytes'] and sha(p)==data['sha256']
    artifact_lines='\n'.join(f"- `{v['path']}` | {v['bytes']:,} bytes | SHA-256 `{v['sha256']}`" for v in artifacts.values())
    report=f'''# REPACK-MYTHIC — PASS TEKNIS · OWNER UAT PENDING

19 November 2026, Asia/Jakarta. AAB signed lokal selesai; **tidak ada upload Play atau perubahan console**.

## Perubahan dan identitas

Judul **Kinetic: Pendulum Melody**, application ID **com.akrh.mlb_guide**, versi **2.4.6 / 38**.
Versi pembanding dari pubspec, AAB dan instalasi Mythic Coach lokal: **2.4.5 / 37**.
Kotlin/R/Room namespace tetap `com.kineticmusic.pendulum`. Toolchain AGP8.13.2,
Kotlin2.3.21, Gradle8.14.3, JDK17, compile/target36 dan min29 dipertahankan.
Release R8 minify/shrink ON, `debuggable=false`, `testOnly=false`.

Release membaca key.properties dan upload-keystore.jks Mythic Coach langsung pada
lokasi asli. Private key dapat dibaca dan sertifikat valid; seluruh payload AAB
lama dan baru diverifikasi independen terhadap sertifikat SHA-256
`{release['certificate_sha256']}`. Tidak membuat kunci, menyalin password atau
keystore, atau menggunakan kunci Kinetic sebelumnya.

| Format | ID produksi di AAB |
|---|---|
| AdMob App | {release['admob_app_id']} |
| Native | {release['production_ad_units']['NATIVE']} |
| App Open | {release['production_ad_units']['APP_OPEN']} |
| Interstitial | {release['production_ad_units']['INTERSTITIAL']} |

Plugin Google Services/Crashlytics/Performance, BoM dan SDK Firebase
Analytics/Crashlytics/Performance, runtime sink, variant/runner Firebase QA,
manifest metadata/provider Firebase serta `app/google-services.json` dihapus.
Switch analytics/diagnostics dan deskripsinya dihapus pada seluruh resource locale.
Privacy & Data mempertahankan Google UMP/AdMob. Hook telemetry internal tetap
disabled agar pipeline real-time tidak perlu diubah.

**Pengecualian dependensi yang disengaja:** MediaPipe → DataTransport masih
membawa tiga utilitas serialisasi lokal `firebase-encoders`, `-json`, `-proto`.
Ini bukan layanan/proyek Firebase. Tidak ada SDK FirebaseApp, Analytics,
Crashlytics atau Performance. Notice lisensinya dipertahankan. Dependency insight
dan inventory tersedia di evidence. Verifier awal yang melarang seluruh group
Maven Firebase diperbaiki untuk membedakan helper ini dari service SDK;
tidak memaksa exclude dependensi kamera.

## Pemeriksaan yang benar-benar dijalankan

- Build release AAB dan APK: PASS. Debug terisolasi APK dan instrumentation: PASS.
- JVM release app: {results['release_app']}. JVM debug app: {results['debug_app']}.
- Music JVM: {results['music']}; lihat log music rerun untuk eksekusi pada tugas ini.
- Lint release: {results['release_lint']}; debug: {results['debug_lint']}. Tidak ada error/fatal;
  warning yang tersisa dilaporkan, bukan dianggap bersih tanpa warning.
- Tes awal gagal pada satu assertion identitas lama; diperbarui ke package dan
  sertifikat Mythic yang sekarang, lalu suite release/debug lulus.
- Bundletool1.18.3 validate PASS; ZIP CRC/duplicate/path traversal PASS.
  Jarsigner verify exit{release['jarsigner_verify_exit']}, strict exit{release['jarsigner_strict_exit']}.
  Sertifikat self-signed/chain dan tiadanya trusted timestamp merupakan notice
  verifikasi JAR; seluruh payload dicek lagi memakai JarFile dan fingerprint
  owner. AGP menempatkan manifest JAR di akhir; diagnostik JarInputStream tidak
  dijadikan bukti unsigned. Baca `new_v38_payload_signature.json`.
- APK signature verify dan zipalign16K PASS. {release['native_16k_static_libraries']} library native
  memenuhi pemeriksaan ELF16K; BundleConfig memakai PAGE_ALIGNMENT_16K.
  Tidak menjalankan device16K; POCO yang digunakan memiliki page{native['page_size_bytes']} bytes.
- Isi release DEX/resources/manifest diperiksa: keempat ID baru cocok, ID lama
  dan demo tidak ada, konfigurasi Firebase/Google App ID tidak ada.
- Perangkat fisik POCO model24069PC21G, API{native['api']}, serialdf286ab3;
  hanya memasang `com.akrh.mlb_guide.monetizationqa` dan runner QA-nya.
  Native Play/Pause, save/reopen/rename/delete ID QA sendiri, FileProvider sharing
  readability, status telemetry disabled, serta catalog19 pola/19 template/
  20 instrumen/8 palet/12 Songs diperiksa. Screens Privacy360/393dp,
  font1.0×/1.3× diuji native. Owner gate tetap PENDING.
- Saat smoke, UMP masih `UPDATING` / ads `CONSENT_PENDING`; tidak ada bukti
  form consent, load/show/impression iklan pada sesi ini. Uji integrasi ID release
  adalah inspeksi binary/config, bukan pembuktian serving akun AdMob.
- Tidak menjalankan iklan produksi. Tidak ada uninstall/clear data, wipe,
  perubahan volume/network/display global, atau penggantian instalasi Mythic.

## Preservasi dan batas hasil

{protected} file baseline selain perubahan terdaftar dan dua helper baru tetap
identik SHA-256; {len(changed)} file dimodifikasi, {len(deleted)} dihapus secara terotorisasi.
Seluruh enam input Mythic eksternal yang diproteksi tetap identik, termasuk
key.properties, JKS, AAB lama, pubspec, Gradle dan JSON proyek lama. Tidak mengubah
`D:\\flutter_project\\mlb_guide`; permintaan hapus JSON diterapkan pada proyek Kinetic.
Musik/GL/audio, Room/DataStore model, recording/export, ikon dan visual R7 tetap.
Tidak membaca/mengubah database instalasi owner; versi dan waktu instal/update
Mythic diverifikasi tetap. Kreasi Kinetic di package lain tidak otomatis dipindah.

Min SDK29 Kinetic lebih tinggi dari min24 Mythic; perangkat API24–28 tidak akan
menerima update ini. Perilaku update dengan seluruh data Mythic nyata belum diuji
agar instalasi owner tidak ditimpa. Gunakan internal testing dari Play untuk UAT.
Emulator, runtime16K, optical Hand/Face, ekspor WAV/MP4 besar, semua screen/locale,
performa dan listening audio menyeluruh tidak diuji ulang pada repack ini.

Konsol Play/AdMob tidak diakses: kode38 harus masih belum terpakai dan lebih tinggi
dari seluruh upload akun; upload certificate dan konfigurasi AdMob di console
harus cocok. Listing Mythic, screenshot, deskripsi, kategori, Data safety dan
policy eksternal perlu diselaraskan owner dengan aplikasi musik tanpa pelaporan
Firebase. URL policy yang sudah ada dipertahankan; konten situs tidak diubah.
Tidak mengklaim persetujuan Play atau iklan produksi pasti tersedia.

Identitas yang sama diperlukan untuk update menurut
[Android Developers](https://developer.android.com/build/configure-app-module);
AAB memakai upload key dan APK Play dapat ditandatangani ulang oleh Play App
Signing sesuai [dokumentasi signing](https://developer.android.com/studio/publish/app-signing).
Pemeriksaan16K mengikuti [panduan Android](https://developer.android.com/guide/practices/page-sizes).

## Artefak, DELTA dan UAT

{artifact_lines}

DELTA: `D:\\PROJECT\\KINETIC_PENDULUM_ARKHDEV_NEW_APP\\handover\\repack_mythic\\Kinetic_Pendulum_Melody_REPACK_LEAN_DELTA.zip`.
Byte/SHA-256 DELTA dan seluruh artefak tercatat di `DELIVERY_INTEGRITY.json`
di direktori yang sama. Manifest source ada di `DELTA_MANIFEST.csv`.
DELTA tidak membawa APK/AAB, key/password/JSON, cache/build, screenshot/log,
database atau source baseline yang tidak berubah. Tiga JSON verifikasi kecil
disertakan sebagai bukti esensial; media/log/index evidence besar tetap di luar.
Manifest tidak hash dirinya sendiri; hash manifest dan semua anggota ZIP
diverifikasi pada integrity JSON eksternal untuk menghindari referensi siklik.
Penghapusan adalah instruksi dalam manifest dan harus diterapkan saat menerapkan DELTA.

Evidence: `handover/repack_mythic/evidence_optional/`, indeks
`docs/reports/repack_mythic/EVIDENCE_INDEX.csv`. UAT Indonesia:
`docs/reports/repack_mythic/02_OWNER_UAT_CHECKLIST_ID.md`.
Git **NO_GIT_REPO**; tidak init/commit/push/reset/clean.

**STOP — AWAIT OWNER REVIEW.**
'''
    reportpath='docs/reports/repack_mythic/01_IMPLEMENTATION_AND_RELEASE_REPORT.md'
    (R/reportpath).write_text(report,encoding='utf-8')
    if reportpath not in added:added.append(reportpath)
    for rel in ['handover/repack_mythic/AAB_VERIFICATION.json','handover/repack_mythic/NATIVE_QA_VERIFICATION.json','handover/repack_mythic/TEST_SUMMARY.json']:
        if rel not in added:added.append(rel)
    rows=[]
    for action,paths in [('ADD',added),('MODIFY',changed),('DELETE',deleted)]:
        for rel in sorted(set(paths)):
            p=R/rel;data=before[rel] if action=='DELETE' else info(p)
            rows.append({'path':rel,'action':action,'bytes':data['bytes'],'sha256':data['sha256'],
                         'reason':'Owner-authorized repack/Firebase removal/release verification'})
    manifest=D/'DELTA_MANIFEST.csv'
    with manifest.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['path','action','bytes','sha256','reason']);w.writeheader();w.writerows(rows)
    members={row['path']:row for row in rows if row['action']!='DELETE'}
    members[manifest.relative_to(R).as_posix()]={'sha256':sha(manifest),'bytes':manifest.stat().st_size}
    archive=H/'Kinetic_Pendulum_Melody_REPACK_LEAN_DELTA.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for rel in sorted(members):z.write(R/rel,rel)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        names=z.namelist();assert set(names)==set(members)
        assert len(names)==len(set(x.casefold() for x in names))
        for name in names:
            assert '..' not in PurePosixPath(name).parts and not name.startswith(('/', '\\')) and ':' not in name
            assert not name.endswith(('.apk','.aab','.jks','.keystore'))
            assert hashlib.sha256(z.read(name)).hexdigest()==members[name]['sha256'],name
    integrity={'status':'PASS','delta':info(archive),'artifacts':artifacts,
               'actions':dict(Counter(row['action'] for row in rows)),
               'crc_duplicate_path_membership_per_file_hashes':'PASS','manifest':info(manifest),
               'zip_members_sha256':{name:v['sha256'] for name,v in members.items()},
               'unchanged_baseline_files':protected,'external_mythic_inputs_unchanged':6,
               'git':'NO_GIT_REPO','owner_uat':'PENDING','play_uploaded':False}
    (H/'DELIVERY_INTEGRITY.json').write_text(json.dumps(integrity,indent=2),encoding='utf-8')
    (H/'SHA256SUMS.txt').write_text('\n'.join(v['sha256']+'  '+Path(v['path']).name for v in [*artifacts.values(),info(archive)])+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in integrity.items() if k!='zip_members_sha256'},indent=2))

if __name__=='__main__':main()
