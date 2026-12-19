# PHASE 08B — consent and serving-policy evidence

**PARTIAL · owner Console publication VERIFIED BY OWNER; runtime UMP verification BLOCKED by physical installation.** The owner supplied the App ID, European/US publication and privacy-options configuration, live policy URL, and GENERAL declaration. SDK age-restricted treatment is UNSPECIFIED; users are not assumed age-verified. Excluded `local.properties` feeds both manifest metadata and InitializationConfig; Firebase google_app_id is not substituted. No owner credential/JSON is packaged. Release remains disabled and packaging blocked.

`ConsentCoordinator` remains the sole official UMP flow owner: refresh each process launch, foreground-safe required form, privacy-options entry point when required. `AdConsentGate` requires a called update, resolved/nonpending flow and SDK eligibility. GMA initialization itself is gated because it can preload, runs on IO and receives audience request configuration in InitializationConfig before initialization. No custom preloader is used. Both UMP and current SDK eligibility are rechecked before app loads/shows. App functionality remains available on failures.

No guessed PA/NPA/LTD category, TC strings, purpose consents, US opt-out strings, region heuristics, NPA extras, cookie-consent override or production reset. Refusal with SDK eligibility true may request eligible demo inventory; refusal with eligibility false permits no initialize/load/show. No test in this phase establishes actual LTD serving.

| Observation / choice | Application behavior | Deterministic evidence | Real owner-message evidence |
|---|---|---|---|
| Before update / unknown | No initialize/request/show | PASS | Native runner checks counts |
| Required form pending | Suppress all formats | PASS | Actual form not demonstrated |
| Accept | Only SDK eligibility controls requests | PASS via eligibility true | BLOCKED / not demonstrated |
| Manage | Official form; generation changes, invalidate owned cache | PASS | BLOCKED / not demonstrated |
| Refuse + canRequestAds true | May request subject to audience/state/pacing; serving mode unknown | PASS | BLOCKED / not demonstrated |
| Refuse + canRequestAds false | Zero initialization/request/show; app still usable | PASS | BLOCKED / not demonstrated |
| US state opt-out | Official configured UMP flow; no EEA heuristic | Eligibility adapter tested | BLOCKED / not demonstrated |
| No-consent-required | Use actual SDK result, never invent consent | Gate tested | Native observation in report 04; not proof of other regions |
| Prior valid eligibility / refresh error | Current SDK eligibility remains authoritative after refresh outcome | PASS | Actual prior grant not established |
| Privacy options / revoke | Invalidate embedded/fullscreen caches and reject stale callback generations | PASS policy; source inspected | Actual options not demonstrated |
| No fill / offline / SDK error | Continue result/navigation immediately; no deferred show | PASS policy | No-fill is not automatically a policy failure |
| First launch | No App Open | PASS | Native launch executed separately |
| Background / resume | No display outside stable foreground; no late Home ad | PASS policy | Native scope in report 04 |

Official QA inputs: `-PkineticUmpGeography=EEA|US|OTHER` and `-PkineticUmpTestDevices=HASH[,HASH]`, using the actual hash emitted by UMP on the test phone. They compile only into test-ad builds, use ConsentDebugSettings and never reset consent. Default is NONE; forced geography/test hashes are absent from the delivered APK. The test-only UmpRuntimeVerification runner opens actual settings/options and clicks only requested official Accept/Refuse controls. It does not fabricate SDK results. These scenarios compiled but could not execute on POCO because installation was refused. No test hash was guessed or production decision overwritten.

Before publication was owner-confirmed, the earlier emulator SDK returned publisher misconfiguration/no forms for this App ID while canRequestAds was true. Initialization stayed zero then because audience was UNKNOWN. This is dated earlier evidence, not a claim that the newly published messages are still missing. The owner update closes the Console prerequisite; runtime propagation/form behavior remains untested. The policy URL independently returned HTTPS200 (91,333 response bytes, developer/contact present); opening it through the new in-app button remains physical-UAT pending.

**OWNER_DECISION_ON; ACCOUNT_SETTING_UNVERIFIED.** Programmatic limited ads ON is already the owner's decision. No AdMob web console was accessed or changed; no screenshot proving the account toggle was supplied. It is an account-wide setting. Google documents invalid-traffic-only cookies/local storage in this context; truthful privacy disclosures, CMP vendor/purpose transparency and applicable permissions remain necessary. LTD eligibility, inventory and fill are not guaranteed. No source-code flag impersonates the console toggle.

Primary references checked 2026-11-14: [UMP Next-Gen](https://developers.google.com/admob/android/next-gen/privacy), [initialization](https://developers.google.com/admob/android/next-gen/quick-start), [targeting before initialization](https://developers.google.com/admob/android/next-gen/targeting), [Limited ads](https://support.google.com/admob/answer/10105530), [European message setup](https://support.google.com/admob/answer/10113207), [CMP requirements](https://support.google.com/admob/answer/13554116). These are engineering references, not legal acceptance.
