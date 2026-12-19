# R7 WATERMARK — PASS TEKNIS · OWNER UAT PENDING

Watermark sekarang bertuliskan **Kinetic Music**, dengan gradasi lilac/violet
ke cyan dan ikon pendulum R7 baru. ExportSignature dipakai bersama oleh MP4
Composer dan overlay rekaman Hand/Face. Perubahan berlaku untuk media baru.
Tidak menyunting rekaman lama atau melakukan perubahan musik/scene.

## Pemeriksaan yang benar-benar dijalankan

- POCO fisik model24069PC21G, serialdf286ab3, API36, USB ADB; bukan emulator.
- Capture native sebelum dari APK R7 terpasang: violet0/cyan1585/magenta1505.
  Capture sesudah: violet11574/cyan3726/magenta0, menurut classifier pixel QA.
  Ini jumlah pixel pada badge1024×224, bukan benchmark persepsi warna.
- Canvas native16 kombinasi:720×1280,1080×1920,1280×720,1080×1080; kedua pojok;
  background putih/hitam. Warna baru hadir, magenta0, semua pixel di luar
  bounds watermark tetap. Tidak ada screen layout atau kontrol dp yang diubah.
- MP4 nyata melalui NativeMp4Renderer, encoder **c2.qti.avc.encoder**:
  720×1280/30fps,90 sample video,141 packet AAC,
  durasi container3.008s. Tiga frame hasil decode
  (awal/tengah/akhir) menunjukkan violet/cyan dan magenta0 di ROI watermark.
  Preview dan video QA asli di evidence_optional/native/.
- `gradlew.bat :app:assembleDebug :app:assembleDebugAndroidTest
  -PkineticClosedTestDemoAds=true --console=plain`: BUILD SUCCESSFUL.
  Native runner R7WatermarkVerification PASS. Compile test helper awal sempat
  gagal karena import RenderCancellation belum ada; diperbaiki dan build final
  serta tes native berhasil. Full HandR3/camera suite, lint,227 tes dan ekspor
  panjang tidak dijalankan ulang; perubahan test HandR3 sudah dikompilasi.
- APK DEMO debug sama package/version3/0.1.1-closed/permissions/sdk dan
  sertifikat debug R7. apksigner verify PASS. Tiga unit resmi demo hadir dalam
  DEX; unit produksi tidak ada. Install -r -t dan launch POCO berhasil.
- 637 file baseline tetap SHA-256; hanya1 file produksi
  dan2 file test baseline berubah. Semua21 file musik/renderer/preview yang
  dipantau tetap. Bounds dan seluruh class GlExportSignature identik dengan
  source baseline, yang dicocokkan dengan original read-only. Camera overlays,
  NativeMp4Renderer, audio/storage/ads/Gradle/strings/icon R7 tetap.
  Seluruh delivery R7 sebelumnya dalam inventaris juga tetap.

## Batas dan preservasi

Hand/Face memakai komponen sama, tetapi jalur rekaman kamera/mirror/Save/Share
tidak dites ulang secara fisik dalam perbaikan ini. Tetap perlu owner UAT.
Tidak mengklaim owner acceptance, speaker listening atau pixel equivalence
semua19 scene dari tes watermark. Tidak membaca/mengubah database/prefs privat,
tidak uninstall/clear/reset device atau menyimpan kreasi owner. QA memakai
file baru milik runner, tanpa publikasi MediaStore. Font/global settings tidak
diubah. WAV tidak mempunyai watermark video dan tidak diubah.

## Delivery

APK: `D:\PROJECT\KINETIC_PENDULUM_ARKHDEV_NEW_APP\handover\arkhdev_r7_watermark\Kinetic_ARKHDEV_R7_WATERMARK_DEMO_QA.apk` | 148,193,887 bytes
SHA-256: `bedea27d38e0a74895516e82f5252296e61c13b8a195beafe6da0764d1cc660e`.

DELTA: `Kinetic_ARKHDEV_R7_WATERMARK_LEAN_DELTA.zip`, changed/new saja;
APK/MP4/PNG QA/log/cache/AAB/keys/Firebase JSON/database tidak di dalam ZIP.
Jumlah/bytes/hash/CRC/membership: `DELIVERY_INTEGRITY.json`.
Manifest: `DELTA_MANIFEST.csv`. Tidak ada DELETE.
Evidence di luar DELTA: `evidence_optional/`, index `EVIDENCE_INDEX.json`.
Preview: `evidence_optional/R7_WATERMARK_BEFORE_AFTER.png`.
Checklist: `R7_WATERMARK_UAT_ID.md`.

Git NO_GIT_REPO; tidak init/commit/push/reset/clean. Tidak membuka keystore,
membuat AAB, upload Play atau tindakan dashboard. Original workspace read-only.

**STOP — AWAIT OWNER REVIEW.**
