# Redesign 2026-12-19 — PARTIAL · Owner UAT PENDING

Baseline: `cca032d6983a6b5d7643c3eeb3f3277cb5533423` (`main`), clean before edits. Local tree SHA matched the GitHub connector inventory. Scope authorized directly by the owner: new application package, demo AdMob for Native/Interstitial/App Open, reskin, and one additional useful feature while retaining existing functionality. No named historical phase was invoked.

## Implemented

- Application ID `aulorganization.pendulum.music`, existing `com.kineticmusic.pendulum` Kotlin/Room namespace retained. Removed the old application's signing key and certificate checks. New release build is unsigned and has demo ads; it is **not** publication ready.
- All variants now use Google's sample AdMob App ID and official demo units for Native, Interstitial and App Open. Existing SDK placement, consent, frequency, and gating code was left intact. Older QA checks for the old package and AdMob app ID were adjusted.
- Reskinned shared shell, surfaces, navigation, button accents and existing home art treatments around the approved true black + magenta/cyan identity. The OpenGL stage, camera rendering, exported audio/video and persisted composition models were untouched.
- Added Tap tempo beside the Composer BPM slider. The first tap starts measurement, subsequent taps derive 30–180 BPM from up to four recent intervals; very fast double taps are ignored, and a gap over two seconds resets the sample. Changes use the existing `model.edit` path, including audio preview and dirty state.
- Store rating is temporarily disabled with a clear label because this new application ID has no verified store listing.

## Verification performed

- `git diff --check`: PASS.
- Parsed base strings XML and checked unique resource names; verified the new ID, namespace retention, demo App ID and all three demo unit IDs, and absence of old production IDs in the app Gradle file: PASS.
- Read existing Native placement, App Open, Interstitial and consent orchestration source. No device interaction or ad impression was observed.
- `bash gradlew --offline :app:testDebugUnitTest :app:assembleDebug`: BLOCKED. The Gradle 8.14.3 wrapper distribution is absent; its attempted download from services.gradle.org returned `Network is unreachable` in this environment. There is also no Android SDK configured here. No APK, lint, JVM test execution or emulator/physical-device result can be claimed.

## Review limits

- Changing application ID installs a separate app. Android does **not** automatically copy saved creations or settings from the old ID. No database migration, uninstall, data clear or signing change on the owner's device was attempted.
- New strings fall back to English in other supported locales. Review all eight localized screens at larger text before publication.
- The current privacy URL still points at the earlier Kinetic Melody page; verify a policy appropriate for this new package before publication. Sample AdMob IDs must be replaced with newly registered production IDs for the new app before a public release.
- This deliverable is a source-level preview. Owner UAT and native build are pending; functionality retention is an architectural assessment, not a device-verified outcome.

Git status: local changes only. No commit, push, reset or clean. See `DELTA_MANIFEST.csv` and the Indonesian `OWNER_UAT_ID.md`. STOP — AWAIT OWNER REVIEW.
