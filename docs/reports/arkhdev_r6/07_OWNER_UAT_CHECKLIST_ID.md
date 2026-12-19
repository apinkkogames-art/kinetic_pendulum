# R6 — checklist UAT owner

Gunakan `handover/arkhdev_r6_fast_ads/Kinetic_ARKHDEV_R6_ADS_DEMO_QA.apk`
untuk QA. AAB produksi hanya untuk review teknis, bukan pengujian iklan live.
Tidak perlu uninstall, clear data, reset consent, mengubah jam atau dashboard.

- [ ] Pastikan komposisi/favorit dan fitur non-iklan R5 tetap tersedia.
- [ ] Tutup iklan melalui tombol penutup resmi SDK. Jangan klik creative/CTA.
  Jangan force-stop saat iklan masih terbuka: ini sah memicu guard pemulihan.
- [ ] Setelah onboarding pernah selesai dan consent SDK eligible, tutup aplikasi
  setelah iklan dismiss, tunggu setidaknya 16 detik dari impression terakhir,
  lalu jalankan cold process baru. App Open hanya boleh muncul pada loading,
  dalam window persiapan maksimal 4 detik. Dismiss harus menuju Home.
- [ ] Ulang cold launch. Background lalu kembali tanpa mematikan proses harus
  menghasilkan nol App Open, termasuk setelah permission/Share Sheet.
- [ ] Rekam satu Hand dan satu Face dengan musik valid. Beri jarak >15 detik dari
  impression fullscreen terakhir. Bila consent eligible, creative READY, route
  aman dan cap belum 8/jam, iklan boleh muncul setelah finalisasi output dan
  sebelum pilihan Save/Share. Verifikasi gerakan optik dan audio secara manual;
  QA otomatis menggunakan kontrol musik sintetis dengan kamera/mux nyata.
- [ ] Saat no-ready/offline/floor/cap/consent/guard menolak, Save/Share tetap
  tersedia segera, tanpa iklan terlambat atau retry paksa. Tidak ada cooldown
  rekaman 90 detik. Tidak ada jaminan produksi selalu mendapat creative.
- [ ] First-ever onboarding harus nol App Open. Native first-ever belum diuji
  ulang pada data owner existing; jangan clear data untuk mengejar checklist.

PowerShell, pada perangkat yang identitasnya sudah diverifikasi:

```powershell
adb -s df286ab3 logcat -v epoch 'AdsR6:D' 'Ads08BR1:D' 'Ads08B:D' 'Privacy08A:D' '*:S'
```

`SHOW_ATTEMPT` bukan bukti impression. Cari `SDK_SHOW`/`PRESENTED`,
`SDK_IMPRESSION` dan `DISMISS`/`SDK_DISMISSED` dengan PID/timestamp yang sama.
`clock_block_remaining_ms`, jarak fullscreen dan cap membantu menjelaskan skip.
Log QA tidak berisi media, landmark wajah, consent string atau password.

**OWNER UAT PENDING. PLAY_UPLOAD_AUTHORIZED=false. STOP — await owner review.**
