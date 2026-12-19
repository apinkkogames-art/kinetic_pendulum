# ADR 08B — final owner directives

2026-11-14, Asia/Jakarta. Scope remains PHASE08B only.

- Owner supplied the genuine AdMob App ID for UMP lookup, manifest and Next-Gen initialization. It stays in excluded local properties; all four units remain Google's demos.
- Owner confirmed European and US messages PUBLISHED/ENABLED, European Consent/Do not consent/Manage choices, US opt-out and the public PalapaDevStudio policy/contact. Console publication is owner-verified; runtime is a separate gate.
- Audience is GENERAL, primarily adults, not child-directed or specifically under age of consent. SDK AgeRestrictedTreatment is UNSPECIFIED. No universal age-verification claim or forced personalization flag.
- Final app applicationId is only com.kineticmusic.pendulum. The earlier proposed .adsqa variant and legacy .debug app suffix were removed from final configuration. Existing debug and firebaseQa build types share the same implementation/identity; the delivered firebaseQa APK is debug-signed/testOnly, with one real Firebase project. A separate instrumentation test APK package is tooling, not another app implementation.
- After the physical-only directive, no further emulator calls were made. POCO24069PC21G/API36 was verified by its real USB serial. Main package was absent before installation. Initial install and one retry were denied with INSTALL_FAILED_USER_RESTRICTED; no additional retries/security-setting changes.
- Owner permits clear data/uninstall of old dummy data if necessary. This supersedes prior session preservation restrictions for that data only, but no reset/uninstall was needed or executed. No source/reference deletion, Git action, account change, production ad unit, release signing, Play upload or08C is authorized.
- Finish all independent implementation/build/QA/artifact work and report remaining physical/runtime blockers. Owner acceptance remains PENDING. No claim of native UMP/creative PASS from mocks or Console statements.

The approved monetization timers/placements remain unchanged. Historical authority evidence is preserved; this scoped ADR records current authorization instead of rewriting it.
