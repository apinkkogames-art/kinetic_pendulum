# UAT owner PHASE 08A — Bahasa Indonesia

**OWNER UAT PENDING.** Analytics DebugView sudah dikonfirmasi owner; itu bukan penerimaan seluruh fase. Instruksi terakhir memilih POCO fisik. Pengujian gesture/performa fisik lengkap tetap FINAL INTEGRATION.

1. Bedakan aplikasi: `.debug` lama/data owner dipertahankan; **Firebase QA** baru memakai `com.kineticmusic.pendulum`, testOnly dan JSON project produksi yang benar. Jangan uninstall, clear data atau memaksa update berbeda signer.
2. Buka Home, Composer, Songs, Hand dan Face pada QA. Pastikan tidak ada iklan, splash baru atau penantian jaringan yang mengunci musik. Jangan menyamakan smoke otomatis dengan UAT gesture/listening.
3. Settings → Privacy & Data: teks lokal/vendor, Back/scroll dan pilihan pelaporan harus jelas. Varian QA terkonfigurasi menyediakan switch; `.debug` biasa sengaja tanpa telemetri dan bukan target JSON produksi.
4. Pada QA saja, pilih Usage analytics dan Diagnostics/performance secara terpisah. Cabut kembali; musik tetap bisa digunakan. Default keduanya mati. Tes otomatis telah memulihkannya mati. Periksa tampilan normal/font besar bila diinginkan tanpa mengubah data karya.
5. Analytics: owner telah melihat `home_feature_select` dan `composer_open`, build_mode=firebase_qa, pada DebugView POCO sekitar 17:23 WIB. Crashlytics/Performance dashboard tetap belum diverifikasi. Jangan membuat test crash tanpa persetujuan khusus.
6. UMP sample boleh NOT_REQUIRED tanpa form. Itu bukan bukti owner-message sudah dikonfigurasi. Jika message wajib tersedia pada pengujian terarah, hanya form resmi dan Privacy options yang diwajibkan SDK boleh muncul, tanpa mengganggu editor/kamera/picker.
7. Cek karya, rekaman dan preset Anda pada `.debug` lama. Tes fisik tidak mengganti aplikasi itu; 80 berkas sandbox baseline tetap identik. Rekaman publik tidak dihapus. Smoke QA telah memverifikasi audio, WAV30s/MP415s dan hanya membersihkan dua URI baru milik tes.
8. Catat ACCEPT / REQUEST FIX beserta langkah dan perangkat/API. Jangan kirim database, judul privat atau rekaman wajah untuk laporan umum. Penilaian suara/gesture, thermal, ekspor panjang dan pengujian modul lengkap menunggu FINAL INTEGRATION.

STOP — AWAIT OWNER REVIEW. Jangan mulai 08B.
