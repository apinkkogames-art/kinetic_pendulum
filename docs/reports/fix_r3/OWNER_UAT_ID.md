# FIX-R3 - checklist pemilik (PENDING)

Pasang `handover/fix_r3/Kinetic_Pendulum_Melody_FIX_R3_DEBUG.apk` langsung dari
file di ponsel. Izinkan pemasangan dari aplikasi pengirim bila Android meminta.
Label **Kinetic: Pendulum Melody QA**, paket **com.akrh.mlb_guide.fixr3qa**.
Paket terpisah dari aplikasi utama, menggunakan unit iklan demo, tanpa perlu
USB debugging. Jangan hapus data aplikasi utama.

- [ ] Introduction 1/2/3: judul, Continue/Get started, Skip dan scroll bekerja.
  Jika SDK mengisi iklan, Native ada di bawah tombol, bertanda iklan dan memiliki
  AdChoices. Tanpa fill/consent/jaringan, halaman tetap dapat dilanjutkan.
  Emulator mendapat NO_FILL pada ketiga slot; penayangan perlu dicek kembali.
- [ ] Hand Music: izinkan kamera; tidak ada model unavailable. Coba 1/2 tangan,
  1-4 jari, tangan terbuka dan kepalan sesuai petunjuk; garis tracking mengikuti
  tangan dan suara merespons. Coba ganti kamera/kembali ke hub. Tanpa mikrofon.
- [ ] Face Music: model dimuat, kalibrasi netral selesai, garis wajah mengikuti
  gerakan dan kontrol musik merespons. Coba hilang tracking/kembali ke frame
  dan kamera depan/belakang. Ini kontrol gerakan, bukan pengenalan emosi.
- [ ] Layar kecil/font besar: Back, judul, Save, Export, Settings dan Play tetap
  terlihat; kontrol Composer dapat digulir; header Hand/Face tidak bertumpuk.
- [ ] Songs: buka katalog, cari/filter, preview/pause, buka beberapa detail,
  gunakan lagu di Composer dan kembali. Jika crash, catat model Android,
  ukuran/font dan langkah terakhir. Crash ponsel belum terulang di emulator.
- [ ] Home > Settings > Back, tiga kali. Peluang ketiga dapat menampilkan
  interstitial navigasi bila consent/creative siap. Tiga Back berikutnya sebelum
  90 detik tidak menampilkan lagi. Setelah 90 detik, ulangi tiga Back.
  Menutup dialog dan expand/collapse tidak dihitung.
- [ ] Ekspor WAV/MP4 dan hasil rekaman kamera bekerja. Iklan output dan App Open
  tidak mengatur ulang hitungan/cooldown navigasi. Tidak ada iklan memotong
  permainan kamera aktif. Uji speaker/headphone dan file ekspor di ponsel.
- [ ] Privacy Options dapat dibuka dari Settings bila diwajibkan SDK. App Open
  hanya pada cold-start loading yang memenuhi syarat, bukan setiap kembali
  dari izin/kamera/iklan lain. Jangan clear data/reset consent untuk pengujian.
- [ ] Simpan/buka kembali karya QA. Aplikasi utama dan karya pemilik tetap utuh.

Isi hasil PASS / PARTIAL / FAIL, model Android, font/ukuran layar dan langkah
reproduksi. Owner UAT tidak dianggap lulus dari tes emulator.
