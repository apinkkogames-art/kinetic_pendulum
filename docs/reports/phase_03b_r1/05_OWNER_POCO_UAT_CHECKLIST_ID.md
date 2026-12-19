# UAT owner POCO — PHASE 03B-R1 / PENDING

Penilaian visual premium dan kualitas musik tetap keputusan owner. Jangan uninstall,
clear data atau wipe AVD. APK memakai package dan sertifikat debug yang sama.

```powershell
Set-Location D:\PROJECT\KINETIC_PENDULUM
.\RUN_POCO_F5_PRO_KINETIC.ps1 -ApkPath 'D:\PROJECT\KINETIC_PENDULUM\handover\phase_03b_r1\Kinetic_Music_Pendulum_03B_R1_Premium_Studio_debug.apk'
```

1. Pastikan tiga kreasi lama masih ada. Buka tanpa menyimpan ulang, cocokkan suara,
   nama dan konfigurasi. Periksa versi03B-R1 di About.
2. Bandingkan Home/Songs/Detail/Templates/My creations/Settings/Composer/dialog dengan
   contact sheet sebelum/sesudah. Nilai konsistensi tombol, ikon, warna, keterbacaan
   dan manfaat artwork. Periksa pressed/selected/disabled pada tombol dan chip.
   Koreksi terakhir: gambar pendulum pada hero harus menyatu dengan latar tanpa
   kotak hitam. Di Songs, Favorites dan jumlah lagu harus berada di satu baris
   ringkas tanpa jarak vertikal berlebihan; coba aktif/nonaktifkan Favorites.
3. Songs → Neon Nocturne → Use This Song → Edit arrangement. Pastikan My Version
   jelas. Pilih Intro/Main A/Variation B/Outro; perhatikan offsets dan isi nada berbeda.
4. Add note/rest, pilih event, ubah pitch±1, posisi, durasi, velocity dan layer; hapus.
   Coba melewati batas section, pitch atau velocity: edit harus ditolak tanpa mengubah
   skor. Audition memainkan versi saat ini; setiap edit menghentikan audition.
5. Phrase → Copy bar; pindah posisi/section lalu Paste here. Duplikasikan bar ke bar
   berikutnya, transpose, Clear bar. Copy section lalu paste ke section yang cukup
   panjang. Collision identik harus memberi pesan; Replace range meminta konfirmasi.
6. Lakukan setidaknya30 perubahan, Undo sampai skor awal dan Redo sampai akhir.
   Undo lalu edit baru: Redo harus nonaktif. Save tidak menghapus history sesi;
   reopen/restart mengawali history baru dengan skor tersimpan yang sama.
7. Back ke Composer: edit tetap ada. Back keluar komposisi: coba Keep Editing,
   Discard, lalu Save. Simpan dengan nama baru; restart dan Reopen. Save as New
   menghasilkan salinan terpisah. Original12 Songs harus tetap sama.
8. Export WAV30s dan MP415s dari versi edit; buka dan dengarkan/lihat. Pastikan
   perubahan nada ikut keluar. Coba Share (pilih penerima hanya bila owner ingin
   mengirim), Cancel/Retry dan export lain. UAT02B durasi panjang tetap terpisah.
9. Periksa19 mode/19 Templates,20 instrumen,8 palet dan kontrol live; bandingkan
   sebelum/sesudah mengedit skor. Coba pause, background, kembali dan expanded player.
10. Uji360/393dp,font1.0/1.3,keyboard nama,landscape dan TalkBack. Pastikan Save,
    Export, Undo/Redo, Audition, event selection dan ± terjangkau, tidak terpotong,
    serta terucap/berperilaku benar. Laporkan screenshot, alur dan hasil per langkah.

Catat PASS/PARTIAL/FAIL setiap butir. Hasil otomatis, emulator dan waveform tidak
menggantikan UAT owner atau pengujian perangkat fisik. STOP di03B-R1.
