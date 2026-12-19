# 00 — Sources, Evidence Policy & Architectural Decision Register

## Dokumen otoritas dan batasan
Status `DRAFT_OWNER_REVIEW`. Saat memulai di project lain, urutan otoritas adalah:
1. Persetujuan owner pada percakapan project baru (untuk arah yang belum final).
2. `03_SRD_PRODUCT_REQUIREMENTS.md` dan `06_UI_UX_DESIGN_SYSTEM_AND_SCREENS.md` setelah keduanya disetujui/locked.
3. Dokumen arsitektur/scope lainnya yang terhubung ke FR/NFR.
4. Audit APK, Google Play resmi, dan dokumentasi teknologi (evidence, bukan mandat implementasi internal kompetitor).
5. Hipotesis desain — tidak boleh diperlakukan sebagai fakta runtime.

## Kategori bukti
- **A — Static confirmed:** langsung terbaca dalam manifest, APK resource, navigation graph, audio inventory, class identifiers. Bukti ini menunjukkan komponen tersedia, *tidak menjamin fitur runtime berhasil*.
- **B — Official listing claim:** halaman resmi Google Play menyatakan fitur tersedia, perlu UAT untuk kualitasnya.
- **C — Third-party estimate:** AppBrain/AppsXray, angka historis/estimasi bukan data developer/retention/negara.
- **D — Proposed design:** usulan produk sendiri, belum divalidasi.
- **E — Runtime verified:** hanya boleh digunakan setelah tes langsung pada perangkat resmi dan ada evidence screenshot/video & tanggal.

## Decision register
| ADR | Usulan keputusan | Status | Rationale / verifikasi |
|---|---|---|---|
| ADR-001 | Kotlin + Jetpack Compose untuk shell/UI; OpenGL ES atau shader khusus untuk canvas visual saat perlu | PROPOSED | Hindari Compose recomposition 60 fps untuk seluruh animasi |
| ADR-002 | Audio clock menguasai timeline; visual derive time dari audio playback position | PROPOSED | Cegah audio drift dan export mismatch |
| ADR-003 | Fungsi core offline tanpa login/server/AI APIs | PROPOSED | Biaya kecil, kompetitor punya audio assets lokal |
| ADR-004 | MVP terbatas Pendulum Composer, Hand Music dipisah ke fase parity | PROPOSED | Modul gesture memerlukan camera privacy, ML testing, memory optimization |
| ADR-005 | Output MP4 9:16 H.264/AAC, fallback 720p | PROPOSED | Tujuan organik video pendek, compatible sharing |
| ADR-006 | No interstitial saat app open, editor, playback, record atau export | PROPOSED | Menangani keluhan kompetitor, dukung retention |
| ADR-007 | UMP consent before requests for ads; privacy options per region | PROPOSED | US/UK/EEA consent compliance; verify latest docs at implementation |
| ADR-008 | Revenue model AdMob first; optional Remove Ads nonconsumable setelah MVP | OPEN | Owner belum menetapkan SKU/pricing; iklan dapat mengganggu audio |
| ADR-009 | App name/branding orisinal, tidak memakai nama/lambang kompetitor | REQUIRED | Hindari impersonation, IP, Play policy |
| ADR-010 | Pemakai dapat play/save/export tanpa internet; ad failure tidak block app | PROPOSED | Produk inti offline; no forced monetization gate |
| ADR-011 | Library audio legal (CC0/owned/synthesized original); tidak menyalin OGG kompetitor | REQUIRED | `.apks` memuat OGG dengan lisensi campuran; jangan copy |
| ADR-012 | TargetSdk ditetapkan saat mulai coding sesuai Play requirement terkini | OPEN | Tidak kunci SDK versi lama pada template design |
| ADR-013 | PenduGalSon di-screen ulang sebagai potensial pesaing keempat | OPEN / CRITICAL | Sumber pihak ketiga ada, listing aktif Google Play belum dapat diverifikasi, job-to-be-done mungkin berbeda |
| ADR-014 | UI default dark premium, light/high-contrast sebagai opsi desain yang dikaji | PROPOSED | Visual neon lebih hidup pada canvas gelap; aksesibilitas |

## Go/no-go business gates
1. **Competition:** empat atau lebih *listing Play aktif dengan core job identik* => SKIP peluang Blue Ocean, kecuali owner sengaja memutuskan strategi non-Blue-Ocean setelah meninjau hasil; docs boleh dipakai untuk eksperimen teknis.
2. **Demand:** CSV Keyword Planner adalah Google Search, bukan Google Play; jangan fabrikasi Play search volume. Audit autocomplete dan actual US/UK chart terpisah.
3. **Product:** P0 export audio+visual sinkron pada target hardware, berkas bisa dimainkan di editor lain.
4. **Retention:** pengujian pengguna, observasi repeat creations dan D1/D7 diukur setelah soft launch — tidak boleh diasumsikan dari download pesaing.
5. **Monetization:** ad UX compliant, tidak menginterupsi playback, reward jelas.

## Informasi yang wajib ditinjau ulang
- APK yang diterima melalui APKCube adalah build **1.0.9** (versionCode 9). Status Play listing dan paket update dapat berubah.
- Klaim AppsXray `min Android 7.0` bertentangan dengan **manifest APK `minSdkVersion=29 (Android 10)`**; gunakan manifest untuk build yang diaudit, bukan sumber pihak ketiga sebagai otoritas untuk versi yang sama.
- Export player, billing dan Hand Music terbukti ada lewat layout/class/resource, tetapi kualitas runtime belum diperiksa di perangkat.
- Ada indikasi AppsFlyer, RevenueCat, Firebase, AdMob, AppLovin/MAX, Meta Audience Network, Pangle, Mintegral. *Presence of SDK != proof every integration monetizes or collects user data*.

## Tautan sumber publik
- Listing resmi: https://play.google.com/store/apps/details?id=com.atri.pendulum.music
- Pesaing: https://play.google.com/store/apps/details?id=de.danielbark.twa
- Pesaing paid: https://play.google.com/store/apps/details?id=de.danielbark.twaPro
- Potensial pesaing tambahan (belum terverifikasi aktif di Play): https://chrome-stats.com/d/com.tonetxo.pendugalson
- Media3: https://developer.android.com/media/media3
- AdMob UMP: https://developers.google.com/admob/android/privacy
- Android audio: https://developer.android.com/games/sdk/oboe

## Update protocol
Owner yang menyetujui harus menyebut: nama dokumen, versi, keputusan yang disetujui, pengecualian. Codex tidak boleh menandai APPROVED dengan asumsi sendiri. Konflik dokumen dilaporkan sebelum coding, bukan diatasi dengan redesign sepihak.
