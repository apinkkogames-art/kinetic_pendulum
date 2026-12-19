# Inventaris UI R7

Seluruh route produksi diperiksa dari `PendulumApp.kt`; tidak ada route baru.

| Surface | Implementasi/coverage | Validasi |
|---|---|---|
| Loading/startup | ExportMotionHero, progress dan teks memakai token violet/lilac | Capture startup POCO asli |
| Onboarding 3 halaman | Background + foreground dekoratif difilter; step/CTA bertoken; logo ikon baru | Inventaris sumber; replay visual akhir masih owner UAT |
| Home/header/nav/cards | Dua background difilter, CTA/outline/ikon/nav violet, logo baru | Sebelum/sesudah POCO |
| Composer/expanded | Toolbar, tab, slider, dropdown, selector frame dan dialog memakai token baru | Capture default; Play/Pause/Reset; renderer tetap |
| Arrangement | Hanya tinta layer pada editor note menjadi violet/lilac/lavender | Sumber; algoritme/score tetap |
| Templates | ArtHeader dekoratif difilter; chip/button/teks lilac | Sumber; KineticPreview/palet konten tetap |
| Songs/detail/favorites | Token UI, category/nomor lilac, error Danger, header difilter | Sumber; catalog/score/audio tetap |
| My Creations/favorites | Token UI inherited; thumbnail geometri/palet konten tetap | Sumber; tidak membuka/mengubah file privat owner |
| Settings/About/Support | Header dekoratif difilter, panel/outline/teks/aksi bertoken | Sebelum/sesudah POCO |
| Privacy & Data/language/licenses | Material scheme dan token shared | Sumber; string/pilihan/URL/perilaku tetap |
| Hand hub/help/controls | Magenta/cyan dekoratif menjadi violet/lilac; guide dan ikon hub | Sebelum/sesudah hub POCO |
| Hand live/recording/library | Overlay/controls inherited; success label lilac; fallback artwork difilter | Sumber; preview/landmark/recognition/rekaman tidak difilter |
| Face hub/help/controls | FaceAccent/FaceLight tetap sama, surface shared diselaraskan; satu panah guide cyan menjadi lilac | Sebelum/sesudah hub POCO |
| Face live/recording/library | Shared controls/overlays/loading | Sumber; vision dan hasil video tetap |
| WAV/MP4/save/share UI | Dialog/sheet/textfield/chip/progress/CTA/Lottie dari shared tokens/filter | Popup save native; engine/export tidak dijalankan ulang |
| Native ad app-owned layout | Warna container/CTA saja menjadi violet/lilac | Registrasi/placement/cache/guard/SDK media tetap |
| SDK/system UI | Tidak difilter | UMP, creatives, permission/share chooser bukan UI milik app |
| System bars | Hitam #000000 tetap; XML colorAccent menjadi #8854FF | Sumber/capture |
| Brand icons | SVG baru Pendulum Gate violet/ungu/cyan, semua density, adaptive foreground, monochrome, UI dan PNG512 | Otorisasi lanjutan owner; safe core ≤33dp |

## Dua background Home wajib

`app/src/main/res/drawable-nodpi/bg_home_cyberfunk_full.webp` dan
`bg_home_premium.webp` tetap memakai nama/byte/dimensi/alpha asli, dengan
`StudioArtColorFilter` tepat pada kedua Image produksi di `PendulumApp.kt`.
Keduanya tampil hitam/violet/lilac pada capture. Ini recolor native saat draw,
bukan penggantian bitmap sumber. Overlay hitam transparan dan ContentScale.Crop
tetap. ArtHeader Settings/Songs/Templates dan keenam artwork onboarding memakai
filter sama; tidak ada file gambar stock baru.

## Lottie: 2 asset produksi

- `res/raw/export_loading_premium.json`: 512×512, 30 fps, 120 frame/4s, 3 layer.
  Dua stroke dekoratif cyan/magenta menjadi lilac/violet; bitmap sculpture
  difilter lewat keypath tepat `Original imagegen loading sculpture`.
- `res/raw/export_success_premium.json`: 512×512, 30 fps, 72 frame/2,4s, 1 layer.
  Bitmap sculpture difilter lewat `Original imagegen success sculpture`.
- `ExportMotionHero` dipakai startup/WAV/MP4/Face/Hand. Fallback Image biasa,
  termasuk Hand saat animasi sistem nonaktif, juga difilter. Iteration/play
  policy, progress produksi, transforms, keyframes dan embedded image tetap.
- JSON, bitmap embedded, dan struktur dibandingkan terhadap APK R6 demo.
  Native loadability/render dicatat pada hasil runner visual, bukan disimpulkan
  hanya dari JSON valid.

Pencarian target pada semua berkas Kotlin UI tidak menyisakan literal
FF2BB5/19F1FF/C21597/7D145E. Cyan baru sengaja ada pada ikon; magenta/cyan
Composer/preset, warna kamera/media/SDK dan semantik error dipertahankan.
