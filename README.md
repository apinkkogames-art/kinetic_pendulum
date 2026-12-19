# Kinetic: Pendulum Melody — Mythic Coach replacement

Owner-authorized release repack, 19 November 2026 (Asia/Jakarta).
Application ID `com.akrh.mlb_guide`; version `2.4.7` / code `39` replaces the locally verified Mythic Coach `2.4.5` / `37`.
Kotlin/Room namespace stays `com.kineticmusic.pendulum`. Minimum Android remains API 29; target/compile API 36.

Release reads the ORIGINAL `D:\flutter_project\mlb_guide\android\key.properties` and its referenced `android\app\upload-keystore.jks` in place.
No passwords/keystore are copied to this project or DELTA. Certificate SHA-256 is checked against the old signed AAB.
Firebase plugins, SDKs, runtime sink, QA variant and `app/google-services.json` are removed.
Production AdMob app and three format IDs are the ones supplied for this repack. Debug uses official demo IDs.

PowerShell release build: `.\gradlew.bat --no-daemon :app:bundleRelease :app:assembleRelease`
Isolated demo QA: `.\gradlew.bat --no-daemon -PkineticIsolatedQa=true :app:assembleDebug :app:assembleDebugAndroidTest`
The isolated debug package is `com.akrh.mlb_guide.monetizationqa`; never replace the owner's Mythic Coach installation for developer ad QA.
No uninstall, clear-data, Play upload or console edits were performed. Older handovers/scripts describe historical identities and must not be used to sign this release.

See `docs/reports/repack_mythic/` and `handover/repack_mythic/` for verification, deliverables and owner UAT.

R2: privacy URL `https://sites.google.com/view/kineticmelody`; localized Rate us opens the production Play listing. Consent QA uses `-PkineticIsolatedQa=true -PkineticConsentQa=true` (owner App ID, demo units, package `.consentqa`). Release rejects these QA flags. See `docs/reports/repack_mythic_r2/`.
