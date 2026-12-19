# PHASE 01A-R2 — checklist UAT owner

**Status: PENDING. Jangan anggap tes otomatis sebagai OWNER UAT PASS.**

Pasang APK melalui pembaruan, tanpa uninstall atau clear data:

```powershell
adb install -r "D:\PROJECT\KINETIC_PENDULUM\handover\phase_01a_r2\Kinetic_Music_Pendulum_01A_R2_debug.apk"
```

Gunakan AVD `Kinetic_Phase_01A_API36`, idealnya RAM runtime 4 GB. AVD 2 GB sempat mengalami System UI ANR saat boot. Volume media diatur sendiri oleh owner; aplikasi tidak mengubah volume sistem.

- [ ] Home dan tiga halaman pengantar tetap sesuai visual yang disetujui; onboarding tidak muncul ulang setelah sudah selesai.
- [ ] Create → Play. Tahan dan geser Balls, BPM, dan Tempo Delta perlahan, lalu cepat. Angka, jumlah bola dan musik bereaksi **sebelum jari dilepas**, tanpa kembali ke awal setiap langkah. Perubahan suara melewati buffer sekitar 200 ms ditambah coalescing; jangan mengharapkan latensi nol.
- [ ] Pause → geser parameter → ganti tab → tutup/buka panel → Resume. Nilai tetap sama dan tidak ada crash atau nada tertahan. Reset tetap menghentikan dan kembali ke awal.
- [ ] Dengarkan **Piano, Music Box, Kalimba, Warm Glass** pada volume media normal, lalu melalui headphone. Bedakan karakter, pitch, attack dan ekornya; nilai apakah musikal dan nyaman. Uji Master volume termasuk nol, tanpa perubahan volume sistem.
- [ ] Mainkan keempat template. Periksa hubungan bunyi dengan bola melintasi pusat dan kontur nada yang berulang. Nilai yang ditampilkan tetap sama setelah kembali dari Settings.
- [ ] Buka Root/Scale/Sound. Semua opsi dapat dibaca, dipilih, digulir dan ditutup; popup tidak terpotong. Periksa 360dp dan 393dp pada font 1,0×/1,3×, termasuk label panjang dan CJK.
- [ ] Nilai besar bola, glow, rod dan trail pada 2 serta 12 bola. Tidak terpotong di ekstrem dan latar Composer hitam; tidak ada wallpaper baru.
- [ ] Buka kreasi R1 yang sudah ada. Save kreasi uji baru, reopen, rename, Save as new dan hapus **hanya kreasi uji**. Jangan hapus data lama. Bandingkan parameter, bukan kesamaan waveform dengan mesin R1.
- [ ] Ganti bahasa, kembali ke Composer, lalu Home/background dan kembali. Playback berhenti saat background dan tidak hidup sendiri. Tujuh terjemahan selain English masih **UNVERIFIED_TRANSLATION**.

Dengarkan rekaman native di [evidence](evidence/): `native_default_PIANO_84_A_MINOR_PENTATONIC_8.wav`, `native_MUSIC_BOX_64_C_MAJOR_6.wav`, `native_KALIMBA_112_D_NATURAL_MINOR_10.wav`, `native_WARM_GLASS_96_G_MINOR_PENTATONIC_12.wav`. Lihat `live_drag_393.mp4` (video tanpa audio) serta screenshot `live_*_finger_down_*`. WAV ini hanya bukti pengujian, bukan fitur Export.

Kembalikan **PASS / PARTIAL / FAIL**, sebutkan instrumen/template, parameter, volume media, perangkat/output, screenshot dan masalah yang masih terasa. Kualitas piano sintetis belum berarti setara piano rekaman atau bank kompetitor 19 instrumen.

**STOP setelah review R2. Tidak ada otorisasi fase berikutnya.**
