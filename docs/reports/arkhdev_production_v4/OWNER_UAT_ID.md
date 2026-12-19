# Checklist UAT pemilik — ARKHDEV Production V4

1. Pilih listing Google Play dengan package `com.arkhdev.kineticpendulum`.
   Periksa App integrity dan pastikan sertifikat upload SHA-256 cocok dengan
   `03:29:A5:C2:3B:A8:28:FB:EB:92:1F:54:64:FC:74:03:91:CB:EF:52:AE:00:56:5F:2F:AB:FA:3B:43:EE:91:F9`.
2. Gunakan `Kinetic_Pendulum_Music_PRODUCTION_v4.aab`. Setelah Play Console
   memprosesnya, pastikan tampil `versionCode 4`, `versionName 2.4.9`,
   target API 36, dan status dukungan ukuran halaman 16 KB di App Bundle Explorer.
3. Pada perangkat dengan closed test code 3 dari listing yang sama, lakukan
   pembaruan dari track pengujian yang dituju. Periksa kreasi lama, favorit,
   preferensi, serta bahwa aplikasi bisa membuat dan membuka proyek baru.
4. Dari Settings, tekan Rate us dan periksa bahwa Play Store membuka listing
   `com.arkhdev.kineticpendulum`. Periksa juga menu About dan tautan privasi.
5. Pada perangkat uji AdMob, periksa UMP sesuai wilayah dan konfirmasi
   App Open, Native dan Interstitial masuk di penempatan yang sudah berlaku.
   Uji demo tetap memakai unit Google demo. Periksa asosiasi aplikasi ARKHDEV
   dan status penayangan di akun AdMob.
6. Jalankan Play/Pause, preview Songs, Save/Reopen, serta ekspor WAV dan MP4.
   Periksa kamera Hand dan Face serta output rekaman pada perangkat fisik.
   Jika tersedia, ulangi smoke test di perangkat dengan page size 16 KB.
7. Catat hasil `PASS`, `PARTIAL` atau `FAIL` dengan model perangkat, versi
   Android, track, dan langkah yang memunculkan masalah.
