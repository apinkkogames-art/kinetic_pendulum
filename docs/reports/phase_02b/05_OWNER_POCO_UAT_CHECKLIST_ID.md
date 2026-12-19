# PHASE 02B — UAT owner POCO (PENDING)

Hasil engineering tidak menggantikan pengujian dan keputusan owner. Gunakan AVD
**POCO_F5_PRO** yang ada atau perangkat fisik; jangan clear data/wipe/reinstall bersih.

```powershell
Set-Location D:\PROJECT\KINETIC_PENDULUM
.\RUN_POCO_F5_PRO_KINETIC.ps1 -ApkPath 'D:\PROJECT\KINETIC_PENDULUM\handover\phase_02b\Kinetic_Music_Pendulum_02B_MP4_Export_debug.apk'
```

1. Buka My Creations dan pastikan komposisi lama masih ada dan parameternya benar.
   Buka template, ubah BPM/bola/instrumen/pola/palet tanpa Save. Export harus memakai
   edit saat ini; judul file tidak boleh mengubah nama komposisi.
2. Export menampilkan pilihan Audio (WAV) dan Video (MP4). WAV tetap menyediakan
   pilihan lokasi. MP4 menampilkan Portrait 9:16, 720×1280, 30fps, audio termasuk,
   nama file, estimasi ukuran dan kebijakan foreground/pause.
3. Ekspor MP4 15/30/60/120 detik. Tunggu MP4 SAVED; periksa nama aktual, ukuran,
   durasi terukur dan lokasi Movies/Kinetic Music/. Sedikit padding AAC dicatat;
   video harus bergerak dari awal, tegak dan tidak menjadi slideshow.
4. Ulang Pendulum, Flower, Wave, Orbit, Helix Bloom serta seluruh 19 mode untuk
   review visual owner yang masih terbuka. Periksa ekstrem 2/12 bola, delapan palet,
   intensitas glow rendah/tinggi, rod/trail dan batas objek di frame.
5. Dengarkan Piano, Music Box, Kalimba, Warm Glass, Guitar/Koto/Flute; lanjutkan
   review 20 model. Periksa onset, pitch, sinkronisasi awal/tengah/akhir, fade dan
   tidak ada pop/tail senyap panjang. Master 0 memang senyap tetapi track AAC ada.
6. Tap Play / Open, geser posisi pada player asli, lalu Share. Pastikan video dapat
   dibuka di aplikasi tujuan. Mengirim berkas ke orang lain adalah tindakan owner.
7. Cancel pada awal, tengah dan akhir render; Try again harus mempertahankan
   pilihan. Tidak boleh ada file rusak yang dipublikasikan. Setelah sukses, Cancel
   yang terlambat tidak boleh menghapus hasil. Done dan Export another berfungsi.
8. Rotasi saat render: job yang sama bertahan. Home/background: render batal dengan
   pesan jelas. Buka ulang dan coba lagi. Tidak ada janji render di background.
9. Uji WAV lagi: 15/30/60/120, Play, Share, Cancel/Try again dan chosen-location.
   Jangan jalankan WAV bersamaan dengan MP4; aplikasi menolak job kedua.
10. Periksa setup/progress/Cancel/sukses dan nama panjang pada 360dp/393dp dan font
    1,0×/1,3×, keyboard, safe area, scroll dan TalkBack. Terjemahan tujuh locale
    tambahan berstatus UNVERIFIED_TRANSLATION sampai direview penutur asli.
11. Lakukan pengamatan perangkat fisik: suhu, respons Cancel, waktu render, memori,
    kualitas suara/visual dan ruang penyimpanan. Emulator tidak mewakili semuanya.

Catat setiap kasus: PASS/PARTIAL/FAIL, pola, instrumen, palet, durasi, perangkat/API,
dan gejala. **OWNER UAT PENDING. STOP setelah 02B; tidak ada fase berikut otomatis.**
