# Release 2.4.8 / 40 - Internal Testing

Upload `Kinetic_Pendulum_Melody_2.4.8_40_RELEASE.aab` ke Internal Testing
pada entri Mythic yang sama. Package `com.akrh.mlb_guide`, signing asli.
Promosikan setelah uji perangkat ini lulus; jangan clear data aplikasi utama.

- [ ] Songs pada Android11: katalog, detail, preview/pause/stop, gunakan lagu,
  simpan/buka kembali dan ekspor. Crash durasi lagu sudah direproduksi dan
  diperbaiki; smoke dari APK hasil AAB pada API30 lulus buka/detail.
- [ ] App Open: tutup lewat Back dari Home, lalu buka lagi. Lottie empat detik,
  kemudian App Open bila SDK/consent/creative siap. Ulangi. Minimize lewat Home
  lalu kembali: tidak ada App Open. Minimize saat loading: tidak ada ad terlambat.
  First-install/onboarding tetap tidak menampilkan App Open.
- [ ] Hand pada HP lama: kamera tampil, model siap, garis mengikuti tangan,
  1-4 jari memainkan chord, open-five berhenti, mode dua tangan tetap bekerja.
  Emulator API30 masih gagal pada assertion kesiapan Hand, sehingga langkah
  ini WAJIB dikonfirmasi di perangkat sebelum promosi Production.
- [ ] Face, Composer, Songs, template, favorit, Save/Reopen, undo/redo,
  WAV/MP4 dan karya lama tetap benar. Uji speaker/headphone pada perangkat.
- [ ] Native introduction/daftar, Back3/90s, export/recording interstitial dan
  UMP tetap benar. App Open tidak mengubah counter/cooldown navigasi/output.

Isi PASS/PARTIAL/FAIL, model HP/Android, langkah terakhir dan screenshot bila
masih gagal. Build bertanda tangan dan bundle valid tidak berarti owner UAT PASS.
