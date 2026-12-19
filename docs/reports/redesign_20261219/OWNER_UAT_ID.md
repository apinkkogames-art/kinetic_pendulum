# UAT pemilik — redesign Kinetic Music: Pendulum

Persiapan di PC Windows dengan Android SDK 36 dan JDK 17: jalankan `.\gradlew.bat :app:testDebugUnitTest :app:assembleDebug`. Catat hasil dan lokasi APK. Build debug reguler bertanda `testOnly`, jadi pasang dengan `adb install -t -r .\app\build\outputs\apk\debug\app-debug.apk`. Paket baru terpasang berdampingan dengan aplikasi lama; jangan hapus data aplikasi lama.

1. Pastikan paket terpasang adalah `aulorganization.pendulum.music` dan judul aplikasi `Kinetic Music: Pendulum`; kreasi aplikasi lama tetap berada pada instalasi lama. Periksa Home pada lebar 360dp dan 393dp serta ukuran font 1.0× dan 1.3×; teks hero, tombol, navigasi, dan ad slot tidak terpotong.
2. Buat komposisi baru. Periksa warna dan kontras Home, Songs, Templates, Creations, Settings, dan Composer; kanvas animasi tetap hitam dan tidak tertutup elemen visual.
3. Composer → Simple → Tap tempo: ketuk tiap sekitar 500 ms dua kali (hasil sekitar 120 BPM), lalu ketuk teratur lagi. Ketukan terlalu cepat tidak mengubah tempo; tunggu lebih dari dua detik, lalu ketuk kembali untuk memulai pengukuran baru. Pastikan BPM, suara, perubahan belum disimpan, Simpan, buka kembali, dan undo/redo skor tetap masuk akal.
4. Periksa Play/Pause, 19 pola, 19 template, 20 instrumen, 8 palet, 12 lagu, favorit, Hand Music dan Face Music dengan izin kamera sesuai kebutuhan. Ekspor WAV dan MP4 dari komposisi uji, lalu putar hasilnya.
5. Setelah persetujuan iklan sesuai wilayah/perangkat, cek Native pada Home/Songs, Interstitial pada transisi yang memenuhi kebijakan aplikasi, dan App Open ketika membuka kembali. Semua harus kreatif **demo/test**, tidak mengganggu editor aktif atau kamera. Ketersediaan tayangan bergantung jaringan/consent.
6. Settings → Rate us harus menampilkan alasan penonaktifan selama demo. Cek tautan kebijakan privasi dan teks Share; tandai bila kontennya perlu disesuaikan untuk paket baru.

Kirim kembali hasil PASS/PARTIAL/FAIL beserta perangkat/API, catatan tampilan atau audio, dan langkah reproduksi untuk masalah. Belum ada hasil UAT perangkat dari lingkungan ini.
