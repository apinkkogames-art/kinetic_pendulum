# R7 — otorisasi UI violet dan ikon baru

19 November 2026, Asia/Jakarta. Jenis tugas: implementasi visual, APK debug DEMO,
preview POCO fisik; tanpa rilis atau upload.

Instruksi langsung owner mengaktifkan
`CODEX_R7_VIOLET_PURPLE_UI_RECOLOR_FACE_MUSIC_REFERENCE.md` dan meminta POCO USB.
Instruksi berikutnya menegaskan Lottie startup, bar loading dan seluruh magenta
dekoratif ikut menjadi violet. Owner kemudian memperluas scope ikon menjadi
violet/ungu/cyan dan memilih eksplisit **“Buat desain baru, tetap jelas
menggambarkan pendulum”**. Keputusan terbaru ini menggantikan BRAND EXCEPTION
prompt R7 hanya untuk ikon: master SVG, logo dalam aplikasi, launcher legacy,
adaptive/themed, dan PNG ikon 512 px. Feature graphic, screenshot listing lama,
AAB R5/R6/closed-test dan teks listing tidak diubah.

Scope ini juga menggantikan warna UI magenta dari arahan visual lama. Warna
konten 19 motion/palet Composer tetap dilindungi. Shell tetap #000000.
Tidak ada otorisasi fase fungsional, perubahan kamera/audio/ekspor/iklan,
signing upload key, versioning produksi baru, dashboard atau operasi Git.

Keputusan implementasi: recolor bitmap dekoratif secara native melalui color
matrix yang dipasang hanya pada Image dekoratif dan layer gambar Lottie yang
bernama tepat. Bitmap sumber, alpha, ukuran, crop dan struktur tidak diregenerasi.
Dua stroke Lottie dan satu aksen ilustrasi panduan yang merupakan vector diubah
langsung. Ini mempertahankan artwork asli secara deterministik; APK menampilkan
background Home dan Lottie ungu. Ikon berbeda: SVG first-party baru dirasterisasi
deterministik dengan Chrome, lalu diekspor ke ukuran Android. Tidak menggunakan
generasi bitmap atau aset pihak ketiga.

Validasi terbatas: build/resource/kontras; capture enam layar sebelum/sesudah,
startup dan override Compose 360/393 dp × font 1,0/1,3 di POCO. Bukan audit ulang
227 tes, benchmark, optical camera QA, listening UAT atau validasi ekspor panjang.
APK R6 demo bersertifikat debug sama sempat dipasang dengan `install -r -d -t`
untuk capture pembanding yang benar, kemudian diperbarui kembali ke R7 memakai
`install -r -t`. Tidak uninstall, clear data, rollback snapshot, migrasi atau
perubahan pengaturan global. Semua edit komposisi QA tetap tidak disimpan dan
dibuang melalui dialog miliknya sendiri; tidak ada komposisi owner yang diedit.

Runner layout awal mengungkap masalah sequencing harness: Back belum menutup
popup sebelum pergantian constraint. Percobaan kedua dihentikan ketika masih
pada kasus font pertama, sebelum ada konfirmasi Save. Runner diperbaiki memakai
aksi **Cancel** eksplisit dan menunggu dialog hilang; tidak ada panggilan Save
konfirmasi. Ini koreksi harness pengujian, bukan perubahan flow produk. Run
final menghasilkan 24 capture layout + 2 render Lottie dan seluruh assertion
berhasil. Log awal/interrupt disimpan sebagai bukti opsional, bukan PASS produk.

Owner acceptance tetap PENDING. STOP setelah paket ini; tidak membuat AAB baru.
