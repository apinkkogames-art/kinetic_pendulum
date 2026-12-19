# Design and asset readiness — PHASE 00C-00

Status: DRAFT_OWNER_REVIEW. Sources: R4 System Design §§2–8; Asset Production Spec §§2–5; HTML screen/interaction source; existing `design/reference/R4_Home_393.png` and `R4_Composer_393.png` visually inspected. These are references, not approved Android screens or final production assets.

| Item | Coverage / current evidence | Classification | Future production / acceptance dependency |
|---|---|---|---|
| True black / Hyper Magenta tokens | Owner OD-002/003; R4 HTML final CSS root and shell overrides | READY_REFERENCE | Native visual validation after translation; no browser computed-style or runtime Android test performed |
| App logo/wordmark | Procedural concept mark; spec 512px artboard, two lockups | REQUIRES_DESIGN_APPROVAL | 00B-01 original symbol readable at 48px; owner accepts art; title already approved |
| Adaptive launcher icon | Spec 3 layers and mask/safe-area proposal; no production layers | REQUIRES_ORIGINAL_ASSET | 00B-02 or explicitly scoped later batch; validate platform constraints then |
| Home artwork | Four concept feature cards; optional separate Create hero file | REQUIRES_DESIGN_APPROVAL | 00B-01 one sample first, then approved 00B-02; fifth file does not authorize fifth card |
| Onboarding illustrations | Three concept SVG scenes embedded in HTML; 1080x1270 proposed masters | REQUIRES_ORIGINAL_ASSET | One sample in 00B-01; batch after approval; safe crop, 360/393dp text/insets |
| Template artwork/previews | HTML SVG concept patterns, bundled demo rows | READY_REFERENCE | Final thumbnails derive from accepted renderer and original composition metadata; no bitmap substitutes for real music motion |
| Custom music controls | Compose/Advanced/Visual tabs, steppers/sliders/pickers in R4 | REQUIRES_DESIGN_APPROVAL | Resolve bounds/scales/patterns; approve nav/fullscreen/dirty states; functional controls become Compose, not WebP |
| SVG / custom icons | 8–12 music glyph proposal; common actions from legal consistent icon family | REQUIRES_ORIGINAL_ASSET | Source viewBox, stroke/24dp/18dp checks and rights register; no SVG files generated now |
| WebP exports | Sizes/crops and 1x/2x derivation documented | REQUIRES_ORIGINAL_ASSET | Derive only from approved masters; alpha/crop/glow/size preview checks |
| Lottie cues/result motion | Two onboarding cues + success/error proposals, local fallback | REQUIRES_ORIGINAL_ASSET | Optional P1; not music timing master or renderer; reduced-motion/static fallback; must not block engine spike |
| Fonts | System fallback; one licensed family, 2–3 weights proposed | REQUIRES_DESIGN_APPROVAL | Owner selects family; independent upstream license, punctuation/numerals and scaling coverage |
| Empty/error/success art | Empty Creations concept; export failure/progress UI simulations | REQUIRES_ORIGINAL_ASSET | Complete Templates empty, storage full, codec/publish failure, permission, cancel and recovery state coverage |
| Instrument artwork | Earlier addendum AS-09 suggests six pictograms; current spec custom music glyphs does not define instrument-specific roster | REQUIRES_DESIGN_APPROVAL | Approve six actual sounds and need for pictograms; avoid assuming artwork scope from old draft |
| Audio samples/timbres | Six P1 / nineteen P2 proposal; no independently acquired bank in workspace | REQUIRES_ORIGINAL_ASSET | Separate ENG-02 rights/audio gate; sample metadata roots/range/rate/ADSR or accepted original synth patches |
| Original local presets | 8–12 original loops proposed; HTML demo data is concept content | REQUIRES_DESIGN_APPROVAL | Music review, deterministic schema/events, rights/provenance; no copyrighted song imitation |
| Hand Music instructional art | One/two hands, tracking lost, privacy guide; no production set | DEFERRED_P2 | Approve gesture state table before assets; CameraX/MediaPipe must use independently acquired licensed library/model |
| Songs artwork/content | Concept tile and synthetic-note rows only | DEFERRED_P2 | Actual legally sourced music, replay engine and separate owner UAT |
| Play Store icon/feature graphic/screenshots/videos | Future sizes and truthful-native-capture rules documented | REQUIRES_ORIGINAL_ASSET | Release stage after native alpha; verify then-current official requirements; no listing published |

Approved direction is expressive premium cyberfunk on an exact #000000 global shell, with magenta/cyan/violet focused glow and local artwork/CTA gradients. Surfaces/art may use specified gradients; inherited CSS color names are not new approved palette choices. Static screenshots cannot establish runtime FPS, audio synchronization, native accessibility, or every screen state. Existing Home image contains P2 concept tiles and both screenshots show persistent bottom navigation; those remain subject to native scope/360–393dp UAT.

Competitor OGG, graphics, fonts, model files, screenshots and proprietary code must not enter production. The audit documents historical provenance statements; it does not certify licenses for assets not yet acquired. No SVG, WebP, Lottie, icon/font/audio production, APK or Android source was generated in this phase.
