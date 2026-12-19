# REPACK-MYTHIC-R2 — PASS TEKNIS · OWNER UAT PENDING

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
  App `ca-app-pub-2977279147214946~6595928004`;
  Native `ca-app-pub-2977279147214946/6698919370`;
  App Open `ca-app-pub-2977279147214946/8113457565`;
  Interstitial `ca-app-pub-2977279147214946/7887445489`.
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
{
  "mode": "ump",
  "official_debug_geography": "EEA",
  "official_test_device_registered": true,
  "form_visible_labels": [],
  "qa_refusal_clicked": true,
  "privacy_options_reopened_from_settings": true,
  "official_form_observed": true,
  "form_show_calls": 2,
  "stage": "RESOLVED_CAN_REQUEST_ADS",
  "can_request_ads": true,
  "privacy_options_required": true,
  "update_error_code": null,
  "update_error_message": null,
  "driver_timeout": false,
  "ad_requests": 0,
  "status": "PASS_OFFICIAL_UMP_FORM",
  "package": "com.akrh.mlb_guide.consentqa",
  "model": "24069PC21G",
  "api": 36
}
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
  `{"debug": {"tests": 98, "failures": 0, "errors": 0, "skipped": 0}, "release": {"tests": 98, "failures": 0, "errors": 0, "skipped": 0}, "debug_lint": {"Warning": 118}, "release_lint": {"Warning": 119}}`.
- Rate us diuji native360/393dp, font1.0×/1.3×; delapan locale resource PASS.
  Intent market diintersepsi ke package produksi dan HTTPS fallback serta
  no-handler diuji tanpa mengirim review/mengubah akun Google Play.
- Bundletool1.18.3 validate, ZIP CRC/duplicate/path traversal, seluruh signature
  payload terhadap keystore Mythic asli, APK signature dan zipalign16K: PASS.
  Sertifikat SHA-256 `52819E58489FE24933EAB1655C905A9B4777635F72B4D7FC2B37B032C9EF27A3` sama dengan AAB lama37.
  Jarsigner verify0, strict4 karena self-signed/trust notices;
  pemeriksa JarFile independen memverifikasi seluruh payload.
- Actual release manifest/DEX/resources: package/version39/label/URL baru,
  semua empat ID owner, tanpa ID demo/ID produksi lama, tanpa konfigurasi
  Firebase, tanpa test geography/devicehash.20 library ELF16K PASS statis;
  runtime16K tidak diuji. Min29/target36, pinned toolchain tetap.
- Label resource kontak developer yang sudah tidak dipakai boleh tersisa dalam
  resource table; kode Settings dan native UI membuktikan menu yang aktif Rate us.
  Verifier awal terlalu ketat pada unused resource lalu dikoreksi ke perilaku nyata.

3150 file baseline tetap SHA-identik; 20 file dimodifikasi,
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

- `D:\PROJECT\KINETIC_PENDULUM_ARKHDEV_NEW_APP\handover\repack_mythic_r2\Kinetic_Pendulum_Melody_2.4.7_39_RELEASE.aab` | 54561131 bytes | SHA-256 `1b1cf8bfece031f77f21249ac9e6aa43b1e70f022878382f93dadb12ba13863a`
- `D:\PROJECT\KINETIC_PENDULUM_ARKHDEV_NEW_APP\handover\repack_mythic_r2\Kinetic_Pendulum_Melody_2.4.7_39_RELEASE.apk` | 92717501 bytes | SHA-256 `5832c754ef295a5dc2782d32d842da5a958908623407e680c03396a3ed34740a`
- `D:\PROJECT\KINETIC_PENDULUM_ARKHDEV_NEW_APP\handover\repack_mythic_r2\Kinetic_Pendulum_Melody_2.4.7_39_CONSENT_DEMO_QA.apk` | 142820295 bytes | SHA-256 `f80251cfb77f624595deb45924e7b972407ac058e5ba1352dac17f59bd66b044`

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
