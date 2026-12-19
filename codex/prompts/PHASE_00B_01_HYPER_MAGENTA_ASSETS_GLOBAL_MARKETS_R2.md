# CODEX EXECUTION — PHASE 00B-01
## Kinetic Music: Pendulum — Original Branding Sample + Global Priority-Market Localization

**WORKSPACE:** `D:\PROJECT\KINETIC_PENDULUM`
**SCOPE:** Approved visual identity sample creation and minimally necessary DRAFT SRD/localization update only.
**NO ANDROID CODE. NO GRADLE. NO GIT COMMIT/PUSH.**

## 0. Role & working agreement

Act as senior product visual designer, Android UI/UX architect, asset pipeline engineer, technical writer, and QA engineer. Codex is the executor. Owner reviews output, sends report plus DELTA ZIP to architect, then manually approves the next phase. **Do not continue to PHASE 00B-02 automatically.**

The owner selected the name `Kinetic Music: Pendulum`, global true-black `#000000`, hard-neon premium **Hyper Magenta Drive** (#FF2BB5, #19F1FF, #8854FF, sparing #FFCF58), Kotlin/Compose/renderer direction and a 25 November 2026 **alpha MVP**, not full parity. The owner additionally requires early **global priority-market localization**, including US/UK/Canada/Australia, major Western Europe, Japan, South Korea, Brazil, Taiwan/Hong Kong. The 25 November alpha gate must not be compromised by unreviewed translations. These decisions outrank older reference SRDs / legacy soft-navy/teal assets.

## 1. Preflight: protect owner state

1. Confirm exact root `D:\PROJECT\KINETIC_PENDULUM`; list existing files. Read `AGENTS.md`, `README.md`, `docs/authority/*`, `docs/reports/phase_00c_00/01_PHASE_00C_00_BOOTSTRAP_REPORT.md`, `/02_CONFLICT_REGISTER.md`, `/05_DESIGN_ASSET_READINESS.md`, `/08_NEXT_PHASE_READINESS.md`, and actual original documents `03_SRD_PRODUCT_REQUIREMENTS.md`, `06_UI_UX_DESIGN_SYSTEM_AND_SCREENS.md`, `09_QA_UAT_ACCEPTANCE.md` under `docs/reference/design_pack_v1/docs/`.
2. Read full `design/authority/Kinetic_Music_Pendulum_PHASE_00A_R4_True_Black_Prototype.html`, `design/authority/Kinetic_Music_Pendulum_PHASE_00A_R4_SYSTEM_DESIGN.md` and `design/authority/Kinetic_Music_Pendulum_PHASE_00B_ASSET_PRODUCTION_SPEC.md`. Inspect original R4 screenshot references. Inventory asset files before any edits.
3. Read documented constraints in the phase gates. **This is an explicitly authorized bounded next-phase prompt**. Do not interpret it as approval to change all product decisions or to start Android development.
4. Inspect optional competitor reference ZIP ONLY if owner has copied it into project (search `design/reference/competitor/` and root for `KINET DEISNG COMPOTITOR.zip`); if absent, report NOT AVAILABLE and use the grounded visual-reference observations in section 2 below. Do not download/redistribute competitor media or include ZIP in DELTA. Do not alter existing R4 authority HTML/system design files in place.
5. Record initial file sizes/hash and Git state. If no repo, report `NO_GIT_REPO`. Do not init, commit, push, reset, clean or delete user data.

## 2. Grounded competitor screen reference

User provided 17 portrait 610x1356 screenshots. They SHOW: Home 4 cards (Templates, Songs, Hand Music, My Creations), 3 onboarding pages, Language list of 12 including French/Spanish/Portuguese-Portugal but not German/Italian, Template categories + two-column thumbnails, empty Creations, Settings, Hand Music camera/tone/key/tutorial/record screens. They DO NOT show complete Composer or Export journeys; never pretend otherwise.

Use the screenshots to match the **quality bar and information hierarchy** (artwork prominence, legible typographic scale, compact premium cards, readable labels and strong luminous accents), not to trace pixels, copy artwork, color arrangement, instrument samples or screen text.

P1 Home must not show Songs/Hand Music as functional buttons until implemented; keep the separate Create hero and real available cards. Target full parity remains subsequent phases. No screenshot may be added under `design/source/` or `design/export/`.

## 3. Exact 00B-01 visual deliverables (THREE samples)

Create ORIGINAL editable masters + exports:

A. BRAND: `design/source/brand/kinetic_music_mark.svg`:
- 512x512 artboard, compact abstract kinetic/pendulum symbol, readable at 48px and 24px, balanced near circular/squircle masks.
- Provide `design/export/previews/kinetic_music_mark_512.png` and `kinetic_music_mark_48.png` if local renderer supports; ensure no clipped bloom.
- Do not base symbol on competitor logo, musical note clipart, random star/cosmic noise, generic 3D AI style. Design it geometrically.

B. HOME SAMPLE: `design/source/home/home_templates.svg`:
- 1024x640 artboard, original neon pendulum/orbit arrangement for *Templates* card, designed for mobile crop. Strong magenta primary, cyan counterpoint, violet depth, tiny gold only if needed.
- Export `design/export/webp/home_templates.webp` in original resolution, plus a 512x320 preview WebP if practical.
- Do NOT bake 'Templates' or other translatable words into image. Original vector geometry, no imported competitor image.

C. ONBOARDING SAMPLE: `design/source/onboarding/onboard_hear_motion.svg`:
- 1080x1270 artboard; original scene showing swing-to-sound relation with controlled glow. Keep focal object centered, whitespace for **native localized text** outside the image.
- Export `design/export/webp/onboard_hear_motion.webp` at source dimensions; preview at 393dp crop.
- No baked-in onboarding sentence, no copied phone screenshot or stock asset.

No batch generation of remaining 3 Home cards, 2 onboarding pages, remaining 8-12 icons, Lottie, audio bank, or Store media in this phase. Do not create a 4th Create hero sample unless separately approved by owner.

## 4. Asset quality & formats

- Keep the **application shell truly #000000**. Only local illustration/canvas/card interiors may contain gradients and halo illumination. Do not reintroduce wallpaper/starfield/vignette behind the whole screen.
- Keep subject silhouettes sharp with 2- or 3-layer glow (thin bright core, medium halo, broad low-alpha bloom) using transparent or black-safe art depending on intended placement.
- Avoid global neon outlines on every UI component, noisy random dots, fuzzy text, ungrounded symbols, excessive gradients.
- All sources must be editable pure SVG with organized reusable gradients/filters, valid XML, finite viewBox; no base64-embedded scraped raster art. If SVG-to-WebP converter does not support blur filters, use a compatible rasterization path; don't silently deliver missing glow or rename PNG to WebP. If a converter/tool is missing, report blocker and original SVG instead of false PASS.
- Font in SVG only if necessary for brand lockup; samples should have NO copy. Do not acquire/download fonts without a verified license. For fonts, note candidates only in register.
- Create preview contact sheet showing brand at 512/48/24px, Home art in mobile card crop and onboarding art in 360/393dp layout, both on true black. Show controls/text as generic UI overlay from R4, not baked into asset. Use actual generated asset files, not hand-drawn lookalike previews.
- Asset file names stable, no overgeneration or duplicate variants. Document SVG sizes, resulting WebP sizes, source rights, method, sha256 and color-token consistency.

## 5. Global priority-market localization documentation revision (NO Android resources yet)

The owner prioritizes high-value Google Play markets worldwide, not Europe only. **Country distribution is not the same as language coverage**; one English resource can initially cover US/UK/Canada/Australia/NZ, with region-dependent formatting when needed. Market tier is not a guarantee of app-specific AdMob eCPM. Brazil is a major Android scale market and strategically important even though its eCPM is not automatically equivalent to US/Japan.

**IMPORTANT — CHINA:** Mainland China is NOT a normal Google Play distribution market. The current Google Play consumer app availability list includes Hong Kong and Taiwan, but not mainland China. Do not label mainland China "P1 Google Play". Prioritize **Traditional Chinese (`zh-Hant`, Taiwan/Hong Kong)** for a reachable Google Play audience. Simplified Chinese (`zh-Hans`, e.g. Singapore/Malaysia) is a future candidate only; any mainland distribution would be a distinct project strategy requiring separate marketplace/regulatory review. Google Play developer-account registration from China is NOT evidence of consumer Play availability in mainland China.

Create `docs/drafts/v1_1/03_SRD_PRODUCT_REQUIREMENTS_v1.1.md` as a complete revised copy from original SRD (not a detached fragment), retain every original FR/NFR ID. Update naming/design/localization/alpha passages ONLY as needed, retaining other requirements and marking open technical assumptions DRAFT_OWNER_REVIEW.

**Proposed P1 target roster — 8 language families; OWNER REVIEW REQUIRED**:
1. English, `en` default (`en-US` formatting; `en-GB` regional overrides only if needed): US, UK, Canada, Australia, New Zealand, Singapore.
2. German, `de-DE`: Germany, Austria, German-speaking Switzerland.
3. French, `fr-FR`: France, French-speaking Belgium/Switzerland/Canada (region-specific changes only when evidenced).
4. Spanish, `es-ES`: Spain; LATAM users may fall back to Spanish, add es-419 later if needed.
5. Japanese, `ja-JP`: Japan — new high priority.
6. Korean, `ko-KR`: South Korea — new high priority.
7. Brazilian Portuguese, `pt-BR`: Brazil — replaces `pt-PT` in P1.
8. Traditional Chinese, `zh-Hant` with Taiwan-focused QA: Taiwan/Hong Kong — new high priority.

**P2 candidates, not committed and not necessarily low-value markets**: Italian (`it-IT`), European Portuguese (`pt-PT`), Dutch (`nl-NL`), Polish (`pl-PL`), Simplified Chinese (`zh-Hans`, Google Play-reachable markets), Arabic (`ar`, requires RTL UX effort), Turkish (`tr`). FR-104 continues to mean **12 reviewed localizations in full parity**, final four selected based on evidence and owner approval. Do not present any market or language as unprofitable without category-specific revenue/retention data.

**Alpha 25 Nov quality gate**: implement localization architecture and all UI strings externalized from day one; the eight-language roster is the *target*, not a claim that eight translations are already validated or must displace the core composer/export work. Add per-language translation status `MISSING / DRAFT / NATIVE_REVIEWED / UAT_PASS`. A language may be advertised as fully supported only if translated, proofread, and all primary flows passed clipping/formatting tests; otherwise keep it unadvertised with English fallback until ready. Provide the owner with an achievable prioritized subset at the alpha gate rather than automatically marking all eight PASS.

Update **FR-001** P1: system-default app language and in-app picker, persisted selection, system sync, safe switching with dirty editor state, fallback. Update **NFR-16**: complete resource externalization, plurals, locale formatting, font & glyph coverage (Latin, Japanese, Hangul, Traditional Han), input/text length, accessibility and no translatable text in visual images. Keep **FR-104** P2 as expansion to 12 **human-reviewed** locales; no duplicate FR IDs. Do not modify archived references or assert 8 languages already exist.

Create:
- `docs/drafts/v1_1/LOCALIZATION_GLOBAL_MARKETS_SPEC.md`: country→locale mapping, distribution vs language, prioritized P1/P2 plan, Mainland China Google Play distinction, fallback and translation status matrix, exact res naming plan, pre-Android13 and Android13+ per-app language integration, fonts/glyph fallback, pseudolocale/long string/non-Latin and RTL-future checks, offline operation and QA ownership. Do not create misleading `LOCALIZATION_EUROPE_SPEC.md` as the canonical output. If a previous draft already exists, preserve it and document supersession rather than silently deleting it.
- `docs/drafts/v1_1/06_UI_UX_DESIGN_SYSTEM_AND_SCREENS_v1.1.md`: complete revised copy, preserve UX-00..18, selected Hyper Magenta/True Black, `UX-01` and `UX-12`, native-script language names, 360/393dp and text 1.3x, glyph rendering (Japanese/Korean/Chinese), fallback, state preservation. Mark screen details DRAFT_OWNER_REVIEW.
- `docs/drafts/v1_1/COMPETITOR_VISUAL_REFERENCE_MATRIX.md`: screenshot index, observed vs unverified, UX mapping, gaps/asset need, P1/P2. Do not invent Composer or Export evidence from screenshots.

Localization implementation recommendations for future Android work:
- `res/values/strings.xml` as full English fallback; appropriate language resources after native foundation authorization. Do not hardcode visible text or use on-device runtime translation calls.
- Actual resource filenames follow Android resource qualifier rules; use official BCP-47 language tags in product docs, and verify folder qualifiers at implementation (`values-ja`, `values-ko`, `values-pt-rBR`, `values-b+zh+Hant` as appropriate).
- Android13+ app languages should sync with in-app picker; AndroidX-compatible approach for older versions, checking exact activity superclass; avoid two independent conflicting persistence systems.
- Translation QA: English/German/French/Spanish/Japanese/Korean/Brazilian Portuguese/Traditional Chinese, unsupported locale fallback, date/time/decimal/number formatting, 1.3x font scaling and 360/393dp screenshots. Mark NON-REVIEWED strings visibly in reports, never claim localization accuracy solely from generated text.
- Embedded text in SVG/WebP/Lottie illustration is forbidden where it should be localized. Keep names users create untouched by translation.
- No paid translation API, no backend, no need to delay initial asset sample production for translating non-functional examples.

Official references:
https://developer.android.com/guide/topics/resources/app-languages
https://developer.android.com/guide/topics/resources/localization
https://support.google.com/googleplay/answer/2843119?hl=en

## 6. Documentation and tracking

- No edits to `docs/reference/design_pack_v1/` or previous 00C reports. Do not mark complete SRD/UX as LOCKED automatically.
- Write `design/inventory/ASSET_REGISTER.csv` with asset path/source/license/size/type/provenance/status and checksum.
- Write `design/inventory/RIGHTS_AND_LICENSES.md` documenting all sample assets are original CodeX-generated geometry; list any third-party runtime tool/license separately; never assume a font or icon license without evidence.
- Write `design/inventory/ASSET_PREVIEW_CONTACT_SHEET.png` using actual generated files.
- Write `docs/reports/phase_00b_01/01_PHASE_00B_01_REPORT.md`, `02_VISUAL_QA.md`, `03_LOCALIZATION_SRD_CHANGELOG.md`, `04_OWNER_UAT_CHECKLIST.md`, `05_NEXT_PHASE_PLAN.md`, `DELTA_MANIFEST.csv`.

## 7. Validation & owner UAT

Perform actual checks and log exact commands/versions/outputs:
1. SVG valid XML, nonempty geometry/viewBox, distinct originals; zero external URL reference; no embedded competitor graphics; original master files present.
2. WebP decoded by independent reader; dimensions equal spec; alpha/crop/no-edge-glow-cutoff checks, plus visual contact sheet.
3. Check screenshot sample in 360 and 393dp frame; optional 1.3 font scaling simulation. No native UI claims.
4. Read both v1.1 docs and compare FR/NFR/UX ID sets to originals; report added/removed/renamed IDs (expected no removals).
5. Check selected color tokens, true black background, no translatable copy inside rendered SVGs.
6. Inspect localization roster, fallback, switch/lifecycle and formatted strings spec; review unsupported locales.
7. Check existing reference docs and authority untouched (hash). If pre-existing changes exist, preserve and disclose.
8. Record everything not executed as NOT RUN. No Android build or emulator UAT in this phase.

Manual owner UAT (mark PENDING): logo readability, originality vs competitor, Home artwork quality, onboarding clarity, glow not clipped, true black, translated text fits layouts, approval of proposed P1 8-language global market roster and phased translation gates. Do not claim owner approval yourself.

## 8. DELTA ZIP and Git safety

Create `handover/phase_00b_01/PHASE_00B_01_ASSETS_AND_L10N_DELTA.zip` with ONLY newly created/modified files relative to preflight baseline; preserve project-relative paths. Include reports, source SVG, actual WebP, preview contact sheet, draft docs and manifest. Exclude unchanged references, competitor screenshots/APK, cache, downloads, `.git`, `.gradle`, Android build outputs, ZIP self. CSV columns `path,action,sha256,bytes,reason`; ZIP membership == CSV payload + manifest; hash/CRC/path traversal validation. Report ZIP bytes/SHA-256 after closure. Git: detect status/HEAD or NO_GIT_REPO, do not initialize/commit/push.

## 9. Final response and STOP

Report status `PASS` / `PARTIAL` / `FAIL`, exact generated assets, previews paths, document changes (FR-001/NFR-16/FR-104), global localization roster, China market caveat, per-language translation status and pending human review, original-vs-current hashes, tests actually run, ZIP validation/bytes/SHA-256, Git state, owner checklist and P0 gaps. Do not start 00B-02 or native Android coding without explicit owner approval.

**END PHASE 00B-01**
