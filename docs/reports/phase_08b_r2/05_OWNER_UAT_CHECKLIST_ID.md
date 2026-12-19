# Checklist owner — PHASE 08B-R2

Status: PARTIAL_WITH_EXPLICIT_BLOCKERS · OWNER UAT PENDING. Gunakan APK testOnly com.kineticmusic.pendulum; semua iklan aktif DEMO Google. Jangan klik materi/Install iklan; gunakan Continue to app / tombol tutup resmi.

- [ ] Setelah beberapa pemakaian nyata dan menyelesaikan aktivitas musik, keluar ke Home Android lalu buka lagi setelah >3 detik. App Open dievaluasi sekali; screenshot/log harus menunjukkan alasan jika skip. Tidak ada cooldown antar-App Open; guard terhadap interstitial tetap berlaku.
- [ ] Coba task ditutup lalu dibuka lagi, background biasa, dan bounce 1–2 detik. Tidak boleh ada duplikasi atau iklan mendadak sesudah Home sudah dipakai.
- [ ] Force-stop lalu buka: jika belum ada cache, Home harus langsung terbuka dan tidak disusul App Open terlambat. Iklan pada setiap buka tidak dijamin.
- [ ] Play/Pause Composer/Song dan kembali dari Hand/Face, recording, export, permission, Privacy Options, browser policy, serta perubahan orientasi: tidak ada fullscreen mengejutkan atau crash.
- [ ] Settings → Privacy & Data: tautan policy HTTPS benar. Consent resmi EEA/US hanya diuji lewat instrumentation resmi pada perangkat terdaftar; APK kiriman tidak memaksa region.
- [ ] Hand Music Studio: toggle Harmonic Accompaniment berada di kartu fitur sendiri. Iklan terpisah di bawahnya dengan jarak hitam, label Ad/Iklan dan AdChoices; mengetuk toggle tidak membuka iklan.
- [ ] Templates dan Songs: native horizontal sekitar 160dp muncul sebagai peluang setelah item 4, 8, 12 dan seterusnya; filter menghitung item yang terlihat. Periksa font 1.0/1.3 dan layar 360/393dp. SDK tetap dapat tidak mengisi slot.
- [ ] Audition Hand, izin kamera dan live preview: tidak ada native/request baru saat terlindungi, serta tidak ada fullscreen mengejutkan ketika kembali. Dengarkan audio di speaker/headphone.
- [ ] Review temuan EEA: SDK menyimpan bit purpose pilihan, tetapi toggle resmi saat dibuka ulang berbeda. Jangan terima persistence visual sebagai PASS sebelum isu UI/vendor jelas.
- [ ] Review bukti US: opt-out tetap terpilih setelah form selesai dirender, restart, dan perubahan pilihan analytics. Tidak ada klaim PA/NPA/LTD dari canRequestAds.
- [ ] Pastikan musik/rekaman/ekspor milik Anda tetap sesuai harapan setelah setup dummy QA; beri keputusan ACCEPT / REVISE beserta gejala dan langkah reproduksi.

Build/test bukan OWNER ACCEPTED. Tidak melanjutkan 08C atau release sebelum keputusan owner.
