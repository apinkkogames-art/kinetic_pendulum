# CODEX EXECUTION — PHASE 00B-02
# KINETIC MUSIC: PENDULUM — PREMIUM PLASMA BACKGROUNDS & P1 ASSET COMPLETION

## ROLE AND AUTHORITY
Act as Senior Android UI/UX Art Director, SVG/WebP Production Engineer, Localization-Aware UI Designer, and QA Engineer.
Workspace: `D:\PROJECT\KINETIC_PENDULUM`.
Execute PHASE 00B-02 ONLY, after owner explicitly authorizes it. Do not start any later phases.

## PURPOSE / OWNER FEEDBACK
PHASE 00B-01 automated validation PASS; owner likes Hyper Magenta palette but finds the overall Home and onboarding too empty and flat-black. Keep all existing approved directions, original sources and report artifacts. Finish a premium, distinctive, high-energy atmosphere on top of true-black. Do not redesign unrelated UI or change colors. Deliver original P1 asset batches efficiently to preserve 25 November alpha target.

## MANDATORY PREFLIGHT
1. Verify workspace path, inventory, existing files, Git status/HEAD if applicable, and protect any user changes. NO Git init/commit/push/clean/reset.
2. Read `AGENTS.md`; `docs/authority/*`; R4 HTML, R4 System Design and Asset Spec from `design/authority/`; draft SRD/UX v1.1 and localization global spec in `docs/drafts/v1_1/`; PHASE 00B-01 report, Visual QA, Owner UAT, rights, register, original three SVG masters and preview HTML.
3. Inspect `design/reference/competitor/` for the owner's `KINET DEISNG COMPOTITOR.zip` (17 screenshot photos). If absent, mark NOT AVAILABLE; do not claim direct competitor visual verification or invent evidence. Reference images are read-only, cannot be reused as production artwork, and are excluded from DELTA ZIP.
4. Preserve 00B-01 immutable source snapshots and unchanged historical SRD. Create new candidate masters under the folders specified below. Update draft docs only as authorized by current feedback.

## VISUAL SYSTEM LOCK
- Brand: Kinetic Music: Pendulum.
- Global screen, canvas, nav and system bars: true black `#000000`.
- Neon Magenta `#FF2BB5`; Laser Cyan `#19F1FF`; Ultraviolet `#8854FF`; small Accent Gold `#FFCF58`.
- Owner approves palette direction; not final artwork.
- Add **premium atmospheric lighting to selected screen regions** using transparent overlay art and native-friendly gradients. Do NOT introduce an opaque full-screen navy/space wallpaper, generic starfield, AI-noise nebula, shiny fake glass cards, excessive decorative bloom or unrelated colors.
- Atmosphere style: elegant plasma arcs, elliptical light refraction, narrow light streaks, a few restrained particles, magenta/cyan rim lights, several layers with sharp core + medium halo + low-opacity broad bloom.
- Strong visual focal hierarchy: main pendulum/orbit > primary CTA > highlighted cards > atmosphere. Keep text uncluttered, legible and outside the most intense glows.

## REQUIRED PRODUCTION OUTPUT — PRIORITY ORDER
P0-A: Atmosphere master(s) with ALPHA, original editable SVG:
- `design/source/backgrounds/home_plasma_atmosphere.svg` (1080x1400 reference layout)
- `design/source/backgrounds/onboarding_plasma_atmosphere.svg` (1080x1600 reference layout)
- Produce transparent WebP exports under `design/export/webp/backgrounds/` with appropriate 720px-wide variants if quality permits; actual WebP alpha must be validated.
- The base page is black, but these alpha assets/gradients provide localized cinematic light. Keep edges able to fade naturally to `#000000` and preserve readability. No baked text.
- Templates/Creations should use local glow/card artwork, not a large background image. Composer must keep the center black and allow a *subtle* side-edge atmosphere only if explicitly demonstrated harmless for live renderer and performance; do not make background motion appear to be actual note events.

P0-B: Home visual completion, preserving existing original `design/source/home/home_templates.svg` unless a focused revision is necessary:
- Design original `design/source/home/home_creations.svg` (1024x640), crop-safe in the 360/393dp two-column Home cards.
- Create `design/source/home/home_create_hero.svg` only as artwork accompanying the existing **Create CTA**, not a fifth navigation card. Must visibly communicate pendulum melody and give visual weight to Home upper section.
- Derive WebP exports in `design/export/webp/` and include exact preview crops.
- If `home_templates.svg` requires adjusted framing or light balance for parity with the new Home card, make a small versioned revision and explicitly record differences. Never overwrite approved assets silently.
- Do NOT create working links for unimplemented Songs or Hand Music; any P2 illustration would be inventory-only and is NOT needed in this batch.

P0-C: Onboarding visual completion:
- Preserve `onboard_hear_motion.svg` master; optionally create a separate non-destructive variation if needed to make it more cinematic, clearly marking as proposal.
- Create original editable master SVGs (1080x1270) for the remaining two onboarding stories: `onboard_shape_sound.svg` and `onboard_share_creation.svg`.
- Derive optimized WebP. All three onboarding illustrations should feel like one designed set, maintain top visual focal point and text-safe lower zone, and never contain text baked into the image.

P1-D: Foundation asset guidelines (NO large extra production batch):
- Create a concise final P1 inventory/checklist for custom editor icons, state illustrations, pattern thumbnails, fonts, Lottie/animated cues, and deferred Hand Music/Songs/store art.
- Specify where UI should use Compose vector primitives or Material icons instead of static WebP/Lottie. No animated pendulum trajectories as Lottie; those belong in OpenGL live renderer.
- Native code, Gradle files, soundbanks, MediaPipe models, AdMob and translations are OUT OF SCOPE.

## FORMAT & IMPLEMENTATION LIMITS
- Editable SVG: unique gradient/filter IDs, no external links/embedded source screenshot, finite viewBox and safe crop. Do not rely on SVG filter support in Android VectorDrawable; raster WebP is appropriate for glow art.
- WebP: genuine decodable format, record dimensions/bytes/alpha; target visual compression efficiency without obvious banding. PNG previews are allowed for QA only.
- Source assets must remain original and suitable for later app use. Document provenance, license assumptions and exact derivation.
- Optimization: avoid oversized full-screen alpha bitmaps if gradients can be drawn by Compose/renderer; supply fallback and size/memory budget for eventual native implementation.
- Localization: no language text inside master images, support `en`, `de-DE`, `fr-FR`, `es-ES`, `ja-JP`, `ko-KR`, `pt-BR`, `zh-Hant` only as a resource/layout plan. Do NOT fabricate translated strings or claim verified localization.

## MANDATORY VISUAL UAT PREVIEW
Produce:
- A side-by-side comparison **before 00B-01 Home** / **after Premium Plasma Home** using the same 360dp/393dp framing and text.
- All three onboarding screens at 360dp and 393dp.
- A concept preview of Templates card and a restrained Composer sample, clearly marked static simulation.
- Contact sheet (all genuine new assets) and standalone static HTML preview with a toggle to compare atmosphere ON/OFF.
- Each 360/393 screenshot at 1.0x and 1.3x font simulation; check controls, safe-area insets, and local text contrast. Remember browser screenshots are NOT native UAT.

## ACCEPTANCE CRITERIA
1. Global black still pixel-perfect `#000000` outside localized glow regions.
2. Home no longer looks empty: clear premium atmospheric hero, recognisable Create artwork, distinct art in both Templates and My Creations cards; NO P2 fake entries.
3. Onboarding glows and atmosphere are cinematic and professional; the same brand language across three pages, no clipped highlights or crowded copy.
4. Cyan is used as a counter-light, violet for depth, gold rare/transient; vivid but not overexposed. All supplied overlays fade smoothly into black.
5. 360dp/393dp 1.0x/1.3x layouts have no measured clipping/overflow in sample previews; source XML/SVG and WebP decode are valid.
6. Source SVGs editable, resources original, asset file sizes and hashes recorded. No competitor data in production dirs/DELTA.
7. Existing approved palette, 46 FR/16 NFR and 19 UX IDs preserved; any proposed new background contract only appended to draft UI/UX/ADR and clearly marked OWNER_REVIEW; no rewrite of archived SRD or active authority without explicit owner approval.
8. Android code, real-time renderer, audio/MP4/locale tests: NOT RUN; do not report PASS.
9. Owner visual acceptance status remains PENDING until actual review. No Git init/commit/push.

## REQUIRED REPORTS / DELIVERY
Create under `docs/reports/phase_00b_02/`:
- `01_PHASE_00B_02_REPORT.md`
- `02_VISUAL_COMPARISON_QA.md`
- `03_ASSET_PRODUCTION_REGISTER.md`
- `04_OWNER_UAT_CHECKLIST.md`
- `05_ANDROID_INTEGRATION_NOTES.md`
- `06_NEXT_PHASE_GATE.md`
- `DELTA_MANIFEST.csv` (`path,action,sha256,bytes,reason`)
Create `handover/phase_00b_02/PHASE_00B_02_PREMIUM_PLASMA_ASSETS_DELTA.zip` with ONLY new/modified files, preserving project-relative paths and excluding the archive itself, original competitor media and unchanged baseline.
Validate real ZIP CRC, path safety, member uniqueness, size and SHA-256 matches and on-disk delta. Report exact ZIP path, byte size, SHA-256 and Git state.

## FINAL RESPONSE
PHASE 00B-02 — PASS/PARTIAL/FAIL with (a) changes, (b) asset/file list, (c) before/after screenshots, (d) test evidence, (e) issues, (f) DELTA ZIP, (g) owner UAT, (h) recommendation for the next authorized phase.
STOP after handover. Do not start Kotlin/Compose/Gradle or further asset batches without owner approval.
