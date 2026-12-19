# Checklist UAT owner — FINAL R3

Status OWNER UAT PENDING. Pakai APK debug DEMO package com.arkhdev.kineticpendulum; jangan instal/jalankan APK release produksi untuk QA iklan, jangan klik iklan, dan jangan upload Play.

- [x] Key final sudah dibuat dengan persetujuan dan password tersembunyi owner; metadata/fingerprint diverifikasi. Jangan membuat ulang key untuk UAT biasa. Jangan kirim password melalui chat.
- [ ] Buat dua backup JKS terenkripsi di media berbeda; simpan password terpisah. Keystore otomatis terdahulu bukan key final.
- [ ] Pastikan aplikasi baru muncul independen, Privacy Filter dan aplikasi/data lama tetap ada; jangan uninstall/clear aplikasi lama.
- [ ] Buka Home/Composer, Play/Pause, ubah instrumen/pola/palet, dengarkan speaker/headphone pada volume pilihan Anda. Nol underrun otomatis tidak menggantikan pemeriksaan distorsi/sinkronisasi.
- [ ] Simpan kreasi QA baru, reopen/rename/delete hanya kreasi QA tersebut; favorit, undo/redo/editor/mixer tetap bekerja.
- [ ] Ekspor WAV/MP4, periksa audio/video dan Share Sheet; uji durasi panjang secara terpisah, tidak hanya30/15detik.
- [ ] Uji izin kamera ditolak lalu diberikan; Hand/Face tracking optik dan kontrol/rekaman pertama/kedua. Bukti otomatis sebelumnya memakai input musik sintetis, bukan proof gestur optik.
- [ ] First-run tidak memaksa App Open; cold process setelah onboarding boleh mengevaluasi App Open; warm return tidak menampilkan App Open. Iklan boleh skip karena consent/offline/no-fill/guard.
- [ ] Pada recording selesai, Save/Share tetap tersedia walau iklan tidak siap/guard. Jangan memaksa iklan melewati15detik, cap8/jam atau pemulihan CLOCK.
- [ ] Buka Privacy & Data → policy Google Sites baru; About/Contact menunjukkan Arkh Dev dan akrh.dev08@gmail.com. Tidak ada Blogger/email lama.
- [ ] Tinjau pilihan UMP/Privacy Options. Form EEA reject/consent sudah diamati pada build test khusus; US-state dan semua kombinasi belum terbukti. Pelaporan Firebase tetap defaultOFF dan terpisah.
- [ ] Uji jaringan benar-benar OFF/reconnect dengan perubahan jaringan yang Anda kendalikan sendiri; musik/save/export harus tetap berfungsi dan policy memberi pesan sopan.
- [ ] Tinjau delapan bahasa, font besar dan scrolling. Switching/layout otomatis bukan proofreading seluruh terjemahan atau audit aksesibilitas.
- [ ] Perbaiki penyebutan banner/notifikasi pada policy publik sesuai produk aktual bila Anda setuju; source tidak memiliki Banner ID untuk dihapus.
- [ ] Verifikasi asosiasi store/app-ads.txt/serving pada akun resmi secara terpisah jika kelayakan developer sudah terselesaikan. Tidak ada izin upload pada tugas ini.

Laporkan hasil PASS/PARTIAL/FAIL per item. Tidak ada OWNER UAT PASS otomatis. STOP — AWAIT OWNER REVIEW.
