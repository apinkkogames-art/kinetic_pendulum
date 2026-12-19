# REPACK-MYTHIC — otorisasi dan keputusan terbatas

19 November 2026, Asia/Jakarta. Tugas owner langsung mengotorisasi perubahan
aplikasi di `D:\PROJECT\KINETIC_PENDULUM_ARKHDEV_NEW_APP` menjadi pengganti
Mythic Coach: MLBB AI Guide: judul **Kinetic: Pendulum Melody**, application ID
**com.akrh.mlb_guide**, keystore Mythic Coach yang sudah ada, kenaikan versi,
empat ID AdMob yang diberikan, penghapusan Firebase/Google Services JSON,
dan pembuatan AAB signed untuk owner unggah.

Ini menggantikan keputusan identitas/signing/Firebase R3–R6 dan nama OD-001
hanya untuk salinan proyek ini. Tidak mengubah dokumen sejarah/authority asli.
Tidak ada unggah Play, perubahan console, kunci baru atau operasi Git.

Keystore dibaca langsung dari `D:\flutter_project\mlb_guide\android\key.properties`
dan referensinya ke `android\app\upload-keystore.jks`; tidak disalin dan password
tidak dicetak. Sertifikat SHA-256
`52819E58489FE24933EAB1655C905A9B4777635F72B4D7FC2B37B032C9EF27A3`
cocok dengan AAB lama `mlbb-ver-4.5-37.aab`. Versi lokal/pubspec/AAB/perangkat
lama adalah 2.4.5/kode37; pengganti dipilih 2.4.6/kode38. Konsol Play belum
diakses sehingga kode versi tertinggi di akun dan sertifikat upload yang
terdaftar di console belum diverifikasi.

Namespace Kotlin/Room tetap `com.kineticmusic.pendulum`; ini kompatibel dengan
application ID berbeda. Min SDK Kinetic tetap29, target/compile36, toolchain
dan seluruh mesin musik/kamera/export/asset yang diterima tetap. Mythic lama
min24: perangkat API24–28 tidak menerima pembaruan Kinetic ini. Tidak menurunkan
min SDK tanpa audit API yang terpisah.

Tidak mengimpor Flutter, data Mythic, SDK Firebase atau aset Mythic ke Kinetic.
DataStore/Room Kinetic tidak dimigrasi destruktif. File dan data instalasi lama
tidak dihapus; kompatibilitas pembaruan dengan data pengguna nyata perlu UAT
melalui jalur Play/internal testing. Paket QA demo dipisahkan menjadi
`com.akrh.mlb_guide.monetizationqa` agar tidak mengganti instalasi lama.

Firebase dicopot dari plugin, dependency, manifest, runtime sink dan runner QA
khusus Firebase; pilihan analytics/diagnostics di UI dan keterangannya dihapus.
Hook telemetry internal tetap inert agar pipeline musik/kamera/export tidak
perlu refactor. Google Mobile Ads dan UMP tetap untuk iklan; bukan Firebase.
Debug memakai ID resmi demo; release hanya ID produksi owner, minify/shrink,
non-debuggable/non-testOnly dan sertifikat yang diverifikasi. Tidak menjalankan
iklan produksi sebagai QA. Penerimaan owner tetap PENDING.

Dependency insight setelah build menemukan tiga helper encoding lokal dengan
group Maven `com.google.firebase`: `firebase-encoders:17.0.0`,
`firebase-encoders-json:18.0.0`, `firebase-encoders-proto:16.0.0`, dibawa
MediaPipe tasks-core → DataTransport. Ini utilitas serialisasi, bukan Firebase
App/Analytics/Crashlytics/Performance atau koneksi proyek Firebase. Dipertahankan
untuk kompatibilitas kamera SDK; service SDK dan konfigurasi Firebase tetap
dicopot seluruhnya. Notice Apache helper dipertahankan. Tidak melakukan exclude
transitif yang dapat menyebabkan NoClassDefFoundError pada kamera debug.
