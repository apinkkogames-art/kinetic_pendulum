# App Open ? final bounded startup and real SDK proof

Gate: PASS for the tested cold-process show/impression and warm suppression. The owner explicitly approved the maximum4s preparation window in ADR09; this supersedes the initial no-ad-wait restriction. Earlier no-wait results remain historical PARTIAL, not relabeled success.

On the bounded-startup QA APK SHA256 `a9e3db4ddcd6d4a89c252558a337714caa9a2496be2e9d17c9e257e5cf422fb2`, physical POCO24069PC21G/API36 produced:

| Genuine process PID | Official show | Official impression | Show minus process entry | Dismissal | Same-PID warm return |
|---|---:|---:|---:|---|---|
|12882|1|1|3,213ms|Official Continue to app|0 App Open events|
|14467|1|1|2,958ms|Official Continue to app|0 App Open events|

These are official `onAdShowedFullScreenContent` and `onAdImpression` callbacks, each tied to a unique process opportunity. The two processes have different PIDs. No production ad request/display/click occurred; test units are official Google DEMO. Actual callback ledgers, screenshots and hashes are in external `app_open_bounded/`. One close was automated; the second used the inspected official Continue to app control after its header finished loading, with no creative/Install click.

The process-owned opportunity begins once in PendulumApplication. Onboarding is restored from DataStore, the same bundled loading Lottie is decoded, and MainActivity's real first traversal remains required. The deadline is monotonic and counts the total preparation window from coordinator start; it is never restarted on Activity recreation or warm resume. There is no minimum dwell. Local content and consent/SDK/creative readiness may finish earlier; show immediately if safe. A show that begins before4s may complete normally, then Home releases after dismissal. The preparation timer does not auto-dismiss a valid fullscreen.

First-ever process is excluded, including after first-process onboarding/consent completion. Required UMP form, ineligible consent, unconfigured/failed SDK, failed load or background interruption closes the opportunity and continues. A creative arriving at/after the deadline is destroyed. No loading chance or App Open cache survives into interactive Home or warm return. Interstitial inventory remains independent. The later owner-requested loading bar adds a thin indeterminate magenta indicator and localized preparation label, with no fabricated percentage or additional dwell.

The original isolated fresh first-ever candidate showed zero App Open. The pre-window candidate also physically covered same-PID returns1/3/10/30/60/120seconds with zero App Open. These results retain their original APK hashes; after the startup-only change the owner requested no repeated broad QA, and only targeted App Open checks ran. Final loading-bar visual smoke is indexed separately. Unit tests cover first-ever, onboarding, timeout, exact deadline, immediate ready/no minimum, stale/closed window and recreation without budget reset.

Initial no-wait coordinator TTI was440?551ms. The approved new wait changes the cold-start latency intentionally and transparently. There is no fresh matched original-baseline comparison, no promised production fill and no claim that every device/region will show. Full EEA/US/revoke/offline/rotation/standby coverage remains explicitly identified in CSV. The physical POCO has4096-byte pages; no16KB runtime claim is made. OWNER UAT / external Play readiness remain separate from the demonstrated callbacks.
