# PHASE 03B-R3 — Checklist UAT owner POCO (PENDING)

Isi PASS / PARTIAL / FAIL sendiri. Build dan telemetry bukan penerimaan visual/
pendengaran. Jangan uninstall, clear data, wipe, ubah Hz/resolusi atau menimpa kreasi.

```powershell
Set-Location D:\PROJECT\KINETIC_PENDULUM
.\RUN_POCO_F5_PRO_KINETIC.ps1 -ApkPath 'D:\PROJECT\KINETIC_PENDULUM\handover\phase_03b_r3\Kinetic_Music_Pendulum_03B_R3_Adaptive_FPS_debug.apk'
adb devices
adb -s SERIAL emu avd name
```

1. Pastikan versi03B-R3 dan nama AVD POCO_F5_PRO. Periksa tiga kreasi lama tanpa
   menyimpan ulang: ID, judul, parameter, arrangement dan favorit tidak berubah.
2. Composer → Visual: Auto /30 FPS /60 FPS terlihat dan bisa disentuh. Auto adalah
   rekomendasi/default. Animation, Palette, Glow tetap dapat dijangkau dengan scroll.
3. Mainkan Pendulum, Wave, Lissajous Loom pada12 bola/BPM180/delta4/glow100. Ganti
   Auto→30→60→Auto sambil mendengar. Musik/posisi tidak restart atau duplikasi.
4. Bedakan target dari angka GL ~FPS dan Display Hz. Tunggu2–4 detik untuk sampel.
   Jika ~9 tetap muncul, catat konfigurasi/rute/waktu; jangan menilainya30 hanya
   karena target30. Label Measuring saat belum ada sampel adalah normal.
5. Bandingkan kelancaran30 dan60 pada sesi yang sama, normal serta expanded. Nilai
   stabilitas gerak, freeze/long gap, sinkronisasi dan kenyamanan; tidak perlu60
   jika30 lebih nyaman. Catat kondisi emulator setelah reconnect/boot.
6. Pilih30, buka Settings/kembali, pindah layar, rotasi, tutup proses lalu buka lagi.
   Pilihan harus tetap30. Background harus pause; kembali tidak auto-resume.
7. Coba2/8/12 bola,20 instrumen,19 animasi,8 palet,12 Songs dan19 Templates. Dengarkan
   speaker/headphone pada volume nyaman dan volume penuh secara manual; crackle
   sebelumnya belum dinyatakan selesai. Catat MEDIA/host volume dan rute.
8. Edit Song, Undo/Redo, audition; Save/Reopen dan Save as New pada salinan QA.
   Jangan mengedit kreasi asli untuk pengujian. Preview Song tetap kontinu saat FPS diganti.
9. Ekspor arrangement edit WAV30s dan MP415s saat pilihan Auto/30/60. Video harus
   tetap720×1280/30fps dan musik sama. Coba cancel/retry. UAT panjang60/120s lama
   tetap terbuka; hasil15s tidak menutupnya.
10. Periksa360/393dp dan font1,0/1,3 pada perangkat yang sesuai tanpa mengubah AVD
    utama hanya demi QA. Coba TalkBack: setiap radio punya nama/status dipilih,
    teks terbaca, tidak tertutup dock/gesture area. Terjemahan non-English masih draft.

Hasil owner: ____ · Tanggal: ____ · AVD/perangkat/API/Hz: ____ · FPS GL: ____.
Audio route/MEDIA/host volume: ____ · Langkah/kejadian/waktu: ____.

STOP — tunggu review dan persetujuan owner; tidak memulai fase lain/kamera/layering/ads.
