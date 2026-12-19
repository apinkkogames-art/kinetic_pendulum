# PHASE 06-R3 — UAT chord jari otomatis berkelanjutan

OWNER UAT PENDING. Konsep terbaru: jumlah jari memainkan chord otomatis; tidak perlu Play Chord atau downstroke. Iringan tetap OFF. Jangan uninstall/hapus data.

1. Hand Music → Start Camera → 1 Hand. Tahan 1 jari, lalu 2 → 3 → 4. Setiap pose yang jelas/stabil harus langsung memainkan atau mengganti chord tanpa tombol.
2. Tahan tiap pose 3 detik. Suara berlanjut; tidak menyerang ulang setiap frame. Saat berganti 1–4, chord lama bertahan sampai pose baru stabil lalu berganti dengan halus.
3. Buka lima jari: langsung STOP/senyap. Kepalkan: chord kelima. Ubah kepal → 1 → 2 → 3 → 4: musik berlanjut berganti chord, tanpa menekan Play Chord.
4. Ulangi menggunakan tangan satunya dalam 1 Hand. Dalam 2 Hands, LEFT memainkan chord dan RIGHT mengatur ekspresi. RIGHT saja memang senyap.
5. Tekan Release: harus tetap berhenti walau pose sama ditahan. Ubah pose atau gunakan Play Chord untuk melanjutkan. Lima jari terbuka tetap STOP.
6. Uji tangan keluar/masuk frame, ganti kamera, Fullscreen hide/unhide, dan Home/background: tidak ada nada tersangkut/sesi ganda. Watermark tetap kanan bawah.
7. Catat ada/tidaknya jeda antar-chord, lag, crackle, salah hitung jari dan label kiri/kanan. Periksa hasil rekaman nyata jika digunakan; kamera, skeleton, HUD, synth dan watermark harus sinkron.

Isi PASS/PARTIAL/FAIL per langkah. Uji sintetis tidak membuktikan tracking manusia atau kualitas speaker. UAT ekspor/player dan modul lama yang belum diulang tetap mengikuti checklist fase asli; butir iringan dan instruksi downstroke lama telah dibatalkan/diganti oleh keputusan ini.


Tambahan UI final (sudah AUTO TEST PASS pada POCO, tanpa mengklaim kualitas rekaman tangan nyata):

8. Fullscreen → Record → mainkan gestur → Stop recording → Save to gallery. Tombol Record/Stop tersedia di kiri bawah dan watermark tetap kanan bawah.
9. Buka My recordings untuk daftar tersendiri dengan thumbnail dan durasi. Putar rekaman; gunakan ⋮ untuk Bagikan atau Hapus. Open/Save a copy tersedia pada detail.
10. Hapus → Cancel harus mempertahankan video. Hapus → konfirmasi menghapus hanya video yang dipilih. Lokasi dokumen yang menolak penghapusan harus menampilkan error tanpa menghapus rekaman lain.

Uji otomatis akhir merekam kamera nyata dengan perintah musik sintetis, menyimpan dan mendekode MP4, serta menghapus hanya video QA yang baru dibuat. Semua rekaman sebelumnya dipertahankan. Owner tetap menilai kenyamanan, kualitas suara/video dan penggunaan rekaman nyata.
