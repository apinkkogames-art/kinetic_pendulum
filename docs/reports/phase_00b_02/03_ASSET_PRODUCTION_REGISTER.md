# Asset production register — 00B-02

**OWNER_REVIEW.** Seven editable masters, 15 WebPs. Detailed machine records: [complete SVG/WebP/PNG register](COMPLETE_ASSET_REGISTER.csv), [export derivation register](ASSET_EXPORT_REGISTER.csv), [source alpha/XML checks](SOURCE_VALIDATION.json), [source map](../../../design/inventory/PHASE_00B_02_SOURCE_MAP.json). Every actual asset has bytes, dimensions and SHA-256; full DELTA file hashes are in [manifest](DELTA_MANIFEST.csv).

| WebP | Pixels | Encoded bytes | Actual alpha min–max | RGBA decode bytes |
|---|---|---:|---|---:|
| home_plasma_atmosphere.webp | 1080×1400 | 330332 | 0–178 | 6048000 |
| home_plasma_atmosphere_720.webp | 720×933 | 224292 | 0–189 | 2687040 |
| onboarding_plasma_atmosphere.webp | 1080×1600 | 328540 | 0–178 | 6912000 |
| onboarding_plasma_atmosphere_720.webp | 720×1067 | 224594 | 0–190 | 3072960 |
| home_create_hero.webp | 1024×640 | 282484 | 0–255 | 2621440 |
| home_create_hero_512.webp | 512×320 | 85218 | 0–255 | 655360 |
| home_creations.webp | 1024×640 | 168322 | 0–255 | 2621440 |
| home_creations_512.webp | 512×320 | 57006 | 0–255 | 655360 |
| onboard_shape_sound.webp | 1080×1270 | 317300 | 0–255 | 5486400 |
| onboard_shape_sound_720.webp | 720×847 | 201658 | 0–255 | 2439360 |
| onboard_share_creation.webp | 1080×1270 | 257462 | 0–255 | 5486400 |
| onboard_share_creation_720.webp | 720×847 | 172842 | 0–255 | 2439360 |
| onboard_hear_motion_cinematic_proposal.webp | 1080×1270 | 270874 | 0–255 | 5486400 |
| onboard_hear_motion_cinematic_proposal_720.webp | 720×847 | 186930 | 0–255 | 2439360 |
| onboard_hear_motion_720.webp | 720×847 | 51596 | 255–255 | 2439360 |

No Templates revision; its original 1024×640 master/export is referenced directly. Hear Motion original remains untouched, with an explicitly optional transparent candidate and a separate smaller opaque export. New-master outer borders all have alpha=0. Lossless alpha exports prioritize smooth low-opacity glow without introducing compression banding; perceptual quality remains owner review. QA PNGs must not be copied as runtime assets.

Derived PNG screenshots and 4 exact crop sizes are recorded in COMPLETE_ASSET_REGISTER.csv. SVG source metadata contains names/descriptions only; no rendered language strings. Preview English is separate UI. No imagegen/stock/competitor inputs, no font binaries and no new third-party dependency. [Provenance and exact variation changes](../../../design/inventory/PHASE_00B_02_RIGHTS_AND_DERIVATION.md). [Remaining P1 checklist](../../../design/inventory/PHASE_00B_02_P1_FOUNDATION_CHECKLIST.md) is inventory only, not produced features.
