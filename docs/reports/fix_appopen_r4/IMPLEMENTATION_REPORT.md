# RELEASE 2.4.8 (40) - bundle PASS, runtime PARTIAL - INTERNAL UAT PENDING

20 November 2026, Asia/Jakarta. Owner menerima FIX-R3 pada perangkat utama,
kemudian melaporkan App Open, Songs Android11, dan Hand pada hardware lama.
Owner meminta AAB R8 terbaru untuk Internal Testing sebelum promosi Production.

## Hasil rilis

AAB `com.akrh.mlb_guide`, versi2.4.8/kode40, min29/target36. Minify/R8 dan
resource shrink aktif. Keystore Mythic asli dibaca in-place, certificate SHA256
`52819E58489FE24933EAB1655C905A9B4777635F72B4D7FC2B37B032C9EF27A3`.
Bundletool validate, JarFile seluruh payload/signature, APK signature, ZIP CRC,
16K ELF/alignment statis, identitas dan semua ID produksi: PASS.
Tidak ada upload, ID demo, test geography/device hash atau Firebase service/config
di AAB. Encoder lokal transitive MediaPipe tetap bukan FirebaseApp/reporting.
Metadata terperinci: `handover/fix_appopen_r4/AAB_VERIFICATION.json`.

APK dari AAB benar-benar dibangun dengan bundletool dan signing Mythic asli.
DEX byte-identik dengan DEX dalam AAB; kedua model task juga identik.
APK tersebut dipasang hanya pada AVD API30 baru, tidak menimpa instalasi pemilik.
Uji buka Songs, detail dan kembali pada APK AAB asli: **PASS**.

## Perubahan

- App Open dahulu hanya sekali per proses dan bisa menutup loading sebelum4s.
  Sekarang fresh task/activity setelah penutupan mendapat peluang baru; Back
  dari Home menyelesaikan/menghapus task. Resume/rotasi tidak membuat peluang.
  Lottie berlangsung4s dari first frame. Di akhir window, ready creative tampil;
  jika consent/load gagal/tidak siap, lanjut content tanpa iklan terlambat.
- Cache App Open dipertahankan/dipreload pada permukaan pasif aman, berbeda
  dari inventory/journal/counter navigasi dan output. Gap15s tidak diterapkan
  antar fresh App Open entries. Reboot bersih tidak dianggap in-flight App Open;
  interrupted App Open mempertahankan history tanpa quarantine1h baru. Proteksi
  clock rollback dan kebijakan navigasi/output yang lama tetap dipertahankan.
- Pada API30 crash nyata `NoSuchMethodError BigInteger.longValueExact()` di
  ScoreTime berhasil direproduksi. Pengganti menggunakan bitLength<=63 lalu
  toLong, mempertahankan overflow/rounding integer yang sama. Tes batas Long
  positif/negatif dan semua score/sample/nanosecond boundary lulus.
- Hand: fallback Preview+Analysis kini memiliki overlay landmark Compose
  dengan transform sensor-to-view resmi CameraX. Cleanup candidate VideoCapture
  diperbaiki. Empat hasil nyata lambat dapat memakai budget input450ms yang
  terbatas; satu cold spike tidak mengubah profil. Profil cepat180ms tetap.
  Recording overlay juga mengikuti budget hasil lambat tersebut. Startup effect
  yang tidak siap setelah6s mencoba dua-stream fallback setelah inference selesai;
  harus ada hasil model baru sebelum ready, tanpa memalsukan readiness.

Referensi: [App Open resmi](https://developers.google.com/admob/android/next-gen/app-open),
[transform PreviewView](https://developer.android.com/reference/androidx/camera/view/PreviewView),
[emulator otomatis test device](https://developers.google.com/admob/android/next-gen/test-ads).
QA memakai unit demo. Smoke artefak produksi hanya pada Android Emulator yang
diidentifikasi SDK sebagai test device; tidak klik creative/iklan produksi.

## Validasi dan batas yang belum selesai

- Debug dan release build/JVM: PASS, app103 tes; music137 tes PASS.
  Lint debug dan release lintVital yang dieksekusi tidak menghentikan build.
- R8 QA API36: tiga fresh task dalam PID sama masing-masing menerima SDK
  impression App Open; background return, recreation dan interrupted-loading
  tidak menghasilkan ad baru/terlambat: PASS. Log mencatat empat detik loading.
- API30 720x1600/density320 RAM1536MB, Google APIs x86_64, SwiftShader;
  API36 POCO_F5_PRO AVD adalah emulator, bukan perangkat POCO fisik.
  Image API30 resmi diunduh/verifikasi checksum; AVD baru tidak mengubah config
  AVD lama. Tidak uninstall/wipe/clear data atau reset consent/history.
- Songs API30 sebelum fix: crash; sesudah fix: buka/detail PASS, termasuk
  APK yang berasal dari AAB final. Tidak ada crash BigInteger pada smoke final.
- Pengujian otomatis preview/core playback pada emulator API30 gagal menemukan
  state/tombol Pause yang diharapkan. Ini belum ditutup sebagai PASS.
- **Hand API30 pada APK AAB final belum melewati assertion model/audio readiness**:
  preview dan sampel0 tangan teramati, tetapi status tetap loading. Fallback
  sudah diimplementasikan; hasil ini tidak boleh diklaim sebagai dukungan lama
  yang sepenuhnya lulus. Verifikasi fisik hardware lama wajib sebelum promosi.
- Kualitas audio perangkat, positive gesture tracking pada hardware lama,
  durasi export panjang dan runtime16K tidak diuji ulang/lulus otomatis.

## Preservasi / serah-terima

Tidak ada perubahan schema Room, ID/karya/favorit, model task, assets/musik
first-party, program/timbre/palette, FPS export, AdMob IDs atau signing identity.
Perubahan timing Hand hanya pada fallback/hasil nyata lambat. Legacy happy-path
tetap default. Original Mythic inputs dan handover sebelumnya dilindungi hash.
Tidak ada Git repository; tanpa init/commit/push/reset/clean.

Path/ukuran/hash artefak ada di `ARTIFACTS.json`. Manifest dan evidence index
di folder report ini; bulk evidence, SDK image, APK/AAB, cache dan secrets tidak
masuk DELTA. Integrity JSON berada di `handover/fix_appopen_r4/`.
[Checklist Internal Testing](OWNER_UAT_ID.md). **STOP - AWAIT OWNER INTERNAL REVIEW**.
