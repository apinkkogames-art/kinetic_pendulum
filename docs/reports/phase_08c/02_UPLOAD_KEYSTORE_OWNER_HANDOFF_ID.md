# Serah terima upload key — CREATED_VERIFIED

- Lokasi lokal: `D:\SECURE_ANDROID_KEYS\KINETIC_PENDULUM\kinetic_pendulum_upload.jks`; alias `pendulum_upload`.
- Satu PrivateKeyEntry, RSA4096, validitas10000 hari.
- Berlaku `2026-11-15T02:01:52Z` sampai `2054-04-02T02:01:52Z` (UTC; WIB+7).
- SHA-256 sertifikat publik: `0E:90:42:4C:7C:9B:D4:45:48:EF:35:B8:1A:31:43:F5:FE:CB:8A:B6:D4:B9:D8:8E:66:27:EE:2C:1C:C9:55:62`.
- PEM publik cocok dengan JKS: True. Direktori owner-only dengan inheritance dilindungi telah diperiksa secara lokal.
- Password dipilih dan dimasukkan pemilik di terminal lokal tersembunyi. Codex tidak mengetahui atau mencatat password. Tidak ada key yang ditimpa/diputar; tidak ada private JKS/credential di handover atau DELTA.
- Backup: **OWNER_ACTION_PENDING**. Buat setidaknya dua backup offline yang aman untuk JKS; simpan password dan alias secara terpisah di password manager offline. Jangan kirim JKS ke chat, Google Drive atau paket handover.

Ini **upload key**, bukan private app-signing key Google Play. Aktifkan Google Play App Signing pada langkah Console terpisah; Google-managed app-signing key tetap tindakan pemilik yang belum dilakukan. Upload-key reset melalui Console dapat tersedia, tetapi tidak menggantikan backup. [Panduan resmi](https://developer.android.com/studio/publish/app-signing).

Perintah lokal untuk build DEMO bertanda tangan: `& 'D:\PROJECT\KINETIC_PENDULUM\scripts\phase_08c\Owner-Secure-Upload.ps1' -BuildSignedQa`. Keystore yang ada tidak diganti; secrets hanya ada sementara di proses/env, build memakai no-daemon/no-configuration-cache dan finally membersihkan env/BSTR. Tidak ada izin upload Play dari perintah ini.
