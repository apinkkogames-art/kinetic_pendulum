# Panduan owner — satu Firebase production project dan QA aman

**Konfigurasi asli sudah tersedia dan dipakai. Tidak perlu membuat project Firebase lain atau mendaftarkan `.debug`.** Project owner: **Kinetic-Music-Pendulum**; client terdaftar: **`com.kineticmusic.pendulum`**.

## Build yang benar

Pertahankan file asli di `D:\PROJECT\KINETIC_PENDULUM\app\google-services.json`. Jangan kirim kata sandi, server key atau service-account JSON. File ini tidak dimasukkan ke DELTA dan tidak perlu dibuat ulang. Build QA:

```powershell
Set-Location 'D:\PROJECT\KINETIC_PENDULUM'
.\gradlew.bat :app:assembleFirebaseQa -PkineticFirebaseVariant=firebaseQa
```

`firebaseQa` menggunakan **`com.kineticmusic.pendulum`**, label **Firebase QA**, flag **testOnly**, sertifikat debug yang sudah ada, serta client produksi yang cocok. Ini APK pengujian, bukan APK release/Play. Aplikasi debug biasa tetap **`com.kineticmusic.pendulum.debug`** dan telemetrinya sengaja nonaktif karena tidak didaftarkan pada Firebase. JSON produksi tidak mendukung `.debug`. Build biasa tetap:

```powershell
.\gradlew.bat :app:assembleDebug
```

Jangan memasang QA menimpa aplikasi produksi yang sudah ada atau berbeda sertifikat. Pada POCO saat tes, package produksi belum ada; varian QA dipasang sebagai aplikasi baru dan `.debug` lama tidak diganti. Jangan uninstall/clear data untuk mengatasi konflik. Script `scripts\phase_08a\verify_firebase_qa.py` memeriksa identitas/sertifikat/testOnly dan menolak aplikasi produksi yang bukan QA milik sesi ini.

## Hasil Firebase yang sudah terbukti

Firebase asli berhasil diinisialisasi pada POCO fisik. Usage analytics dan Diagnostics/performance default mati, diuji terpisah, dapat dicabut dan dipulihkan mati. Owner sudah mengonfirmasi dua event di DebugView pada **17:23:33–17:23:50 WIB, 14 November 2026**: `home_feature_select`, `composer_open`, dengan `build_mode=firebase_qa`. Analytics backend: **PASS — pengamatan owner**.

Crashlytics dan Performance berhasil diinisialisasi/dikontrol di client; penerimaan dashboard masing-masing **belum terverifikasi**. Tidak ada test crash atau exception palsu. Uji crash debug terisolasi memerlukan persetujuan khusus; jangan membuat aplikasi reguler crash untuk membuktikan dashboard.

Jika pengujian DebugView berikutnya memang diperlukan, verifikasi perangkat dengan `adb devices -l`, gunakan varian QA yang benar, aktifkan Usage analytics secara sadar, lalu gunakan properti debug yang hanya menargetkan package itu. Pada sesi ini properti sementara sudah dipulihkan dan pilihan pelaporan sudah dimatikan. Pengujian ulang terarah dapat dijalankan pada POCO yang serialnya sudah diverifikasi:

```powershell
py -3 scripts\phase_08a\verify_firebase_qa.py --serial df286ab3 --physical
```

Script menolak perangkat bertipe salah, menolak overwrite instalasi tak dikenal, memeriksa signer, mengaktifkan mode DebugView secara terbatas, lalu memulihkan properti sebelumnya. Jangan menjalankan ulang tanpa kebutuhan; dua event cukup untuk bukti awal. Gunakan serial aktual bila perangkat berubah. Tidak ada pengaturan volume, refresh rate, jaringan atau font OS yang diubah.

QA memberi label build_mode dan version suffix, bukan user ID. Periksa developer-traffic data filter di Analytics agar traffic pengembang tidak mencemari laporan/BigQuery; debug mode saja tidak menjamin semua tujuan data sudah mengecualikannya. Codex tidak mengubah filter Console atau membuat project baru.

## UMP, kebijakan dan gate

Sample AdMob App ID tetap milik Google untuk debug/QA. Owner AdMob Privacy & messaging/message REQUIRED belum diverifikasi. Jangan mengganti dengan ID produksi atau memuat iklan untuk menguji fondasi 08A. Form hanya boleh resmi UMP; Privacy options muncul jika UMP mewajibkan. Tidak ada reset otomatis atau debug geography yang ditebak.

GMA initialization masih ditahan karena SDK dapat preload saat initialize sementara 08A melarang request/preload. Firebase yang sudah benar tidak membuka gate iklan. Audience/preload decision tetap item terbuka, bukan izin 08B.

URL HTTPS kebijakan privasi yang disetujui belum tersedia. Hosting/teks kebijakan, Data Safety, payload vendor otomatis dan proofreading delapan bahasa tetap gate 08C. Tidak ada URL contoh, release signing/AAB/publish, atau iklan produksi.

Referensi: [Firebase setup](https://firebase.google.com/docs/android/setup), [DebugView](https://firebase.google.com/docs/analytics/debugview), [UMP](https://developers.google.com/admob/android/next-gen/privacy). STOP — AWAIT OWNER REVIEW.
