# ARKHDEV Production V4

2 Desember 2026, Asia/Jakarta.

Pemilik mengarahkan perubahan identitas Android dari `com.akrh.mlb_guide`
ke `com.arkhdev.kineticpendulum`, pemakaian keystore ARKHDEV yang sudah ada,
penggantian konfigurasi AdMob, dan pembuatan AAB production. Riwayat ARKHDEV
memakai code 2 untuk standar dan code 3 untuk closed test dengan iklan demo.
Pemilik mengonfirmasi bahwa code 4 adalah penerus closed test code 3 untuk
rilis production pada listing ARKHDEV. Otorisasi ini mencakup perubahan lokal
dan penandatanganan. Dokumen dan artefak fase terdahulu tetap menjadi arsip.

- Target Gradle `bundleRelease` menghasilkan production code 4. Target
  `bundleStandard` dan `bundleClosedTest` mereproduksi code 2 dan 3.
- Production dan standar memakai tiga unit AdMob milik pemilik. Closed test
  mempertahankan pola pada AAB code 3 terdahulu berupa App ID ARKHDEV dengan
  ketiga unit demo resmi Google serta konfigurasi geography UMP normal.
- Versi yang ditampilkan tetap `2.4.9` pada production dan standar karena
  pemilik menentukan `versionCode`. Varian closed test memakai `2.4.9-closed`.
- Sertifikat upload dipatok ke sidik jari ARKHDEV yang terverifikasi pada AAB
  code 2 dan 3. Signing mengambil kata sandi dari environment proses lokal.
- Kotlin/Room namespace tetap `com.kineticmusic.pendulum`. Android memberi
  identitas baru ruang data sendiri. Data instalasi `com.akrh.mlb_guide`
  tetap berada di aplikasi tersebut. Jalur upgrade yang dimaksud adalah dari
  code 3 dengan package ARKHDEV dan app-signing key yang sama di Google Play.
