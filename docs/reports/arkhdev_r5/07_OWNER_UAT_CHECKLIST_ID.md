# Checklist owner — FINAL R5 · OWNER UAT PENDING

Gunakan `handover\arkhdev_r5\Kinetic_ARKHDEV_R5_DEMO_QA.apk` untuk pengujian. APK ini memakai tiga ad unit demo resmi; AdMob App ID owner tetap digunakan untuk konfigurasi UMP. Jangan instal APK release produksi untuk QA iklan, jangan klik konten iklan, dan jangan upload AAB ke Play. Tombol tutup resmi iklan boleh digunakan.

- [ ] Tinjau ikon baru di launcher POCO, splash sistem, Home dan onboarding. Periksa preview 48/72/192/512 px serta circle/squircle/rounded-square di `handover\arkhdev_r5\icon\`. Pastikan bentuk/gap atas-kanan, pivot, bola, magenta/violet/cyan dan latar hitam disetujui. Themed icon mengikuti warna sistem bila fitur tersebut dipilih sendiri oleh owner.
- [ ] Pastikan kreasi/favorit yang sudah ada tetap tersedia. Buat satu kreasi QA sendiri; Play/Pause, Save/Reopen/Save as New, editor, undo/redo, layer/instrumen/pola/palet dan Songs tetap sesuai harapan. Hapus hanya kreasi QA yang identitasnya Anda kenal.
- [ ] Dengarkan speaker dan headphone pada volume yang Anda pilih, termasuk volume tinggi bila nyaman. Catat distorsi, crackle, sinkronisasi dan jeda. Peak/underrun otomatis tidak menggantikan pemeriksaan pendengaran.
- [ ] Ekspor WAV/MP4 pendek dan panjang, putar sampai selesai, periksa sinkronisasi dan Share Sheet. Profil MP4 tetap 720×1280/30 fps. Jangan menganggap uji 30 detik WAV/15 detik MP4 membuktikan semua durasi.
- [ ] Uji izin kamera ditolak, diberikan dan dicabut melalui kontrol Android untuk Kinetic saja. Hand/Face harus menjelaskan status izin dan pulih tanpa kehilangan kreasi. Jangan mengubah izin aplikasi Privacy Display Screen Filter.
- [ ] Uji gestur Hand dan gerakan wajah Face secara optik, kalibrasi, diam/kehilangan tracking, rekaman pertama/kedua, Save/Share dan pemutaran hasil. Bukti pipeline dengan kontrol sintetis bukan bukti deteksi gestur optik.
- [ ] App Open tidak muncul pada first-ever/onboarding atau warm resume. Cold process yang memenuhi syarat boleh menampilkan demo dalam window startup yang dibatasi; consent/no-fill/lifecycle/guard boleh menyebabkan skip. Jangan reset journal untuk memaksa show.
- [ ] Setelah rekaman Hand/Face valid, Save/Share tetap tersedia saat interstitial skip. Tidak ada cooldown rekaman 90 detik. Floor fullscreen 15 detik dan cap interstitial 8/jam tetap berlaku. Catat placement dan callback yang benar-benar diamati, bukan asumsi impression.
- [ ] Periksa Privacy & Data, pilihan analytics/diagnostics, Privacy Choices saat tersedia, policy Google Sites, About dan alamat `akrh.dev08@gmail.com`. Analytics/diagnostics adalah pilihan terpisah; jangan mengubah pilihan hanya untuk membuat QA lulus.
- [ ] Uji pilihan UMP sesuai wilayah Anda; bila diperlukan, uji EEA/US-state dengan build demo khusus yang konfigurasi QA-nya terdokumentasi. Status dashboard/message tidak membuktikan seluruh serving regional.
- [ ] Dengan pengaturan jaringan yang Anda kendalikan sendiri, uji offline lalu reconnect. Musik, simpan dan ekspor tetap berfungsi; link policy menjelaskan kondisi offline. Codex tidak mengubah setting jaringan global.
- [ ] Tinjau delapan locale secara bahasa, scrolling, safe area dan font 1.0×/1.3× pada 360/393dp. Switching otomatis dan audit string bukan proofreading profesional.
- [ ] Sebelum aset listing digunakan di masa depan, perbarui header ikon lama yang masih terlihat pada feature graphic dan delapan screenshot historis. File tersebut hanya diaudit, tidak diterbitkan atau diubah oleh R5.
- [ ] Buat/verifikasi dua backup JKS terenkripsi pada media berbeda dan uji restore di lingkungan owner. Gunakan key yang sama, alias `kinetic_arkhdev_upload`; cocokkan fingerprint publik. Jangan kirim password/JKS melalui chat atau DELTA. Backup/restore tetap OWNER_ACTION_PENDING sampai terbukti.
- [ ] Runtime native 16 KB membutuhkan perangkat/emulator dengan page size 16384. POCO yang diuji ber-page 4096; validasi ELF/ZIP statis tidak membuktikan runtime 16 KB.
- [ ] Selesaikan kelayakan akun developer secara resmi. PLAY_UPLOAD_AUTHORIZED=false; PLAY_ACCOUNT_ELIGIBILITY=UNRESOLVED; ADMOB_STORE_ASSOCIATION=UNVERIFIED. Signed technical release candidate bukan persetujuan Google Play atau jaminan tayang.

Laporkan PASS/PARTIAL/FAIL per item. STOP — AWAIT OWNER REVIEW.
