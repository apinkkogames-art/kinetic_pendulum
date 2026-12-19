# REPACK-MYTHIC — PASS TEKNIS · OWNER UAT PENDING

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
`52819E58489FE24933EAB1655C905A9B4777635F72B4D7FC2B37B032C9EF27A3`. Tidak membuat kunci, menyalin password atau
keystore, atau menggunakan kunci Kinetic sebelumnya.

| Format | ID produksi di AAB |
|---|---|
| AdMob App | ca-app-pub-2977279147214946~6595928004 |
| Native | ca-app-pub-2977279147214946/6698919370 |
| App Open | ca-app-pub-2977279147214946/8113457565 |
| Interstitial | ca-app-pub-2977279147214946/7887445489 |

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
- JVM release app: {'tests': 98, 'failures': 0, 'errors': 0, 'skipped': 0}. JVM debug app: {'tests': 98, 'failures': 0, 'errors': 0, 'skipped': 0}.
- Music JVM: {'tests': 131, 'failures': 0, 'errors': 0, 'skipped': 0}; lihat log music rerun untuk eksekusi pada tugas ini.
- Lint release: {'Warning': 118}; debug: {'Warning': 118}. Tidak ada error/fatal;
  warning yang tersisa dilaporkan, bukan dianggap bersih tanpa warning.
- Tes awal gagal pada satu assertion identitas lama; diperbarui ke package dan
  sertifikat Mythic yang sekarang, lalu suite release/debug lulus.
- Bundletool1.18.3 validate PASS; ZIP CRC/duplicate/path traversal PASS.
  Jarsigner verify exit0, strict exit4.
  Sertifikat self-signed/chain dan tiadanya trusted timestamp merupakan notice
  verifikasi JAR; seluruh payload dicek lagi memakai JarFile dan fingerprint
  owner. AGP menempatkan manifest JAR di akhir; diagnostik JarInputStream tidak
  dijadikan bukti unsigned. Baca `new_v38_payload_signature.json`.
- APK signature verify dan zipalign16K PASS. 20 library native
  memenuhi pemeriksaan ELF16K; BundleConfig memakai PAGE_ALIGNMENT_16K.
  Tidak menjalankan device16K; POCO yang digunakan memiliki page4096 bytes.
- Isi release DEX/resources/manifest diperiksa: keempat ID baru cocok, ID lama
  dan demo tidak ada, konfigurasi Firebase/Google App ID tidak ada.
- Perangkat fisik POCO model24069PC21G, API36, serialdf286ab3;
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

3127 file baseline selain perubahan terdaftar dan dua helper baru tetap
identik SHA-256; 32 file dimodifikasi, 3 dihapus secara terotorisasi.
Seluruh enam input Mythic eksternal yang diproteksi tetap identik, termasuk
key.properties, JKS, AAB lama, pubspec, Gradle dan JSON proyek lama. Tidak mengubah
`D:\flutter_project\mlb_guide`; permintaan hapus JSON diterapkan pada proyek Kinetic.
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

- `D:\PROJECT\KINETIC_PENDULUM_ARKHDEV_NEW_APP\handover\repack_mythic\Kinetic_Pendulum_Melody_2.4.6_38_RELEASE.aab` | 54,561,553 bytes | SHA-256 `5f22155114a0dbda71d94e8224c802b9c705e0719a7b90eabe1899db08701675`
- `D:\PROJECT\KINETIC_PENDULUM_ARKHDEV_NEW_APP\handover\repack_mythic\Kinetic_Pendulum_Melody_2.4.6_38_RELEASE.apk` | 92,716,541 bytes | SHA-256 `46f7763b06fd3c1777e1d6701df4327dc30f9ba37b9fbbd4b0059d0242287892`
- `D:\PROJECT\KINETIC_PENDULUM_ARKHDEV_NEW_APP\handover\repack_mythic\Kinetic_Pendulum_Melody_2.4.6_38_ISOLATED_DEMO_QA.apk` | 142,819,339 bytes | SHA-256 `2a7de8c991c165ff36784881f9c4d7ac23d31abc66372f0af012e0ec7a5f174d`

DELTA: `D:\PROJECT\KINETIC_PENDULUM_ARKHDEV_NEW_APP\handover\repack_mythic\Kinetic_Pendulum_Melody_REPACK_LEAN_DELTA.zip`.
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
