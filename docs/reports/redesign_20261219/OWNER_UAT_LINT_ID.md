# UAT pemilik — perbaikan terjemahan redesign

1. Setelah menarik commit perbaikan terbaru, jalankan `.\gradlew.bat --no-daemon :app:testDebugUnitTest :app:assembleDebug :app:lintDebug`. Pastikan ketiganya selesai dengan `BUILD SUCCESSFUL`; kirim keluaran lengkap jika masih ada `MissingTranslation` atau kegagalan lain.
2. Di Composer → Simple, periksa teks Tap tempo dan petunjuk ketuk pada English, Deutsch, Français, Español, Português (Brasil), 日本語, 한국어, dan 繁體中文. Buka Settings dan periksa alasan tombol Rate us yang belum aktif pada setiap bahasa.
3. Pada layar 360dp dan 393dp serta ukuran font 1.3×, periksa agar teks dan tombol tidak terpotong. Fungsi Tap tempo dan penyimpanan dicek sesuai checklist utama `docs/reports/redesign_20261219/OWNER_UAT_ID.md`.

Belum ada pengujian perangkat terhadap revisi terjemahan ini dari lingkungan kerja Codex.
