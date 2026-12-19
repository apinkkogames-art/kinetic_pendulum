"""Generate compact, factual owner reports and a reports-only DELTA after artifact review."""
from pathlib import Path, PurePosixPath
import csv, hashlib, io, json, re, zipfile

R = Path(__file__).resolve().parents[2]
H = R/'handover/final_integration'
E = H/'evidence_optional'
P = R/'docs/reports/final_integration'

def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()

def info(path):
    return dict(path=path.relative_to(R).as_posix(),bytes=path.stat().st_size,sha256=sha(path))

def write(name,text):
    (P/name).write_text(text.strip()+'\n',encoding='utf-8')

def main():
    result=json.loads((H/'PRODUCTION_AAB_INTEGRITY.json').read_text())
    assert result['technical_aab_valid'] and result['runtime_ad_callsite_review']=='PASS_STATIC_DEX_AND_MAPPING'
    assert not result['play_upload_authorized'] and not result['ready_to_publish']
    baseline=json.loads((E/'baseline_protection.json').read_text())
    changed=[name for name,value in baseline.items() if not (R/name).is_file() or sha(R/name)!=value['sha256']]
    assert not changed, 'Protected baseline changed: '+repr(changed)
    protection=dict(files=len(baseline),all_hashes_match=True,changed=[],deleted=[],
                    device_app_data='NOT_TOUCHED; NO_DEVICE_ATTACHED',git='NO_GIT_REPO; NO_GIT_COMMANDS')
    (E/'baseline_protection_result.json').write_text(json.dumps(protection,indent=2))
    artifact=result['artifact'];apk=result['optional_static_only_apk']
    tests=result['tests'];lint=result['lint']
    P.mkdir(parents=True,exist_ok=True)
    write('00_SCOPED_AUTHORIZATION_AND_PRESERVATION_ADR.md', '''
# FINAL INTEGRATION — scoped authorization, 15 November 2026 (Asia/Jakarta)

Owner explicitly invoked CODEX_FINAL_INTEGRATION_PRODUCTION_ADMOB_SIGNED_AAB_OWNER_DIRECTIVE.md from Downloads and added PRODUCTION ADS SAFETY. This authorizes a new production upload-signed AAB using the three supplied units and existing key; it supersedes historical docs-only/demo-only execution gates for this bounded build. The later direct safety instruction takes precedence over document suggestions: no production APK/AAB installation, launch or test on physical POCO; no production ad request, display or click during QA. No Play upload/publication or Git operation is authorized.

No application, Gradle configuration, dependency, authority, original asset, music/camera algorithm, Room schema or preference code change was necessary. Release inputs were transient environment variables plus public Gradle properties. No keystore generation/conversion/private-key export occurred. The local owner entered passwords through a masked dialog; process variables were cleared in finally. The baseline Gradle metadata task's fixed 08C evidence file was copied as new evidence and its prior exact bytes restored. Historical deliverables were not relabeled or repackaged as production.

New local release helper/verifier scripts are supporting tools, not runtime changes. The minimal DELTA contains only newly created compact reports/integrity/manifest; these scripts and all raw evidence remain separately indexed outside DELTA. No deleted baseline files. Existing debug/demo APKs remain unchanged, with no redundant debug rebuild or device rerun because application source and unaffected features are unchanged. Owner acceptance remains pending; no successor phase.
''')
    write('FINAL_INTEGRATION_RELEASE_MATRIX.md', f'''
# FINAL INTEGRATION — PARTIAL · OWNER UAT PENDING

15 November 2026, Asia/Jakarta. `AAB_READY_FOR_OWNER_REVIEW`; `TECHNICAL_AAB_VALID=true`; `PLAY_UPLOAD_AUTHORIZED=false`; `READY_TO_PUBLISH=false`.

A fresh production release was compiled and upload-signed with the existing owner JKS. Application source/configuration changes: **0**. No production installation, launch, ad request/display/click, new device QA, account change, Play upload/publication or Git command. Device enumeration returned no attached devices. PHASE 08C physical evidence is reused only for unchanged paths, never labeled as a production-binary runtime test.

| Gate | Result | Actual proof / limitation |
|---|---|---|
| Production IDs | PASS static | Generated release BuildConfig plus actual AAB DEX callsite/register/mapping inspection; IDs below |
| Identity/manifest | PASS | com.kineticmusic.pendulum; code2/name0.1.0; min29/target36; debuggable=false/testOnly=false; correct App ID |
| Release mode | PASS build | :app:verifyReleaseMode; production (default); ADS_TEST_ENABLED=false, ADS_QA_DIAGNOSTICS=false, FIREBASE_CONFIGURED=true; GENERAL; UMP NONE/empty devices |
| Existing upload key | PASS | RSA4096/JKS/alias pendulum_upload, public PEM equals JKS certificate, pinned SHA256; no new key |
| AAB validity/signing | PASS | bundletool validate, CRC, jarsigner, all {result['signature']['signed_payload_entries']} payload entries verified against the pinned owner certificate |
| R8/resource shrinking | PASS build | Actual minify/shrink tasks, mapping/configuration/resources outputs; embedded AAB mapping equals local mapping |
| APK static comparison | PASS | Same DEX/native payload as AAB; upload certificate and apksigner/zipalign; never installed |
| JVM checks | PASS | 83 app release tests executed, 131 prior music results reused with unchanged source; {tests['tests']} total passing cases; evidence_optional/build_task_results.json |
| Release lint | PASS | {lint['Error']} errors, {lint['Fatal']} fatal, {lint['Warning']} warnings; existing warnings remain |
| Native 16KB static | PASS | {result['native_16k']['native_library_count']} actual AAB .so files, ELF PT_LOAD >=16384/congruence; PAGE_ALIGNMENT_16K; same libraries in zipaligned APK |
| Native 16KB runtime | NOT_TESTED | No connected device or readily available verified16KB environment; previous POCO4096 only; static does not prove startup/Hand/Face on16KB |
| UMP/GMA wiring | PASS static; historical runtime reused | requestConsentInfoUpdate, official forms/privacy options, live canRequestAds before SDK init and safe-surface loading; regional matrix incomplete |
| Firebase | PASS static | Existing real main-package JSON -> generated and compiled resources match; optional analytics/diagnostics defaultOFF; no new runtime events or console verification |
| Production ad QA | SKIPPED owner safety | Zero production QA requests/displays/clicks; no production app initialization |
| Physical POCO regression | REUSED 08C | Exact signed DEMO APK hash below; bounded core/camera/settings/App Open proof only; no fresh physical claim |
| EEA accept/reject/manage, US opt-out | NOT_TESTED final production | Existing08C gap preserved; no forced geography in production; additional runtime QA requires separate official-DEMO build |
| Offline/reconnect/restart/revoke/all placements | PARTIAL historical | Source guards inspected; complete optimized regional/all-placement matrix not executed |
| Store/UI/localization | REUSED/PARTIAL | No UI/resources changed; 676 keys x8 locales historical static coverage; professional proofreading/accessibility/all360/393/font1.0/1.3 remain incomplete |
| Public Privacy Policy | PASS HTTP | HTTP200; reachability alone does not certify legal/content/Data Safety compliance |
| app-ads.txt | OWNER_ACTION | Blogger root /app-ads.txt returned404; actual Play developer-website domain and AdMob crawler status unavailable |
| App/unit association, published EEA/US messages | OWNER_CONSOLE_VERIFY | IDs supplied by owner; no authenticated AdMob Console access; format/build checks do not prove account mapping |
| AdMob readiness/policy/store link/full serving | OWNER_CONSOLE_VERIFY | No account or serving approval inferred |
| VersionCode / Play signing/listing/forms | OWNER_CONSOLE_VERIFY | Kept baseline code2; actual highest code/tracks unknown. Before any future upload verify uniqueness; rebuild higher if required |
| Two encrypted/offline upload-key backups | OWNER_ACTION | Not confirmed; no key/credentials/config copied into DELTA |
| Owner acceptance | PENDING | Technical success is separate from owner UAT/release approval |

## Active units and preserved placements

App ID in manifest **and** SDK initialization: `ca-app-pub-2977279147214946~9380267110`.

| Format | Active unit | Existing runtime path and placement |
|---|---|---|
| App Open | ca-app-pub-2977279147214946/4369668921 | GoogleFullscreenLoader -> AppOpenAd; entry2+ and safe foreground/loading re-entry; no late callback display |
| Native | ca-app-pub-2977279147214946/9127171584 | NativeAdSlot -> NativeAdRequest/NativeAdLoader; labeled Home/Songs/Templates/Creations/Face catalog/recording lists/approved Hand browse |
| Interstitial | ca-app-pub-2977279147214946/1142684447 | GoogleFullscreenLoader -> InterstitialAd; natural completed sessions/Hand/Face/verified recording/export only when guards allow |

No Banner/rewarded/IAP introduced. Existing caps (8 interstitial impressions/hour),90s family guards,15s cross-format guard, privacy revocation/cache destruction, audio/editor/camera/recording/export protections retained. GENERAL audience uses UNSPECIFIED age treatment, not age verification. App-configured UMP geography is NONE, UMP test-device list empty; no owner/POCO GMA test-device hashes are configured. The pinned vendor RequestConfiguration.Builder automatically includes its standard emulator identifier; this was confirmed in the1.6.0 AAR bytecode and explains its inlining into DEX. It is preserved vendor behavior, not an owner-registered test device or a permission to run production QA. [Google documents automatic emulator test-device treatment](https://developers.google.com/admob/android/next-gen/test-ads). See evidence_optional/production_runtime_path_review.json and production_dex_extended_callsites.json for actual optimized callsites.

Gradle completed successfully in4m12s (82 actionable tasks:37 executed/45 up-to-date). Windows PowerShell5 stderr redirection raised RemoteException after the build; the completed-build excerpt from this exact single-use Gradle daemon recovers the successful result. Artifacts were copied from the new build outputs after this was established, then independently validated. No password re-entry, redundant build or binary patch occurred. Original client per-task lines are unavailable; fresh R8/shrink/test/lint outputs and daemon success are the retained execution evidence. The local helper's logging was corrected and syntax-checked for future use without rerunning this production build. A daemon-registry shutdown-hook warning occurred after successful build completion; it did not alter verified artifacts.

Jarsigner reports expected self-signed/no trusted chain/no timestamp and JarInputStream entry-ordering notices. These are disclosed rather than treated as trust-chain approval; independent verifying JarFile reads every638 payload entry and checks its signature against the expected upload certificate.

## Exact artifacts and reused evidence

- AAB: `{artifact['path']}` | {artifact['bytes']} bytes | SHA256 `{artifact['sha256']}`.
- Optional APK for static inspection only: `{apk['path']}` | {apk['bytes']} bytes | SHA256 `{apk['sha256']}`. Do not install/launch for developer QA.
- Certificate SHA256: `0E:90:42:4C:7C:9B:D4:45:48:EF:35:B8:1A:31:43:F5:FE:CB:8A:B6:D4:B9:D8:8E:66:27:EE:2C:1C:C9:55:62`. This is the upload certificate, not a claim about the future Google-managed distribution certificate.
- Historical DEMO AAB SHA256 `8cf0ec9ed198c8ee244e4f74e08c1b26ccf033acd7187b8eec99c8315216d760`; DEMO APK `d569de7d7c1c204a7bdf8dd5dcd1cac393467532ca646d8cc6e0845399168c3b`. Neither file was relabeled, altered or used as production.
- Historical physical POCO24069PC21G/API36 evidence: `docs/reports/phase_08c/05_POCO_OPTIMIZED_QA_MATRIX.csv`; `handover/phase_08c/evidence_optional/final_signed_core/core_result.json`, `final_signed_core/media_validation.json`, `final_signed_camera/camera_result.json`, `final_signed_settings/settings_result.json`, `app_open_upload_signed/results.json`, `final_signed_standby_result.json`, `final_signed_runtime_callbacks.txt`.
- Reused bounded results: Play/Pause/Save/Reopen; WAV30s PCM16/stereo48kHz/no clipped samples; MP415s720x1280/30fps/450frames/AAC; Hand/Face model readiness; optional collection defaultOFF; demo Home Native/App Open callbacks. No full optical performance, long recordings/exports, listening acceptance, all locales or full consent matrix inferred.

New evidence: `handover/final_integration/evidence_optional/` and its EVIDENCE_INDEX.json; no screenshots/media/database/keystore/config included in DELTA. Baseline protection: all {len(baseline)} captured files hash-match, no deletions; device/user data untouched. Native 16KB runtime, full consent/localization matrix and Console checks remain release-review risks, not compilation failures. APK splits from bundletool were not generated; equivalent production APK DEX/native payload, ZIP alignment and all AAB native headers were verified.

Official distinctions used for inspection: [UMP gating](https://developers.google.com/admob/android/next-gen/privacy), [Android16KB static/runtime](https://developer.android.com/guide/practices/page-sizes), [AdMob app-ads.txt/readiness](https://support.google.com/admob/answer/14538460). Public policy HTTP result is local evidence, not inferred from search. No authenticated Play/AdMob connector was available.

STOP — AWAIT OWNER REVIEW. No upload/publish permission or next-phase authorization.
''')
    write('OWNER_ACTIONS_BEFORE_PLAY_UPLOAD_ID.md', '''
# Tindakan pemilik sebelum upload Play — FINAL INTEGRATION

**OWNER REVIEW PENDING. Belum ada izin upload/publikasi.** AAB teknis valid tidak membuktikan iklan sudah aktif atau akun siap serving.

- [ ] Cocokkan App ID dan ketiga unit produksi di AdMob dengan aplikasi Android com.kineticmusic.pendulum dan format App Open/Native/Interstitial yang benar. Pastikan pesan `Pendulum Music - European Consent` dan `Pendulum Music - US Privacy` masih published untuk App ID tersebut.
- [ ] Tentukan developer website milik pemilik yang dicantumkan di listing Play. Ambil potongan app-ads.txt **persis dari akun AdMob**, jangan menebak barisnya. Sediakan file publik di root domain website itu, tunggu crawler, lalu periksa status verifikasi. Root Blogger yang diperiksa saat ini404; halaman Privacy Policy200 bukan bukti app-ads.txt valid. Tidak ada website yang diubah/dideploy.
- [ ] Periksa AdMob app readiness, policy status, linked Play listing dan hasil crawler; jangan menganggap publikasi Play otomatis menjamin fill/approval.
- [ ] Periksa app baru/lama di Play Console, seluruh track dan versionCode tertinggi. Kandidat ini memakai baseline **2 /0.1.0**; bila2 sudah dipakai/lebih rendah, perlu rebuild dan verifikasi ulang dengan kode lebih tinggi sebelum upload. Tidak ada akses Console untuk memastikan saat ini.
- [ ] Konfirmasi Play App Signing dan upload certificate SHA256 `0E:90:42:4C:7C:9B:D4:45:48:EF:35:B8:1A:31:43:F5:FE:CB:8A:B6:D4:B9:D8:8E:66:27:EE:2C:1C:C9:55:62`.
- [ ] Konfirmasi dua backup terenkripsi/offline yang dikuasai pemilik untuk JKS/alias/sandi; simpan sandi terpisah. Jangan masukkan material privat ke chat/DELTA.
- [ ] Lengkapi listing/icon/feature graphic/screenshot asli, kontak, Privacy Policy, Contains ads=Yes, audience GENERAL, IARC, Data Safety sesuai AdMob/UMP/Firebase, deklarasi kamera/permission, region/store availability dan status trader EEA/UK bila berlaku. Belum diperiksa/disubmit di Console.
- [ ] Tinjau batas16KB_RUNTIME_NOT_TESTED, proofreading8bahasa, aksesibilitas, full EEA/US consent/offline/revoke/all-placement matrix dan batas08C. Jika runtime tambahan diperlukan, gunakan QA terpisah dengan unit demo resmi Google dan applicationId tetap sama; jangan jalankan APK/AAB produksi pada POCO untuk QA.
- [ ] Setelah ada izin upload terpisah di masa depan, periksa Play SDK/API/16KB warnings, App Bundle Explorer dan pre-launch report yang nyata; laporan ini tidak menyatakan pemeriksaan Console tersebut sudah lulus.
- [ ] Berikan keputusan review PASS/PARTIAL/FAIL untuk hasil ini. Upload/publikasi tetap memerlukan instruksi terpisah.

Tidak ada akun, listing, website, Git atau data perangkat yang diubah dalam FINAL INTEGRATION.
''')
    write('OWNER_UAT_CHECKLIST_ID.md', '''
# Checklist review pemilik — FINAL INTEGRATION

Status awal: **OWNER UAT PENDING**. Review ini tidak meminta pemasangan produksi di POCO dan tidak mengizinkan iklan nyata atau upload Play.

- [ ] Periksa nama AAB produksi baru, ukuran dan SHA256 pada PRODUCTION_AAB_INTEGRITY.json; bedakan dari artifact08C berlabel NOT_UPLOAD_DEMO.
- [ ] Cocokkan tiga unit/App ID, package, version, release flags dan fingerprint upload dengan laporan integritas.
- [ ] Periksa bukti R8/resource shrinking, verifikasi seluruh entri tanda tangan AAB, bundletool dan16KB statis; akui16KB runtime belum diuji.
- [ ] Tinjau bukti fisik08C yang digunakan ulang beserta hash APK DEMO dan batasnya; jangan menyimpulkan runtime produksi sudah diuji.
- [ ] Konfirmasi source/config/schema/assets dan file historis terlindungi, Git tidak dioperasikan, serta data POCO tidak disentuh.
- [ ] Lengkapi OWNER_ACTIONS_BEFORE_PLAY_UPLOAD_ID.md: Console/versi/signing/app-ads.txt/privacy/listing/backups. Catat yang masih pending.
- [ ] Jangan install/launch APK/AAB produksi pada POCO untuk review developer; bila perlu QA regional tambahan, gunakan build DEMO resmi yang terpisah sesuai protokol.
- [ ] Berikan PASS/PARTIAL/FAIL untuk review. Persetujuan hasil teknis ini tidak otomatis mengizinkan upload atau publikasi.

STOP — AWAIT OWNER REVIEW.
''')
    payload=sorted(P.glob('*.md'))+[H/'PRODUCTION_AAB_INTEGRITY.json']
    manifest=H/'DELTA_MANIFEST.csv'
    rows=[dict(path=p.relative_to(R).as_posix(),action='ADD',sha256=sha(p),bytes=p.stat().st_size,
               reason='New compact owner-review report; no application source/configuration changes') for p in payload]
    with manifest.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=['path','action','sha256','bytes','reason']);w.writeheader();w.writerows(rows)
    archive=H/'Kinetic_Music_Pendulum_FINAL_INTEGRATION_MINIMAL_DELTA.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for path in payload+[manifest]: z.write(path,path.relative_to(R).as_posix())
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        names=z.namelist();assert len(names)==len(set(x.casefold() for x in names))
        assert set(names)=={p.relative_to(R).as_posix() for p in payload+[manifest]}
        for name in names:
            path=PurePosixPath(name)
            assert not path.is_absolute() and '..' not in path.parts and '\\' not in name and ':' not in name
            assert hashlib.sha256(z.read(name)).hexdigest()==sha(R/name)
        assert {x['path'] for x in rows}==set(names)-{manifest.relative_to(R).as_posix()}
        assert all(not re.search(r'\.(?:aab|apk|jks|pem|env|log|png|mp4|wav)$',x,re.I) for x in names)
    reused=[R/x for x in [
        'docs/reports/phase_08c/05_POCO_OPTIMIZED_QA_MATRIX.csv',
        'docs/reports/phase_08c/07_PHASE_08C_OWNER_ACCEPTANCE_AND_FINAL_INTEGRATION_HANDOFF.md',
        'handover/phase_08c/evidence_optional/final_signed_core/core_result.json',
        'handover/phase_08c/evidence_optional/final_signed_core/media_validation.json',
        'handover/phase_08c/evidence_optional/final_signed_camera/camera_result.json',
        'handover/phase_08c/evidence_optional/final_signed_settings/settings_result.json',
        'handover/phase_08c/evidence_optional/app_open_upload_signed/results.json',
        'handover/phase_08c/evidence_optional/final_signed_standby_result.json',
        'handover/phase_08c/evidence_optional/final_signed_runtime_callbacks.txt']]
    index=dict(new_evidence=[info(p) for p in sorted(E.rglob('*')) if p.is_file() and p.name!='EVIDENCE_INDEX.json'],
               supporting_tools=[info(p) for p in sorted((R/'scripts/final_integration').glob('*')) if p.is_file()],
               reused_08c=[info(p) for p in reused])
    (E/'EVIDENCE_INDEX.json').write_text(json.dumps(index,indent=2))
    integrity=dict(zip=info(archive),zip_crc='PASS',duplicates_casefold='PASS',path_traversal='PASS',
                   manifest_membership='PASS',per_file_hashes='PASS',
                   manifest_self_hash='Manifest excludes its own recursive row; its hash and membership are verified here.',
                   payload=[info(p) for p in payload+[manifest]],counts=dict(ADD=len(payload)+1,MODIFY=0,DELETE=0),
                   delta_scope='REPORTS_ONLY; no application source/configuration changes; no fabricated source delta',
                   baseline_protection=protection,production_artifacts=[artifact,apk],
                   exclusions='APK/AAB/keys/credentials/local.properties/google-services.json/databases/evidence/media/caches/unchanged source excluded',
                   evidence_index=info(E/'EVIDENCE_INDEX.json'),owner_review='PENDING',play_upload_authorized=False)
    (H/'DELIVERY_INTEGRITY.json').write_text(json.dumps(integrity,indent=2))
    print(json.dumps(dict(zip=integrity['zip'],counts=integrity['counts'],baseline=protection),indent=2))

if __name__=='__main__': main()
