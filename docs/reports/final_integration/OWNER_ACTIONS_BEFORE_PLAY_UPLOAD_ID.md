# Tindakan pemilik sebelum upload Play — FINAL INTEGRATION

**OWNER REVIEW PENDING. Belum ada izin upload/publikasi.** AAB teknis valid tidak membuktikan iklan sudah aktif atau akun siap serving.

- [ ] Cocokkan App ID dan ketiga unit produksi di AdMob dengan aplikasi Android com.kineticmusic.pendulum dan format App Open/Native/Interstitial yang benar. Pastikan pesan `Pendulum Music - European Consent` dan `Pendulum Music - US Privacy` masih published untuk App ID tersebut.
- [ ] Tentukan developer website milik pemilik yang dicantumkan di listing Play. Ambil potongan app-ads.txt **persis dari akun AdMob**, jangan menebak barisnya. Sediakan file publik di root domain website itu, tunggu crawler, lalu periksa status verifikasi. Root Blogger yang diperiksa saat ini404; halaman Privacy Policy200 bukan bukti app-ads.txt valid. Tidak ada website yang diubah/dideploy.
- [ ] Periksa AdMob app readiness, policy status, linked Play listing dan hasil crawler; jangan menganggap publikasi Play otomatis menjamin fill/approval.
- [ ] Periksa app baru/lama di Play Console, seluruh track dan versionCode tertinggi. Kandidat ini memakai baseline **2 /0.1.0**; bila2 sudah dipakai/lebih rendah, perlu rebuild dan verifikasi ulang dengan kode lebih tinggi sebelum upload. Tidak ada akses Console untuk memastikan saat ini.
- [ ] Konfirmasi Play App Signing dan upload certificate SHA256 `0E:90:42:4C:7C:9B:D4:45:48:EF:35:B8:1A:31:43:F5:FE:CB:8A:B6:D4:B9:D8:8E:66:27:EE:2C:1C:C9:55:62`.
- [ ] Konfirmasi dua backup terenkripsi/offline yang dikuasai pemilik untuk JKS/alias/sandi; simpan sandi terpisah. Jangan masukkan material privat ke chat/DELTA.
- [ ] Lengkapi listing/icon/feature graphic/screenshot asli, kontak, Privacy Policy, Contains ads=Yes, audience GENERAL, IARC, Data Safety sesuai AdMob/UMP/Firebase, deklarasi kamera/permission, region/store availability dan status trader EEA/UK bila berlaku. Belum diperiksa/disubmit di Console.
- [ ] Tinjau batas16KB_RUNTIME_NOT_TESTED, proofreading8bahasa, aksesibilitas, full EEA/US consent/offline/revoke/all-placement matrix dan batas08C. Jika runtime tambahan diperlukan, gunakan QA terpisah dengan unit demo resmi Google dan applicationId tetap sama; jangan jalankan APK/AAB produksi pada POCO untuk QA.
- [ ] Setelah ada izin upload terpisah di masa depan, periksa Play SDK/API/16KB warnings, App Bundle Explorer dan pre-launch report yang nyata; laporan ini tidak menyatakan pemeriksaan Console tersebut sudah lulus.
- [ ] Berikan keputusan review PASS/PARTIAL/FAIL untuk hasil ini. Upload/publikasi tetap memerlukan instruksi terpisah.

Tidak ada akun, listing, website, Git atau data perangkat yang diubah dalam FINAL INTEGRATION.
