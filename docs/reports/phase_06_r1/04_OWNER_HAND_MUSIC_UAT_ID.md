# PHASE 06-R1 — UAT owner di HP POCO fisik

Status: OWNER UAT PENDING. Sesuai instruksi owner terbaru, seluruh pengujian manual dilakukan nanti pada HP POCO fisik. Hasil otomatis/fixture/emulator tidak menggantikannya. Tanggal pelaksanaan dan verdict diisi owner; jangan menyatakan PASS sebelum dicoba.

APK: `D:\PROJECT\KINETIC_PENDULUM\handover\phase_06_r1\Kinetic_Music_Pendulum_06R1_Hand_Chord_Camera_debug.apk`.
Pasang sebagai pembaruan APK debug dengan tanda tangan yang sama. Jangan uninstall atau hapus data. Bila memakai ADB, verifikasi serial HP fisik lalu gunakan `adb -s <SERIAL_POCO_FISIK> install -r "D:\PROJECT\KINETIC_PENDULUM\handover\phase_06_r1\Kinetic_Music_Pendulum_06R1_Hand_Chord_Camera_debug.apk"`.

## Persiapan dan privasi

- [ ] Catat model POCO, Android/API, speaker/headphone, dan versi APK `0.1.0-06R1`. Gunakan cahaya baik dan tampilkan tangan sepenuhnya.
- [ ] Cold launch tetap ke aplikasi biasa; kamera tidak aktif dan tidak ada permintaan izin kamera/mikrofon saat startup.
- [ ] Buka Home → Hand Music Studio. Coba manual audition 1–5 tanpa mengaktifkan kamera; suara adalah triad asli, bukan bukti tracking.
- [ ] Tekan Start camera. Hanya izin CAMERA diminta. Tolak satu kali, coba lagi, dan cek alur izin diblokir → Settings. Composer tetap dapat digunakan.
- [ ] Setelah diizinkan, kamera dan model bekerja tanpa internet. Periksa kamera depan/belakang, skeleton dan label LEFT/RIGHT mengikuti tangan fisik. Crossing/rotasi/occlusion belum tervalidasi fisik.

## Mode satu tangan dan chord

- [ ] Pilih Magenta Chords, C, Major, Bank A, 1 Hand. Gunakan tangan kiri lalu tangan kanan secara terpisah.
- [ ] Tahan 1 jari: C major = C · E · G. 2: D minor = D · F · A. 3: E minor = E · G · B. 4: F major = F · A · C. 5: G major = G · B · D. Ibu jari ikut dihitung; coba kombinasi jari lain dengan jumlah sama.
- [ ] Tahan jumlah yang sama selama 10 detik: hanya satu serangan chord, tetap berbunyi, tidak menyerang ulang setiap frame.
- [ ] Kepalkan 0 jari: chord dilepas. Keluarkan/halangi tangan: suara berhenti dengan release singkat setelah timeout; tidak ada nada menggantung. Tangan kembali harus stabil sebelum berbunyi.
- [ ] Bank B: 1 = A minor (A · C · E), 2 = B diminished (B · D · F), 3 = C major, 4 = F major, 5 = G major. Pindah bank sambil menahan chord: chord lama dilepas, chord baru benar.
- [ ] Pilih Natural minor: C minor = C · D♯ · G; degree II = D · F · G♯ diminished; Bank B VI = G♯ · C · D♯, VII = A♯ · D · F. Coba root selain C untuk memastikan transposisi dan pergantian oktav.
- [ ] Coba tiga template: Piano/C major; Warm Glass/A natural minor; Marimba/E natural minor. Ketiganya harus terdengar berbeda. Ubah salah satu dari 20 instrumen, root, scale dan volume saat aktif tanpa nada tersangkut.

## Mode dua tangan dan keamanan audio

- [ ] Pilih 2 Hands. Hanya tangan KIRI memilih chord. Tangan KANAN saja tidak memainkan chord. Tidak terjadi perpindahan diam-diam ke 1 Hand.
- [ ] Tahan chord kiri. Gerakkan telapak kanan vertikal: atas lebih keras, bawah lebih pelan. Gerakkan horizontal: brightness/filter benar-benar berubah pada suara dan indikator; bukan hanya animasi.
- [ ] Keluarkan tangan kanan: chord kiri tetap hidup; ekspresi membeku sebentar lalu kembali netral dengan halus. Keluarkan kiri: chord dilepas. Coba tangan bersilang, salah satu tertutup dan gerakan cepat.
- [ ] Ubah mode, bank dan instrumen saat aktif, lalu Back, Home Android, rotasi, layar mati, dan gangguan audio. Kamera berhenti setelah keluar/background, tidak autoresume, tidak ada nada tersangkut atau dua sesi audio sekaligus.
- [ ] Dengarkan pada volume nyaman, kemudian cek volume tinggi sesuai kenyamanan. Nilai crackle/distorsi dan respons pada speaker/headphone. Nol underrun otomatis bukan bukti suara fisik bebas distorsi.

## Rekaman, hasil dan galeri

- [ ] Record 15–60 detik dengan adegan kamera nyata, sedikitnya tiga chord berbeda dan ekspresi kanan. Periksa timer, Stop, finalizing, dan hasil.
- [ ] Putar hasil: gambar kamera nyata + audio synth chord yang dibuat saat performa; bukan mikrofon, bukan animasi Composer, bukan video senyap. Skeleton live tidak tertanam di hasil, sesuai pemberitahuan. Mirroring hasil mungkin berbeda dari preview.
- [ ] Cek serangan chord dibanding gestur pada awal, tengah dan akhir. **Sinkronisasi optik belum disertifikasi**: origin audio memakai estimasi callback Start CameraX. Catat offset/drift yang terdengar/terlihat; durasi track sama tidak membuktikan sinkronisasi.
- [ ] Coba Play internal, Open aplikasi video lain, Share ke target pilihan Anda, dan Save copy via pemilih berkas. Periksa nama dan durasi; galeri tetap muncul setelah tutup/buka aplikasi. Berkas yang dihapus di luar aplikasi ditangani tanpa crash.
- [ ] Batalkan saat merekam dan finalizing; ulangi Record. Tidak ada hasil parsial publik. Coba background saat rekam dan ruang penyimpanan kurang bila memungkinkan tanpa menghapus data owner.

## Regresi dan hasil

- [ ] Tiga kreasi owner sebelumnya masih dapat dibuka dengan ID/konten/favorit semula. Save as New dan Single/Layered/Mute/Solo 03C tetap berjalan; Hand Music tidak menimpa Composer.
- [ ] Composer, Songs/editor/undo-redo, 19 animasi/template, 20 instrumen, 8 palet, Auto/30/60, WAV 30 s dan MP4 15 s tetap dapat dipakai. UAT MP4 lama 60/120 s serta masalah jank 03C tetap terbuka sampai ditutup terpisah.
- [ ] Periksa font besar 1.3×, scroll, safe area, TalkBack, bank/mode terpilih dan kontrol rekam pada POCO. Tujuh terjemahan adalah UNVERIFIED_TRANSLATION.

Verdict owner: **PENDING / PASS / PARTIAL / FAIL**. Catat langkah gagal, ekspektasi, aktual dan apakah dapat diulang. Tidak perlu melakukan UAT manual pada emulator. STOP — AWAIT OWNER REVIEW.
