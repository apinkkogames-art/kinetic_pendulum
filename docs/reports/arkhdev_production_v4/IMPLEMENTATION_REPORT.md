# ARKHDEV PRODUCTION V4 — PASS teknis · OWNER UAT PENDING

2 Desember 2026, Asia/Jakarta. Perubahan mencakup package Android, konfigurasi varian, AdMob, dan signing bundle untuk rilis setelah Closed testing – Alpha code 3. Screenshot pemilik menampilkan `3 (0.1.1-closed)` sebagai rilis aktif pada track itu. AAB production memakai `com.arkhdev.kineticpendulum`, `versionCode 4`, `versionName 2.4.9`, min API 29 dan target API 36.

| Target Gradle | Code | AdMob |
| --- | ---: | --- |
| `:app:bundleStandard` | 2 | Unit production |
| `:app:bundleClosedTest` | 3 | Tiga unit demo Google, App ID ARKHDEV |
| `:app:bundleRelease` | 4 | Unit production |

## Identitas dan konfigurasi

- App ID `ca-app-pub-2977279147214946~7758690533`
- Interstitial `ca-app-pub-2977279147214946/9477085987`
- Native `ca-app-pub-2977279147214946/4288338489`
- App Open `ca-app-pub-2977279147214946/2201231191`
- Rate us mengarah ke listing ARKHDEV. Di emulator offline, fallback browser menampilkan URL listing ARKHDEV yang benar. FileProvider memakai authority `com.arkhdev.kineticpendulum.recordings`. Perbandingan manifest menunjukkan permission lama dipertahankan dengan penyesuaian nama permission internal yang berasal dari package.
- Signing memakai JKS yang ada di `D:\KINEKTIC MUSIC PENDULUM AKRH DEV\KEYSTORES\kinetic_arkhdev_upload.jks`. Fingerprint SHA-256 `03:29:A5:C2:3B:A8:28:FB:EB:92:1F:54:64:FC:74:03:91:CB:EF:52:AE:00:56:5F:2F:AB:FA:3B:43:EE:91:F9` cocok dengan AAB ARKHDEV code 2 dan arsip closed test code 3. Kredensial hanya dipakai dalam environment proses lokal.
- Build Gradle menggunakan JDK 17, Gradle 8.14.3 dan AGP 8.13.2 yang sudah dipatok. Room schema, UI, audio, kamera, ekspor, katalog, aset, penempatan iklan, dan alur UMP tetap byte-identik dengan baseline. Dari 417 file baseline, 410 identik. Perubahan produksi terbatas pada konfigurasi Gradle dan tautan Rate us, ditambah lima file test yang mengikuti identitas baru.

## Validasi yang dijalankan

| Pemeriksaan | Hasil |
| --- | --- |
| `bundleRelease`, `assembleRelease`, `assembleDebug`, `assembleDebugAndroidTest` | PASS. R8 dan resource shrinking berjalan. Mapping R8 ada di dalam AAB dan di `app/build/outputs/mapping/release/mapping.txt`. |
| `testReleaseUnitTest` dan `testDebugUnitTest` | Masing-masing 103 test berjalan, 0 gagal dan 0 error. |
| `:music:test --rerun` | 137 test berjalan pada build QA terisolasi, 0 gagal dan 0 error. Build utama memakai hasil cache. |
| `lintRelease`, `lintDebug` | 0 error/fatal. Warning tersisa 120 release dan 119 debug. |
| `bundleStandard` dan `bundleClosedTest` | PASS. Manifest hasil build memuat code 2 dan 3. Ketiga unit demo hanya ditemukan pada varian closed test di antara ketiga AAB. |
| `bundletool validate`, `jarsigner -verify` dan verifier `JarFile` | PASS. Semua 643 payload AAB v4 ditandatangani sertifikat ARKHDEV. Manifest memastikan code 4, package baru, App ID, dan non-debug/non-test build. DEX v4 memuat tiga unit pemilik dan dua tautan Rate us ARKHDEV. |
| Kompatibilitas 16 KB | PASS statis. `PAGE_ALIGNMENT_16K`, 20 ELF library, 4 ABI, dan `zipalign -c -P 16 -v 4` lulus pada APK release langsung serta APK hasil AAB dari `bundletool`. |
| Native upgrade code 3 → 4 | PASS di POCO_F5_PRO AVD API 36, x86_64, SwiftShader, page size 4096, offline. Universal APK dibuat langsung dari arsip AAB code 3 dan AAB v4, masing-masing dengan sertifikat debug lokal yang sama untuk simulasi update. `adb install -r` mempertahankan appId Android dan firstInstallTime. Satu kreasi QA tersimpan dari code 3 tetap terlihat dan terbuka di Composer code 4. Play → Pause → Resume terlihat di UI. Package lama `com.akrh.mlb_guide` tetap terpasang di lokasi semula. |
| `IdentityMigrationVerification` | PASS pada APK debug demo `com.arkhdev.kineticpendulum.monetizationqa`. Verifikasi FileProvider dan baca URI, Play/Pause, save/reopen/rename, pembersihan hanya ID QA yang dibuat test, serta inventaris 19 pola, 19 template, 20 instrumen, 8 palet dan 12 Songs. UMP offline melaporkan `RECOVERABLE_ERROR` dan tidak meminta iklan. |

`jarsigner -strict` mengembalikan 4 karena rantai sertifikat upload self-signed. Pemeriksaan juga mencatat timestamp eksternal yang kosong dan posisi manifest JAR di akhir arsip. `JarFile` memverifikasi seluruh payload. `JarInputStream` tidak mendeteksi manifest awal pada AAB v4, sama dengan hasil pada arsip closed test v3. AAB dibuat oleh Gradle dan dipertahankan dalam bentuk hasil signing.

## Sisa verifikasi

Play Console dan penayangan AdMob production belum diverifikasi. Riwayat penggunaan code 4 pada track Play lainnya belum diketahui. Runtime pada page size 16 KB, perangkat fisik, kondisi jaringan/UMP live, serta regresi ekspor dan kamera end-to-end belum dijalankan dalam tugas ini. AVD dijalankan read-only tanpa menyimpan snapshot. Instalasi dari package lama berada dalam sandbox Android terpisah. Simulasi upgrade mencakup package ARKHDEV yang sama.

## Handover

- AAB production `D:\PROJECT\KINETIC_PENDULUM_ARKHDEV_NEW_APP\handover\arkhdev_production_v4\Kinetic_Pendulum_Music_PRODUCTION_v4.aab`, 54.618.695 byte, SHA-256 `c8c5e9159edec4d05db0265fcd59bce617f9a367370f08c984f2fbc5bcb14a6c`.
- APK debug demo terisolasi dan ZIP DELTA berada di `handover/arkhdev_production_v4/`. `DELIVERY_INTEGRITY.json` mencatat ukuran, hash, CRC, pemeriksaan jalur aman dan duplikasi, keanggotaan manifest, verifikasi setiap member dan proteksi baseline.
- `AAB_VERIFICATION.json` memuat hasil pengecekan ketiga bundle. Log Gradle, manifest publik, ELF, dan evidence AVD berada di `handover/arkhdev_production_v4/evidence_optional/`, di luar DELTA.
- `NO_GIT_REPO`. Tidak ada init, commit, push, atau upload Play. Owner UAT tersedia di [OWNER_UAT_ID.md](OWNER_UAT_ID.md).

Build ulang dari PowerShell dengan `KINETIC_UPLOAD_STORE_PASSWORD` dan `KINETIC_UPLOAD_KEY_PASSWORD` tersedia hanya di environment proses lokal.

```powershell
.\gradlew.bat --no-configuration-cache --no-daemon -PkineticAdsAudience=GENERAL :app:bundleRelease
```

Referensi Google [versionCode](https://developer.android.com/studio/publish/versioning), [target API Play](https://support.google.com/googleplay/android-developer/answer/11926878?hl=id), dan [dukungan page size 16 KB](https://developer.android.com/guide/practices/page-sizes).

**STOP — menunggu review pemilik.**
