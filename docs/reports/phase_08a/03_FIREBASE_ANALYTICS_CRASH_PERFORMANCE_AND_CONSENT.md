# Firebase configuration, collection and verification — 08A

**Real owner configuration PRESENT and matching. Analytics DebugView PASS — OWNER OBSERVED on physical POCO. Crashlytics/Performance backend NOT VERIFIED. Overall PARTIAL · OWNER UAT PENDING.**

## Configuration and privacy boundaries

The latest owner directive supersedes the initial missing-config state. One project only: **Kinetic-Music-Pendulum**. `app/google-services.json` has the production `com.kineticmusic.pendulum` client. The dedicated `firebaseQa` build uses that exact package with testOnly, a QA label and the existing debug certificate. It initializes real Firebase after loading privacy preferences and drawing the first UI frame. `debug` retains `.debug` and deliberately does not use the production JSON. No separate debug project/client registration, dummy config, server key or release-signing change.

Actual Google services/Crashlytics/Perf plugins processed the QA build. The normal debug build remains possible with the real root JSON present because configuration is explicitly QA-only. No mapping or symbol upload is authorized/enabled. Config JSON is excluded from ZIP/evidence; only its checksum and package-match result are recorded.

Manifest defaults: collection off; ANALYTICS_STORAGE, AD_STORAGE, AD_USER_DATA, AD_PERSONALIZATION denied; advertising-ID collection and automatic screen reporting off. Runtime `setConsent` controls all four types, `setAnalyticsCollectionEnabled` controls usage reporting, and the real Crashlytics/Performance collection APIs control diagnostics independently. Only an explicit usage choice grants ANALYTICS_STORAGE; the three ad-related types stay denied. UMP cannot grant Firebase telemetry. DataStore adds two safe-default keys only; Room/composition schemas stay unchanged.

Revocation takes effect before preference writes; custom traces close once and unsent Crashlytics reports are removed while diagnostics is off. Disabled events are dropped, not replayed after opt-in. SDK failure cannot block creation. Vendor initialization may contact settings services; disabled app-event collection is not a promise of zero vendor configuration network traffic. Automatic diagnostic/device/network metadata still needs final owner privacy/Data Safety review.

## Typed events and actual triggers

| Event | Real boundary |
|---|---|
| home_feature_select / composer_open | Actual Home feature and Composer route entry; process route guard |
| song_preview / song_save | Real preview start/resume and successful repository save |
| hand_camera_start / face_camera_start | Distinct domain LOADING entry observed on main |
| face_preset_selected | Factory selection action; no custom title/ID payload |
| record_start / record_complete | Actual RECORDING / recording RESULT stage |
| export_begin / export_success / export_failure | Real rendering; verified controller success; actual failure/cancel, once per operation; picker cancellation alone is excluded |
| recording_open | Recording selection/preview state; no URI or filename payload |

Only enum feature/export_type/result dimensions are supplied. QA adds the code-defined finite `build_mode=firebase_qa` parameter/property. No titles, filenames, URIs, landmarks, expression/gesture streams, compositions, raw media/audio, user IDs, location or device serials are accepted by the event gateway. A local SDK-dispatch counter counts completed app calls only; it never represents backend receipt. No custom session/consent Analytics event or 08B ad event.

## Observed real-service evidence

Physical **24069PC21G / API36**, fresh testOnly production-package QA installation. `FIREBASE_QA_POCO_SUMMARY.json` records native client assertions PASS: generated resource/runtime project+app match; defaults denied; disabled event path; usage opt-in independent of diagnostics; two actual SDK event dispatches; real Crashlytics and Perf collection setters/getters; custom trace start/stop; revocation; QA preferences restored off; DebugView property restored exactly. **Zero forced crashes.**

The narrow app-specific `debug.firebase.analytics.app` property was temporarily enabled for this explicitly requested DebugView test, then restored to its prior value. Events were sent **14 Nov 2026, 17:23:33–17:23:50 WIB**. The owner directly confirmed **“Kedua event terlihat”** in the selected project, for `home_feature_select` and `composer_open` with QA mode. **Analytics backend receipt PASS (owner-observed)**. Codex has no connected Console session and does not claim a fabricated dashboard screenshot or direct Console inspection. Evidence attribution is stored in `BACKEND_VERIFICATION.json`.

Earlier same-task emulator client QA also passed before the owner switched to physical-only. That historical result is separate from the current physical proof. Full PHASE 08A owner acceptance is still pending; the DebugView confirmation is specific to Analytics.

QA limits pollution using testOnly/QA build identity, finite QA labels, app-specific DebugView mode, just two custom events and collection restored off. Debug mode does not automatically prove exclusion from every production report/BigQuery destination; the owner should inspect the Analytics developer-traffic filter. No Console filter was silently changed. See [official DebugView behavior](https://firebase.google.com/docs/analytics/debugview).

## Crash/performance limits

Configured Crashlytics 21.1.0 initialization was observed; independent runtime flags passed. No crash or fake failure was manufactured. **Crashlytics backend receipt NOT VERIFIED.** Actual handled export/camera errors emit capped sanitized nonfatals (max eight/process) with a code category and no original message/path/cause/stack. Automatic crashes require the diagnostics choice and final policy review.

Custom traces: app_start (post-preference readiness, not the automatic cold-start definition), composer_open through next Compose frame, camera-ready proxy, export_wav/mp4. They are bounded, lifecycle-safe, close on revocation, and avoid per-frame/audio/GL callbacks. Hand LIVE is a usable-session readiness proxy, not a new sensor timestamp. QA custom traces carry build_mode. Real Perf runtime and a trace were exercised; **Performance Console receipt NOT VERIFIED**. Full enabled-vs-disabled overhead, automatic payload review, thermal/gesture/acoustic tests remain FINAL INTEGRATION.

References: [collection controls](https://firebase.google.com/docs/analytics/android/configure-data-collection), [app consent](https://developers.google.com/tag-platform/security/guides/app-consent?consentmode=basic&platform=android), [Crashlytics controls](https://firebase.google.com/docs/crashlytics/customize-crash-reports?platform=android), [Perf controls](https://firebase.google.com/docs/perf-mon/disable-sdk?platform=android). STOP — AWAIT OWNER REVIEW.
