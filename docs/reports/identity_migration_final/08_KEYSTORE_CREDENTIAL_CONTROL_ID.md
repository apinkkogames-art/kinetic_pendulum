# Kontrol credential keystore owner — PASS · backup terenkripsi PENDING

18 November2026 Asia/Jakarta. Owner menyetujui pembuatan ulang melalui terminal Windows, memasukkan sendiri password store dan key secara tersembunyi, serta mengonfirmasi penyimpanan kedua password dalam password manager yang dikendalikan owner. Batas khusus16karakter telah dihapus sesuai instruksi terbaru. Tidak ada password yang diminta/dikirim lewat chat, ditampilkan di log, disimpan plaintext dalam source/properties, atau dimasukkan ke artefak/DELTA.

- Keystore final: `D:\PROJECT\KEYSTORES\kinetic_arkhdev_upload.jks`.
- Alias: `kinetic_arkhdev_upload`.
- CN: `Arkh Dev`; Organization: `Arkh Dev`; algorithm RSA4096; store JKS; validity10000days; satu PrivateKeyEntry.
- Certificate SHA-256: `03:29:A5:C2:3B:A8:28:FB:EB:92:1F:54:64:FC:74:03:91:CB:EF:52:AE:00:56:5F:2F:AB:FA:3B:43:EE:91:F9`.
- Certificate SHA-1: `B9:F6:A3:8D:B8:34:BC:E8:9D:E4:F1:DB:37:44:00:AE:AA:06:34:67` (sertifikat publik yang diperiksa lokal).
- Sertifikat publik PEM: `D:\PROJECT\KEYSTORES\kinetic_arkhdev_upload_cert.pem`.
- Credential tersedia bagi owner: **YA, dipilih/dimasukkan manual dan penyimpanannya dikonfirmasi owner**. Ini bukan inferensi hanya dari keberhasilan keytool.
- Signing final lokal: key metadata verifier + Gradle berhasil, fingerprint pada APK dan setiap payload AAB dicocokkan independen ke sertifikat owner. Kinetic lama dan Privacy Filter tidak dipakai sebagai key final.

Evidence lokal di luar DELTA: owner_credential_control_receipt.json, upload_key_verification.json, owner_interactive_release_build.log, aab_all_entries_signing.json, release_apk_signing.txt. Password hanya digunakan sebagai environment sementara proses terminal/child build; akhirnya dibersihkan. Tidak ada password acak baru/DPAPI otomatis pada key final.

Key otomatis terdahulu `D:\PROJECT\identity_migration_r3_tools\signing_local_only\kinetic_arkhdev_new_upload.jks` alias arkhdev_kinetic_upload dan fingerprint `0C:3C:37:49:43:6B:8A:BE:94:CB:06:32:1C:44:08:45:14:75:A9:B0:C5:F2:81:5E:22:03:C8:D8:60:84:9B:EE` disimpan sebagai riwayat lokal terpisah, bukan final. Credential-nya tidak diasumsikan diketahui owner. Artefak bertanda tangan key tersebut dikarantina sebagai superseded; tidak diregistrasikan/upload ke Play dan tidak dihapus diam-diam.

Backup owner: buat dua salinan JKS pada media/lokasi offline terenkripsi yang berbeda dan telah Anda buka/kuasai. Verifikasi checksum salinan lokal terhadap JKS asli tanpa membuka private key. Simpan alias, fingerprint publik dan lokasi backup; simpan password store/key secara terpisah di password manager sendiri. Jangan menaruh JKS/password dalam ZIP handover, source, email/chat atau drive publik. Backup kedua dan pengujian restore belum dilakukan Codex: OWNER_ACTION_PENDING. File DPAPI lama bukan backup portable untuk key final.

PLAY_UPLOAD_AUTHORIZED=false. Sertifikat upload ini bukan bukti sertifikat distribusi Google Play atau kelayakan akun/serving. Tidak ada perubahan Console.
