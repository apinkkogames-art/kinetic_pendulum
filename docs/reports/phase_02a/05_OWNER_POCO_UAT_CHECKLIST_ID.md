# UAT owner PHASE02A — PENDING

1. Instal sebagai pembaruan tanpa menghapus data. Dari PowerShell proyek:
   `powershell -ExecutionPolicy Bypass -File .\RUN_POCO_F5_PRO_KINETIC.ps1 -ApkPath 'D:\PROJECT\KINETIC_PENDULUM\handover\phase_02a\Kinetic_Music_Pendulum_02A_WAV_Export_debug.apk'`.
   Periksa AVD dengan `adb -s SERIAL emu avd name`. Jangan uninstall/clear data.
2. Buka kreasi lama dan periksa parameter/nama tetap benar. Entri baru
   `02A_QA_CUSTOM`, bila ada, adalah kreasi pengujian yang sengaja disimpan;
   empat baris awal harus tetap utuh. Riwayat penerimaan R3R1 belum otomatis PASS.
3. Templates → Magenta Current/Piano, lalu Glass Garden/Music Box → Export.
   Pilih30s, cek nama/format/lokasi. Export WAV harus menghasilkan file di
   Music/Kinetic Music/. Playback dijeda; posisi disimpan dan tombol Resume
   melanjutkan setelah selesai. Save Composition terpisah dari Export Audio.
4. Uji15/30/60/120s. Ukuran tepat:2.880.044 /5.760.044 /11.520.044 /23.040.044
   byte. Format48kHz, PCM16, dua kanal identik (bukan panning stereo).
   Play/Open, seek awal/tengah/akhir, Share lalu batalkan dan kembali ke Composer.
5. Ubah BPM/Scale/Instrument/volume/Animation hingga19 pilihan; ekspor draft
   tanpa Save harus tidak menambah My Creations. Simpan secara eksplisit, ekspor
   lagi dan pastikan kreasi tersimpan tidak berubah. Tes hasil di telinga Anda.
6. Mulai120s lalu Cancel; tidak boleh ada WAV rusak yang dipublikasikan. Retry
   harus berhasil. Keluar ke Home sampai aplikasi benar-benar berhenti di depan,
   lalu kembali: ekspor harus dibatalkan dengan pesan jelas. Rotasi selama ekspor
   tidak boleh membuat pekerjaan kedua. Tidak ada janji ekspor di background.
7. Save to chosen location → batalkan picker (nama/durasi tetap), lalu pilih
   Downloads dan simpan. Provider tertentu bisa menolak cleanup; jika ada pesan
   file tidak lengkap, hapus file ekspor yang baru itu secara manual di lokasi
   pilihan. Jangan menghapus file lama. Default MediaStore adalah jalur utama.
8. Periksa360/393dp, font1.0/1.3, nama panjang, keyboard dan bahasa Anda. Semua
   terjemahan baru selain sumber Inggris masih UNVERIFIED_TRANSLATION. Periksa
   animasi Lottie loading/hasil dan teks putih saat animasi berjalan lama; artwork
   tidak boleh menutup teks. Progres tetap berasal dari render nyata.
   expanded player, Play/Pause/Reset, slider, Save/Open, Settings dan palette lama.
9. Agen tidak mengubah volume sistem (awal15/15; snapshot yang dimuat ulang5/15).
   Setelah sesi terputus, AVD kembali ke snapshot lama berisi1kreasi, dibanding5
   pada akhir sesi sebelumnya. Database snapshot itu dipertahankan; pemulihan
   lintas-snapshot belum dilakukan. Periksa laporan SESSION_RESUME_VERIFICATION.
   Bila owner mengizinkan dan
   ingin menutup kasus A/B, lakukan sendiri lewat UI Android: ekspor snapshot
   identik pada5/15 lalu12/15; byte/SHA-256 WAV harus sama. Jangan menyamakan
   volume dengar speaker dengan master volume pada file. Kualitas fisik, seluruh
   katalog, TalkBack, bahasa dan performa tetap perlu penerimaan owner.

Laporkan PASS/PARTIAL/FAIL beserta langkah/konfigurasi dan nama file. Hasil teknik
bukan penerimaan owner. Tidak ada MP4, kamera, iklan, rilis atau fase02B otomatis.
