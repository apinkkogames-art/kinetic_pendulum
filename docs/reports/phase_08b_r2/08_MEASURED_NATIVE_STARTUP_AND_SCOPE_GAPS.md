# Native startup observations and explicit incomplete gates

POCO 24069PC21G, API 36, serial df286ab3. A single pre-change R1 native am start -W cold launch measured TotalTime=510ms (initial preflight tool output). Final owner-follow-up APK real force-stop cold sample measured TotalTime=672ms, WaitTime=682ms. Each has n=1 and different surrounding SDK/network state; these are native first-display measurements, not a paired speedup benchmark or measured time to interactive Home.

Structured INTERACTIVE events measure entry-to-destination route commit. They do not measure completion of Home transition or first interactive presentation; no statistical TTI success is claimed. Cold final Home was observed for 12 real seconds after launch without a late App Open. Callback ledger proves actual shows separately.

Unpaired dumpsys gfxinfo observations (mixed UI/SDK/QA workload, not comparable performance conditions):

| Sample | Frames | Janky | Frame p95 |
|---|---:|---|---|
| R1_initial | 3 | 1 (33.33%) | 133ms |
| R2_before_owner_followup | 104 | 10 (9.62%) | 150ms |

These aggregates do not prove smoother navigation. Full paired TTI/pacing measurement remains NOT_TESTED. No renderer/display Hz or audio/export algorithm was changed. Real song playback, SDK native/interstitial/App Open callbacks and verified Hand AVC/AAC output ran. Owner speaker/headphone listening UAT remains pending; no audio quality certification or zero-distortion claim.

REQUIRED_COVERAGE_MATRIX.csv lists all 22 named requirements separately from the per-attempt physical ledger. NOT_TESTED marks incomplete variants even when related subcases passed. Earlier-candidate app lifecycle failure is marked FAIL_APP and tied to successful corrected runs; it is not excused as no-fill. Earlier incomplete QA dismissal/runner registration is BLOCKED_ENV. The official EEA rendered-toggle discrepancy is an unresolved external UI gate; the exact required-form helper API deviation is separately explicit in report 03.

The owner self-cooldown adjustment changed AdPolicy and its targeted JVM test. Subsequent owner-authorized native work additionally changed the listed UI/orchestrator files; report 10 covers that final scope. Privacy/recording algorithm source remains unchanged by the native follow-up. Owner-repeat SDK shows were 14.888s and 75.724s after the preceding App Open dismissal. General shared/cross-gap trace fields describe remaining protection for other fullscreen formats; policy OPPORTUNITY=NONE is authoritative for consecutive App Open, which has no self cooldown.

Delivered APK repeat: `AO-R2-05-DELIVERY-CURRENT` measured native COLD TotalTime=677ms, WaitTime=681ms and observed Home for12s without late App Open. This remains n=1 first-display evidence, not measured interactive TTI. `OWNER-DELIVERY-REENTRY-01` and `02` each have real SDK show/impression/dismiss on the identical delivered APK SHA; callback ledger preserves exact identity.
