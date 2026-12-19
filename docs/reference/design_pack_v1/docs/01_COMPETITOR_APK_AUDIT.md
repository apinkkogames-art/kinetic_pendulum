# 01 — Competitor APK Static Audit — Kinetic Melody: Pendulum 1.0.9

## Scope & chain of custody
- File diterima: `Kinetic-Melody-Pendulum_1.0.9_apkcube.apks` (container APKs ZIP; pihak ketiga APKCube; **bukan sumber resmi untuk instalasi**).
- SHA-256 paket `.apks`: `b911d648a716e1afb91543eb0b69978d195bc522b48804efcff89be01837ed85`.
- SHA-256 inner `base.apk`: `bd95a82fc94366ddd70769d3523116861ac574627e8767b49be1c445d6468fd9`.
- Isi wrapper: `base.apk`, `split_config.arm64_v8a.apk`, dan tujuh split density (ldpi, mdpi, tvdpi, hdpi, xhdpi, xxhdpi, xxxhdpi), plus `APKCube.txt`.
- Metode: pemeriksaan ZIP entries, binary AndroidManifest XML, binary layout dan navigation resource, resource string table, DEX class-name inventory. **Tidak diinstal, tidak dijalankan, tidak mendekompilasi algoritma proprietary, tidak melakukan network test**.
- Bukti terutama **A-static**. Nama kelas/resource hanya menyatakan keberadaan screen/logic, bukan operasional sukses.

## Identitas build dan requirement nyata
| Aspek | Audit APK |
|---|---|
| Package id | `com.atri.pendulum.music` |
| Version | `1.0.9` / code `9` |
| Main activity | `com.npt.pendulum.music.ui.MainActivity` |
| Minimum SDK manifest | 29 (Android 10) |
| Target SDK manifest | 36 |
| Compile SDK metadata | 37 |
| Orientation | Main Activity portrait |
| User-facing languages | `en`, `fr`, `mr`, `es`, `zh`, `pt-PT`, `ru`, `id`, `fil`, `bn`, `pt-BR`, `af` (12 locale entries) |
| Main UI technology | Android XML/Fragments + Navigation; custom GL surface; Room present. Ini **bukan bukti Compose**. |
| Primary renderer clue | `PendulumGLSurfaceView` (OpenGL) |
| Other renderer clue | `SongWheelView` |
| Local DB clue | `PendulumDatabase` + Room generated implementation |
| Purchase SDK clues | Play Billing, RevenueCat |
| Analytics/ads clues | Firebase, AppsFlyer, AdMob, AppLovin/MAX, Meta Audience Network, Pangle, Mintegral |

**Izin manifest:** INTERNET, ACCESS_NETWORK_STATE, POST_NOTIFICATIONS, CAMERA, AD_ID/AdServices identifiers, BILLING, VIBRATE, WAKE_LOCK, FOREGROUND_SERVICE, ACCESS_WIFI_STATE, RECEIVE, install referrer, license check, dan library-specific entries. Front camera declared **optional** (`required=false`). Ini bukan daftar yang otomatis harus dipakai app baru. Foto/video media read permission tidak muncul sebagai syarat utama; export kemungkinan menggunakan system APIs, perlu UAT untuk membuktikan.

## Inventory audio: kuat dan terukur
- `assets/instruments/` berisi **19 folder instrumen** dan **160 file `.ogg`**; filename sample menyebut nomor MIDI note (mis. `60.ogg`, `72.ogg`). Ini menyokong hipotesis *sample-based offline playback* tetapi playback/pitch-shifting spesifik **tidak terbukti**.
- 19 folder: `celesta` (8), `electric_piano` (11), `flute` (8), `glockenspiel` (6), `guitar` (9), `harp` (8), `jal_tarang` (8), `kalimba` (9), `koto` (8), `marimba` (10), `music_box` (8), `piano` (10), `sitar` (8), `steel_drum` (8), `synth` (11), `tabla` (7), `tubular_bells` (3), `violin` (12), `xylophone` (8).
- `assets/instruments/LICENSE.txt`: mereferensikan **VSCO-2 CE CC0** untuk beberapa instrument rekaman, dan menyatakan instrumen lain dibuat sintetis untuk aplikasi itu. Kita **wajib memperoleh aset sendiri** dan bukti lisensinya; **jangan menyalin file `.ogg` dari APK**.

## Screen inventory dari `res/navigation/nav_graph.xml`
| Layar yang teridentifikasi | Bukti resource | Fungsi yang diindikasikan |
|---|---|---|
| Splash | `SplashFragment` | startup |
| Language | `LanguageFragment` | pilihan bahasa awal/settings |
| Onboarding | `OnboardingFragment` | tutorial pengantar |
| Home | `HomeFragment` | entry ke template/creations/settings/song/hand music |
| Templates | `TemplatesFragment` | kategori dan katalog preset |
| Edit | `EditFragment` | parametric pendulum editor |
| Enjoy | `PlayingFragment` | full-screen play |
| Tutorial | `TutorialFragment` | balls, tempo, delta, root, scale, save |
| Save Success | `SaveSuccessFragment` | konfirmasi simpan |
| My Creations | `MyPendulumsFragment` | pendulum presets + hand music recordings |
| Settings | `SettingFragment` | language/settings lainnya |
| Songs / Song player | `SongsFragment`, `SongPlayerFragment` | melodi siap-play |
| Hand Music Templates | `HandMusicTemplatesFragment` | pola permainan tangan |
| Hand Music Preview | `HandMusicPreviewFragment` | preview template; ada error memuat video dari koneksi |
| Hand Music | `HandMusicFragment` | live camera/gesture chord |
| Hand Music Success | `HandMusicSuccessFragment` | hasil rekaman |
| Recording Player | `RecordingPlayerFragment` | pemutaran rekaman |

Layout XML yang ditemukan antara lain `dialog_export`, `dialog_edit_color`, `dialog_edit_options`, `dialog_edit_root_key`, `dialog_edit_stepper`, `dialog_preset_name`, `dialog_preset_thumbnail`, `dialog_hand_music_guide`, `item_song`, `item_template`, `fragment_*` sebagaimana daftar screen.

## Evidence untuk parameter dan fitur pendulum
- Parameter: **Balls, Tempo BPM, Tempo Delta 1/X, Root Key, Scale, Instrument, Animation, Color** (resource strings & tutorial).
- Scales: Chromatic, Major, Major Pentatonic, Major 5th, Minor, Minor Pentatonic, Minor 5th; One Tone dan Quarter Tone berlabel PRO.
- Visual styles resource labels (15): Pendulum, Wave, Orbit, Infinity, Spiral, Flower, Heart, Star, Disc, Bounding, Fan, Half Disc, Spoke, Roundabout (PRO), Tunnel (PRO). Resource ada, **tidak berarti semuanya dapat diaktifkan dalam tiap versi**.
- Template categories: Classic, Groove, Hypnotic, Relax, Shapes.
- Song controls: speed %, shape, rainbow color, show/hide lanes, replay.
- Export dialog: type audio/video, format, duration, progress, retry, save, share. **Pilihan codec/resolusi spesifik belum diekstrak/diuji.**
- My Creations: create/edit, save, rename, delete, choose thumbnails. Hand Music recording juga tersimpan.
- Monetization UI clues: PRO upgrade, paywall labels, ads-loading messages, native ad view in template and song screen.

## EXTRA FITUR BESAR: Hand Music (harus menjadi workstream parity)
- `assets/hand_landmarker.task` ~7.8 MB dan `libmediapipe_tasks_vision_jni.so` ~14.4 MB ada di arm64 split. Ini cocok dengan stack **on-device hand tracking** namun tidak membuktikan pipeline kamera secara runtime.
- UI strings menyinggung permission CAMERA, 1-hand/2-hands mode, feedback tracking, chord major/minor, chord quality (7th etc.), volume menurut posisi tangan, key/tone selector, tutorial gesture, camera failure, Hand Music Recording, dan saved video.
- **Mengapa penting:** sebelum audit APK, deskripsi listing dominan pendulum. Jika hanya membangun editor, produk belum mencapai parity terhadap versi APK ini.
- **Risiko:** baterai, suhu, kamera/privasi, kondisi gelap, landmark detection, audio latency. Rancang UX tersendiri dan hardware gating.
- Catatan: teks permission di APK menyatakan kamera direkam hanya ketika user memilih Record; jangan terima klaim ini sebagai validasi privasi tanpa UAT/network audit.

## Komponen besar yang tampaknya tidak proporsional
- `base.apk` ~40 MB dalam wrapper, audio samples 160 file OGG.
- `split_config.arm64_v8a.apk` ~16.8 MB (uncompressed), library MediaPipe Vision ~14.4 MB.
- `assets/hand_landmarker.task` ~7.8 MB.
- Banyak SDK ads/analytics pihak ketiga membuat package dan method count besar. **Produk kita tidak perlu meniru semua dependency**; pilih minimal stack untuk ukuran, performa, privasi.

## Batas bukti dan kebutuhan inspeksi lanjutan
- Tidak ada eksekusi aplikasi; belum terverifikasi layar visual final, walkthrough, PRO gating, subscription terms, aturan popup, ad frequency, actual FPS/latency, export format, save schema, runtime localization coverage.
- APKCube adalah pihak ketiga; file dapat berbeda dari release resmi. Validasi menggunakan **aplikasi terinstal dari Google Play** pada perangkat UAT, jangan melewati proteksi lisensi.
- UI/resource bukan izin menggunakan artwork, fonts, icons, OGG samples, model ML milik pihak lain.
- Jangan menyalin identifier SDK, token, secret atau debug configurations competitor ke project baru.

## External references
- https://play.google.com/store/apps/details?id=com.atri.pendulum.music
- https://www.appbrain.com/app/kinetic-melody-pendulum/com.atri.pendulum.music
- https://appsxray.com/app/com.atri.pendulum.music
