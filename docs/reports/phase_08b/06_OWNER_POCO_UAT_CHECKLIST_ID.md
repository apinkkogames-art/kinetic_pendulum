# PHASE 08B — checklist UAT pemilik POCO

**OWNER UAT PENDING; instalasi ADB fisik BLOCKED.** APK memakai package utama `com.kineticmusic.pendulum`, debug-signed/testOnly, sesuai arahan terbaru. Tidak ada app sandbox tambahan. Pemilik mengizinkan clear/uninstall data dummy bila diperlukan, tetapi tidak dilakukan. Instalasi awal dan satu retry ditolak ponsel; tidak ada retry tambahan otomatis atau perubahan setelan keamanan. Tidak ada iklan produksi/pendapatan.

- [ ] Cocokkan SHA-256 APK dengan `handover/phase_08b/DELIVERY_INTEGRITY.json`. Gunakan POCO yang benar dan package utama; jalur instalasi masih memerlukan persetujuan/setelan fisik pemilik. Jangan menganggap penolakan instalasi sebagai UMP gagal.
- [ ] Periksa Home, Songs dan katalog Face pada360/393dp serta font1.0/1.3: CTA terbaca, scroll/inset baik, tidak ada ruang iklan kosong permanen. Bila iklan demo native muncul, harus ada label Ad, AdChoices, media/aset resmi dan klik SDK; jangan menyebut objek loaded sebagai rendered.
- [ ] Banner hanya Home; tidak menutup navigasi/CTA. Catat ordinary, collapsible-requested, dan expanded-benar-benar-terlihat secara terpisah. Demo tidak dijamin expand/fill.
- [ ] Dengan pesan UMP asli yang terbit: uji Accept, Manage, Do not consent sesuai pilihan pesan; catat `canRequestAds` sebenarnya. Refusal+true bukan bukti LTD. Refusal+false harus tanpa init/request/show dan musik/ekspor tetap bekerja.
- [ ] Uji US opt-out dan Privacy options bila pesan/entry point sebenarnya tersedia. Buka ulang pilihan; native/banner/cache harus dilepas dan tidak muncul iklan usang sesudahnya.
- [ ] Launch pertama tanpa App Open. Resume Home biasa tanpa iklan terlambat. App Open hanya boleh saat loading sungguhan, setelah≥30menit dan engagement sebelumnya; jangan membuat loading palsu untuk mengujinya.
- [ ] Selesaikan Composer lalu Save dan keluar. NORMAL hanya dipertimbangkan pada batas pekerjaan selesai; Back biasa, discard, Help, izin dan membuka fitur tidak menampilkan interstitial.
- [ ] Ekspor WAV30detik dan MP415detik. Hasil terverifikasi tersedia sekali; iklan opsional hanya sebelum Result, tidak menahan file untuk menunggu load. Uji batal/gagal/SAF-cancel/offline/no-fill: langsung lanjut tanpa iklan.
- [ ] Sesudah fullscreen, ekspor lain di<90detik tidak memunculkan iklan. NORMAL berikut di119detik dilewati;120detik baru boleh dipertimbangkan bila gap, dua aksi dan cap juga lolos. Tidak ada sandwich App Open/interstitial.
- [ ] Composer/preview/audio, kamera Hand/Face, recording, proses simpan/ekspor, picker, dialog dan privacy bebas iklan. Periksa background/resume/rotasi tanpa navigasi ganda atau hasil hilang.
- [ ] Uji native pada daftar rekaman yang benar-benar mempunyai≥6entri, bukan membuat entri palsu. Player/share/delete dialog tidak tertutup iklan.
- [ ] Putar instrumen/layer,19pola,20instrumen,8palet; save/reopen, Songs/undo-redo, Hand dan Face tetap normal. Kreasi/favorit/rekaman lama tetap ada. Dengarkan audio sendiri; nol underrun tidak berarti lolos kualitas akustik.
- [ ] AnalyticsOFF tidak otomatis melarang ads yang UMP-eligible; AnalyticsON tidak mengizinkan ads ketika UMP-ineligible. Diagnostics tetap terpisah. Jangan mengklik unit produksi.

Kirim putusan **PASS / PARTIAL / FAIL**, model perangkat/API, masalah UX/audio, dan bukti pesan/toggle yang tidak mengandung kredensial. Actual serving mode dan Limited Ads tetap NOT_VERIFIED tanpa bukti server. Tidak ada otorisasi08C atau release dari checklist ini.
