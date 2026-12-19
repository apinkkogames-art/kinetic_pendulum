# Validation — phase 00B-01

Automated content checks: PASS. Detailed exact observations: [VALIDATION_RESULTS.json](VALIDATION_RESULTS.json), browser logs and protected-file hashes in this folder. Native and human-language gates remain NOT RUN / PENDING.

| Executed check | Result |
|---|---|
| Workspace and Git | PASS |
| Pre-existing files preserved | PASS |
| Verbatim task prompt | PASS |
| SVG design/source/brand/kinetic_music_mark.svg | PASS |
| SVG design/source/home/home_templates.svg | PASS |
| SVG design/source/onboarding/onboard_hear_motion.svg | PASS |
| PNG dimensions, edge black, signature mask safety; lossless WebP | PASS |
| Independent browser WebP reader and static placements | PASS |
| Complete draft ID sets and untouched unrelated rows | PASS |
| Localization proposal and honest status matrix | PASS |
| UTF-8, local Markdown links, bounded non-Android scope | PASS |

Commands executed from D:\PROJECT\KINETIC_PENDULUM in PowerShell:

```powershell
node --version
py -c "import sys, PIL; from PIL import features; print(sys.version); print(PIL.__version__); print(features.check('webp'))"
node docs\reports\phase_00b_01\render_phase_00b_01.mjs assets
py docs\reports\phase_00b_01\author_phase_00b_01.py
py docs\reports\phase_00b_01\validate_phase_00b_01.py --exports
node docs\reports\phase_00b_01\render_phase_00b_01.mjs previews
py docs\reports\phase_00b_01\validate_phase_00b_01.py --package
py docs\reports\phase_00b_01\validate_phase_00b_01.py --verify
```

Python 3.13.15, Pillow 12.3.0, bundled WebP 1.6.0; Node/browser exact versions in BROWSER_ASSETS_RESULTS.json and BROWSER_PREVIEWS_RESULTS.json. WebP full-size pixels exactly match lossless reference PNG, and independent browser Image.decode/canvas readback succeeded. Opaque black-safe alpha is intentional. Original master count 3; asset register includes 20 actual images and five unacquired font candidates.

Initial browser probes reported heading ink exceeding tight line boxes; final preview line height was increased and all eight final phone simulations plus contact sheet have zero measured overflow. Contact sheet viewport increased to include the complete footer. This is static English Windows/Chromium simulation, not Android font scaling/accessibility or translated-layout acceptance.

The first --package attempt stopped on a link to not-yet-generated PROTECTED_HASH_COMPARISON.csv before archive creation. Evidence generation order was corrected; the final strict link check runs after all referenced evidence and manifest exist. Subsequent package and read-only verification exited zero. No missing-link exception remains enabled for final verification.

Exploratory environment checks: git status/rev-parse reported no repository; Python websocket module unavailable (not used); no dedicated Inkscape/ImageMagick/resvg/FFmpeg/Gradle CLI selected. Existing Edge plus Node built-ins rendered real SVG blur successfully. No dependencies installed. Java was discovered but not executed for building. Web sources verified separately in OFFICIAL_REFERENCE_CHECK.md.

The --package invocation creates the CSV then ZIP and executes exact membership, duplicate/path traversal, CRC, each payload SHA-256/bytes, disk equality and changed-file inventory checks. --verify repeats read-only verification against the closed archive. Each exits nonzero on failure. Closed ZIP bytes/hash are printed after closure and reported outside the archive to avoid recursive self-hashing. Manifest excludes its own row and ZIP container; ZIP contains the manifest exactly once. No unchanged reference or prior ZIP is included.

NOT RUN: Android build/lint/JVM/instrumentation compilation or execution, emulator/physical-device UAT, native glyph/IME/locale/recreation/export/audio/GL tests, actual translated primary-flow screenshots, native linguistic review, trademark/competitor originality sign-off. Owner UAT remains PENDING. No native test was merely compiled or counted as executed.
