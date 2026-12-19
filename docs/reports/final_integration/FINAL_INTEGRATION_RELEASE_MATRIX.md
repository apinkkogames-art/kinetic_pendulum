# FINAL INTEGRATION — PARTIAL · OWNER UAT PENDING

15 November 2026, Asia/Jakarta. `AAB_READY_FOR_OWNER_REVIEW`; `TECHNICAL_AAB_VALID=true`; `PLAY_UPLOAD_AUTHORIZED=false`; `READY_TO_PUBLISH=false`.

A fresh production release was compiled and upload-signed with the existing owner JKS. Application source/configuration changes: **0**. No production installation, launch, ad request/display/click, new device QA, account change, Play upload/publication or Git command. Device enumeration returned no attached devices. PHASE 08C physical evidence is reused only for unchanged paths, never labeled as a production-binary runtime test.

| Gate | Result | Actual proof / limitation |
|---|---|---|
| Production IDs | PASS static | Generated release BuildConfig plus actual AAB DEX callsite/register/mapping inspection; IDs below |
| Identity/manifest | PASS | com.kineticmusic.pendulum; code2/name0.1.0; min29/target36; debuggable=false/testOnly=false; correct App ID |
| Release mode | PASS build | :app:verifyReleaseMode; production (default); ADS_TEST_ENABLED=false, ADS_QA_DIAGNOSTICS=false, FIREBASE_CONFIGURED=true; GENERAL; UMP NONE/empty devices |
| Existing upload key | PASS | RSA4096/JKS/alias pendulum_upload, public PEM equals JKS certificate, pinned SHA256; no new key |
| AAB validity/signing | PASS | bundletool validate, CRC, jarsigner, all 638 payload entries verified against the pinned owner certificate |
| R8/resource shrinking | PASS build | Actual minify/shrink tasks, mapping/configuration/resources outputs; embedded AAB mapping equals local mapping |
| APK static comparison | PASS | Same DEX/native payload as AAB; upload certificate and apksigner/zipalign; never installed |
| JVM checks | PASS | 83 app release tests executed, 131 prior music results reused with unchanged source; 214 total passing cases; evidence_optional/build_task_results.json |
| Release lint | PASS | 0 errors, 0 fatal, 113 warnings; existing warnings remain |
| Native 16KB static | PASS | 20 actual AAB .so files, ELF PT_LOAD >=16384/congruence; PAGE_ALIGNMENT_16K; same libraries in zipaligned APK |
| Native 16KB runtime | NOT_TESTED | No connected device or readily available verified16KB environment; previous POCO4096 only; static does not prove startup/Hand/Face on16KB |
| UMP/GMA wiring | PASS static; historical runtime reused | requestConsentInfoUpdate, official forms/privacy options, live canRequestAds before SDK init and safe-surface loading; regional matrix incomplete |
| Firebase | PASS static | Existing real main-package JSON -> generated and compiled resources match; optional analytics/diagnostics defaultOFF; no new runtime events or console verification |
| Production ad QA | SKIPPED owner safety | Zero production QA requests/displays/clicks; no production app initialization |
| Physical POCO regression | REUSED 08C | Exact signed DEMO APK hash below; bounded core/camera/settings/App Open proof only; no fresh physical claim |
| EEA accept/reject/manage, US opt-out | NOT_TESTED final production | Existing08C gap preserved; no forced geography in production; additional runtime QA requires separate official-DEMO build |
| Offline/reconnect/restart/revoke/all placements | PARTIAL historical | Source guards inspected; complete optimized regional/all-placement matrix not executed |
| Store/UI/localization | REUSED/PARTIAL | No UI/resources changed; 676 keys x8 locales historical static coverage; professional proofreading/accessibility/all360/393/font1.0/1.3 remain incomplete |
| Public Privacy Policy | PASS HTTP | HTTP200; reachability alone does not certify legal/content/Data Safety compliance |
| app-ads.txt | OWNER_ACTION | Blogger root /app-ads.txt returned404; actual Play developer-website domain and AdMob crawler status unavailable |
| App/unit association, published EEA/US messages | OWNER_CONSOLE_VERIFY | IDs supplied by owner; no authenticated AdMob Console access; format/build checks do not prove account mapping |
| AdMob readiness/policy/store link/full serving | OWNER_CONSOLE_VERIFY | No account or serving approval inferred |
| VersionCode / Play signing/listing/forms | OWNER_CONSOLE_VERIFY | Kept baseline code2; actual highest code/tracks unknown. Before any future upload verify uniqueness; rebuild higher if required |
| Two encrypted/offline upload-key backups | OWNER_ACTION | Not confirmed; no key/credentials/config copied into DELTA |
| Owner acceptance | PENDING | Technical success is separate from owner UAT/release approval |

## Active units and preserved placements

App ID in manifest **and** SDK initialization: `ca-app-pub-2977279147214946~9380267110`.

| Format | Active unit | Existing runtime path and placement |
|---|---|---|
| App Open | ca-app-pub-2977279147214946/4369668921 | GoogleFullscreenLoader -> AppOpenAd; entry2+ and safe foreground/loading re-entry; no late callback display |
| Native | ca-app-pub-2977279147214946/9127171584 | NativeAdSlot -> NativeAdRequest/NativeAdLoader; labeled Home/Songs/Templates/Creations/Face catalog/recording lists/approved Hand browse |
| Interstitial | ca-app-pub-2977279147214946/1142684447 | GoogleFullscreenLoader -> InterstitialAd; natural completed sessions/Hand/Face/verified recording/export only when guards allow |

No Banner/rewarded/IAP introduced. Existing caps (8 interstitial impressions/hour),90s family guards,15s cross-format guard, privacy revocation/cache destruction, audio/editor/camera/recording/export protections retained. GENERAL audience uses UNSPECIFIED age treatment, not age verification. App-configured UMP geography is NONE, UMP test-device list empty; no owner/POCO GMA test-device hashes are configured. The pinned vendor RequestConfiguration.Builder automatically includes its standard emulator identifier; this was confirmed in the1.6.0 AAR bytecode and explains its inlining into DEX. It is preserved vendor behavior, not an owner-registered test device or a permission to run production QA. [Google documents automatic emulator test-device treatment](https://developers.google.com/admob/android/next-gen/test-ads). See evidence_optional/production_runtime_path_review.json and production_dex_extended_callsites.json for actual optimized callsites.

Gradle completed successfully in4m12s (82 actionable tasks:37 executed/45 up-to-date). Windows PowerShell5 stderr redirection raised RemoteException after the build; the completed-build excerpt from this exact single-use Gradle daemon recovers the successful result. Artifacts were copied from the new build outputs after this was established, then independently validated. No password re-entry, redundant build or binary patch occurred. Original client per-task lines are unavailable; fresh R8/shrink/test/lint outputs and daemon success are the retained execution evidence. The local helper's logging was corrected and syntax-checked for future use without rerunning this production build. A daemon-registry shutdown-hook warning occurred after successful build completion; it did not alter verified artifacts.

Jarsigner reports expected self-signed/no trusted chain/no timestamp and JarInputStream entry-ordering notices. These are disclosed rather than treated as trust-chain approval; independent verifying JarFile reads every638 payload entry and checks its signature against the expected upload certificate.

## Exact artifacts and reused evidence

- AAB: `D:\PROJECT\KINETIC_PENDULUM\handover\final_integration\Kinetic_Music_Pendulum_PRODUCTION_UPLOAD_SIGNED_OWNER_REVIEW.aab` | 56034414 bytes | SHA256 `245043da86b79c0d2f2e6f13e439c93f59dc18e660d46006072fedf9cc59e8a2`.
- Optional APK for static inspection only: `D:\PROJECT\KINETIC_PENDULUM\handover\final_integration\Kinetic_Music_Pendulum_PRODUCTION_UPLOAD_SIGNED_OWNER_REVIEW.apk` | 93948916 bytes | SHA256 `f6bc4545ad3de328d54e3edc8d04514c9bf3bcf7c776427c79539cb04a382138`. Do not install/launch for developer QA.
- Certificate SHA256: `0E:90:42:4C:7C:9B:D4:45:48:EF:35:B8:1A:31:43:F5:FE:CB:8A:B6:D4:B9:D8:8E:66:27:EE:2C:1C:C9:55:62`. This is the upload certificate, not a claim about the future Google-managed distribution certificate.
- Historical DEMO AAB SHA256 `8cf0ec9ed198c8ee244e4f74e08c1b26ccf033acd7187b8eec99c8315216d760`; DEMO APK `d569de7d7c1c204a7bdf8dd5dcd1cac393467532ca646d8cc6e0845399168c3b`. Neither file was relabeled, altered or used as production.
- Historical physical POCO24069PC21G/API36 evidence: `docs/reports/phase_08c/05_POCO_OPTIMIZED_QA_MATRIX.csv`; `handover/phase_08c/evidence_optional/final_signed_core/core_result.json`, `final_signed_core/media_validation.json`, `final_signed_camera/camera_result.json`, `final_signed_settings/settings_result.json`, `app_open_upload_signed/results.json`, `final_signed_standby_result.json`, `final_signed_runtime_callbacks.txt`.
- Reused bounded results: Play/Pause/Save/Reopen; WAV30s PCM16/stereo48kHz/no clipped samples; MP415s720x1280/30fps/450frames/AAC; Hand/Face model readiness; optional collection defaultOFF; demo Home Native/App Open callbacks. No full optical performance, long recordings/exports, listening acceptance, all locales or full consent matrix inferred.

New evidence: `handover/final_integration/evidence_optional/` and its EVIDENCE_INDEX.json; no screenshots/media/database/keystore/config included in DELTA. Baseline protection: all 565 captured files hash-match, no deletions; device/user data untouched. Native 16KB runtime, full consent/localization matrix and Console checks remain release-review risks, not compilation failures. APK splits from bundletool were not generated; equivalent production APK DEX/native payload, ZIP alignment and all AAB native headers were verified.

Official distinctions used for inspection: [UMP gating](https://developers.google.com/admob/android/next-gen/privacy), [Android16KB static/runtime](https://developer.android.com/guide/practices/page-sizes), [AdMob app-ads.txt/readiness](https://support.google.com/admob/answer/14538460). Public policy HTTP result is local evidence, not inferred from search. No authenticated Play/AdMob connector was available.

STOP — AWAIT OWNER REVIEW. No upload/publish permission or next-phase authorization.
