# Checklist owner — FINAL MONETIZATION

OWNER_UAT_PENDING · PLAY_UPLOAD_NOT_PERFORMED · READY_TO_PUBLISH_NOT_CLAIMED.

Gunakan hanya APK **DEMO_NOT_FOR_PLAY_UPLOAD** untuk QA iklan. AAB produksi dan APK **PRODUCTION_STATIC_ONLY** bukan artefak QA perangkat. Paket QA `.monetizationqa` terpisah; aplikasi utama/data owner tidak dihapus atau di-update oleh tugas ini. Izin owner tentang data dummy dicatat, tetapi tidak dipakai untuk menghapus aplikasi utama.

- [ ] Pembukaan pertama sandbox baru: onboarding/UMP tidak terganggu dan tidak ada App Open. Setelah onboarding selesai pada proses pertama, tetap tanpa App Open.
- [ ] Tutup hanya proses QA, lalu buka kembali. Proses/PID baru boleh mendapat satu App Open jika consent eligible dan creative siap sewaktu loading lokal masih aktif. Owner menyetujui window persiapan maksimal4detik tanpa minimum delay. Dua cold PID baru sudah menghasilkan masing-masing satu show/impression resmi pada3,213/2,958detik setelah entry; warm return sama-PID nol show. Timeout/gagal tetap lanjut Home tanpa iklan terlambat.
- [ ] Minimize/kembali1/3/10/30/60/120detik, standby, Settings/share/permission return dan rotasi: tidak ada App Open selama proses sama. Periksa PID, bukan asumsi dari tombol Back.
- [ ] Hand: lakukan musik dengan tangan nyata, rekam dan Stop. Face: kalibrasi wajah nyata, lakukan ekspresi musikal, rekam dan Stop. Setelah file valid/finalisasi, Interstitial DEMO yang siap harus dievaluasi sekali sebelum Simpan/Bagikan interaktif. Lima fixture Codex membuktikan media/SDK, **bukan QA optik**.
- [ ] Ulangi Hand→Hand, Face→Face, Hand→Face, Face→Hand pada16–89detik dari impression sebelumnya. Tidak ada penekanan90detik. Floor15detik, cap8impression/jam, consent, fullscreen lock dan keadaan aman tetap berhak SKIP. Untuk <15detik periksa `SKIP_FULLSCREEN_15S`; di cap periksa `CAP`.
- [ ] Rekaman gagal/kosong/cancel/interrupted: tanpa Interstitial. Valid auto-finish menerima satu evaluasi tanpa mengarang manual Stop. No-fill/show gagal tidak menghilangkan output atau menyebabkan iklan terlambat di hasil interaktif.
- [ ] Save, Share, Back, rotasi dan callback ulang untuk file sama tidak menayangkan iklan kedua. Uji Gallery, chooser dan buka kembali media. Jangan klik materi/CTA iklan.
- [ ] Composer Play/Pause, Save/Reopen/Save as New, favorit, mixer3layer,19animasi,20instrumen,8palet,12Songs dan editor tetap benar. WAV30s dan MP415s tetap snapshot musikal sama; video720×1280/30fps tidak mengikuti preferensi FPS live.
- [ ] Dengarkan speaker/headphone termasuk volume penuh: tidak ada crackle/distorsi. Nol underrun terukur tidak menggantikan penerimaan pendengaran owner.
- [ ] Tinjau loading/scroll/safe-area360dp/393dp dan font1.0×/1.3×, Settings8bahasa. Lakukan consent EEA accept/reject/manage, US opt-out, revoke dan offline memakai konfigurasi QA resmi yang diotorisasi. Jangan mengubah flags produksi atau membuat form Google tiruan.

Sebelum kemungkinan upload terpisah di masa depan:

- [ ] Verifikasi keunikan **versionCode2** di semua track Console; saat ini `VERSION_CODE_CONSOLE_UNVERIFIED`. Jika sudah terpakai, pilih kode lebih tinggi berdasarkan bukti Console, rebuild dan audit ulang.
- [ ] Cocokkan upload certificate `0E:90:42:4C:7C:9B:D4:45:48:EF:35:B8:1A:31:43:F5:FE:CB:8A:B6:D4:B9:D8:8E:66:27:EE:2C:1C:C9:55:62`, Play App Signing dan dua backup terenkripsi/offline kunci lama. Jangan kirim kunci/sandi ke chat.
- [ ] Verifikasi asosiasi App ID/3unit AdMob, app readiness/policy, EEA/US messages published, app-ads.txt domain listing yang benar dan crawler, Privacy Policy, Data Safety, Contains ads, audience GENERAL, rating serta listing asli. Pemeriksaan biner tidak membuktikan kondisi Console ini.
- [ ] Runtime16KB belum diuji pada POCO dengan page4096. Static16KB bukan bukti runtime16KB.
- [ ] Berikan keputusan owner PASS/PARTIAL/FAIL. **Tidak ada izin upload/publish Play dari task ini.**

STOP — AWAIT OWNER REVIEW.
