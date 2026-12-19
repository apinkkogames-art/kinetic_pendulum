# Checklist review pemilik — FINAL INTEGRATION

Status awal: **OWNER UAT PENDING**. Review ini tidak meminta pemasangan produksi di POCO dan tidak mengizinkan iklan nyata atau upload Play.

- [ ] Periksa nama AAB produksi baru, ukuran dan SHA256 pada PRODUCTION_AAB_INTEGRITY.json; bedakan dari artifact08C berlabel NOT_UPLOAD_DEMO.
- [ ] Cocokkan tiga unit/App ID, package, version, release flags dan fingerprint upload dengan laporan integritas.
- [ ] Periksa bukti R8/resource shrinking, verifikasi seluruh entri tanda tangan AAB, bundletool dan16KB statis; akui16KB runtime belum diuji.
- [ ] Tinjau bukti fisik08C yang digunakan ulang beserta hash APK DEMO dan batasnya; jangan menyimpulkan runtime produksi sudah diuji.
- [ ] Konfirmasi source/config/schema/assets dan file historis terlindungi, Git tidak dioperasikan, serta data POCO tidak disentuh.
- [ ] Lengkapi OWNER_ACTIONS_BEFORE_PLAY_UPLOAD_ID.md: Console/versi/signing/app-ads.txt/privacy/listing/backups. Catat yang masih pending.
- [ ] Jangan install/launch APK/AAB produksi pada POCO untuk review developer; bila perlu QA regional tambahan, gunakan build DEMO resmi yang terpisah sesuai protokol.
- [ ] Berikan PASS/PARTIAL/FAIL untuk review. Persetujuan hasil teknis ini tidak otomatis mengizinkan upload atau publikasi.

STOP — AWAIT OWNER REVIEW.
