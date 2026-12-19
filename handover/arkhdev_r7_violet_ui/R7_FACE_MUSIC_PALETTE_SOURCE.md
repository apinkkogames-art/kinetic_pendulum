# Sumber palet Face Music — R7

Sumber sebelum perubahan: `app/src/main/java/com/kineticmusic/pendulum/ui/FaceMusicScreen.kt`
baris 46–47: `FaceAccent=Color(0xFF8854FF)` dan
`FaceLight=Color(0xFFB779FF)`. Keduanya adalah UI produksi, bukan warna pixel
vision/recording. Nilai yang sama juga ada pada `res/drawable/face_guide_*.xml`.
Definisi Face sekarang menunjuk token UI yang sama, tanpa perubahan nilainya.

| Peran | HEX/ARGB R7 | Asal/rasional |
|---|---|---|
| Accent / FaceAccent | #8854FF / 0xFF8854FF | Nilai Face produksi asli; ikon, indikator, garis aktif |
| Highlight / FaceLight | #B779FF / 0xFFB779FF | Nilai Face produksi asli; teks aksen dan kontrol Material |
| Background | #000000 / 0xFF000000 | Shell/stage hitam tetap |
| Ink | #140E24 | Turunan violet gelap dari panel lama |
| ControlInk | #20162F | Panel kontrol ungu gelap |
| PrimaryInk → PrimaryEnd | #6035BF → #713ED6 | Violet gelap yang menjaga kontras teks putih; endpoint lama #713ED6 dipertahankan |
| Surface | #1B122B → #100B1E | Violet gelap, tanpa fill neon besar |
| Control | #271A3B → #171025 | Kontrol/sheet/dialog |
| Selected | #382351 → #271B4F | Pilihan aktif |
| QuietBorder | #8976AA | Outline dengan kontras terukur |
| White | #FCFAFF | Teks utama lama tetap |
| Secondary | #C1B4D8 | Teks pendukung lavender |
| Danger | #FF8097 | Semantik error/destruktif dipertahankan |
| Cyan ikon | #19F1FF | Hanya ikon baru sesuai perluasan instruksi owner |

Token berada di `ui/PremiumComponents.kt`, Material3 scheme di `ui/PendulumApp.kt`;
filter dekorasi terpusat di `ui/StudioArtwork.kt`. Filter memetakan luminance
ke #B779FF, dengan alpha identitas dan offset nol; hitam tetap hitam. Filter
tidak dipasang pada root, EGL, kamera, thumbnail rekaman atau media iklan.

Kontras terhitung dari sRGB: putih/CTA 6,025–7,342:1; teks pendukung/panel
paling terang 7,063:1; lilac/panel pilihan 4,709:1; outline/panel pilihan
3,428:1. #8854FF dipakai sebagai ikon/garis, dengan 3,116:1 pada panel pilihan;
teks aksen memakai #B779FF. Nilai lengkap: `R7_VALIDATION.json`.
