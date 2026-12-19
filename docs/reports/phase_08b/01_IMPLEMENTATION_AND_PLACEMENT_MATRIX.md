# PHASE 08B — implementation and placement matrix

2026-11-14, Asia/Jakarta. **PARTIAL · OWNER UAT PENDING.**

Authorization: owner directly invoked the V2 prompt, supplied the real AdMob App ID, confirmed European/US messages published and the public policy URL, and declared GENERAL with SDK age treatment UNSPECIFIED. The final owner directive requires only applicationId `com.kineticmusic.pendulum`, physical POCO only for further native QA, and no more than one install retry. Historical 00C/08A locks are superseded for this scope. Authority, AGENTS.md and contract remain unchanged. No08C, production ads, release signing, account action or Git mutation.

Baseline: 08A OWNER ACCEPTED WITH DOCUMENTED LIMITATIONS. Its 109,723-byte DELTA/hash and historical 160-test result remain historical evidence. Required UMP forms/options, Crashlytics/Performance backend receipt and physical audio render p95 11.48ms versus 10.67ms remain open; this phase does not promote them to PASS. The current source already includes Phase 07, independent three-layer instruments and Hand/Face modules, superseding the root historical feature snapshot.

## Insertion map

| Surface | Before | After / restrictions |
|---|---|---|
| Home | Feature CTAs and navigation | Adaptive banner in bottom scaffold, above navigation on spacious normal-font layouts; native below all CTAs on compact/large-font layouts. One format selected, no blank no-fill container. |
| Songs list | Actual song rows | SDK NativeAdView after sixth actual filtered song; no insertion into preview/detail. |
| Face preset catalog | Ten real presets | Native after six real presets; removed behind recording library. |
| My Face / Hand Recordings | Actual recording rows | One native after sixth recording; absent for short/empty lists and player details. |
| Composer verified WAV / MP4 | Success directly publishes result | Single EXPORT evaluation after inspection/publication, before success state; skip immediately if unavailable. No media generation change. |
| Hand / Face verified MP4, Face verified WAV | Verified destination completion | Same pre-result evaluation; private output/ledger handling retained. |
| Save and finish Composer session | Save dialog closes, leave editor | One NORMAL consideration after genuine successful save and dialog dismissal; clean Back, discard, unsaved/cancel/Help do not trigger. |
| Genuine loading | Existing real loading route | App Open adapter/policy considers cached creative only at genuine foreground loading, never late on interactive Home. No additional loading UI/timer. Ordinary warm Home resume intentionally has no opportunity. |
| Editor/live/audio/camera/export/SAF/privacy/dialog/background/unknown | Protected creative work | All display suppressed. SDK calls run outside real-time audio/GL/tracking callbacks. |

## Source structure / before–after

New `ads/AdPolicy.kt`, `AdsOrchestrator.kt`, `GoogleDemoAds.kt` and `ui/AdPlacements.kt`: deterministic policy, single runtime owner, actual Next-Gen loaders and Compose/View interop. Existing `privacy/PrivacyFoundation.kt` now delegates its 08A held initialization to the 08B coordinator. `UmpConsentDriver.kt` adds only official QA geography/test-device support and audience tagging; no consent reset/string fabrication.

Modified Activity/app UI, Songs and Hand/Face list surfaces, ViewModel's explicit saved-session finish and four export controllers provide bounded integration hooks. The camera/recording controllers only wrap verified publication callbacks; CameraX, MediaPipe, gesture mapping, PCM synth, deterministic codecs, renderer and schemas are unchanged. Eight `strings_ads.xml` files add localized attribution. Eight existing privacy resource files and the informational status asset correct the obsolete no-ads statement; translations remain drafts.

`app/build.gradle.kts` retains every dependency pin, uses only `com.kineticmusic.pendulum` for app build types, marks debug/QA testOnly, and adds local App ID configuration and a build-time four-demo-unit guard. `firebaseQa` enables the one real owner Firebase project. No `.debug`/`.adsqa` app suffix or additional app implementation remains. Release ad enablement is false and release packaging explicitly fails. Instrumentation necessarily has its separate test APK identity, not another product app.

Full changed/new classification, bytes and SHA-256: `DELTA_MANIFEST.csv`. No deletions. APKs are separate from the ZIP. Local properties, owner Firebase JSON, QA media/logs and unchanged models/assets are excluded.

## Four independent gates

| Format | Source/API implementation | Actual SDK demo creative loaded/rendered | Real owner UMP message behavior | Owner POCO UX |
|---|---|---|---|---|
| App Open | PASS (compiled; policy tested) | BLOCKED / not demonstrated | BLOCKED / not demonstrated | BLOCKED / pending |
| NORMAL/EXPORT Interstitial | PASS (compiled; policy tested) | BLOCKED / not demonstrated | BLOCKED / not demonstrated | BLOCKED / pending |
| Native Advanced | PASS (compiled; registered assets/media/AdChoices) | BLOCKED / not demonstrated | BLOCKED / not demonstrated | BLOCKED / pending |
| Adaptive/Collapsible Banner | PASS (compiled; `collapsible=bottom` conditional) | BLOCKED / expanded state not observed | BLOCKED / not demonstrated | BLOCKED / pending |

No dummy creative or mock screenshot, no revenue/fill claims. Real serving mode: **NOT_VERIFIED / SERVING_MODE_UNVERIFIED**. All current physical runtime gates are blocked by `INSTALL_FAILED_USER_RESTRICTED` after the initial attempt and one retry. See04 for historical early-emulator evidence and final-build evidence. No emulator was used after the owner requested physical-only testing.
