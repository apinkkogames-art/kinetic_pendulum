# UMP lifecycle and privacy matrix — 08A

**PARTIAL · OWNER UAT PENDING**. Official SDK integration is executed; owner-message required-form coverage is configuration-dependent.

`privacy/ConsentCoordinator.kt` is a main-thread observable state machine. `UmpConsentDriver.kt` is the only real UMP adapter. It retains an Activity weakly, rechecks foreground/critical-UI eligibility, and never persists an imitation consent truth. Each process starts one info update after reaching a safe Home/Settings surface; explicit Settings retry is bounded to one outstanding request. A 15-second update timeout permits a recoverable error without blocking app startup. UMP's current `canRequestAds()` is checked after invoking update and after form/options callbacks. Previous valid SDK state can survive an offline/error result. A grant does not enable Firebase collection or bypass the GMA initialization-policy hold.

Forms are deferred during editor/audio/camera/exports, background, permission/SAF workflows and app dialogs; Settings language selection also suppresses automatic presentation. No custom consent dialog, stored-grant shortcut, geography guess, SDK reset or account credential was added.

## Scoped API decision ADR 08A-03

The normal `loadAndShowConsentFormIfRequired` helper loads and shows asynchronously. A user can enter a camera/editor or rotate while its load is pending. The adapter uses the same **official UMP ConsentForm APIs**, first checks SDK `ConsentStatus.REQUIRED`, then loads with `loadConsentForm` and rechecks the current Activity/safe state immediately before `ConsentForm.show`. Deferred callbacks remain pending until safe again. This deliberate split prevents a delayed form over active music. `showPrivacyOptionsForm` remains the official Settings action when UMP reports REQUIRED. There is no imitation form.

| Case | Implemented / evidence | Coverage |
|---|---|---|
| First/subsequent process | New coordinator updates once; repeats/rotation do not duplicate | JVM + real SDK update count |
| Prior valid grant + offline/error | Current UMP eligibility survives a recoverable update error | JVM fake; network-off real-device test not run |
| No reply / timeout | Caller remains usable; adapter bounds update to 15s | JVM no-reply + source timeout; no real network shaping |
| Duplicates/stale callbacks | Per-request generation and delivery guards | JVM |
| REQUIRED/NOT_REQUIRED | Official SDK requirement; options only when required | Both JVM; real sample observed without visible form |
| Active camera/editor/dialog/SAF | Main/UI safety gates; load completion rechecks host | JVM deferred form; native privacy navigation |
| Background/recreation | Weak host detach, safe-resume drain, no per-Activity update state | JVM races; native lifecycle smoke; comprehensive rotation/optical UAT deferred |
| Revoke/options | Official options form, state/eligibility refreshed | JVM; actual REQUIRED form blocked by owner account/message setup |
| No config / release | Empty release App ID keeps launch consent update disabled | Source/build guard; release execution not run |

The sample AdMob App ID produced real SDK eligibility in the emulator. This is **not** proof that the owner's AdMob privacy message is configured. The final native evidence records UMP status code, update count, no-op form checks separately from actual form show calls, and GMA disabled state. No test geography or reset was used. The actual SDK logged a hashed emulator test-device ID, but it was not hardcoded, exported as telemetry or used to fabricate EEA coverage.

Remaining gate: owner-selected AdMob account/message and a deliberate debug-only configured test must exercise required-form display, options reopen, dismiss/error, real process restoration and constrained-network behavior. See Indonesian guide 06. Local consent diagnostics are debug-only; they are never Analytics events.
