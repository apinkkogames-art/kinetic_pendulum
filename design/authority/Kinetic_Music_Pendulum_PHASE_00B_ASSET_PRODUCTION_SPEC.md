# PHASE 00B — Asset Production Specification & Design Inventory

**Project / Google Play title:** Kinetic Music: Pendulum  
**Baseline prototype:** `Kinetic_Music_Pendulum_PHASE_00A_R4_True_Black_Prototype.html`  
**Theme:** Hyper Magenta Drive — TRUE BLACK  
**Date:** 12 November 2026  
**Status:** `DESIGN_SELECTED / ASSETS_NOT_CREATED / OWNER_REVIEW_REQUIRED`  
**Deadline:** 25 November 2026 = aggressive **alpha MVP**, not full feature parity or Play Store release.

## 1. Keputusan owner — jangan diganti tanpa persetujuan

1. **Nama untuk listing Google Play:** `Kinetic Music: Pendulum` (23 karakter). Jangan gunakan brand `Aureloop` pada pekerjaan baru.
2. **Background aplikasi, status/navigation shell, dan area kosong:** solid `#000000`. Tidak ada cosmic/navy background, starfield wallpaper, patterned dark image, diffuse background wash, atau vignette untuk layer global.
3. **Tetap Hyper Magenta Drive:** `#FF2BB5` hot magenta, `#19F1FF` laser cyan, `#8854FF` ultraviolet, `#FFCF58` rhythmic gold; text `#FCFAFF` dan secondary `#ADABD1`.
4. **Gradient dan glow tidak dihapus:** hanya aktif di objek Hero, feature-card artwork, control highlight terpilih, bola pendulum, visual trails, dan CTA. Kontainer fungsional tetap gelap/terkontrol, bukan glowing sepanjang perimeter.
5. HTML prototype adalah **UI authority candidate**, bukan source code Android. Jangan mengubah arsitektur, fitur, navigasi, atau menambah asset UI secara liar.
6. Referensi APK `Kinetic-Melody-Pendulum_1.0.9_apkcube.apks` untuk audit kompetitor saja. Dilarang menyalin grafis, soundbank, font, hand landmark model, atau source competitor tanpa hak.
7. Semua pembuatan aset **mengikuti approval per batch**, dengan Codex di VS Code sebagai executor. Tidak membuat aplikasi Android, tidak push Git, tidak menganggap HTML export sebagai fitur nyata.

## 2. Design token canonical

| Token | Nilai | Penggunaan |
|---|---|---|
| `background` | `#000000` | Background screen & navigation root, tanpa wallpaper |
| `surface-primary` | `#151329` | Card surface / input surface |
| `surface-elevated` | `#201839` | Bottom sheet, modal, selected panels |
| `border-quiet` | `#443361` | Stroke non-emphasis, lebih tipis daripada kontur neon |
| `neon-magenta` | `#FF2BB5` | Identitas/glow utama |
| `neon-cyan` | `#19F1FF` | Kontras energi dan pendulum |
| `neon-violet` | `#8854FF` | Gradient transition dan ambient element lokal |
| `event-gold` | `#FFCF58` | Transient note flashes, jarang |
| `text-primary` | `#FCFAFF` | Heading & controls |
| `text-secondary` | `#ADABD1` | Metadata & subdued descriptions |
| `error` | `#FF647E` | Error, destructive confirmation |

**Hero artwork gradient:** magenta → violet → cyan pada objek ilustrasi, **bukan** full-screen app wallpaper. **CTA:** magenta → violet, teks yang memenuhi kontras. **Pendulum:** bright core + focused bloom + thin motion trail. Glow default `medium`, dapat disable/reduce motion. **Black must render literally RGB(0,0,0)** pada area yang dinyatakan black, bukan `#070711`.

## 3. Apa yang perlu dibuat dari desain kompetitor (original only)

**P0 = sebelum Codex Android foundation**; **P1 = saat alpha P1 dirakit**; **P2 = full parity / setelah alpha**.

| Kelompok | Count deliverable | Format master → runtime | Priority | Ukuran / kontrak |
|---|---:|---|---|---|
| Brand symbol / wordmark | 1 symbol + 2 lockups | SVG → Android VectorDrawable + WebP preview | P0 | 512×512 artboard mark; wordmark horizontal + compact |
| Android adaptive icon | 3 layer (foreground, background, monochrome) | SVG/VectorDrawable (atau PNG layer) | P0 | 108×108dp design grid; 66×66dp safe area |
| Google Play icon | 1 | PNG | P1/Release | 512×512, 32-bit alpha, ≤1 MB |
| Home feature illustration | 4 | SVG source → WebP | P0 | 1024×640 source; render on cards ~512×414 equivalent cropping safe |
| Onboarding illustration | 3 | SVG source → WebP | P0 | 1080×1270 artboard, predictable safe crop |
| Empty states | 3 (Creations, Templates, Export failure) | SVG → WebP or VectorDrawable | P0/P1 | 720×460 artboard; minimal restrained glow |
| Pattern previews | 5 MVP | Derived from native/prototype renderer; WebP thumbnails optional | P1 | 480×480 preview source, no duplicated animations |
| Icon set — common UI | 0 bespoke for common actions | Material/Lucide-style vector exported legally → VectorDrawable | P0 | 24dp consistent stroke 1.8–2dp; standard icons from library preferred |
| Icon set — custom music glyph | 8–12 | Original SVG → VectorDrawable | P0/P1 | 24×24 viewBox, no blur filter/unsupported paths |
| Lottie onboarding cues | 2 short variants | Authored Lottie JSON + preview GIF/MP4 (QA only) | P1 | 1.5–3.0s seamless, no external network/assets; low complexity |
| Lottie success/error | 2 | JSON + first-frame SVG/PNG fallback | P1 | 1.2–2.5s; distinct success vs failure |
| Fonts | 1 family, 2–3 weights | Download directly from licensed source → TTF/OTF | P0 | Cover English punctuation and numbers; license file |
| Local presets | 8–12 original compositions | JSON / app domain seed (not binary illustration) | P1 | Deterministic, distinct category/duration/music ranges |
| Sound bank / synth timbres | 6 MVP; 19 parity later | Legal original sample WAV/OGG **or procedural synth engine** | P1/P2 | Metadata roots, ADSR, note range, sample rates, source license |
| Hand Music instructional visuals | 3–5 gestures | SVG → WebP / VectorDrawable | P2 | 1 hand, 2 hands, recognition lost, privacy states |
| Store feature graphic | 1 | PNG/JPEG | Release | 1024×500, no alpha |
| Real store screenshots | 4–8 suggested | PNG/JPEG captured from native application | Release | 1080×1920 target captures with truthful functionality |
| Audio/video previews | 1–2 short demo videos | MP4 from **real engine** | Release | Audio & render parity; not generated before engine |

Notes: source WebP images from older `Pendulum_Phase00A_Prototype_and_Assets.zip` use a teal-lime concept, **NOT approved for Hyper Magenta**; regenerate or replace. R4 HTML generates procedural SVG illustrations in-page; treat them as **geometry prototypes**, not automatically approved commercial artwork.

### 3.1 Required P0 file register (prefer descriptive stable names)

```text
design/
  authority/
    Kinetic_Music_Pendulum_PHASE_00A_R4_True_Black_Prototype.html
    PHASE_00B_ASSET_PRODUCTION_SPEC.md
    PHASE_00A_R4_SYSTEM_DESIGN.md
  tokens/
    colors.json
    typography.json
    dimensions.json
  source/
    brand/
      kinetic_music_mark.svg
      kinetic_music_wordmark_horizontal.svg
      kinetic_music_wordmark_compact.svg
      adaptive_foreground.svg
      adaptive_background.svg
      adaptive_monochrome.svg
    home/
      home_create.svg
      home_templates.svg
      home_creations.svg
      home_songs.svg
      home_hand_music.svg
    onboarding/
      onboard_hear_motion.svg
      onboard_shape_sound.svg
      onboard_save_share.svg
    states/
      empty_creations.svg
      empty_templates.svg
      export_error.svg
    icons_custom/
      music_ball.svg
      music_wave.svg
      scale_notes.svg
      orbit_pattern.svg
      trails.svg
      tempo_delta.svg
      hand_music.svg
      export_audio.svg
      export_video.svg
  export/
    webp/
      home_*.webp
      onboard_*.webp
      empty_*.webp
      export_error.webp
    vector_drawable/
      *.xml
  motion/
    src/
    json/
    previews/
  fonts/
    LICENSE.txt
  inventory/
    ASSET_REGISTER.csv
    ASSET_PREVIEW_CONTACT_SHEET.png
    RIGHTS_AND_LICENSES.md
    ASSET_QA_REPORT.md
```

`home_create.svg` is an additional editorial hero artwork when design needs a separate Create experience. Home's four feature cards can continue to be Templates/Creations/Songs/Hand Music; **do not add a fifth card or change nav without owner approval**.

### 3.2 Specific creative directions (avoid generic AI-looking UI)

- **Logo:** abstract kinetic pendulum orbit/swing motif, recognizable at 48px. No pasted musical note on generic hexagon. Must work in monochrome and under OEM round/squircle masks. Do not imitate competitor's app mark.
- **Home Create hero:** clear arc geometry, 3–7 pendulum orbs; one magenta primary pulse and one cyan contrast accent. Sharp edges, white-hot light cores, controlled halo. Avoid random chrome filigree and stars.
- **4 feature cards:** consistent camera/lighting; unique subject per feature: pattern geometry (Templates), nested loops (Creations), waveform/rhythm (Songs), landmark stylization (Hand Music). Text overlay is native UI, **not baked into WebP**.
- **Onboarding:** 3 coherent scenes with same line width, glow model, object scale. Subject: hearing motion, shaping sound, saving/sharing. Transparent/black backgrounds as appropriate; no grainy atmospheric wallpaper.
- **Empty states:** simple, 1 graphic message each, not decorative noise; preserve 30%–40% negative space.
- **Lottie:** micro-motion for checkmark, subtle note-burst, or onboarding hint. **Not** background pendulum, not music timing master, not MP4 renderer.
- **True black:** black full app underlay even when all cards are removed; no screenshot of legacy navy gradient behind scroll.

## 4. Design vs runtime boundary

| Visual/function | Build asset? | Why |
|---|---|---|
| Pendulum balls, trails, glow and pulses | **NO bitmap/Lottie** | Native GL/Canvas renders from one music timeline; keeps WAV/MP4 deterministic |
| Pattern catalog thumbnail | Optional snapshot generated from renderer | Prevent mismatch from static graphics |
| Theme gradient, borders, buttons, chips | **NO WebP** | Compose Brush/Shape/Shader reusable tokens |
| Splash / icon | **YES** | Platform branding resource |
| Onboarding / Home cards | **YES** | Editorial asset can be optimized/cached |
| Decorative success animation | **YES, light Lottie** | Independently timed feedback, no impact on music sync |
| Camera landmarks in Hand Music | **NO baked animations** | Real-time user tracking; static gesture instructions as separate art |
| Instruments | **YES** if sampled; else synth patch configurations | Must be legal + pitch accurate and offline |

## 5. Technical design pipeline for Codex (design-only phase)

1. Read authority HTML and current SRD before authoring anything. Extract existing typography/layout/colors into token JSON.
2. Produce one **design contact sheet** first, combining 4 sample compositions: logo, hero, one feature card, one onboarding illustration at 393px preview. Owner approval gate before expanding.
3. Author master SVGs with deterministic editable shape paths and named groups. Include viewBox. Avoid unsupported filters in Android VectorDrawable. Glow-heavy art can be prerendered as WebP; functional simple glyphs convert to VectorDrawable.
4. Generate WebP from approved SVGs at 1x and 2x resolutions, preserve transparent alpha where required, and verify output file dimensions. Use semantic names. Do not auto-generate hundreds of density variants unless they matter.
5. Generate small Lottie JSON only where helpful, test import/playback offline, reduced-motion fallback, and first/last frame coherency; no `http`, base64 external bitmap layers, or arbitrary code.
6. Validate licenses: fonts from official upstream with OFL or compatible license, any samples from explicitly authorized provenance. Never extract assets from competitor APK for use.
7. Make side-by-side screenshots at 360dp and 393dp against authority. Check icon visual consistency, safe areas, contrast, clipping, text readability.
8. Report files created, dimensions, formats, licensing, before/after visual comparison, tests, unresolved issues. **Do not create Android project or commit/push** in asset phase.

### 5.1 Minimum acceptance criteria — each asset

- Filename, dimensions, format, owning screen and intended usage listed in `ASSET_REGISTER.csv`.
- Original SVG source retained; no malformed XML, empty artboard, raster pasted into SVG, uncontrolled embedded content, or unlicensed external dependency.
- WebP opens and looks correct at card's actual rendered size, not only 100% artboard. No banding, unwanted black matte, glow clipping, or fuzzy text.
- SVG icons still readable at 24dp and 18dp; icon family maintains consistent stroke and optical size.
- Two device widths 360/393dp with font scale 1.0/1.3; no overflow of `Kinetic Music: Pendulum` in relevant places.
- Glow does not reduce text contrast or interfere with CTA; static asset rendering supports Reduce Motion and Low Glow fallback.
- Animated Lottie has JSON validation and fallback; limit repeat loops, avoid blocking UI thread.
- Contact sheet approved by owner before batch marked `APPROVED`.

## 6. Timebox to support 14-day alpha

- **Day 1:** branding, palette/tokens black, mark and critical Home/Composer direction approval.
- **Day 2:** master SVGs for 4 home cards + 3 onboarding + 2–3 system states, previews and QA. These are maximum two design workdays; if delayed, prioritize Home/Composer and defer decorative animation.
- **Day 3:** convert approved SVGs to WebP/VectorDrawable, verify at actual device scales, freeze P0 assets.
- **After design gate:** Codex Android/audio/renderer work begins only upon explicit owner approval. Lottie and store marketing assets should not block music-engine spike.
- **Soundbank:** separate technical/audio licensing gate; not automatically generated by Lottie/svg tasks.

**Priority order:** (1) approved Home/Composer + logo / tokens → (2) 4 Home cards + onboarding → (3) icons and system states → (4) optional Lottie → (5) Play listing assets from real native build.

## 7. Explicit exclusions / approvals

- Hand Music P2 visuals can be prepared, but camera, gesture ML, recording, and Play policy are outside the two-week alpha.
- English MVP first; localization graphics defer. No flags needed for multilingual list unless owner approves.
- Do not treat the HTML's WebAudio demo, export progress simulation, or illustration geometry as production implementation.
- Do not copy competitor sound files, illustrations, fonts, model, or exact composition layouts.
- Do not create APK, source Kotlin, or Google Play listing automatically in asset production.
- Owner still must sign off logo and visual quality; choosing theme/name does **not** approve every graphic.

## 8. Official references

- Google Play app title: max 30 characters: https://support.google.com/googleplay/android-developer/answer/9859152
- Store graphic icon and feature graphic requirements: https://support.google.com/googleplay/android-developer/answer/9866151
- Adaptive icons 108dp + 66dp safe area: https://developer.android.com/develop/ui/compose/system/icon_design_adaptive

