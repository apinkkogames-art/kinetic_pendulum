# PHASE 08B — orchestration and timer matrix

Single `AdsOrchestrator` owns initialization, eligibility generation, cache ownership and one fullscreen lock. `AdPolicy` is Android/Compose-independent with an injected clock. There is no load wait at an opportunity and no delayed show queue. Consumed output/opportunity IDs are hashed for the persisted local journal, not sent to telemetry.

| Gate | Implemented rule | Test evidence |
|---|---|---|
| NORMAL | 120s from prior actual NORMAL presentation; EXPORT does not reset it | 119/120 boundary, intervening EXPORT |
| Shared fullscreen | 90s from dismissal/end including failed/abnormal presentation | NORMAL→EXPORT 30/90, EXPORT→EXPORT 10/90, App Open→EXPORT20 |
| Meaningful work | First requires real completed work; later two distinct completed actions between interstitial impressions | Duplicate work IDs rejected; scrolling/Back/help are not completion hooks |
| Rolling cap | 8 true NORMAL+EXPORT SDK impression callbacks in rolling60min | Load/ready does not count; duplicate impression callback counts once |
| EXPORT | Once per committed, inspected output; independent NORMAL clock; shared gates retained | Skip consumes opportunity; no late show/retry on same media identity |
| App Open | Not first-ever; previous engagement; away≥30min; actual loading; cached age<4h | First launch,1799999/1800000ms, interactive destination, four-hour expiry |
| Cache | Generation-bound; interstitial expiry1h, App Open4h | Expiry and privacy reopen/revoke cases |
| SDK init | After UMP gate + audience + safe foreground; once per process attempt | Pending/refusal/duplicate callback tests |
| Fail-open | Missing cache/consent/config/unsafe route skips immediately | No-fill/offline/error policy cases; native export regressions separate |
| Lock | Present/impression/end idempotent by active ID; callbacks marshalled to main | Duplicate presentation/impression/end cases |
| Lifecycle | Background blocks embedded; host destruction resolves held continuation; visible host recovery after missing SDK callback | Policy restoration tests; exhaustive rotation/SDK lifecycle UAT still open |

Clock journal stores last checkpoint, monotonic elapsed time, boot count, NORMAL timestamp, fullscreen end, rolling impression timestamps, completed work and consumed opportunity IDs. Same boot reconstructs time using elapsed delta, ignoring user wall-clock changes. Different/unknown boot, persisted in-flight ad or wall rollback conservatively quarantines fullscreen opportunities for one hour. No cooldown is shortened by a backward clock. New app features continue during quarantine. Journal writes use SharedPreferences apply; Android's asynchronous disk persistence is not a transactional exactly-once guarantee against abrupt storage/power failure. Conservative restoration reduces risk; final destructive/power-loss QA remains open.

Caches are destroyed on consent generation change. Native/banner ownership is released on route/safety/disposal/foreground changes; late load callbacks destroy their returned objects. Initialization and already-sent network requests cannot be undone; revocation prevents new app requests/displays and destroys app-owned cache. No claim of retracting vendor traffic already in flight.

The runtime calls no ads from audio/GL/camera-frame callbacks. Existing Firebase analytics permission remains independent. Coarse ad diagnostics are local DEBUG logs only; no custom ad_impression or fabricated revenue event. No new client ad analytics collection was enabled.

Executed deterministic suite: `AdPolicyTest`, existing privacy/domain suites; final counts in report04. Sources compile against locally resolved Next-Gen1.6.0 and UMP4.0.0. Exact APIs were checked with official guides plus local AAR javap. GENERAL now explicitly uses AgeRestrictedTreatment.UNSPECIFIED, per owner instruction. Supported deprecated child/under-age/anchored-banner APIs remain documented in compiler evidence; no legacy ad-loading imports. App Open cache survives Activity teardown, remains consent-bound and can only be considered during an actual new loading traversal before any interactive destination on that resume.

References: [App Open](https://developers.google.com/admob/android/next-gen/app-open), [interstitial](https://developers.google.com/admob/android/next-gen/interstitial), [native](https://developers.google.com/admob/android/next-gen/native/advanced), [collapsible banner](https://developers.google.com/admob/android/next-gen/banner/collapsible), [test IDs](https://developers.google.com/admob/android/next-gen/test-ads), [disallowed placements](https://support.google.com/admob/answer/6201362), [recommended placements](https://support.google.com/admob/answer/6201350).
