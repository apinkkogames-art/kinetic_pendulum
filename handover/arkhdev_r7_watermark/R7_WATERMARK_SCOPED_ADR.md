# R7 WATERMARK — keputusan scope perbaikan

19 November 2026, Asia/Jakarta. Owner menyatakan watermark belum diganti menjadi
tulisan Kinetic Music dengan warna violet/ungu/cyan. Ini otorisasi langsung
untuk watermark video, sebagai perbaikan R7; bukan fase fitur baru.

Watermark berada di ExportSignature terpisah, bukan token UI Compose. Baseline
native APK R7 benar-benar masih menampilkan KINETIC MUSIC putih dengan orbit
magenta/cyan. Caption baru persis **Kinetic Music**, warna lilac-violet→cyan,
serta ikon Pendulum Gate yang sama identitasnya dengan ikon R7. Plate gelap
sedikit lebih pekat untuk keterbacaan pada kamera terang. Tiga bar aksen memakai
#8854FF/#B779FF/#19F1FF. Path dan shader disiapkan sekali per instance.

Instruksi ini memperluas batas R7 sebelumnya yang melindungi tampilan output
media: hanya dekorasi watermark boleh berubah. Batas/posisi/ukuran watermark,
texture/shader GL upload dan blend wrapper, scene 19 motion/palet, musik,
encoder/resolusi/FPS/timing, HUD/landmark/camera transforms/recognition,
Save/Share, ads/identity/Gradle/signing/schema tetap.

Shared component ini dipakai NativeMp4Renderer, HandCameraOverlay dan
FaceCameraOverlay; callsite tidak diubah. File media lama tidak diubah.
Tidak ada database/prefs privat dibaca, kreasi disimpan/dihapus, MediaStore
publishing, pengaturan global, uninstall/clear, AAB baru atau upload.

Test signature HandR3 yang sebelumnya mewajibkan magenta/teks putih diselaraskan
dengan violet/cyan. Native runner baru menguji Canvas dan MP4 Composer 3 detik
di folder QA miliknya sendiri. Kamera Hand/Face tidak direkam ulang.
