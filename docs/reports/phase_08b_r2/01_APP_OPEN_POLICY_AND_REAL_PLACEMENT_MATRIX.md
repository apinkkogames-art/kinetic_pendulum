# PHASE 08B-R2 — App Open policy and physical placements

**PARTIAL_WITH_EXPLICIT_BLOCKERS · OWNER UAT PENDING.** Every eligible opening is evaluated. Every opening showing an impression is a different, unsupported claim. Google fill/revenue is never guaranteed.

| Trigger | Exact implemented boundary |
|---|---|
| Retained-process task startup | One check on genuine startup first traversal, before destination handover; cache must already be ready. |
| Process-death cold startup | Invoke official UMP update first; previous SDK eligibility may be used after that invocation. Initialize/load as safe startup permits. First traversal/cache miss continues immediately; no load callback shows later on Home. |
| Ordinary foreground | User-leave hint + actual onStop, previously safe idle Home, >=3 real seconds stopped, one synchronous evaluation at onResume before current-entry interaction. No new loading UI/timer. |
| Permission/privacy/browser/ad/configuration/music/camera/export return | No qualifying safe stopped-Home event. Pause alone is not re-entry. Settings remains protected. |
| First use | First-ever/unenaged users excluded; third genuine entry AND prior real completed work required for both startup and foreground. Bounce/recreation do not advance entries. |

30-minute gating is removed. The 3-second lifecycle debounce rejects 1–2s task bouncing; latest owner follow-up removes ALL App Open-to-App Open cooldown (including the former 90s/15s self-gap). Cross-format App Open/interstitial protection still enforces 90s and one fullscreen lock; independent recording/session families retain their 15s cross guard. See ADR 07. Expiry remains strictly <4h. A miss consumes that opportunity; a later entry can retry. One pending request per fullscreen format prevents route-change races. Consumed App Open is preloaded again after dismissal when safe/eligible.

Real complete App Open show/impression/dismiss attempts: AO-R2-02-VERIFIED, AO-R2-04-GENUINE-FINAL, OWNER-DELIVERY-REENTRY-01, OWNER-DELIVERY-REENTRY-02, OWNER-NO-COOLDOWN-01, OWNER-NO-COOLDOWN-02, OWNER-NO-COOLDOWN-03. Exact callback counts, route, timestamps, APK SHA and candidate/final distinction are in CALLBACK_LEDGER.csv and PHYSICAL_SCENARIO_MATRIX.csv. Earlier candidate `AO-R2-02-POSITIVE` had a real impression but no dismiss callback before its QA runner ended; it is explicitly NOT PASS_DISPLAY. QA was reset using owner-authorized app-only data clear, not a forged clock/history/cache.

AO-R2-03 short task reopening is exercised by retained-task attempts; actual ordinary background gap is reported from the structured trace's away_ms. Actual callbacks, not readiness/native impressions, decide App Open proof. No production ad unit, BannerAd, second orchestrator or ad-only startup Activity was added. Owner additionally authorized Hand hub native and every-four-item Templates/Songs native; ADR 09 and report 10 record the final 160dp standalone design.

Unobserved real 4h expiry/no-fill/show-failure variants remain conditional; deterministic policy coverage is separate from physical proof. Cold-start positive is network/server dependent and is not promised.
