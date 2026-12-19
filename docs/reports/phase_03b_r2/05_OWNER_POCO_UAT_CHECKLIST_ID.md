# PHASE 03B-R2 — UAT owner POCO (PENDING)

Penilaian: isi PASS / PARTIAL / FAIL sendiri. Hasil build dan angka PCM bukan
persetujuan kelancaran gerak atau kualitas suara. Jangan uninstall, clear data,
wipe, atau menimpa kreasi lama.

```powershell
Set-Location D:\PROJECT\KINETIC_PENDULUM
.\RUN_POCO_F5_PRO_KINETIC.ps1 -ApkPath 'D:\PROJECT\KINETIC_PENDULUM\handover\phase_03b_r2\Kinetic_Music_Pendulum_03B_R2_Performance_debug.apk'
```

Runner historis masih menunjuk APK lama secara default; gunakan `-ApkPath` di atas.
Periksa serial dengan `adb devices` dan `adb -s SERIAL emu avd name` setiap sesi.

1. Periksa tiga kreasi lama, judul, konfigurasi dan isi score; buka tanpa menyimpan
   ulang. Pastikan versi 03B-R2. Simpan percobaan hanya sebagai salinan baru.
2. Mainkan Pendulum, Flower, Wave, Orbit; kemudian 12 bola, BPM 180, delta 4,
   glow 100 pada pola mahal seperti Spiral dan Lissajous Loom. Coba normal dan
   expanded player. Catat freeze, stutter, perangkat/API dan durasi.
3. Saat Play, drag Balls/BPM/delta, ganti instrumen dan palet, buka/tutup editor,
   Pause/Resume/Reset, pindah Home, background lalu kembali. Background harus
   berhenti; kembali tidak memutar otomatis. Tidak ada dua audio bertumpuk.
4. Bandingkan Piano, Sitar, Flute dan Tabla pada app Master 50 dan 100. Catat
   MEDIA volume yang nyaman lalu maksimum secara manual; Codex tidak mengubahnya.
   Bandingkan speaker/headphone jika tersedia dan Android fisik jika tersedia.
   Catat crackle/dropout, keras/pecah, perubahan karakter, bagian dan waktunya.
5. Dengarkan pasangan `baseline_*` / `post_verified_*` di
   `handover\phase_03b_r2\evidence_optional\`. `*_loopback_*` adalah output emulator
   sebelum rute speaker Windows; file lain adalah PCM internal. Semua pasangan
   harus dinilai pada rute/volume host yang sama. File `post_final_*`,
   `post_release_*`, dan `span_candidate_*` adalah percobaan yang tidak dikirim
   sebagai APK final. Guard masih membatasi overload;
   jangan menganggap angka clipping 0 berarti tak ada distorsi yang terdengar.
6. Songs: preview satu lagu sampai akhir, Use This Song, edit note/rest/phrase,
   Undo/Redo (hingga 64 state), audition, Save, Reopen dan Save as New. Pastikan
   12 lagu, 19 Templates/pola, 20 program instrumen dan 8 palet tetap tersedia.
7. Ekspor score edit WAV 30s dan MP4 15s. Dengarkan musikalitas yang sama pada
   output live, WAV dan MP4; perhatikan sinkronisasi dan fade akhir. Coba
   Cancel/Retry. UAT panjang 02B/60–120s yang belum diterima tetap terbuka.
8. Periksa tampilan Hyper Magenta, shell/canvas hitam, bahasa dan aset lama.
   Tidak ada fitur layering instrumen baru; semua layer memakai instrumen global.

Catat: langkah, konfigurasi, hasil, rute audio, MEDIA/host volume, durasi dan waktu
kejadian. Jangan membagikan ekspor ke penerima tanpa keputusan owner.

Verdict owner: ____ · Tanggal: ____ · Perangkat/rute: ____ · Catatan: ____.

STOP — tunggu penerimaan owner; tidak memulai 03C/kamera/monetisasi/release.
