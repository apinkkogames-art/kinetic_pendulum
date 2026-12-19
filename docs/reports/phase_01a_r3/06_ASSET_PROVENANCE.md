# Phase 01A-R3 — Original artwork and WebP derivation

12 November 2026, Asia/Jakarta. Three new assets generated with the built-in **image_gen** tool using **no input/reference images**. Full production prompts and mode are in `IMAGEGEN_PROMPTS.json`. Competitor screenshots were inspected read-only as a quality reference; their artwork, layouts and pixels were not passed to generation, traced, incorporated or delivered. Original prior project assets remain byte-identical.

| Runtime WebP in `app/src/main/res/drawable-nodpi/` | Dimensions | Encoded bytes | Use |
|---|---|---:|---|
| `r3_home_hero.webp` | 960×640 | 23,368 | Home hero only, black text-safe negative space |
| `r3_library_atmosphere.webp` | 720×480 | 11,462 | Creations header, including empty library |
| `r3_settings_atmosphere.webp` | 720×480 | 8,428 | Settings header, About; adapted header framing for Templates |
| **Total runtime artwork** | | **43,258** | **42.24 KiB** |

Masters: `design/export/webp/phase_01a_r3/*_master.webp`, 1536×1024, 69,334 / 73,568 / 37,790 bytes. They are review/source derivations, not bundled in the APK. Generated PNG originals remain in the built-in tool's generated-images location; only selected project-bound WebP deliverables are copied into the workspace. `ASSET_REGISTER.json` records original source SHA-256, derivative hashes/dimensions, format and encoder quality. No SVG batch generation or downloaded artwork.

`prepare_resources.py` uses Pillow for deterministic RGB conversion, Lanczos downsampling and WebP encoding only: method 6, runtime quality 82, master quality 92. All three native assets contain no baked text; UI labels are native/localized. The root, bars and composer remain #000000. Art is static and bounded to headers/cards. No full-page background or continuously animated atmosphere is introduced.

Encoded file size does not equal decoded memory. At four bytes per pixel the theoretical decoded footprint is 2,457,600 bytes for Home and 1,382,400 bytes for each smaller image; all three together are 5,222,400 bytes before caches/overheads. This is a pixel budget, not a measured heap profile. Existing images are preserved rather than silently replaced or deleted.

Artwork is project-generated original imagery, subject to owner visual review; this is not trademark/exclusivity clearance. Original custom line icons and thumbnails are drawn in Compose, with no additional bitmap dependency. Open-source notice text is separately derived from resolved runtime metadata and embedded artifact licenses; no font or competitor sample bank is bundled.
