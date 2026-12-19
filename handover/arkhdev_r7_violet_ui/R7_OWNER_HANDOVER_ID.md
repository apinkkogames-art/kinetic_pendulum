# R7 — PASS TEKNIS · OWNER UAT PENDING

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
  sama; 956 baseline lain tetap;
  587 file original read-only dipantau tetap;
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

APK: `D:\PROJECT\KINETIC_PENDULUM_ARKHDEV_NEW_APP\handover\arkhdev_r7_violet_ui\Kinetic_ARKHDEV_R7_VIOLET_UI_DEMO_QA.apk` | **148,193,887 bytes**
SHA-256: `cd972e759c6d25187fac26561bbf481278bd6df8b93659cbc8122f15a304ceed`.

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
