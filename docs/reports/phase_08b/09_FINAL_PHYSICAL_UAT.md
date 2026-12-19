# PHASE 08B — final physical UAT

14 November 2026, Asia/Jakarta. **PARTIAL · OWNER REVIEW / ACCEPTANCE PENDING.** The requested physical checks below passed. A positive App Open presentation after ≥30 minutes of genuine absence/loading and an expanded collapsible creative were not exercised. This report supersedes the earlier installation-blocked runtime status; it does not turn untested gates into PASS.

## Artifact and scope

Actual device: physical POCO **24069PC21G**, Android API36, USB serial **df286ab3**. Installed with `adb -s df286ab3 install -r -t` using the existing final **com.kineticmusic.pendulum** testOnly APK. Installation succeeded. Installed APK and delivered APK independently match SHA-256:

`99d270c5eebeb11f8e34179e76aba7b1d4a237da0ec63cfb71a795e96222dcab`

The application APK was **not rebuilt**. All originally delivered production source/build/resource hashes remain unchanged. The earlier191-JVM-test and0-error/109-warning lint evidence was reused, not rerun. Only the separate instrumentation APK was compiled to correct confirmed runner defects and complete these runtime observations. No production ad units, second application identity, Git mutation, data clear/uninstall, account change, production release or08C work.

## Executed physical results

| Check | Result | Actual evidence |
|---|---|---|
| Current non-required-region UMP refresh | PASS | Official SDK resolved eligible, privacy entry not required; GMA initialized once only after the flow resolved. |
| Genuine EEA required form | PASS | Real owner-message form rendered on the registered physical test device with official EEA debug parameters. Before the choice, eligibility false and GMA init/request counts0. |
| EEA Do not consent | PASS, manual owner choice | Official callback resolved; canRequestAds=true. Eligible test requests followed. This is **not** proof of PA/NPA/LTD serving. |
| EEA Consent | PASS, manual owner choice | Settings → Privacy & Data → official privacy options opened; owner chose Consent; callback resolved with canRequestAds=true, one GMA initialization, no duplicate initialization. |
| EEA Manage options | PASS, manual owner action | Actual Manage your data purpose/vendor detail screen inspected; Confirm choices closed it and the official SDK callback was recorded. |
| US privacy options / opt-out | PASS on real UI persistence | Official regulated-US-state test parameters; app Settings entry opened the real form. Owner selected Don't sell or share my data and Save and close. Reopening showed that radio choice still selected. SDK canRequestAds remained true. Numeric GPP opt-out fields were not exposed in the checked preferences; no server restriction/serving-mode claim is derived from that absence or from canRequestAds. |
| Privacy Policy link | PASS | Actual in-app button clicked; external browser displaying the supplied Blogspot policy URL observed. Previous independent HTTPS200 evidence retained. |
| Native in Songs | PASS | Real demo creative rendered after actual songs; Ad attribution visible; SDK load/render/impression callbacks. Google's native validator displayed **No implementation issues found**. |
| Normal interstitial natural break | PASS | Actual completed/saved Composer session; one SDK presentation, one true impression and dismissal; navigation continued. |
| Shared90s fullscreen guard on exports | PASS | After the interstitial ended, WAV/MP4 completions logged SKIP_SHARED_GAP, with0additional fullscreen impressions; both verified results were immediately available. |
| Editor / playback protection | PASS | Live Composer playback had0new ad requests and embeddedAllowed=false; real audio blocks rendered. |
| Hand camera / recording / cancel | PASS | Real CameraX PreviewView STREAMING; actual recording UI state;0new requests during camera/recording; cancel/exit removed the camera view. No raw camera captures or published recordings. |
| Face camera / recording / cancel | PASS | Same real streaming/recording/cancel/exit assertions and0new requests. No raw camera captures or synthetic gesture claims. |
| Save and export essentials | PASS | A real QA creation saved, completed-session transition exercised, and that known QA ID removed. WAV30s and MP415s actually rendered and verified on physical hardware. |
| App Open short resume | PASS, suppression case | App Open SDK object genuinely cached;1.2-second background/resume produced no fullscreen presentation/impression. No fake clock/loading or late Home ad. |

UMP debug geography was supplied **only by the test APK** on the actual SDK-emitted hashed test device. Its request-parameter decorator calls real requestConsentInfoUpdate; eligibility, required/privacy status and form handling still delegate to the app's real UMP driver. No simulated SDK results, forged IAB strings, forced PA/NPA/LTD extras, consent reset or production default-geography change. The decorator ends with the test process; the original app APK's geography remains NONE.

## Four separate ad gates

| Format | Original source/API | Actual SDK creative on POCO | Real owner-message UMP gate | Owner UX acceptance |
|---|---|---|---|---|
| Banner | Reused | PASS ordinary adaptive, genuine impression; isCollapsible=false | PASS in exercised flows | PENDING |
| Native Advanced | Reused | PASS visible creative/impression/SDK validator | PASS in exercised flows | PENDING |
| Interstitial | Reused | PASS NORMAL show/impression/dismiss; EXPORT shared-gap skip | PASS in exercised flows | PENDING |
| App Open | Reused | PASS actual cached object and short-resume suppression; positive long-absence show NOT RUN | PASS eligibility gate | PENDING |

The observed banner was ordinary adaptive (SDK isCollapsible=false); the fallback worked. Conditional collapsible request logic is unchanged, and no expanded creative was observed. No positive long-absence App Open, revenue, fill rate, actual LTD delivery or legal/Play compliance is claimed. **SERVING_MODE_UNVERIFIED** remains correct. Programmatic limited ads remains OWNER_DECISION_ON; ACCOUNT_SETTING_UNVERIFIED.

## Audio and real exports

| Physical probe | Blocks | Render p95 | Underruns / write errors |
|---|---:|---:|---:|
| Focused Composer playback |192|7.685260ms|0 /0|
| Independent bounded audio/export smoke |383|10.055469ms|0 /0|
| Actual ad/session/export flow |267|7.987969ms|0 /0|

Block budget10.666667ms. These are short, different-condition samples, not a matched performance-regression study. Some blocks exceeded budget in the latter probes; subjective speaker/headphone quality, full-volume distortion, optical latency, thermal and long-duration acceptance remain owner/later gates.

WAV30s: **1,440,000frames**. MP415s: **720×1280,30fps,450AVCvideo samples+AAC**, inspected duration15.0187s, video cadence error0; actual `c2.qti.avc.encoder` on POCO. The independent smoke and the logical ad-flow test together created4identified QA media outputs; all4were removed. The one known saved QA creation was removed. No arbitrary owner media/data cleanup. Camera tests recorded briefly then cancelled; they did not certify optical gesture accuracy or publish camera recordings.

## Focused runner corrections and remaining bounds

The first UI runner incorrectly requested AudioEngine diagnostics while playing. It now waits for real playback, pauses and waits for stopped state before reading diagnostics; the focused audio rerun passed. The camera start control is below the long Hand setup content, so its runner now scrolls to it rather than treating an offscreen control as a product defect. A disconnect corrupted the new runner file; it was restored and its camera-focused test compiled/executed successfully. All corrections are AndroidTest-only; no product defect requiring an application rebuild was confirmed.

POCO initially rejected injected input with SecurityException INJECT_EVENTS. No OS/security setting was changed by Codex. The owner performed the EEA/US choices manually. WebView virtual-control observation was unreliable, so final assertions use actual SDK dismissal callbacks plus inspected screenshots, rather than claiming automated taps succeeded. Earlier timeout/observer failures remain separate raw evidence and are not application failures or invented PASS results.

The existing deterministic frequency tests for NORMAL120s, separate EXPORT bucket, two meaningful actions and rolling8/hour cap were reused. This physical run verified a real impression count and shared-gap suppression; it did not generate8impressions, force time, or repeat the full suite. Offline/no-fill, exhaustive rotation/cached-revocation stress, full locale/TalkBack, all catalog combinations and long recordings were not repeated in this bounded final UAT.

Source changes:3modified AndroidTest files plus the new PhysicalAdFlowVerification runner. Minimal correction ZIP adds only those test sources, this report and a manifest. Raw logs/screenshots, APKs, owner configuration and user databases stay outside the ZIP under `handover/phase_08b/physical_uat/`. Original delivery ZIP/APK/integrity evidence is preserved. Adjacent PHYSICAL_UAT_INTEGRITY.json records hashes, CRC/path/membership checks and production-source protection.

Owner remaining review:

- [ ] Judge overall ad UX and audible playback quality on POCO.
- [ ] Accept the documented App Open long-absence and expanded-collapsible evidence limits, or request those specific additional scenarios.
- [ ] Return PASS/PARTIAL/FAIL for08B; runtime button presses are not automatic acceptance of the whole phase.

**STOP — AWAIT OWNER REVIEW.**
