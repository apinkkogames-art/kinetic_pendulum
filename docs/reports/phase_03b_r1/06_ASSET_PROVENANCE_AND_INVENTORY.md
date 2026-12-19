# Final first-party assets and provenance

13 November 2026 · No competitor media/code/OGG/models, purchased fonts, stock images
or watermarks are bundled. Approved historical plasma/onboarding/export Lottie
assets remain unchanged. No new runtime dependency or API/backend was introduced.

| Asset | Source/tool | Runtime |
|---|---|---|
| Home kinetic sculpture | Original built-in image_gen.imagegen + first-party transparent edit,1536×1024RGBA PNG | bg_home_premium.webp,1440×960,RGBA,quality92 |
| Full Home atmosphere | Original built-in image_gen.imagegen,887×1774PNG | bg_home_cyberfunk_full.webp,887×1774,quality90 |
| Songs rhythm motif | Original editable SVG + Pillow geometry | bg_songs_premium.webp,1440×540,quality87 |
| Signal motif | Original editable SVG + Pillow geometry | bg_composer_premium.webp,1440×540,Templates header |
| Settings dial motif | Original editable SVG + Pillow geometry | bg_settings_premium.webp,1440×540,quality87 |
|31 functional glyphs | Original24-unit SVG paths,1.75 stroke | Matching studio_*.xml native vectors |

Source directory:design/source/phase_03b_r1/. Exact prompts:IMAGEGEN_PROMPT.txt,
HOME_FULL_SCREEN_IMAGEGEN_PROMPT.txt and HERO_TRANSPARENT_IMAGEGEN_PROMPT.txt.
The transparent edit uses only our first-party sculpture as its reference; no
competitor media is input. The built-in tool was used, not CLI/API-key fallback. A warm edit was explored
from first-party input, rejected by owner and removed from project/runtime; original
generator output remains outside the project. That rejected variant is not a final
asset. The final magenta hero is a transparent derivative of the original; the
original master and alpha edit are both retained with prompts and hashes.

Five runtime background assets total269408bytes; maximum
decoded RGBA sum across all five is21154952bytes.
Per-file dimensions/mode/bytes/SHA256 are in ASSET_AND_CONTRAST_VALIDATION.json.
The hero has real RGBA transparency: all four runtime corners have alpha0, verified
in HERO_ALPHA_VALIDATION.json, removing its visible black rectangle. The other four
backgrounds are opaque illustrations. No text is baked in. Home alone uses
full-screen artwork, under readable native content. The
GL canvas remains black and its musical palettes are unchanged. Bitmap masters
are never decoded by Android; only optimized WebPs are resources.

create_vector_assets.py reproduces the31 glyphs and three geometric motifs; raster
geometry is supersampled and reduced with Lanczos for smoother edges. Icons and
UI text render natively, not as enlarged bitmap UI screenshots. Hand/Face glyphs
decorate non-interactive Planned previews only; no camera capability is claimed.

Python/Pillow are build tools only. System Android fonts avoid font redistribution;
review-sheet labels use installed Windows fonts as raster review output only.
Original geometry/generated art are owner-project deliverables, without imposing
a new open-source license or certifying trademark exclusivity. Commercial/visual
acceptance is an owner decision, not inferred from generation or file existence.

Read-only competitor references inspected:10.30.11AM onboarding,10.32.41AM(2) Home,
4.21.49PM value selector. None is shipped or used as image-generation input. Native
before/after evidence comes from adb screencap/uiautomator. Contact sheets only
resize/label real frames; no generated artwork is described as a running app screen.
