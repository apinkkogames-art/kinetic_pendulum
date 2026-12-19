# Visual comparison QA — 00B-02

Automated design evidence **PASS**; owner visual acceptance **PENDING**. Browser screenshots are static simulations, not Android UAT.

## What was actually executed

```powershell
Set-Location -LiteralPath 'D:\PROJECT\KINETIC_PENDULUM'
py docs\reports\phase_00b_02\author_phase_00b_02.py sources
node docs\reports\phase_00b_02\render_phase_00b_02.mjs assets
py docs\reports\phase_00b_02\author_phase_00b_02.py exports
py docs\reports\phase_00b_02\build_preview.py
node docs\reports\phase_00b_02\render_phase_00b_02.mjs previews
py docs\reports\phase_00b_02\validate_phase_00b_02.py --package
py docs\reports\phase_00b_02\validate_phase_00b_02.py --verify
```

Existing toolchain: Python 3.13.15, Pillow 12.3.0, bundled WebP 1.6.0; Node v24.20.0 / Edge 157.0.4341.46 per browser JSON. No new dependency installed. No Android toolchain used. Scripts write only phase candidate/evidence paths except the explicitly appended UX proposal. Re-running author/render changes evidence; repackage only after all edits are complete.

| Executed check | Expected / final observed | Evidence |
|---|---|---|
| SVG structure / original sources | 7 finite editable viewBoxes, unique namespaced IDs, resolved internal references; no rendered text/script/raster/external link | SOURCE_VALIDATION.json |
| Actual alpha WebP | RIFF/WEBP + real decode; full-size pixels exactly match rendered RGBA PNG; alpha zero at all new-master outer borders | ASSET_EXPORT_REGISTER.csv / SOURCE_VALIDATION.json |
| Independent WebP reader | Browser Image.decode + canvas corner alpha 0 for all 7 full-size exports | BROWSER_PREVIEWS_RESULTS.json |
| Black shell | #000000 body and screenshot corner/side samples; all artwork exterior composites exactly black | VALIDATION_RESULTS.json |
| Mandatory primary matrix | 16 Home/onboarding screens = 4 screens × 2 widths × 2 font scales; zero measured text, page or scroll overflow | BROWSER_PREVIEWS_RESULTS.json |
| Other captures | 8 Templates/Composer width/scale simulations + 4 true before/after comparisons + 4 atmosphere-OFF + contact sheet = 33 captures total | Browser JSON / preview PNGs |
| Exact card crops | 4 pixel crops from final Home capture; floor/ceil bounds include fractional CSS edge coverage | EXACT_CARD_CROPS.json |
| Control/safe-area simulation | 64 measured button instances >=48×48; top >=29px and bottom reserve >=20px | Browser JSON |
| Local contrast | 208 text range rectangles; text paint removed only for background capture; conservative minimum 4.739:1, meets 4.5 small / 3 large thresholds | Browser JSON localContrast |
| Atmosphere ON/OFF | Actual overlay display toggle tested; each screen pair has changed pixels in recorded bbox; focal art remains | Browser JSON toggleCheck / VALIDATION_RESULTS.json |
| Preservation | 97 unchanged hashes; UX original bytes preserved as prefix; 46 FR/16 NFR/19 UX retained | Protected CSV / REQUIREMENT_ID_COMPARISON.json |
| Closed ZIP | CRC, traversal/drive/absolute path rejection, unique exact members, every SHA/size and disk DELTA equality | --package / --verify terminal results |

Before/after comparisons: [360dp 1.0×](../../../design/export/previews/phase_00b_02/home_comparison_360_font_100.png), [360dp 1.3×](../../../design/export/previews/phase_00b_02/home_comparison_360_font_130.png), [393dp 1.0×](../../../design/export/previews/phase_00b_02/home_comparison_393_font_100.png), [393dp 1.3×](../../../design/export/previews/phase_00b_02/home_comparison_393_font_130.png). Before panels embed exact historical PNG pixels; their pre-existing contrast is not retroactively passed. After keeps the same Home words and widths/heights, adds focal/card/atmosphere art, slightly changes spacing and uses black CTA text. Brand subtitle scales with the simulated font setting.

Codex visually inspected: full contact sheet, before/after at 360dp/1.3×, final 360dp/1.3× Home, all three onboarding stories (including Share at 393dp), and Composer/reference evidence. New card art communicates stored melody through layered frames/bookmark; Shape links trajectory to parameter marks; Share links a portrait composition frame to an outward arrow. Sharp cores retain legibility over dim violet depth; cyan supplies counter-light; gold stays rare. Actual aesthetic acceptance is the owner's decision.

Initial preview exposed 11px of scroll at 360dp/1.3× and contact-sheet footer extent. Hero height was reduced by 20px, capture canvases expanded to include all review labels/footer, then all captures regenerated. A hard-edged low-opacity disk in the first Hear variation was replaced with a fading radial field before final export. Final measured overflow is zero. No native claims follow from these browser corrections.

Sampling limits: alpha-zero source borders and black exterior samples prove those defined regions, not every visual quality judgment. Conservative local-background samples use source foreground color and browser compositing, excluding antialias edge pixels and testing only tagged visible preview text. Status glyphs and real Android dynamic text/semantics/system inset variations are not accessibility certified. Rounded review frames/contact labels are not application chrome. Controls are inert. Locales are plan-only; native reviewer tests NOT RUN. Direct competitor visual review was completed after the late archive appeared; see [reference review](07_REFERENCE_REVIEW.md). It supplies static Home/onboarding/Templates/camera examples only, not runtime or Composer/export evidence. The first read-only ZIP verification correctly rejected this unexpected new input; the final verifier excludes only its exact pinned path/hash while preserving it unchanged. Packaging also rejected UTF-16 console logs produced by PowerShell redirection; those new evidence logs were normalized to UTF-8. Composer lower safe-area pixels initially exposed the control-panel surface; a 24px black reserve was added and all preview/contrast checks re-run.
