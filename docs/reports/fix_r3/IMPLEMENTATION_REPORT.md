# FIX-R3 - PARTIAL TEKNIS - OWNER UAT PENDING

20 November 2026, Asia/Jakarta. Scope: kamera Hand/Face, Native di tiga
introduction, header/Songs pada layar kecil, interstitial tiga Back/90 detik.
Output APK debug untuk pengujian pemilik tanpa USB.

## Perbaikan

Kegagalan model direproduksi pada build teroptimasi: `MessageSchema` tidak dapat
membaca `MediaPipeLoggingProto.SystemInfo.hostEnvironment_` karena field dibuang
R8. Keep rule melindungi field subclass GeneratedMessageLite mengikuti
[Protobuf Lite upstream](https://github.com/protocolbuffers/protobuf/blob/main/java/lite/proguard.pgcfg).
Model tidak diganti/diunduh ulang. Hand dan Face berhasil memuat model dan
menjalankan inferensi kamera emulasi pada optimasi penuh, serta APK kiriman.

- Introduction memakai slot Native berkunci halaman 1/2/3 di bawah CTA,
  dengan layout compact yang sudah ada. UMP host/uiSafe mengizinkan introduction
  setelah syarat SDK terpenuhi. Attribution, AdChoices dan klik aset milik SDK.
- Composer: pada lebar <360dp/font >=1.2x, aksi berada pada baris tersendiri;
  judul maksimal dua baris. Tinggi kontrol memakai batas window aktual,
  kontrol dapat digulir dan GL dibatasi pada viewport stage. Header Hand/Face
  membatasi judul/help; panel Hand aktif memiliki batas tinggi dan scroll.
- Songs menggunakan satu LazyColumn untuk hero, pencarian, filter dan daftar,
  dengan header tetap. Ini menjaga daftar terjangkau pada layar pendek/font
  besar. Crash ponsel belum berhasil direproduksi; akar crash spesifik perangkat
  tersebut belum dapat dipastikan dari emulator.
- Back keluar route yang dikonfirmasi dihitung, toolbar maupun sistem.
  Dialog/collapse, forward navigation dan onboarding tidak dihitung. Setiap
  tiga Back adalah peluang `IN-08`, dengan journal/counter/policy 90s dan cache
  creative navigasi sendiri. Trigger normal completed-work lama tidak lagi
  menampilkan iklan kedua; kontribusi work untuk output tetap dipertahankan.
- Output/rekaman mempertahankan trigger verified-output/recording. App Open
  mempunyai journal policy tersendiri dan trigger cold-start loading yang sama.
  Format tersebut tidak mereset counter/cooldown navigasi. Mutex fullscreen,
  consent, audio/dialog/export guards, freshness, cap8/jam per policy
  interstitial dan proteksi pemulihan jam tetap berlaku. Peluang tidak siap
  dilewati, tidak diantre menjadi iklan terlambat.

## Identitas dan iklan

| Produksi | ID |
|---|---|
| App | ca-app-pub-2977279147214946~6595928004 |
| Native | ca-app-pub-2977279147214946/6698919370 |
| App Open | ca-app-pub-2977279147214946/8113457565 |
| Interstitial | ca-app-pub-2977279147214946/7887445489 |

Release tetap `com.akrh.mlb_guide`, 2.4.7/kode39, dengan keystore Mythic asli.
Guard release memverifikasi sertifikat asli. Tidak ada upload/console edits.
AAB39 lama byte-identik dan belum mencakup FIX-R3. APK ini dipakai untuk UAT.

APK kiriman: `com.akrh.mlb_guide.fixr3qa`, 2.4.7-fix-r3/kode39, debug certificate,
testOnly=false. Dapat dipasang langsung dari file dan berdampingan dengan
aplikasi utama. App ID owner untuk UMP resmi, ketiga unit iklan demo Google.
Release menolak mode QA. Path, byte count dan SHA-256: [APK_HASHES.json](APK_HASHES.json).

## Validasi aktual

- Debug assemble/runner, instalasi `adb install -r` tanpa `-t`: PASS.
  APK kiriman menjalankan Hand/Face pada 360dp/font1.3x: PASS. JVM102/102 PASS.
- Optimized QA `.fixqa`: debuggable=false, minify/shrink aktif, aturan R8
  produksi. Hand/Face mencapai status inferensi/ready pada kamera default dan
  320dp/font1.3x: PASS. Tidak menyimpan frame kamera pribadi.
- Songs, detail, Composer dan Back/Save/Export: PASS di 320/360/393dp x font
  1.0/1.3. Override per Activity, tanpa mengubah wm/font global. Screenshot
  Composer diperiksa: header/aksi terlihat utuh dan panel dapat digulir.
- Optimized core: Play/Pause, Save/Reopen karya QA baru, WAV30 dan MP4 15 detik:
  UI_SUCCESS. Iklan output mencatat impression SDK nyata. Ini bukan uji
  durasi panjang atau penilaian suara dari speaker fisik.
- Paket `.fixr3qa`: ketiga Native introduction diminta dan mendapat callback
  **NO_FILL**. Belum ada bukti rendered/impression Native pada run ini.
  Back3 mendapat impression SDK; Back6 dilewati selama cooldown 90s: PASS.
  Loader/unit demo sesuai [panduan resmi](https://developers.google.com/admob/android/next-gen/native).
  Fill iklan produksi tidak dapat dijamin dari konfigurasi/build.
- UMP `.consentqa`, EEA debug/test-device resmi: form diamati, Do not consent
  berhasil ditutup melalui callback, Privacy Options dibuka lagi dari Settings.
  Dua form show; tanpa error/timeout. Tidak reset consent produksi atau
  menyimpulkan PA/NPA/limited dari canRequestAds. Hasil: PASS_OFFICIAL_UMP_FORM.
- App Open demo mencatat impression pada cold start. SDK events output,
  navigasi dan App Open mencatat policy_domain berbeda.
- Release config/manifest/keystore guard: PASS. Release JVM102/102 PASS.
  Lint debug119 warning/release120 warning, Error/Fatal0. Music131 tes tetap
  PASS dari cache karena source tidak berubah; bukan diklaim dieksekusi ulang.

Mesin: POCO_F5_PRO AVD, Android Emulator API36 x86_64, simulated front/back
camera, SwiftShader, 1440x3200. Bukan POCO fisik. Gerakan tangan/wajah positif,
kualitas speaker, crash spesifik ponsel, runtime minSdk29 dan file durasi panjang
tetap belum diuji fisik. Tidak ada klaim FPS atau owner acceptance.

Percobaan awal runner gagal menutup tombol virtual SDK. Runner diperbaiki
dengan sentuhan pada bounds label close, tanpa klik creative/callback buatan.
Run lama yang berhenti saat ad terbuka mengaktifkan recovery guard di QA lama;
history tidak direset untuk membuat tes lulus. Paket FIX-R3 terpisah dipakai
untuk SDK flow final dan pengujian pemilik. Satu percobaan layout awal tertahan
App Open, lalu lulus setelah penutup SDK diperbaiki.

## Reproduksi, preservasi dan integritas

[Run-QA.ps1](../../../scripts/fix_r3/Run-QA.ps1) memuat perintah PowerShell.
Log, hasil instrumentation, screenshot dan evidence berada di
`handover/fix_r3/evidence_optional/`; ringkasan mesin `handover/fix_r3/TEST_SUMMARY.json`.

Tidak ada migrasi Room/schema, penggantian ID/karya/favorit/assets, perubahan
synth/score/export profile, Firebase baru atau upgrade major dependency.
19 animasi/template, 20 instrumen, 8 palet dan 12 score tetap pada baseline.
Database paket produksi tidak diakses/dibersihkan. Karya QA baru dibuat pada
paket terpisah. Tiga karya pemilik di ponsel tidak dapat diverifikasi ulang;
gate tersebut tetap owner pending, bukan PASS.

Manifest: [DELTA_MANIFEST.csv](DELTA_MANIFEST.csv), DELETE0. Manifest tidak
memuat hash dirinya; ZIP menambahkannya sebagai satu metadata member yang
diperiksa terpisah. Hash/CRC, membership, duplicate/path traversal, perlindungan
baseline/input eksternal dan AAB lama: `handover/fix_r3/DELIVERY_INTEGRITY.json`.
Tidak ada APK/key/secrets/database/build tree/bulk evidence di DELTA. Hanya
indeks evidence [EVIDENCE_INDEX.csv](EVIDENCE_INDEX.csv) ikut dalam ZIP.

Git: NO_GIT_REPO, tanpa init/commit/push/reset/clean. Owner gate **PENDING**.
[Checklist UAT](OWNER_UAT_ID.md). **STOP - AWAIT OWNER REVIEW**.
