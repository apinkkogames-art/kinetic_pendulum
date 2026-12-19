# Owner follow-up: no App Open self cooldown

15 November 2026, Asia/Jakarta. During active 08B-R2 work the owner explicitly clarified that App Open should recur whenever the app is genuinely re-entered with completed consent and a cached creative, with no App Open cooldown, and authorized uninstall/install if needed for verification.

This later scoped owner decision supersedes R1/R2 App Open-to-App Open waiting periods, including the incidental 90-second shared-clock and 15-second guard when the preceding fullscreen was itself App Open. Consecutive genuine eligible entries can show cached App Open immediately regardless of the prior App Open dismissal time. The lifecycle's 3-second stopped-Home transient-bounce filter identifies genuine entries; it is not a post-ad cooldown. Fresh task launches are genuine startup boundaries without that debounce.

The existing single-fullscreen lock, official consent/mandatory-form/first-use eligibility, SDK readiness/<4h age, no late Home overlay, protected activities and cross-format App Open/interstitial anti-sandwich protection remain. No artificial countdown/loading/network wait is introduced. A consent cache does not contain an SDK creative; process death loses an in-memory creative, and uninstall removes app consent/setup too. These cases cannot truthfully guarantee an impression. Official callback evidence, not readiness, remains required.

Targeted unit test explicitly permits a second App Open one deterministic test millisecond after dismissal while still blocking recording/export. Physical follow-up cases use actual SDK reloads and real elapsed time, no clock/history/creative injection. Earlier R2 physical evidence remains labelled by APK hash; privacy, music, camera and export source did not change in this follow-up.

Scope remains 08B-R2, owner acceptance PENDING. No 08C/release or Git operation is authorized.

Actual final-APK SDK callback proof: OWNER-NO-COOLDOWN-01/02/03 each SHOW=1, IMPRESSION=1, DISMISSED=1. Opening 02 SDK_SHOW occurred **14,888ms** after opening 01 SDK_DISMISSED; opening 03 SDK_SHOW occurred **75,724ms** after opening 02 SDK_DISMISSED. Both are under the former 90s gap, and the first is under the former 15s guard. Actual foreground-away duration in opening 03 was **5,263ms**. These are measured real device times, not injected clocks.
