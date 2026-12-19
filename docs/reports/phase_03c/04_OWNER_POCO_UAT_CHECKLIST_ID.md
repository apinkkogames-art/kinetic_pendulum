# PHASE 03C — checklist UAT owner (PENDING)

Pasang APK debug 03C sebagai pembaruan (`adb -s <serial-yang-terverifikasi> install -r <path-apk>`). Jangan uninstall/clear data. Gunakan kreasi QA baru atau Save as New; jangan menimpa kreasi penting. Isi PASS/FAIL dan catatan untuk setiap kelompok berikut.

1. **Single lama:** buka kreasi lama, Play/Pause, ubah instrumen. Karakter musik, tempo dan animasi tetap seperti baseline. Kreasi baru dimulai dalam Single.
2. **Tiga instrumen:** Composer → Sound → Layered. Pilih Piano, Flute, Warm Glass pada layer 1/2/3. Gunakan Song birama 3/4 (misalnya Solar Waltz) yang berisi ketiga layer. Pastikan ketiga karakter terdengar bersamaan. Coba juga Pendulum/Template: bola 1/4/7/10 → layer 1, 2/5/8/11 → layer 2, 3/6/9/12 → layer 3.
3. **Mixer saat Play:** geser setiap level ke 0/50/100; ubah instrumen, Mute dan Solo tanpa Reset. Mute menang atas Solo; beberapa Solo dapat berbunyi bersama; semua Mute harus diam. Periksa tidak ada klik baru, nada macet, suara ganda atau playback kembali ke awal. Audition layer yang Mute/excluded memang diam.
4. **Kejernihan dan kelancaran:** coba master 100/layer 100, 12 bola/BPM 180/delta 4/glow 100 serta score padat. Dengarkan speaker/headphone pada rute normal Anda; jangan menganggap hasil emulator menjamin perangkat fisik. Catat kresek/distorsi dan pola yang tersendat. Coba Visual Auto/30/60, expanded player, Pause/Resume dan background/kembali. Target FPS bukan jaminan FPS aktual/Hz layar.
5. **Editor dan penyimpanan:** ubah note layer 1/2/3 di editor dan dengarkan instrumentasinya. Coba Undo/Redo. Single → Layered → Single → Layered harus memulihkan konfigurasi. Save, buka ulang, Save as New lalu restart aplikasi: mode, instrumen, level, Mute/Solo tetap; tiga kreasi lama tetap tersedia.
6. **Ekspor dan tampilan:** ekspor draft Layered belum disimpan ke WAV 30 detik dan MP4 15 detik. Putar dengan player lain; cocokkan score, instrumen, layer yang diam, tempo dan sinkronisasi. Coba cancel/retry. Uji WAV/MP4 panjang 60/120 detik pada perangkat bila memungkinkan; full MP4 60/120 detik masih gate terbuka. Pada font besar, scroll hingga semua layer dan Master, buka chooser, lalu Save/Discard; tidak boleh terpotong atau menutup kontrol utama.

Balasan owner: `03C UAT: 1 PASS/FAIL; 2 PASS/FAIL; 3 PASS/FAIL; 4 PASS/FAIL; 5 PASS/FAIL; 6 PASS/FAIL`, beserta model perangkat, rute audio, FPS terukur bila ada, dan langkah reproduksi kegagalan. Terjemahan non-English belum diproofread penutur asli. Keputusan owner terpisah dari tes otomatis.

STOP — AWAIT OWNER REVIEW. Checklist ini tidak mengotorisasi fase berikutnya.
