# UAT owner — REPACK-MYTHIC-R2

1. Gunakan AAB **2.4.7/kode39** pada entri Play **com.akrh.mlb_guide** untuk
   menggantikan Mythic Coach. Pastikan kode39 belum digunakan di akun. Jangan
   uninstall/clear data instalasi lama. Keystore tetap keystore Mythic asli.
2. Periksa Privacy & Data → Open Privacy Policy membuka
   https://sites.google.com/view/kineticmelody. Halaman online berjudul
   Kinetic: Pendulum Melody. URL sama untuk seluruh locale.
3. Settings → Support & community: menu kontak developer sudah menjadi **Rate
   us**. Tombol membuka listing aplikasi lama yang sama, bukan package QA.
   Uji Google Play tersedia/tidak tersedia; fallback membuka halaman web Play.
4. Periksa label dalam English, Deutsch, Français, Español, 日本語, 한국어,
   Português (Brasil), 中文繁體. Uji 360/393dp dan font1.0×/1.3×. Terjemahan
   tetap memerlukan penilaian bahasa owner/native speaker.
5. Pada wilayah yang diwajibkan Google, pesan consent UMP harus tampil sebelum
   iklan diperbolehkan SDK. Periksa nama/ikon Kinetic, tombol Consent,
   Do not consent dan Manage options. Ketiadaan pesan di Indonesia tidak
   otomatis berarti cacat: kebutuhan pesan ditentukan UMP.
6. Bila UMP mewajibkan Privacy Options, buka Settings → Privacy & Data →
   Manage ad privacy options dan pastikan formulir resmi dapat dibuka kembali.
   Penolakan consent tidak boleh memblokir fungsi musik/simpan/share.
7. Di AdMob, cocokkan App ID `ca-app-pub-2977279147214946~6595928004` dan unit
   Native `/6698919370`, App Open `/8113457565`, Interstitial `/7887445489`.
   Periksa URL privacy pada pesan yang dipublikasikan juga memakai URL baru;
   mengubah URL di aplikasi tidak mengedit konfigurasi console AdMob.
8. Policy publik baru masih memuat rujukan analytics/diagnostics/banner secara
   umum, sedangkan build ini tidak mengaktifkan fitur tersebut. Selaraskan
   policy/listing/Data safety sebelum rollout. Tidak ada situs/console diubah
   oleh tugas ini. Jangan klik iklan produksi untuk developer QA.

OWNER UAT: PENDING. Laporkan PASS/PARTIAL/FAIL beserta langkah reproduksi.
