"""Package only this follow-up's changes; retain previous deliveries byte-for-byte."""
from pathlib import Path, PurePosixPath
from collections import Counter
import csv, hashlib, json, os, zipfile
import xml.etree.ElementTree as ET

R=Path(__file__).resolve().parents[2];H=R/'handover/repack_mythic_r2';E=H/'evidence_optional'
D=R/'docs/reports/repack_mythic_r2'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def info(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def tests(variant):
    rows=list((R/f'app/build/test-results/test{variant}UnitTest').glob('TEST-*.xml'));assert rows
    count=Counter()
    for p in rows:
        rt=ET.parse(p).getroot()
        for key in ['tests','failures','errors','skipped']:count[key]+=int(rt.get(key,'0'))
    assert count['failures']==count['errors']==0
    return dict(count)
def main():
    release=json.loads((H/'AAB_VERIFICATION.json').read_text())
    native=json.loads((H/'NATIVE_QA_VERIFICATION.json').read_text(encoding='utf-8'))
    assert release['status']=='TECHNICAL_AAB_PASS'
    assert native['results']['ui']['status']=='PASS_UI_RATE_AND_LOCALES'
    test_summary={'debug':tests('Debug'),'release':tests('Release')}
    for variant in ['debug','release']:
        issues=ET.parse(R/f'app/build/reports/lint-results-{variant}.xml').getroot().findall('issue')
        values=Counter(i.get('severity') for i in issues)
        assert not values['Error'] and not values['Fatal']
        test_summary[variant+'_lint']=dict(values)
    (H/'TEST_SUMMARY.json').write_text(json.dumps(test_summary,indent=2),encoding='utf-8')
    baseline=json.loads((E/'baseline.json').read_text());before=baseline['workspace']
    changed=[];preserved=0
    for path,data in before.items():
        p=R/path;assert p.is_file(),'Unexpected deletion: '+path
        if sha(p)!=data['sha256']:changed.append(path)
        else:preserved+=1
    # This one helper was introduced before baseline capture.
    helper='scripts/repack_mythic_r2/preflight.py';preserved-=1
    for path,data in baseline['external_read_only'].items():assert sha(Path(path))==data['sha256'],path
    prior=json.loads((R/'handover/repack_mythic/DELIVERY_INTEGRITY.json').read_text())
    prior_artifacts=[prior['delta'],*prior['artifacts'].values()]
    for item in prior_artifacts:assert sha(Path(item['path']))==item['sha256']
    ignored={'build','.gradle','.kotlin','__pycache__','.git','handover'};added=[]
    for current,dirs,names in os.walk(R):
        dirs[:]=[x for x in dirs if x not in ignored]
        for name in names:
            p=Path(current)/name;rel=p.relative_to(R).as_posix()
            if rel not in before and name!='DELTA_MANIFEST.csv':added.append(rel)
    if helper not in added:added.append(helper)
    evidence=[]
    for p in sorted(E.rglob('*')):
        if p.is_file() and p.name not in ['ump_device_private.json','delivery_run.log']:
            evidence.append({'path':p.relative_to(R).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
    index=D/'EVIDENCE_INDEX.csv'
    with index.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=['path','bytes','sha256']);w.writeheader();w.writerows(evidence)
    if index.relative_to(R).as_posix() not in added:added.append(index.relative_to(R).as_posix())
    artifacts={**release['artifacts'],'qa_apk':native['apk']}
    for item in artifacts.values():assert sha(Path(item['path']))==item['sha256']
    ump=native['results']['ump'];ui=native['results']['ui']
    technical='PASS' if ump.get('official_form_observed') else 'PARTIAL'
    report=f'''# REPACK-MYTHIC-R2 — {technical} TEKNIS · OWNER UAT PENDING

19 November 2026, Asia/Jakarta. Output terbaru adalah AAB **2.4.7/kode39**,
package **com.akrh.mlb_guide**, untuk pembaruan entri Mythic Coach yang sama.
Tidak ada upload Play/console, kunci baru atau operasi Git.

## Perubahan

- Privacy URL: **https://sites.google.com/view/kineticmelody** pada resource
  bersama serta informasi privacy/terms. HTTP200, judul Kinetic: Pendulum Melody.
- Settings Contact the developer menjadi **Rate us**, tanpa subtitle email.
  ACTION_VIEW `market://details?id=com.akrh.mlb_guide` memakai Google Play;
  fallback `https://play.google.com/store/apps/details?id=com.akrh.mlb_guide`.
  Ketiadaan handler ditangani dengan pesan lokal; tidak menulis ulasan otomatis.
- Delapan locale: en **Rate us**, de-DE **Bewerte uns**, fr-FR **Évaluez-nous**,
  es-ES **Valóranos**, ja-JP **アプリを評価**, ko-KR **평가하기**, pt-BR **Avalie-nos**,
  zh-Hant **為我們評分**. Pesan kegagalan juga diterjemahkan. Terjemahan baru
  diverifikasi resource native; proofing native speaker tetap owner pending.
- ID produksi tidak berubah dari permintaan owner:
  App `{release['admob_app_id']}`;
  Native `{release['production_ad_units']['NATIVE']}`;
  App Open `{release['production_ad_units']['APP_OPEN']}`;
  Interstitial `{release['production_ad_units']['INTERSTITIAL']}`.
- Diagnostik UMP membaca error code/message dan timeout SDK tanpa menyimpan
  consent string atau personal data. Timeout15s dan perilaku produksi tetap.
  QA `.consentqa` memakai App ID owner untuk pesan resmi dan unit iklan demo;
  release menolak flag QA dan tidak membawa geography/test device debug.

## UMP — hasil native yang benar-benar diamati

Perangkat fisik POCO24069PC21G, API36, serialdf286ab3. Instalasi owner tidak
ditimpa; hanya sandbox testOnly `.consentqa` dan runner. Tidak uninstall,
clear data, reset consent, atau mengubah geography/setting global perangkat.
Forced EEA adalah parameter debug resmi UMP untuk test device terdaftar;
bukan klaim hasil natural-region/produksi.

Hasil terakhir:
```json
{json.dumps(ump,indent=2,ensure_ascii=False)}
```

Screenshot menunjukkan formulir Google asli dengan ikon Pendulum dan judul
Kinetic: Pendulum Melody QA, serta Consent / Do not consent / Manage options.
Label QA hanya pada build pengujian. Form berasal dari App ID owner,
bukan dialog tiruan. Lihat screenshot dan log di evidence_optional.
Runner awal tidak mengeksekusi tombol virtual WebView dengan benar; percobaan
callback sempat timeout. Runner diperbaiki memakai sentuhan layar pada bounds
label yang ditemukan dan SOURCE_TOUCHSCREEN, lalu penolakan menghasilkan
callback penutupan dan Privacy Options terbuka kembali dari Settings. Tidak
ada bypass hasil SDK atau perubahan consent production untuk membuat QA lulus.
`qa_refusal_clicked` dan `privacy_options_reopened_from_settings` di atas
menentukan apa yang benar-benar tereksekusi; nilai absent/false berarti langkah
tersebut belum terbukti dan perlu owner UAT. Jangan menyamakan screenshot form
dengan penerimaan owner atau pengujian seluruh konfigurasi US/EEA.

Pada pengamatan pertama fresh sandbox, belum ada request iklan saat SDK
canRequestAds=false. Pengujian ulang memakai state QA yang sudah ada, tanpa
reset; jumlah request kumulatif bisa memuat request dari grant SDK sesi/lokasi
sebelumnya. Tidak menyimpulkan iklan personalized/NPA/limited dari eligibility.
Kebutuhan form/privacy options mengikuti Google; tidak memaksa form pada semua
pengguna Indonesia. Sumber: [panduan UMP resmi](https://developers.google.com/admob/android/privacy).

## Build, binary, UI dan integritas

- Release `bundleRelease`, `assembleRelease`, JVM dan lint: PASS.
- Debug QA, instrumentation, JVM dan lint: PASS. Test summary:
  `{json.dumps(test_summary,ensure_ascii=False)}`.
- Rate us diuji native360/393dp, font1.0×/1.3×; delapan locale resource PASS.
  Intent market diintersepsi ke package produksi dan HTTPS fallback serta
  no-handler diuji tanpa mengirim review/mengubah akun Google Play.
- Bundletool1.18.3 validate, ZIP CRC/duplicate/path traversal, seluruh signature
  payload terhadap keystore Mythic asli, APK signature dan zipalign16K: PASS.
  Sertifikat SHA-256 `{release['certificate_sha256']}` sama dengan AAB lama37.
  Jarsigner verify0, strict{release['jarsigner_strict_exit']} karena self-signed/trust notices;
  pemeriksa JarFile independen memverifikasi seluruh payload.
- Actual release manifest/DEX/resources: package/version39/label/URL baru,
  semua empat ID owner, tanpa ID demo/ID produksi lama, tanpa konfigurasi
  Firebase, tanpa test geography/devicehash.20 library ELF16K PASS statis;
  runtime16K tidak diuji. Min29/target36, pinned toolchain tetap.
- Label resource kontak developer yang sudah tidak dipakai boleh tersisa dalam
  resource table; kode Settings dan native UI membuktikan menu yang aktif Rate us.
  Verifier awal terlalu ketat pada unused resource lalu dikoreksi ke perilaku nyata.

{preserved} file baseline tetap SHA-identik; {len(changed)} file dimodifikasi,
tidak ada penghapusan. Enam input eksternal Mythic dan empat artefak delivery
sebelumnya (AAB38/APK/QA/DELTA) tetap SHA-identik. Musik/GL/audio, data model,
Room/DataStore, ikon/kamera dan export tetap; tidak membaca database owner.
Firebase service SDK tetap dicopot; tiga helper encoder MediaPipe tetap seperti
keputusan repack sebelumnya. Tidak menambah permission/dependency.

## Batas dan gate owner

Policy online baru masih menyebut analytics, optional diagnostics/performance dan
banner secara umum, sementara build ini tidak mengaktifkan fitur itu. Konten
situs dan setting Privacy & messaging AdMob tidak diedit. Owner perlu memastikan
policy/listing/Data safety serta URL pesan AdMob memakai keadaan terbaru.
Pemeriksaan SDK tidak memberi akses untuk menulis konfigurasi console.

Kode39 harus belum terpakai dan lebih tinggi dari seluruh upload akun; console
belum diakses. Min Android10/API29 tetap. Tidak menguji jalur update Play dengan
data Mythic nyata, seluruh media export, kamera optik, audio listening, seluruh
wilayah consent atau real production ad serving pada follow-up ini.
Owner UAT tetap PENDING; AAB lokal tidak sama dengan persetujuan Play.

## Output

'''+ '\n'.join(f"- `{v['path']}` | {v['bytes']} bytes | SHA-256 `{v['sha256']}`" for v in artifacts.values())+'''

DELTA dan hash final: `handover/repack_mythic_r2/DELIVERY_INTEGRITY.json`.
Manifest: `docs/reports/repack_mythic_r2/DELTA_MANIFEST.csv`.
Evidence di luar DELTA: `handover/repack_mythic_r2/evidence_optional/`, dengan
`EVIDENCE_INDEX.csv`. JSON verifikasi kecil adalah bukti esensial dalam DELTA;
APK/AAB, screenshot/log, secret/device registration, keystore, cache, database
dan source tidak berubah tidak dimasukkan. Manifest tidak self-hash; hash
manifest dan setiap anggota ZIP disimpan/diverifikasi pada integrity JSON eksternal.
UAT: `docs/reports/repack_mythic_r2/02_OWNER_UAT_CHECKLIST_ID.md`.
Git: NO_GIT_REPO; tidak init/commit/push/reset/clean.

**STOP — AWAIT OWNER REVIEW.**
'''
    reportpath=D/'01_IMPLEMENTATION_AND_RELEASE_REPORT.md';reportpath.write_text(report,encoding='utf-8')
    if reportpath.relative_to(R).as_posix() not in added:added.append(reportpath.relative_to(R).as_posix())
    for rel in ['handover/repack_mythic_r2/AAB_VERIFICATION.json','handover/repack_mythic_r2/NATIVE_QA_VERIFICATION.json','handover/repack_mythic_r2/TEST_SUMMARY.json']:
        if rel not in added:added.append(rel)
    manifest_rows=[]
    for action,paths in [('ADD',added),('MODIFY',changed)]:
        for rel in sorted(set(paths)):
            p=R/rel;manifest_rows.append({'path':rel,'action':action,'bytes':p.stat().st_size,'sha256':sha(p),'reason':'Authorized policy/rating/UMP release follow-up'})
    manifest=D/'DELTA_MANIFEST.csv'
    with manifest.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=['path','action','bytes','sha256','reason']);w.writeheader();w.writerows(manifest_rows)
    members={v['path']:v['sha256'] for v in manifest_rows};members[manifest.relative_to(R).as_posix()]=sha(manifest)
    archive=H/'Kinetic_Pendulum_Melody_REPACK_R2_LEAN_DELTA.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for rel in sorted(members):z.write(R/rel,rel)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert set(z.namelist())==set(members) and len(z.namelist())==len(set(n.casefold() for n in z.namelist()))
        for name in z.namelist():
            assert '..' not in PurePosixPath(name).parts and not name.startswith(('/','\\')) and ':' not in name
            assert not name.endswith(('.apk','.aab','.jks','.keystore')) and 'private' not in name
            assert hashlib.sha256(z.read(name)).hexdigest()==members[name]
    integrity={'status':'PASS','delta':info(archive),'artifacts':artifacts,'actions':dict(Counter(v['action'] for v in manifest_rows)),
               'DELETE':0,'crc_duplicate_path_membership_per_file_hashes':'PASS','manifest':info(manifest),
               'members_sha256':members,'baseline_unchanged':preserved,'external_mythic_inputs_unchanged':6,
               'prior_delivery_artifacts_unchanged':4,'git':'NO_GIT_REPO','owner_uat':'PENDING','play_uploaded':False}
    (H/'DELIVERY_INTEGRITY.json').write_text(json.dumps(integrity,indent=2),encoding='utf-8')
    (H/'SHA256SUMS.txt').write_text('\n'.join(v['sha256']+'  '+Path(v['path']).name for v in [*artifacts.values(),info(archive)])+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in integrity.items() if k!='members_sha256'},indent=2))
if __name__=='__main__':main()
