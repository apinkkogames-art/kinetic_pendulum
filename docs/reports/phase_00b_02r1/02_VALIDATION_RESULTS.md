# Actual validation — 00B-02R1

**Automated asset/layout result: PASS. Phase acceptance: PARTIAL / OWNER_REVIEW_PENDING.**

Executed from `D:\PROJECT\KINETIC_PENDULUM` using the existing toolchain. Commands below reproduce phase artifacts after applying this DELTA to its 00B-02 baseline:

```powershell
py -3.13 docs\reports\phase_00b_02r1\author_phase_00b_02r1.py sources
node docs\reports\phase_00b_02r1\render_phase_00b_02r1.mjs assets
py -3.13 docs\reports\phase_00b_02r1\author_phase_00b_02r1.py exports
py -3.13 docs\reports\phase_00b_02r1\author_phase_00b_02r1.py review
node docs\reports\phase_00b_02r1\render_phase_00b_02r1.mjs previews
py -3.13 docs\reports\phase_00b_02r1\validate_phase_00b_02r1.py --manifest
py -3.13 docs\reports\phase_00b_02r1\validate_phase_00b_02r1.py --validate
py -3.13 docs\reports\phase_00b_02r1\validate_phase_00b_02r1.py --package
py -3.13 docs\reports\phase_00b_02r1\validate_phase_00b_02r1.py --verify
```

Python 3.13.15, Pillow 12.3.0, WebP 1.6.0; Node v24.20.0, Edge 157.0.4341.46. No tool installation or paid API. `python` resolved to the inactive Microsoft Store alias, so the installed interpreter was invoked with `py -3.13`. An initial UTF-8 filename pipe lookup failed; the phase prompt was then copied byte-for-byte with PowerShell LiteralPath. Neither setup issue changed protected files.

| Check actually run | Expected and final observed | Evidence |
|---|---|---|
| SVG structure | 4 XML-valid 1440×1800 masters; unique namespaced IDs and resolved internal URLs; no rendered text/raster/script/external reference | SOURCE_VALIDATION.json |
| Rasterization | 4 actual transparent Edge PNG renders | BROWSER_ASSETS_RESULTS.json / PNGs |
| WebP integrity | 9 RIFF/WEBP files decode in Pillow and Edge; exact lossless RGBA matches; alpha zero on all outer borders | ASSET_REGISTER.csv / validator |
| Offline review | Local file navigation succeeds; all embedded images load with HTTP/HTTPS blocked | BROWSER_PREVIEWS_RESULTS.json |
| Width/font matrix | 16 primary views, zero measured text/page/Home-scroll overflow, defined safe text bounds | Browser metrics |
| Controls | 32 tagged button instances at least 48×48 CSS px | Browser metrics |
| Contrast | 129 text-range samples meet 4.5 small / 3 large; min 4.739 | Browser localContrast |
| Actual prior comparison | 4 embedded Home before panels exactly match historical 00B-02 screenshots at observed DOM bounds | Validator |
| ON/OFF | Functional toggle and visible pixel differences for all 4 scenes | Browser toggleCheck / VALIDATION_RESULTS.json |
| Black foundation | #000000 body, black side/bottom exterior and alpha-zero asset borders; only the unchanged Home nav separator is excluded | Validator |
| Previews | 25 composition PNGs plus 4 source PNGs decode; 1440×1170 contact fits | Browser/validator |
| Preservation | All 197 pre-existing file SHA-256 values unchanged; NO_GIT_REPO | BASELINE_INVENTORY.json / PROTECTED_HASH_COMPARISON.csv |
| Text and links | New text files decode as UTF-8; Markdown links resolve locally | Validator |
| Prompt provenance | Copied prompt bytes equal the external owner-supplied file | Validator |
| Closed archive | CRC, unique safe paths, manifest/exact payload membership, every SHA/size and disk delta equality | --package then --verify terminal output |

Validation harness corrections before final PASS: excluded the known one-pixel Home nav divider from black-shell samples; aligned minimum contrast-sample counts to the 16-scene matrix rather than the old larger matrix; used measured image DOM bounds for before-panel pixel comparison instead of an assumed title offset. No image failure was waived by these corrections; final checks enforce the defined regions and all actual tagged text ranges. The asset/preview content did not require alteration after first rendering.

Browser screenshots simulate CSS font scaling, not Android sp, device density or system accessibility. Conservative contrast sampling removes tagged text paint and samples its composited rectangular background; it does not certify every status glyph, antialiasing edge or translated string. Black exterior checks apply to defined regions; dividers, cards, CTA and artwork intentionally use color. Increased RGB brightness does not establish market competitiveness or aesthetic acceptance.

NOT RUN and NOT COMPILED: Android/Gradle/Kotlin, native UI/accessibility/performance, emulator/device UAT, audio/GL timeline and WAV/MP4. Owner visual acceptance remains PENDING. Closed ZIP digest is printed only after the archive is complete; no self-referential ZIP digest is embedded.
