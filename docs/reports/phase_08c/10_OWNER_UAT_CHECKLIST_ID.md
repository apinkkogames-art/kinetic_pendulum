# Checklist UAT pemilik —08C

Status awal: OWNER UAT PENDING. Gunakan APK final berlabel NOT_UPLOAD_DEMO pada laporan03; ini bukan pendapatan iklan produksi.

- [ ] Pastikan nama Kinetic Music: Pendulum / PalapaDevStudio benar dan Settings tidak menampilkan Firebase QA, Terms palsu atau tombol placeholder.
- [ ] Pembukaan pertama: selesaikan onboarding/consent resmi bila diwajibkan. App Open tidak menumpuk di atas form.
- [ ] Dari Home setelah cache siap, tekan Home lalu buka kembali (termasuk jeda pendek). Ulangi beberapa kali. Dari pembukaan kedua, App Open dievaluasi tanpa syarat membuat musik dan tanpa cooldown antar-App-Open. Periksa juga return dari Templates/Songs/My creations dan standby setelah layar dibuka kembali.
- [ ] Kenali skip yang sah: belum ada creative/no-fill/offline, proses Android sudah mati, consent belum selesai, creative kedaluwarsa, atau pekerjaan terlindungi. Interstitial-to-App-Open masih memiliki proteksi lintas format. Tidak ada jaminan fill pada setiap pembukaan.
- [ ] Saat musik/editor/kamera/recording/export/permission/privacy options aktif, tidak ada App Open yang menyela. Tidak ada ad terlambat setelah Anda mulai berinteraksi dengan Home.
- [ ] Mainkan/pause musik, edit lalu Save/Reopen. Periksa kreasi/favorit yang dipulihkan. Dengarkan speaker/headphone pada volume yang biasa digunakan; laporkan crackle/distorsi, jangan menyimpulkan dari tes PCM saja.
- [ ] Export WAV30 detik dan MP415 detik; buka file hasil dan periksa audio/motion. Video tetap720x1280/30fps, tidak mengikuti pilihan FPS live.
- [ ] Buka Hand/Face, gunakan gerakan nyata dan uji recording/save/share. Bukti kesiapan model tanpa gerakan bukan bukti seluruh alur performance/recording lulus.
- [ ] Uji delapan bahasa dan scroll Settings/Privacy/About; cek teks panjang/font1.3, safe area serta kontrol yang terpotong. Terjemahan masih memerlukan proofreading native.
- [ ] Periksa optional Firebase analytics/diagnostics defaultOFF, Privacy Policy terbuka, dan Ad Privacy Choices muncul saat UMP mewajibkannya. Form resmi regional tetap milik Google.
- [ ] Buat dua backup offline JKS; simpan password/alias terpisah. Jangan kirim private key/password ke chat atau ZIP.

Balas PASS/PARTIAL/FAIL beserta langkah, layar, bahasa, dan kejadian yang ditemukan. Tidak ada izin upload Play atau fase berikutnya dari checklist ini.
