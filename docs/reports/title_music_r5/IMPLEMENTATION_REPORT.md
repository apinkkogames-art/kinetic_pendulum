# TITLE-MUSIC-R5 — PASS · OWNER UAT PENDING — 2.4.9 (41)

20 November 2026, Asia/Jakarta. Owner explicitly requested the current brand
**Kinetic: Pendulum Music**, shared video watermark, one banner and eight listing
PNGs, with all other behavior/signing/package preserved. Owner review PENDING.

## Implemented / preserved

- Display name/app_name, debug launcher label, Share app copy in eight locales,
  and app information headings/body now use the exact current title. Generic
  melody terminology, saved composition names, URLs and storage folders remain.
- The shared `ExportSignature` now paints **Kinetic: Pendulum Music** in full,
  fitting text inside the same plate. Original logo, gradient/colors, baseline,
  position/bounds, safe areas, encoding/audio/timing and export profiles remain.
  Composer GL texture and Hand/Face camera overlays call the same renderer.
- Version increased from 2.4.8 / 40 to **2.4.9 / 41**. Application ID remains
  `com.akrh.mlb_guide`. Original Mythic keystore is read in place; no key/password
  copied into this project, report or DELTA. Certificate SHA-256:
  `52819E58489FE24933EAB1655C905A9B4777635F72B4D7FC2B37B032C9EF27A3`.
- Replaced only the title node in the existing nine HTML/CSS store layouts and
  rendered PNGs through Chrome. No photo/artwork regeneration, synthetic tracking
  modification, font, copy, icon, palette, screenshot/UI or layout changes.
  Exact pixel differences are confined to the replaced title glyphs: banner
  bbox `(308,185,413,227)`, all eight screenshots `(271,101,324,119)`.
  **Every pixel outside those boxes is identical to the prior approved images.**
  Banner 1024×500; eight screenshots 1080×1920; opaque RGB PNG. ZIP has exactly
  nine PNGs; no app icon export or slide numbering added. Original assets remain.
- Production source changes reverse byte-for-byte to baseline when title/version
  substitutions are undone. Separate QA harness changes only synchronize its
  existing layout workflow with the established four-second startup and inspect
  the About title. See `SCOPE_VERIFICATION.json` for the exact source inventory.
  All audio, music, ads, UMP, camera, Room/schema, model, icon, permissions and
  dependency sources are otherwise unchanged. No data reset/uninstall/wipe.

## Build / static release validation

Executed with pinned JDK17/Gradle8.14.3/AGP8.13.2; no dependency upgrades:

1. `gradlew --no-daemon -I scripts/title_music_r5/runtime_inventory.init.gradle
   :app:bundleRelease :app:assembleRelease :app:testReleaseUnitTest :music:test
   :app:lintRelease :app:repackRuntimeInventory` — BUILD SUCCESSFUL, 4m33s.
2. Isolated owner debug QA with the existing package `.fixr3qa`, demo ad units,
   owner AdMob App ID for consent; assembleDebug/AndroidTest, testDebugUnitTest,
   lintDebug — BUILD SUCCESSFUL, 1m31s. QA-only harness rebuild 15s.
3. App JVM results: 103 debug and 103 release, no failures/errors. Music sources
   unchanged; Gradle marks `:music:test` UP-TO-DATE, with 137 prior passing tests.
   This is cached validation, not a fresh music execution. Lint has no blocking
   Error/Fatal findings; existing warnings are retained in reports.
4. Bundletool validate, all-payload JarFile signature checks against original
   Mythic AAB37/certificate, APK signature and 16K ZIP/native ELF alignment:
   PASS. R8 mapping present, minify/resource shrink enabled. Release is not
   debuggable/testOnly; minSdk29, target36. Runtime 16K environment not tested.
5. Production AdMob app and three supplied format IDs are verified inside the
   actual release. No demo IDs, QA geography/device flags, Firebase service/config
   or google-services.json. MediaPipe's pre-existing local encoder helpers remain
   unchanged; they do not initialize Firebase services. Privacy URL unchanged.

Complete public metadata, paths, sizes and SHA-256: `AAB_VERIFICATION.json` in
the handover folder and `ARTIFACTS.json` beside this report.

## Native execution / honest limits

POCO_F5_PRO AVD **API36 emulator**, headless SwiftShader, not physical POCO.
Only the isolated QA target/test APK was updated via install -r. Production
package was not installed/replaced; no system settings or consent reset.

- Existing watermark runner executed native Canvas for 16 size/background/corner
  combinations; all drawing stayed within original bounds. Real 3s MP4 rendered
  using `c2.android.avc.encoder`: 90 video samples, 141 audio packets, duration
  3.021s. Extracted beginning/middle/end frames retain the new watermark colors.
  Native badge inspected visually: complete new title is readable, unclipped.
  Shared Hand/Face callsites inspected; camera recordings not re-executed.
- Small-screen native results and exact device evidence are recorded in
  `TEST_SUMMARY.json` and external `evidence_optional/`. Initial legacy layout
  helper failed because its 3.5s sleep raced the existing 4s startup/demo ad;
  the broader old visual runner timed out waiting for demo dismissal. Both
  attempts are retained. Only the layout test harness was corrected; no change
  to the app's startup/ad behavior was made to obtain validation.
- Final corrected layout workflow: **PASS** on all four actual native Activity
  configurations, 360dp/393dp × font1.0/1.3. Each About screenshot/native tree
  contains the complete new title inside screen bounds and version2.4.9.
  The 360dp/font1.3 title wraps cleanly to two lines; 393dp/font1.0 fits one line.
  Target APK SHA matches the delivered debug QA. Source share copy verified for
  all eight locales. No system configuration changes; per-Activity overrides only.
- Prior R4 legacy-device gaps remain: Hand readiness and API30 Pause automation
  were not fully passing; title scope does not repair or claim to close them.
  Physical camera/audio listening, long exports and Production acceptance need
  owner verification. This title task is not full regression/owner acceptance.

## Handover / integrity

`handover/title_music_r5/` contains signed R8 AAB/release APK, separate debug QA
APK, nine-image upload ZIP, review gallery, verification and integrity JSONs.
Reports include source manifest, store asset sizes/hashes, evidence index and
Indonesian UAT. DELTA contains only changed/new source/layouts/scripts/reports;
APKs/AABs, original artwork, large media, logs/cache/SDK and signing secrets are
excluded. Evidence is external. Integrity verifies ZIP CRC, case-insensitive
duplicates, path traversal, manifest membership and all member SHA-256 hashes.
No deletions. Previous AAB40, original listing PNGs and original signing inputs
are hash-protected. No Git repository; no init/commit/push/reset/clean performed.
No Play upload, remote listing or Google Sites changes performed.

Result: requested title/assets/build scope **PASS**. Full Production runtime
acceptance remains **PENDING**, including the previously disclosed R4 limits.

**STOP — AWAIT OWNER INTERNAL / VISUAL REVIEW.** See [checklist](OWNER_UAT_ID.md).
