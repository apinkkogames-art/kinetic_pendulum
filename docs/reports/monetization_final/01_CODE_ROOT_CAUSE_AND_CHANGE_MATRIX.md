# Root causes and scoped changes

15 November 2026. Implementation and release validation task; historical records stay immutable. Final objective results are in reports 02–07 and the integrity JSONs.

| Root cause in captured baseline | Change / evidence |
|---|---|
| `AdsOrchestrator.attach()` showed App Open on safe warm resume and counted warm entries | `AppEntryBoundary` now owns one irreversible process loading opportunity; lifecycle cannot prepare it again; attach never shows a warm ad |
| Startup checked once on first frame before async consent/init/load could resolve | Readiness is evaluated while real loading is active, after real UMP eligibility; local content completion closes immediately and discards late creatives |
| Recording family clock and App Open clock independently imposed 90 seconds | RECORDING ignores both and the ordinary session clock; only the universal 15-second SDK-impression floor remains |
| `begin/end` advanced timestamps even without an impression | SDK `impression()` alone advances impression histories, pacing and the 8/hour count; failure has an explicit one-second recovery floor |
| App Open request priority delayed Interstitial request | Per-format independent inventory; no App Open preload after the process window closes |
| Automatic recording used an action count that could require later work | A verified musical recording is its own natural completion; no invented manual Stop, no second-file entitlement |
| QA variants shared the installed owner app sandbox | Explicit opt-in `.monetizationqa`, testOnly/debug certificate, three official DEMO units, main Firebase client excluded in this sandbox; production identity preserved |
| Production units previously only checked for syntax/distinctness | Release guard also pins the exact owner App ID and format mapping; QA guard rejects production unit leakage |
| Face preset refresh captured the `HUB` receiver before suspended I/O, overwriting a new camera stage | Read presets first, then copy the latest state. Physical harness reproduced real camera readiness with stale HUB, prompting this bounded concurrency fix |

Hand/Face controller callsites remain after successful native mux verification, camera/audio stop and before `DESTINATION`. Added checks require real output bytes, valid duration and both audio/video samples, and log only metadata. No Room/composition migration, renderer, synthesis, assets, localization or export profile change.

Regression proof uses the original AdPolicy/AppEntryBoundary recovered from the historical 08C DELTA; SHA-256 matches the captured current baseline. In an isolated external Gradle fixture, six tests fail against that exact old policy (recording→recording and App Open→recording at 16/89s, failed show, warm opportunity); the same six pass against the new policy. These are logic tests, not SDK impressions. Main unit tests additionally exercise Hand/Face combinations, auto-stop, one-file dedup, consent, expiry, cap persistence, floor, failed recovery and no late replay.

Physical QA is explicitly split between real optical input and synthetic musical controls driving actual CameraX/AudioTrack/mux/official SDK. A genuine SDK impression from a fixture is reported as a genuine SDK impression; it does not certify optical recognition, result UI or owner acceptance.
