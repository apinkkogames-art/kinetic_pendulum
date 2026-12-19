"""Render the nonsecret owner handover from observed final state; no online actions."""
from pathlib import Path
import json,csv,hashlib,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[2];H=R/'handover/phase_08c';E=H/'evidence_optional';D=R/'docs/reports/phase_08c'
S=json.loads((H/'FINAL_STATE.json').read_text(encoding='utf-8-sig'))
assert S['phase_result'] in ('PASS','PARTIAL','FAIL')
def read(path):return json.loads((R/path).read_text(encoding='utf-8-sig'))
def write(name,text):(D/name).write_text(text.strip()+'\n',encoding='utf-8')
key=read('handover/phase_08c/evidence_optional/upload_key_verification.json')
key['path']=str(Path(key['path']))
owner_helper=str(R/'scripts/phase_08c/Owner-Secure-Upload.ps1')
artifact_lines=[]
for path in S['artifacts']:
 p=R/path;artifact_lines.append(f"- `{p}` | {p.stat().st_size} bytes | SHA-256 `{hashlib.sha256(p.read_bytes()).hexdigest()}`")
artifacts='\n'.join(artifact_lines)
tests={}
for variant,folder in [('debug','app/build/test-results/testDebugUnitTest'),('release','app/build/test-results/testReleaseUnitTest'),('music','music/build/test-results/test')]:
 roots=[ET.parse(p).getroot() for p in (R/folder).glob('TEST*.xml')]
 tests[variant]={k:sum(int(n.get(k,0)) for n in roots) for k in ('tests','failures','errors')}
lint={}
for variant in ('debug','release'):
 nodes=list(ET.parse(R/f'app/build/reports/lint-results-{variant}.xml').getroot())
 lint[variant]={v:sum(n.get('severity')==v for n in nodes) for v in ('Error','Fatal','Warning')}
gates='\n'.join(f"| {name} | {value['status']} | {value['evidence']} |" for name,value in S['gates'].items())
limits='\n'.join('- '+v for v in S['remaining'])
write('01_R8_RELEASE_HARDENING_AND_OPTIMIZATION.md',f'''# PHASE 08C — {S['phase_result']} · OWNER UAT PENDING

Owner-authorized R8/release/signing hardening on the current 08B-R2 workspace, plus the later direct App Open revision in ADR09. NO_GIT_REPO. No dependency, SDK/JDK/Gradle upgrade, account change, live ad test, Play upload or successor phase. Root evergreen contract and current owner instruction supersede historical README/08B execution locks; protected authority was preserved.

## Result and implementation

Release now uses minifyEnabled=true, shrinkResources=true, proguard-android-optimize.txt and app/proguard-rules.pro. Main package com.kineticmusic.pendulum; minSdk29/targetSdk36; versionCode2/versionName0.1.0; actual release manifest debuggable=false/testOnly=false. Native export profile remains720x1280/30fps. Music/GL/export/camera algorithms, Room schema1, original catalogs/assets and deterministic synthesis are unchanged.

Production is the default build mode and fails closed without three distinct owner production units and upload credentials. Explicit `-PkineticReleaseMode=qa` selects only the three official demo units with the real local owner AdMob App ID. SDK and manifest use the same configured App ID. Google Services validates the existing main-package client and runs for release. Firebase optional collection remains defaultOFF; real UMP canRequestAds and post-consent SDK initialization remain effective. Crashlytics mapping uploads are disabled; mapping stays local. No PA/NPA/limited-serving or revenue claim.

Owner follow-up: App Open begins at entry2, without music-engagement or a three-second background minimum; safe stopped/resumed Home/Songs/Templates/My creations are eligible. App Open loads are prioritized. Settings/editor/audio/camera/recording/export/consent/fullscreen protections and cross-format guards remain. Every entry evaluation can skip for a real SDK or safety reason. A killed process loses its in-memory creative; there is no fake loading or late load-callback ad over Home. See ADR09 and physical matrix.

## Precise R8 compatibility fixes

Physical optimized camera testing exposed actual failures. Flogger0.6 lost stack frames needed by forEnclosingClass; preserve that factory and the two stack-based caller-finder methods. MediaPipe JNI directly reads SerializedMessage.typeName/value and calls PacketListCallback.process(List) plus Packet.create(long); preserve these exact contracts, including the interface so generated lambda implementations retain the method. No package-wide keep-all, dontwarn workaround, disabled R8 or missing-class suppression was added. Failed candidates and native aborts remain classified separately from final evidence.

Primary contract references: [Flogger factory](https://github.com/google/flogger/blob/master/api/src/main/java/com/google/common/flogger/FluentLogger.java), [MediaPipe callback lookup](https://raw.githubusercontent.com/google-ai-edge/mediapipe/master/mediapipe/java/com/google/mediapipe/framework/jni/graph.cc), [Packet factory lookup](https://raw.githubusercontent.com/google-ai-edge/mediapipe/master/mediapipe/java/com/google/mediapipe/framework/jni/packet_context_jni.cc). These explain the local measured failures; the pinned installed bytecode and actual POCO runs are the validation authority.

## Executed commands and evidence

`gradlew.bat :app:prepareOptimizedQaApk :app:bundleRelease :app:assembleDebug :app:assembleDebugAndroidTest :app:testDebugUnitTest :app:testReleaseUnitTest :app:lintRelease :app:lintDebug -PkineticReleaseMode=qa --no-daemon --console=plain`

Final validation provenance: `{S['validation_log']}`. Targeted R8 rebuilds were required by measured native failures. Music131 was explicitly rerun earlier in this same phase and its source/toolchain hashes stayed unchanged. Final JVM results: `{json.dumps(tests)}`. Debug and release app suites repeat the same cases; do not double-count them as unique tests. Lint: `{json.dumps(lint)}`. Compiler warnings include pinned SDK deprecations/parameter names; no unreviewed upgrade was used to silence them.

Actual R8 mapping/configuration/seeds/usage/resources outputs exist under app/build/outputs/mapping/release. Resource conversion/optimization tasks executed; resources.txt marks reachable/unreachable resources and optimized_processed_res/release contains the optimized resource archive. This proves execution beyond APK-size inference. Some unused legacy strings can remain conservatively reachable; production UI code no longer exposes obsolete disabled Store/Terms placeholders or Firebase QA branding.

Release signing uses transient environment credentials through the owner-local concealed terminal helper; no credential file or debug fallback in release signingConfig. An explicitly labelled development-certificate APK was used for early optimized QA. Reports03/05 identify exactly which binary was tested; early signed artifacts are superseded baseline evidence.

## Actual limits

{limits}

No owner acceptance is inferred from compilation, tests, screenshot review or SDK impressions. STOP at08C owner review.
''')
write('02_UPLOAD_KEYSTORE_OWNER_HANDOFF_ID.md',f'''# Serah terima upload key — {key['status']}

- Lokasi lokal: `{key['path']}`; alias `{key['alias']}`.
- Satu PrivateKeyEntry, RSA{key['bits']}, validitas{key['validity_days']} hari.
- Berlaku `{key['valid_from']}` sampai `{key['valid_until']}` (UTC; WIB+7).
- SHA-256 sertifikat publik: `{key['certificate_sha256']}`.
- PEM publik cocok dengan JKS: {key['public_pem_matches']}. Direktori owner-only dengan inheritance dilindungi telah diperiksa secara lokal.
- Password dipilih dan dimasukkan pemilik di terminal lokal tersembunyi. Codex tidak mengetahui atau mencatat password. Tidak ada key yang ditimpa/diputar; tidak ada private JKS/credential di handover atau DELTA.
- Backup: **OWNER_ACTION_PENDING**. Buat setidaknya dua backup offline yang aman untuk JKS; simpan password dan alias secara terpisah di password manager offline. Jangan kirim JKS ke chat, Google Drive atau paket handover.

Ini **upload key**, bukan private app-signing key Google Play. Aktifkan Google Play App Signing pada langkah Console terpisah; Google-managed app-signing key tetap tindakan pemilik yang belum dilakukan. Upload-key reset melalui Console dapat tersedia, tetapi tidak menggantikan backup. [Panduan resmi](https://developer.android.com/studio/publish/app-signing).

Perintah lokal untuk build DEMO bertanda tangan: `& '{owner_helper}' -BuildSignedQa`. Keystore yang ada tidak diganti; secrets hanya ada sementara di proses/env, build memakai no-daemon/no-configuration-cache dan finally membersihkan env/BSTR. Tidak ada izin upload Play dari perintah ini.
''')
write('03_RELEASE_AAB_SIGNING_16KB_VERIFICATION.md',f'''# Artifacts, signing and16KB — actual verification

{artifacts}

APK/AAB names explicitly say NOT_UPLOAD_DEMO. Signing alone does not make these production advertising artifacts. Certificate must match upload SHA256 `{key['certificate_sha256']}`; actual apksigner/jarsigner and per-entry JarFile verification are stored outside DELTA. Self-signed certificate trust-chain/no timestamp and JarInputStream ordering notices from jarsigner are distinguished from cryptographic verification; every AAB data entry is read and checked against the pinned public certificate by VerifyAabSignatures.java. No private key is read by this verification tool.

Native/static assessment: actual20 packaged shared libraries checked for ELF LOAD alignment>=16384 and JNI-independent RELRO suffix/padding safety. APK uncompressed library offsets and `zipalign -c -P16 -v4` checked. Bundletool validate/dump config inspected PAGE_ALIGNMENT_16K; bundletool dump manifest verified package/min29/target36 and debuggable=false/testOnly=false. APK signature validation and archive hashes are separate checks. Native permissions are not changed by signing; no microphone or broad storage permission was introduced. Firebase and UMP runtime evidence is in05; no Firebase Console/API-key restriction setting was changed.

POCO24069PC21G/API36 reports PAGE_SIZE4096. **16KB_RUNTIME_NOT_TESTED**; no controlled16KB system image was installed. Do not convert static compatibility assessment into a16KB runtime PASS or all-device claim. [Official distinction and commands](https://developer.android.com/guide/practices/page-sizes).

Exact binary/test distinctions and data preservation: {S['data_protection']}
''')
write('06_PLAY_CONSOLE_AND_ADMOB_FINAL_OWNER_ACTIONS_ID.md',f'''# Langkah pemilik selanjutnya — draft, belum disubmit

**BELUM GOOGLE PLAY READY.** Tiga Ad Unit ID produksi belum diberikan; kandidat tetap DEMO/NOT_UPLOAD. Tidak ada upload, perubahan akun, request/click iklan produksi, atau Final Integration otomatis.

1. Simpan dua backup upload key secara offline dan catat fingerprint publik pada laporan02. Siapkan Play App Signing dengan pemisahan upload key vs Google-managed app-signing key. Jangan menganggap sertifikat upload sebagai sertifikat APK yang nanti didistribusikan Play.
2. Siapkan listing Kinetic Music: Pendulum / PalapaDevStudio, kontak palapadevstudio@gmail.com, English dan tujuh terjemahan (de,fr,es,pt-BR,ja,ko,zh-Hant), ikon, feature graphic dan screenshot aktual. Proofreading native dan semua kombinasi layar/perangkat masih perlu ditutup; jangan menyebut terjemahan sudah disunting profesional.
3. AdMob: nanti berikan tiga ID unit **berbeda** untuk APP_OPEN, NATIVE, INTERSTITIAL, masing-masing format `ca-app-pub-<16 digit>/<10 digit>`. App ID memakai tilde, bukan slash. Variabel build: KINETIC_AD_UNIT_APP_OPEN / KINETIC_AD_UNIT_NATIVE / KINETIC_AD_UNIT_INTERSTITIAL. Jangan menguji unit produksi pada POCO developer. Tidak ada Banner. Preferensi akun Programmatic Limited Ads tidak diubah; tidak ada klaim PA/NPA/Limited tanpa bukti.
4. Isi Contains Ads=Yes; deklarasi audience GENERAL dan treatment UNSPECIFIED dipertahankan. Lengkapi content rating, negara target, dan deklarasi trader EEA/UK bila berlaku sesuai status pemilik. Ini tindakan Console yang belum dilakukan.
5. Tinjau Data Safety terhadap perilaku SDK AdMob/UMP serta Firebase optional analytics/diagnostics, termasuk identifiers/device/network/activity/performance yang berlaku. Kamera/landmark diproses lokal; rekaman/komposisi lokal dan berbagi hanya file pilihan pengguna. Jangan menyatakan 'tidak ada data dikumpulkan' hanya karena engine musik offline atau analytics defaultOFF. Tidak ada akun aplikasi; tinjau applicability account deletion sesuai desain tanpa akun. [Panduan deklarasi SDK dan pemilik](https://support.google.com/googleplay/android-developer/answer/10787469).
6. Privacy Policy publik: https://kantinpalapaofficial.blogspot.com/2026/11/privacy-policy-pendulum-music.html ; HTTP200 dan pembukaan browser diuji. Tidak ada Terms URL palsu. Form UMP EEA/US milik Google/AdMob tetap memakai App ID pemilik; full regional rerun/gap lihat05/07.
7. Tutup UAT08C dan batas yang tercatat. Internal testing di Play hanya setelah instruksi terpisah. Jangan upload AAB DEMO ini.
''')
write('07_PHASE_08C_OWNER_ACCEPTANCE_AND_FINAL_INTEGRATION_HANDOFF.md',f'''# PHASE08C — {S['phase_result']} · OWNER UAT PENDING

Current owner08C authorization plus ADR09 App Open follow-up was implemented. Protected source/assets/schema and explicit data handling are recorded; no next phase, Git mutation or online release operation.

| Technical gate | Status | Evidence / limit |
|---|---|---|
{gates}

## Artifacts

{artifacts}

## Remaining objective gates

{limits}

Early checkpoint00 and pre-revision artifacts describe historical intermediate state only. This final report and the exact hashes above supersede them for delivery. SDK callbacks do not constitute owner acceptance or revenue. All-device, all-locale-screen, optical musical-recording and long-duration behavior are not inferred from bounded smoke.

DELTA_MANIFEST.csv lists payload files; DELIVERY_INTEGRITY.json outside ZIP also covers the manifest itself, ZIP CRC/path/casefold/membership/hashes and baseline protection. APK/AAB, credentials/JKS/PEM, private Google config, databases, logs/screenshots/media/traces/mapping/builds/caches and unchanged source are excluded. Evidence index is outside DELTA.

Data: {S['data_protection']}

NO_GIT_REPO; no init/commit/push/reset/clean. STOP — AWAIT OWNER REVIEW. Do not auto-start Final Integration.
''')
write('08_SCOPED_AUTHORIZATION_AND_PRESERVATION_ADR.md','''# Scoped08C authorization and preservation

Owner explicitly invoked the complete08C release-hardening prompt, later resumed its checkpoint and directly revised App Open to entry2/every safe re-entry. These authorize this bounded implementation and key creation/signing, not Play upload, live ads, account changes, Git mutations or a successor phase. Historical00C/08B execution locks are superseded only within this scope; protected authority/reference files were not rewritten. ADR09 details the later product decision.

No dependency/toolchain upgrade, new app identity, banner, asset regeneration, music/camera algorithm rewrite, Room migration or destructive schema fallback. The only production runtime changes outside build configuration are compile-time ad-unit selection, release eligibility/QA diagnostics, owner-authorized App Open policy/lifecycle/preload priority, Settings contact/placeholder cleanup and eight onboarding descriptions/contact labels. Precise Flogger/MediaPipe rules repair observed R8 compatibility failures. Original source/asset hashes are checked by delivery integrity.

Main-package reinstall for a signing-certificate conflict is expressly authorized for the owner's dummy test POCO in the phase prompt. Actual backup/restore and affected data, if performed, must be reported in07/FINAL_STATE; no unrelated app/data/external music may be cleared. Controlled QA instrumentation packages are distinct by Android convention. No app clear/uninstall should be inferred merely from build success.

One-time migration helper and obsolete newly-created Kotlin harness were removed during implementation; these were never baseline files. Baseline DELETE count remains0. No final ZIP contains those obsolete helpers. The original checkpoint is retained locally as historical evidence, not a current completion report.
''')
write('10_OWNER_UAT_CHECKLIST_ID.md','''# Checklist UAT pemilik —08C

Status awal: OWNER UAT PENDING. Gunakan APK final berlabel NOT_UPLOAD_DEMO pada laporan03; ini bukan pendapatan iklan produksi.

- [ ] Pastikan nama Kinetic Music: Pendulum / PalapaDevStudio benar dan Settings tidak menampilkan Firebase QA, Terms palsu atau tombol placeholder.
- [ ] Pembukaan pertama: selesaikan onboarding/consent resmi bila diwajibkan. App Open tidak menumpuk di atas form.
- [ ] Dari Home setelah cache siap, tekan Home lalu buka kembali (termasuk jeda pendek). Ulangi beberapa kali. Dari pembukaan kedua, App Open dievaluasi tanpa syarat membuat musik dan tanpa cooldown antar-App-Open. Periksa juga return dari Templates/Songs/My creations dan standby setelah layar dibuka kembali.
- [ ] Kenali skip yang sah: belum ada creative/no-fill/offline, proses Android sudah mati, consent belum selesai, creative kedaluwarsa, atau pekerjaan terlindungi. Interstitial-to-App-Open masih memiliki proteksi lintas format. Tidak ada jaminan fill pada setiap pembukaan.
- [ ] Saat musik/editor/kamera/recording/export/permission/privacy options aktif, tidak ada App Open yang menyela. Tidak ada ad terlambat setelah Anda mulai berinteraksi dengan Home.
- [ ] Mainkan/pause musik, edit lalu Save/Reopen. Periksa kreasi/favorit yang dipulihkan. Dengarkan speaker/headphone pada volume yang biasa digunakan; laporkan crackle/distorsi, jangan menyimpulkan dari tes PCM saja.
- [ ] Export WAV30 detik dan MP415 detik; buka file hasil dan periksa audio/motion. Video tetap720x1280/30fps, tidak mengikuti pilihan FPS live.
- [ ] Buka Hand/Face, gunakan gerakan nyata dan uji recording/save/share. Bukti kesiapan model tanpa gerakan bukan bukti seluruh alur performance/recording lulus.
- [ ] Uji delapan bahasa dan scroll Settings/Privacy/About; cek teks panjang/font1.3, safe area serta kontrol yang terpotong. Terjemahan masih memerlukan proofreading native.
- [ ] Periksa optional Firebase analytics/diagnostics defaultOFF, Privacy Policy terbuka, dan Ad Privacy Choices muncul saat UMP mewajibkannya. Form resmi regional tetap milik Google.
- [ ] Buat dua backup offline JKS; simpan password/alias terpisah. Jangan kirim private key/password ke chat atau ZIP.

Balas PASS/PARTIAL/FAIL beserta langkah, layar, bahasa, dan kejadian yang ditemukan. Tidak ada izin upload Play atau fase berikutnya dari checklist ini.
''')
fields=['case','build_sha256','actions','real_sdk_callback','expectation','status','reason','evidence']
with (D/'05_POCO_OPTIMIZED_QA_MATRIX.csv').open('w',newline='',encoding='utf-8-sig') as stream:
 writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
 for row in S['physical_matrix']:writer.writerow({name:row.get(name,'') for name in fields})
print('Reports01/02/03/05/06/07/08/10 rendered from observed FINAL_STATE.')
