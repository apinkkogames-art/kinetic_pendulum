# Pemeriksaan pemilik · Neon Orbit

1. Setelah fetch/merge `main`, jalankan `:app:testDebugUnitTest :app:assembleDebug :app:lintDebug` dengan parameter QA dan APK pemilik yang sama seperti build sebelumnya. Pastikan ketiganya sukses.
2. Pasang APK debug terbaru di ponsel. Periksa ikon launcher dan layar Home: logo berbentuk **orbit lingkaran terbuka dengan bandul diagonal**, bukan rangka segitiga. Periksa juga setelah memulai ulang aplikasi.
3. Cek Home pada lebar 360dp dan 393dp serta ukuran font normal dan 1,3×: tulisan, tombol, dan gambar tetap terbaca serta bisa di-scroll.
4. Periksa Composer, Template, Creations, Settings, Hand dan Face. Kontrol tetap berfungsi; warna antarmuka hitam dengan hijau mint/cyan. Coba Tap tempo dan pastikan BPM berubah.
5. Buat video pendek dari Composer, Hand dan Face. Putar file hasilnya: watermark berjudul `Kinetic Music: Pendulum`, berwarna hijau mint/cyan, terbaca di latar terang maupun gelap dan tidak memotong subjek penting. Rekam Hand/Face dengan izin kamera sebagaimana penggunaan biasa.
6. Buka kreasi tersimpan lama, mainkan musik, ekspor WAV/MP4, dan periksa pilihan 19 pola, 20 instrumen serta 8 palet. Jangan hapus data aplikasi saat menguji.
7. Konfirmasikan kesesuaian logo baru dan kirim tangkapan layar atau catatan jika ada tepi terpotong, kontras rendah, atau watermark yang masih berwarna lama.

APK debug yang diharapkan: `D:\\PROJECT\\KINETIC_PENDULUM_ARKHDEV_NEW_APP\\app\\build\\outputs\\apk\\debug\\app-debug.apk` (cek lokasi sebenarnya dari Gradle). APK belum tersedia dalam handover ini; byte dan SHA-256 harus dihitung setelah build lokal.
