# UAT owner — Kinetic: Pendulum Melody 2.4.6 (38)

Status: **OWNER UAT PENDING**. Jangan uninstall atau clear data aplikasi lama.

1. Di Play Console aplikasi Mythic Coach, pastikan package `com.akrh.mlb_guide`,
   kode38 belum pernah digunakan dan lebih besar dari seluruh kode yang sudah
   diunggah. Periksa sertifikat **upload** terhadap SHA-256 di laporan.
   Keystore lokal dan AAB lama kode37 sudah dibandingkan; console belum diakses.
2. Unggah `Kinetic_Pendulum_Melody_2.4.6_38_RELEASE.aab` ke internal testing pada
   entri aplikasi lama. Pastikan nama listing **Kinetic: Pendulum Melody**,
   deskripsi, ikon, screenshot, kategori, deklarasi iklan, Data safety dan
   kebijakan privasi sesuai aplikasi musik yang sekarang. Firebase reporting
   sudah tidak termasuk; AdMob/UMP masih menggunakan data iklan.
3. Gunakan tester Android10/API29 atau lebih baru yang sudah memakai Mythic
   Coach dari Play. Perbarui melalui Play tanpa uninstall/clear data. Pastikan
   aplikasi membuka Kinetic tanpa crash atau permintaan login Firebase. Sistem
   mempertahankan sandbox lama; data game lama tidak dikonversi menjadi lagu.
4. Periksa nama/ikon launcher, onboarding, Home, Settings, About, Share with
   friends dan Privacy & Data. Pastikan tidak ada pilihan analytics/diagnostics.
   Pilihan privasi iklan harus tetap mengikuti formulir resmi UMP bila tersedia.
5. Buat komposisi singkat, Play/Pause, ubah instrumen/pola/palet, simpan,
   tutup/buka ulang, lalu buka kreasi tersebut. Pastikan hasil tetap tersimpan.
   Uji Songs dan score editor, undo/redo, serta favorit yang Anda buat saat UAT.
6. Ekspor WAV dan MP4; dengarkan hasil dan periksa file dapat dibagikan. Periksa
   fitur Hand/Face yang sudah ada beserta izin kamera, rekaman dan Save/Share.
   Pengujian kamera/video/audio menyeluruh tidak diulang untuk repack ini.
7. Pastikan kreasi atau media yang telah ada pada instalasi Kinetic lain tetap
   ada di aplikasi tersebut. Perubahan package ID ini tidak memindahkan sandbox
   `com.arkhdev.kineticpendulum` ke `com.akrh.mlb_guide`.
8. Untuk developer QA gunakan APK **ISOLATED_DEMO_QA** dengan ID demo resmi dan
   package `.monetizationqa`. Jangan klik iklan produksi untuk menguji rilis.
   Periksa Home/Settings/Privacy pada 360dp dan393dp serta font1.0×/1.3×.
9. Iklan produksi memerlukan konfigurasi/kelayakan app dan unit di akun AdMob.
   Cocokkan App ID dan unit Native/App Open/Interstitial dengan laporan.
   Ketersediaan iklan dan persetujuan Play bukan hasil pengujian lokal.

Kirim keputusan owner: **PASS / PARTIAL / FAIL**, versi/perangkat, langkah
reproduksi dan hasil yang berbeda. Tidak ada upload atau rollout otomatis.
