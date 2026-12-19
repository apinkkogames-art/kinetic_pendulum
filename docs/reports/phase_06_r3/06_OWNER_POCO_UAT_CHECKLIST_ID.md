# PHASE 06-R3 — checklist UAT POCO fisik

**OWNER UAT PENDING.** Hasil otomatis tidak menggantikan persetujuan Anda. APK dipasang sebagai update dengan `adb install -r`; jangan uninstall atau hapus data. Perangkat terverifikasi: Xiaomi 24069PC21G, Android 16/API 36. Isi tanggal, kamera depan/belakang, pencahayaan, instrumen, volume musik dan volume media yang Anda pilih sendiri.

Keputusan owner terbaru: **lima jari terbuka selalu STOP/senyap; kepalan memainkan chord kelima**. Ini mengganti aturan kepal=Release pada prompt awal. Cara utama bermain tidak memerlukan tombol Play Chord.

Urutan awal: buka Hand Music Studio → Start camera → 1 Hand. Tunjukkan lima jari terbuka selama 10 detik: senyap/STOP. Kepalkan untuk chord kelima, tahan, lalu buka untuk berhenti. Untuk chord 1–4, tunjukkan jumlah jari, tunggu READY, turun sekali, diam, naik untuk re-arm, lalu turun lagi. Catat kenyamanan dan jumlah serangan yang terdengar.

| ID | Langkah / hasil wajib | PASS / PARTIAL / FAIL dan catatan |
|---|---|---|
| R3-U01 | Tahan 5 jari terbuka 10 detik: selalu STOP/senyap. Masing-masing 1–4 selama 10 detik: READY chord tanpa suara | ____ |
| R3-U02 | Ubah 5 → 3 → 1 tanpa menggerakkan pergelangan turun. Tidak ada serangan chord | ____ |
| R3-U03 | Chord 1–4: READY → turun sekali → diam → naik → turun sekali → buka 5 jari. Chord 5: buka → kepal → tahan → buka. Satu serangan per aktivasi; masuk frame dengan kepalan tertutup tetap senyap | ____ |
| R3-U04 | Ulangi tangan kanan fisik saja pada 1 Hand, kamera depan dan belakang. Perilaku sama seperti kiri; label anatomi benar | ____ |
| R3-U05 | 2 Hands: kiri memilih/strum, kanan tidak terlihat lalu masuk dan bergerak vertikal/horizontal. Kiri tetap terdengar; kanan mengubah volume/brightness tanpa menyerang chord | ____ |
| R3-U06 | Hanya kanan terlihat pada 2 Hands. Senyap dengan petunjuk untuk menunjukkan LEFT; tidak otomatis mengganti mode | ____ |
| R3-U07 | Piano, Electric Piano, Flute, Warm Glass; volume musik 60/70/100. Gunakan volume media nyaman lalu tingkat lebih tinggi yang biasa Anda gunakan. Strum berulang selama 30–120 detik pada speaker/headphone. Tidak crackle, distorsi, delay mengganggu atau nada tersangkut | ____ |
| R3-U08 | Rekam 15–30 detik dengan fase diam, strum, sustain, re-arm dan release. Kamera/skeleton/HUD/synth sinkron; fase diam awal tetap senyap. Periksa outline tepat pada jari nyata | ____ |
| R3-U09 | Periksa awal/tengah/akhir Hand MP4 depan/belakang dan Composer MP4 9:16. Signature KINETIC MUSIC terbaca, tidak terbalik/terpotong, tidak menutup HUD atau tangan penting | ____ |
| R3-U10 | Help, Sound & mode, ganti root/scale/bank/instrumen/mode, Play Chord/Release, kamera, rotasi, Home/kembali, rekam/cancel/retry, Galeri/SAF, Share/Open/player eksternal. Tidak crash, nada hantu, sesi ganda atau file duplikat. Perubahan setting saat READY tidak berbunyi sendiri | ____ |
| R3-U11 | Tiga kreasi lama pada perangkat yang menyimpannya: ID/isi/favorit tetap. Songs/editor/undo-redo, Single/Layered, Auto/30/60, WAV dan Composer MP4 tetap berfungsi | ____ |
| R3-U12 | Fullscreen menyembunyikan konfigurasi; Show controls menampilkannya lagi. Ulang saat bunyi/rekam. Tidak putus kamera/audio; Stop recording tetap dapat dijangkau; watermark tetap kanan bawah tanpa tertutup tombol | ____ |
| R3-U13 | Sound & mode → Harmonic accompaniment ON. Coba Pad/Pulse/Arpeggio, instrumen berbeda, volume default 30% relatif gestur, tempo/register/brightness. Iringan mengikuti chord/key/scale yang sama, mulai bersama gestur, berhenti bersama telapak terbuka/Release. Rekam dan putar untuk memeriksa iringan serta sinkronisasi | ____ |

Tambahan keselamatan intent: coba tremor ringan, tangan masuk sambil bergerak, putaran telapak, silang/occlusion, keluar/masuk frame dan pindah kamera. Semuanya harus menunggu READY dan strum yang disengaja. Jika downstroke nyaman terlewat atau gerakan kamera menimbulkan serangan, tuliskan langkah pengulangan. Jangan menilai speaker senyap hanya dari screen recording Android; kebijakan audio capture dapat berbeda.

Catatan interaksi owner selama debugging: owner mengonfirmasi tombol bantu berbunyi, lalu versi baru downstroke berbunyi dan lima jari terbuka senyap. Ini bukan persetujuan seluruh UAT, kualitas audio semua instrumen, dua tangan, kamera belakang, Fullscreen atau iringan baru.

Klasifikasi masalah: `AUTO TEST PASS`, `AUTO TEST FAIL`, `OWNER PHYSICAL INTERACTION REQUIRED`, atau `BLOCKED WITH EVIDENCE`. Terjemahan non-Inggris: **UNVERIFIED_TRANSLATION**. Verdict akhir owner: ____ . Tidak ada klaim owner acceptance dari Codex. STOP — AWAIT OWNER REVIEW; tidak lanjut Phase 07/08.
