# AdMob/UMP — IDs PASS; runtime coverage PARTIAL; serving UNVERIFIED

| Format | Old audit reference only | Canonical release |
|---|---|---|
|App ID|`ca-app-pub-2977279147214946~9380267110` OLD_ID_DISABLED|`ca-app-pub-2977279147214946~7758690533`|
|Native|`ca-app-pub-2977279147214946/9127171584` OLD_ID_DISABLED|`ca-app-pub-2977279147214946/4288338489`|
|Interstitial|`ca-app-pub-2977279147214946/1142684447` OLD_ID_DISABLED|`ca-app-pub-2977279147214946/9477085987`|
|App Open|`ca-app-pub-2977279147214946/4369668921` OLD_ID_DISABLED|`ca-app-pub-2977279147214946/2201231191`|

One source of truth: app/build.gradle.kts canonical owner App ID and map APP_OPEN/NATIVE/INTERSTITIAL. Legacy local.properties/environment App/unit overrides cannot reactivate old IDs. Exact release-map guard retained. Release always requires production mode; the obsolete demo release mode now fails explicitly. QA debug/firebaseQa use new owner App ID for UMP and only official demo units (`.../9257395921`, `.../2247696110`, `.../1033173712`). No Banner ID, Banner SDK view or placement exists; owner confirmed only three formats. NativeAdView is a native ad container, not a banner.

Manifest meta-data and Next-Gen InitializationConfig share BuildConfig.ADMOB_APP_ID. Actual optimized release DEX contains the three new units, zero old units and zero demo-unit literals; actual release APK resources and merged manifest were inspected. Source audit 335 active files: zero old App/unit IDs, developer names/email/policy, or banner configuration. Historical docs/phase inspectors describe past binaries only (`OLD_ID_DISABLED`); not blindly rewritten or run for this migration.

Runtime flow preserved: UMP requestConsentInfoUpdate -> official form where needed -> live canRequestAds recheck -> single SDK initialize -> safe-route loading -> official load/show/impression/failure/dismissal callbacks. Existing driver intentionally splits loadConsentForm + form.show with host-safety recheck instead of blindly calling loadAndShowConsentFormIfRequired; privacy-options API is shown only when Google requires it. No duplicate initializer, fake consent or direct state injection. Native slots retain destroy/recycle/privacy-generation invalidation.

Actual default-region UMP resolved CAN_REQUEST_ADS. An additional firebaseQa APK used EEA and the official UMP test-device hash observed on this POCO (not printed), with demo units only. The official consent dialog with this app name was displayed, Do not consent selected, Settings privacy options opened the official dialog again, then Consent selected. No UMP reset/Console/message edit. canRequestAds may remain true after declining personalization; no false DENIED=>zero-serving claim. Normal debug with geography NONE and empty test-device list was reinstalled afterward. Release never receives forced geography/device IDs. Full US-state opt-out and all regional combinations remain SKIP.

Preserved monetization: first launch no App Open; eligible cold starts after onboarding/entry2+ only, at most existing4s window; same-process warm return never starts App Open. Every verified Hand/Face recording is evaluated once after media proof and before destination/Save/Share, bypassing90s recording clocks. Cross-fullscreen15s and interstitial8/hour safety/camera/audio/editor/consent/lifecycle guards remain. No force-show while not ready. Unit policy tests pass; live recording rows were skipped by CLOCK recovery protection, not called actual interstitial impressions.

Actual App Open SDK impression was observed on a qualifying cold process. Same-PID warm return emitted SKIP_WARM_PROCESS and zero App Open impressions; one separate Native impression occurred. The raw generic SDK_IMPRESSION includes Native, so format classification uses placement_id. Hand first/second and Face first/second produced real verified camera/mux outputs with synthetic musical controls, zero interstitial impressions and explicit CLOCK skips. An earlier test process ended while a demo fullscreen was in-flight; conservative persisted recovery is retained instead of clearing its journal to force QA. No ad was clicked.

Full required fact columns and every named scenario: `04A_PLACEMENT_QA_MATRIX.csv`; raw timestamped callback ledger outside DELTA. Do not interpret a SKIP or UNIT_ONLY result as a runtime impression.

ADMOB_NEW_APP_IDS_CONFIGURED=true; OLD_ADMOB_IDS_ACTIVE=false; ADMOB_4_ID_RELEASE_AUDIT_PASS=true. ADMOB_STORE_LINK_VERIFIED=false; ADMOB_SERVING_APPROVED=UNVERIFIED. Owner reports the new app is selected in the published UMP dashboard message and the policy URL entered there; runtime EEA proof is additional, not account/store/serving verification. No AdMob/Blogger/app-ads.txt/Play account change or production ad QA.

Official references checked: [demo IDs](https://developers.google.com/admob/android/next-gen/test-ads), [16KB static versus runtime](https://developer.android.com/guide/practices/page-sizes). Local facts above come from the retained build/device evidence.
