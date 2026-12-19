# PHASE 08B — konfigurasi AdMob pemilik

App ID asli **sudah diterima** dan disimpan di `D:\PROJECT\KINETIC_PENDULUM\local.properties`. Tidak perlu mengirimnya lagi. Nilai QA manifest dan Next-Gen memakai sumber yang sama. Semua Ad Unit tetap empat ID demo Google; jangan menggantinya dengan unit produksi pada08B.

1. **Owner-verified 14 November2026:** European Consent dan US Privacy sudah PUBLISHED/ENABLED; European mencakup EEA+UK+Swiss dengan Consent/Do not consent/Manage options; US mencakup negara bagian yang didukung dengan opt-out aktif. Konfirmasi Console ini diterima; tidak diminta ulang. Runtime tetap perlu dibuktikan setelah instalasi POCO dapat berjalan.
2. European message yang dilaporkan pemilik: Pendulum Music - European Consent, PUBLISHED/ENABLED, EEA+UK+Swiss, Consent/Do not consent/Manage options. Tidak ada permintaan untuk membuat ulang konfigurasi ini; uji runtime resmi masih terbuka.
3. US message yang dilaporkan pemilik: Pendulum Music - US Privacy, PUBLISHED/ENABLED, seluruh negara bagian saat ini/masa depan yang didukung, opt-out aktif. Entry point resmi UMP telah dihubungkan di Privacy & Data ketika SDK melaporkan REQUIRED; tidak ada heuristik wilayah buatan aplikasi.
4. Keputusan **Programmatic limited ads = ON sudah disetujui**. Di **Settings → Account information → Programmatic limited ads**, ON cukup dibiarkan. Jika OFF, pemilik dapat mengubahnya keON. Bukti toggle belum tersedia: `OWNER_DECISION_ON; ACCOUNT_SETTING_UNVERIFIED`. Pengaturan memengaruhi akun; penyimpanan lokal/cookie untuk proteksi invalid traffic dapat berlaku tanpa consent sesuai aturan Google. Tetap perlukan pemberitahuan privasi/transparansi yang benar. Codex tidak membuka/mengubah akun.
5. **GENERAL sudah dikonfirmasi pemilik**, terutama untuk dewasa, bukan child-directed atau khusus under age of consent. `kineticAdsAudience=GENERAL` telah disimpan lokal. SDK memakai UNSPECIFIED untuk age-restricted treatment; bukan verifikasi umur setiap pengguna. Deklarasi final Play harus konsisten.
6. Untuk QA EEA/US, gunakan mekanisme debug UMP resmi pada perangkat uji dengan hashed test-device ID yang diberikan SDK. Tidak ada reset consent produksi. Jika pesan belum terbit/terpropagasi, tandai `OWNER_CONSOLE_SETUP_BLOCKED`, bukan FULL UMP PASS.
7. Privacy options tetap dapat dibuka di Settings ketika UMP melaporkannya REQUIRED, walaupun tidak ada fill. Analytics dan Diagnostics masing-masing tetap opt-in terpisah dan defaultOFF.

Kebijakan publik pemilik: [Privacy Policy PalapaDevStudio](https://kantinpalapaofficial.blogspot.com/2026/11/privacy-policy-pendulum-music.html), kontak palapadevstudio@gmail.com. HTTPS200 terverifikasi; tombol resmi telah ditambahkan pada Privacy & Data. Pemeriksaan legal final bukan cakupan08B.

Build utama PowerShell, satu applicationId:

```powershell
.\gradlew.bat :app:assembleFirebaseQa -PkineticFirebaseVariant=firebaseQa
.\gradlew.bat :app:assembleFirebaseQa -PkineticFirebaseVariant=firebaseQa -PkineticUmpGeography=EEA -PkineticUmpTestDevices=HASH_PERANGKAT_UJI
```

Build menerima App ID dari Gradle property atau file lokal; file tersebut dan `app/google-services.json` tidak masuk ZIP. Jangan memasukkan kredensial akun, kunci server atau service-account JSON. Release tetap ad-disabled dan tidak ada release signing/Play upload.

POCO menolak instalasi awal dan satu retry dengan INSTALL_FAILED_USER_RESTRICTED. Sesuai instruksi efisiensi pemilik, tidak ada retry tambahan atau perubahan setelan keamanan; tandai QA runtime fisik BLOCKED. Pemilik mengizinkan reset data dummy bila perlu, tetapi tidak ada clear/uninstall yang dilakukan.

Rujukan: [UMP](https://developers.google.com/admob/android/next-gen/privacy), [pesan European](https://support.google.com/admob/answer/10113207), [Limited ads](https://support.google.com/admob/answer/10105530).
