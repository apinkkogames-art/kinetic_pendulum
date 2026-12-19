# AR-01 — Pendulum Music Maker | Product & System Design Pack v1.0

**Tanggal baseline:** 2026-11-11 · **Status:** DESIGN BASELINE PROPOSED / NOT YET OWNER APPROVED  
**Tujuan:** Handover ke project ChatGPT tersendiri dan Codex di VS Code. **Belum ada kode produksi dan belum ada keputusan memulai development penuh.**

## Mulai dari sini
1. Baca `docs/00_SOURCE_OF_TRUTH_AND_DECISIONS.md` — hierarki bukti, keputusan terbuka, larangan asumsi.
2. Baca `docs/01_COMPETITOR_APK_AUDIT.md` — temuan nyata dari `.apks` v1.0.9, tingkat keyakinan setiap klaim, dan apa yang belum terbukti runtime.
3. Baca `docs/02_FEATURE_PARITY_AND_DIFFERENTIATION.md` — semua fitur referensi, fase parity, pembeda yang harus lebih baik.
4. Baca `docs/03_SRD_PRODUCT_REQUIREMENTS.md` — spesifikasi sistem utama, seluruh FR/NFR, flows, gate rilis.
5. Baca `docs/04_SYSTEM_ARCHITECTURE.md` dan `docs/05_AUDIO_ANIMATION_EXPORT_DESIGN.md` — rancangan teknis implementasi yang bisa diaudit.
6. Baca `docs/06_UI_UX_DESIGN_SYSTEM_AND_SCREENS.md` — navigasi dan screen-by-screen layout/prototype requirements.
7. Baca `docs/07_DATA_STORAGE_PERMISSIONS_PRIVACY.md`, `docs/08_MONETIZATION_AND_ANALYTICS.md` dan `docs/09_QA_UAT_ACCEPTANCE.md`.
8. Baca `docs/10_ROADMAP_EFFORT_RISK_AND_GATES.md`, `docs/11_RUNTIME_COMPETITOR_WALKTHROUGH.md`, `docs/12_TIER1_KEYWORD_EVIDENCE.md`, dan `codex/AGENTS.md` / `codex/PHASE_00_DESIGN_VALIDATION_PROMPT.md`.

## Status produk
- **Reference competitor:** Kinetic Melody: Pendulum (`com.atri.pendulum.music`), build yang diterima `1.0.9`, `versionCode=9`.
- **Arah produk:** original Android native **Pendulum Music Studio** (nama kerja, jangan langsung pakai merek kompetitor), US/UK first, Jerman berikutnya.
- **Keputusan riset sebelumnya:** GO untuk **validasi prototype**, **bukan** keputusan investasi/perilisan penuh.
- **Batas kompetisi Golden Keyword v2:** maksimal tiga **listing pesaing langsung aktif**; setiap temuan keempat memerlukan audit ulang sebelum klaim Blue Ocean. Ada potensi pesaing tambahan *PenduGalSon* yang masih harus dikonfirmasi status Play Store dan kesetaraan core job-nya.
- **Kondisi benchmark:** kompetitor bukan sekadar pendulum wave editor; dalam APK ada modul **Hand Music** (pelacakan dua tangan, chord, kamera, perekaman), Songs, Template Library, My Creations, editor, player, export, tutorial, monetisasi.
- **Jangan kloning aset/kode/UI visual kompetitor**. Capai fitur yang sebanding lewat implementasi, narasi, visual dan musik orisinal.

## Scope bertingkat (untuk menjaga eksekusi realistis)
- **P0 Technical Spike:** music clock + realtime physics visuals + offline audio + sample-accurate export proof.
- **P1 Core MVP:** onboarding, create/edit/play, basic patterns/instruments/scales, templates, save/reopen, audio/video export, UX premium, offline.
- **P2 Feature Parity:** 19 instrumen dengan aset legal, koleksi visual lengkap setelah QA, Songs/presets, library, Pro/ads setelah pengujian, bahasa inti; **Hand Music** dengan gesture dan recording sebagai workstream terpisah.
- **P3 Differentiation:** advanced editor usability, 9:16 creator workflow, share presets, precise control, repeatable challenges (hypothesis), accessibility.

P0/P1 bukan parity penuh. Jangan pernah mengklaim produk 'setara kompetitor' sebelum P2+ acceptance pada perangkat asli.

## Peta dokumen
| File | Keluaran dan alasan |
|---|---|
| `docs/00_SOURCE_OF_TRUTH_AND_DECISIONS.md` | Decision register dan matriks keyakinan |
| `docs/01_COMPETITOR_APK_AUDIT.md` | APK inventory, manifest, nav, assets, legal/privacy, unknowns |
| `docs/02_FEATURE_PARITY_AND_DIFFERENTIATION.md` | Feature/phase matrix + gap parity |
| `docs/03_SRD_PRODUCT_REQUIREMENTS.md` | SRD ber-ID, user journeys dan NFR |
| `docs/04_SYSTEM_ARCHITECTURE.md` | Modul, komponen, dependency, event & state handling |
| `docs/05_AUDIO_ANIMATION_EXPORT_DESIGN.md` | Math/audio clock, sample rendering, MP4 export contracts |
| `docs/06_UI_UX_DESIGN_SYSTEM_AND_SCREENS.md` | Design tokens, struktur screen, states, UX flows |
| `docs/07_DATA_STORAGE_PERMISSIONS_PRIVACY.md` | DB, entity, lifecycle, offline, permission plan |
| `docs/08_MONETIZATION_AND_ANALYTICS.md` | AdMob, UMP, optional billing, event analytics, KPI |
| `docs/09_QA_UAT_ACCEPTANCE.md` | Traceability tests, performance benchmarks, device UAT |
| `docs/10_ROADMAP_EFFORT_RISK_AND_GATES.md` | Urutan fase Codex, estimasi, risiko, GO gates |
| `docs/11_RUNTIME_COMPETITOR_WALKTHROUGH.md` | Daftar pengujian fitur kompetitor yang belum dapat dibuktikan dari static APK |
| `docs/12_TIER1_KEYWORD_EVIDENCE.md` | Temuan 2 CSV Keyword Planner beserta batas interpretasi |
| `NEW_PROJECT_CHAT_START.md` | Handover siap tempel untuk chat project baru |
| `codex/AGENTS.md` | Kontrak operasional Codex (adopsi di repo saat development disetujui) |
| `codex/PHASE_00_DESIGN_VALIDATION_PROMPT.md` | Prompt pertama, hanya audit dan perencanaan; no production coding |

## Kontrol baseline
Seluruh dokumen ini **PROPOSED v1.0**, bukan spesifikasi terkunci. Project baru harus melakukan review dan owner sign-off. Jika approved, tandai `BASELINE_LOCKED` di decision register, tetapkan versi, dan baru susun fase implementasi. File ZIP ini tidak memuat kode hasil ekstraksi, sample OGG, image, model ML, sertifikat, token, atau kunci pihak lain.
