# Asset handover map — 00B-02R1

**Four original atmosphere candidates; all OWNER_REVIEW_PENDING.** No existing register or master is overwritten. Detailed per-export dimensions, bytes, source master, RGBA estimate, alpha and SHA-256 are in [ASSET_REGISTER.csv](ASSET_REGISTER.csv).

| Stable family | Editable SVG master | Full/720 WebP export prefix | Home extra |
|---|---|---|---|
| Home | [home_background_atmosphere_master.svg](../../../design/source/backgrounds/phase_00b_02r1/home_background_atmosphere_master.svg) | home_background_atmosphere | 512 |
| Hear Motion | [onboarding_hear_motion_background_master.svg](../../../design/source/backgrounds/phase_00b_02r1/onboarding_hear_motion_background_master.svg) | onboarding_hear_motion_background | — |
| Shape Sound | [onboarding_shape_sound_background_master.svg](../../../design/source/backgrounds/phase_00b_02r1/onboarding_shape_sound_background_master.svg) | onboarding_shape_sound_background | — |
| Share Creation | [onboarding_share_creation_background_master.svg](../../../design/source/backgrounds/phase_00b_02r1/onboarding_share_creation_background_master.svg) | onboarding_share_creation_background | — |

Exports: `design\export\webp\backgrounds\phase_00b_02r1\<prefix>_full.webp` and `<prefix>_720.webp`; Home adds `_512.webp`. Full 1440×1800; 720×900; 512×640. PNG source raster references and 360/393 width captures: `design\export\previews\phase_00b_02r1\`. Total 29 PNGs including the contact sheet stored separately in inventory. PNGs are QA evidence, not additional runtime density assets.

The master has named groups for localized-depth-fields, plasma-broad-light, sculpted-light-ribbons, trajectory-halo and precise-trajectory-cores. Every definition is namespaced by asset family. Alter paths/gradient stops/opacity in the master, then rerun source rasterization and WebP export. No flattening or raster embedding in SVG. No UI words belong in those groups.

Palette: magenta #FF2BB5, cyan #19F1FF, violet #8854FF with a restrained pale-magenta light core. All assets are transparent and dark-shell-only candidates; no light theme is delivered. Intended visual-region placements, 720/512 memory budgets and OFF fallback are in [integration notes](05_ANDROID_INTEGRATION_NOTES.md). Preview fonts and UI words remain separate from the art.

The HTML gallery uses the 720 derivatives, with existing project-authored foreground illustrations and exact historical Home PNGs embedded for offline comparison. The page is self-contained. Authoring scripts need the unchanged prior baseline files and existing Edge/Python/Pillow/Node tools; this DELTA is not a full-source replacement.

Owner review: [offline review](../../../design/inventory/PHASE_00B_02R1_PREMIUM_BACKGROUND_REVIEW.html), [contact sheet](../../../design/inventory/PHASE_00B_02R1_CONTACT_SHEET.png), [UAT checklist](04_OWNER_UAT_CHECKLIST.md). Asset rights and derivation: [provenance](07_REFERENCE_REVIEW_AND_PROVENANCE.md).
