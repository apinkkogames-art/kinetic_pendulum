# PHASE 08C checkpoint — owner requested pause

Date: 15 November 2026 (Asia/Jakarta). Owner: `checkpoint dulu codex saya limit`.

**PAUSED AT OWNER REQUEST. Implementation is incomplete. Overall PARTIAL; OWNER UAT PENDING. Do not claim 08C TECHNICAL PASS or Google Play readiness.**

## Authorization and baseline

Owner explicitly invoked `C:\Users\apinkkoo\Downloads\CODEX_PHASE_08C_R8_RELEASE_HARDENING_UPLOAD_KEYSTORE_OWNER_AUTHORIZED_FINAL.md`. Continue that bounded 08C task when owner resumes. Do not ask to reauthorize implementation because of obsolete 00C/08B locks. Do not start Final Integration, upload, enable live ads, change accounts, or perform Git mutations. No delegated agents were used.

Workspace: `D:\PROJECT\KINETIC_PENDULUM`. NO_GIT_REPO; no init/commit/push/reset/clean. Current accepted source baseline was inspected in place, including 08B-R2 native/cooldown ADRs. Protected authority/reference evidence was not rewritten. Baseline nonsecret file hashes: `handover/phase_08c/evidence_optional/baseline.json` (2933 files). Initial device inspection found **no installed main product package**, only older instrumentation packages. No app uninstall/data clear occurred in this session. External media and other applications were not modified.

## Implemented source so far

- `app/build.gradle.kts`: actual release R8 and resource shrinking, optimize rules, main package retained, versionCode 2/versionName 0.1.0, minSdk29/targetSdk36. Production is default and fails closed without three distinct real owner production units and transient upload credentials. Explicit `-PkineticReleaseMode=qa` uses only official demo units with real owner App ID. Firebase local main-package client validation/plugins now apply to actual release. Crashlytics mapping uploads disabled; mapping stays local.
- `app/proguard-rules.pro`: line/source attributes only. Vendor consumer rules retained; no blanket application keep rules or missing-class suppression added.
- Ad loaders use compile-time per-format BuildConfig IDs; `AdsOrchestrator.configured` no longer requires DEBUG. Existing UMP, cadence, cooldowns, native layout and protection orchestration retained. QA-only sanitized callback diagnostics can operate in optimized release; production diagnostics disabled.
- Release label uses normal branding. Settings replaces disabled Store/Terms placeholders with working developer contact. Eight localized contact labels added. Eight onboarding sharing descriptions corrected to existing WAV/MP4 behavior. Static resource coverage currently has no missing keys or format signature differences across the eight locales. Native proofreading remains pending.
- Existing source-contract tests adapted to authorized release-mode protections. New framework-only `OptimizedUiVerification.java` and instrumentation manifest entry permit black-box optimized UI testing without linking obfuscated app/Kotlin names.
- Secure local owner helper: `scripts/phase_08c/Owner-Secure-Upload.ps1`. Never request passwords in chat. It creates one RSA4096/JKS upload key only if absent, secures new directory ACL, uses concealed local keytool entry, lists public metadata, exports public PEM without overwriting, and optionally builds signed DEMO QA with transient env credentials and cleanup.
- `prepareOptimizedQaApk` is an **explicit install-only QA exception**, signing a separate optimized APK using the pre-existing development key. It does not set release signingConfig to debug and must not be mistaken for upload-key signing. It rejects production mode and rejects use when upload credentials are available.

## Executed validation

- Initial optimized assembleRelease/bundleRelease: BUILD SUCCESSFUL, 2m35s.
- Full validation log `evidence_optional/final_validation.log`: assemble release/AAB/debug/androidTest, app debug/release JVM tests, music tests, lint release/debug; BUILD SUCCESSFUL, 5m53s. PowerShell sometimes returned a nonzero wrapper exit for native stderr warnings despite actual Gradle BUILD SUCCESSFUL; inspect log and task outcomes, do not invent failure/pass from wrapper alone.
- Repackaged after final onboarding/resources and explicit QA signer changes: `final_packaging.log`, BUILD SUCCESSFUL, 2m26s. Product artifacts below match this packaging. Later rebuilds affected **test harness only**.
- App JVM tests: 82 debug + 82 release, zero failures/errors. Music: 131 tests, zero failures/errors; explicitly rerun through `:music:test --rerun-tasks` (`music_final_tests.log`, BUILD SUCCESSFUL 1m17s). 213 unique tests, app suite also checked under release configuration.
- Lint debug/release: 0 errors/fatal, 113 warnings at full validation. Preserve warnings/limits; no dependency upgrade performed.
- Actual R8 mapping/configuration/seeds/usage/resources outputs exist under `app/build/outputs/mapping/release/`; mapping about 100MB stays outside DELTA. Shrinker/optimized resource tasks executed (`convertShrunkResourcesToBinaryRelease`, `optimizeReleaseResources`); `resources.txt` includes reachability/removal evidence.
- `inspect_artifacts.py`: actual AAB manifest main package, min29/target36, debuggable=false/testOnly=false; generated release Firebase options present; bundletool validate succeeded; bundle config PAGE_ALIGNMENT_16K; final APK zipalign -c -P16 -v4 succeeded. AAB is **unsigned**, regardless of task name `signReleaseBundle`.
- `verify_native.py`: all 20 packaged native libraries pass ELF LOAD alignment, RELRO suffix/padding safety assessment, and ZIP offsets. No dependency change needed. POCO page size=4096. **16KB_RUNTIME_NOT_TESTED**; no installed 16KB emulator image observed. Static checks are not runtime proof.
- Expected negative production preflight: `:app:verifyReleaseMode` without QA mode fails with `PRODUCTION_BLOCKED: three owner production ad units are required` (`production_gate_negative.log`).
- Public privacy URL returned HTTP200 with branding/contact markers (`privacy_http.json`); browser navigation and full legal review not yet completed.

## Device attempts and current unresolved harness state

Physical POCO model24069PC21G, serial df286ab3, API36. No emulator substituted. First install failed USER_RESTRICTED. Owner said no dialog appeared; one retry succeeded (`install_retry.txt`), no security setting changed. Main optimized QA APK and `com.kineticmusic.pendulum.test` runner installed. Older test packages were left alone.

Direct native app launch succeeded (cold samples 242ms and196ms ActivityManager TotalTime, **not first-interactive timing or statistical performance proof**). Scoped `direct_launch_log.txt` shows real UMP resolved/canRequestAds=true. No forced EEA geography, consent writes/resets or production units were used.

Initial Kotlin runner crashed at instrumentation initialization (`NoClassDefFoundError kotlin.jvm.functions.Function0`) because it was compiled against unobfuscated debug classes; this was a **harness/target mismatch**. Framework-only Java replacement avoids adding keep rules to production. Obsolete Kotlin source was removed (it was new in this phase, not a baseline deletion).

Early Java attempts failed `Navigate songs` while onboarding remained active. Manual **stable-screen** Skip tap subsequently reached Home. Do not infer an app regression from timing/navigation assertions. `smoke_framework_instrumentation.txt` / `smoke_accessibility_instrumentation.txt` preserve these attempts.

Latest `smoke_onboarded_instrumentation.txt` reached Songs, Templates, My creations and Settings; native attribution visible in both Songs and Templates. Composer Play/Pause and Save actions were attempted, then runner failed **`Leave saved editor`**. This is unresolved: inspect actual current window/ad callback/Save state before changing product code. No claim of completed save/reopen, WAV30 or MP415 smoke. Those export steps were not reached. `ui_attempt3/` contains reached-screen evidence, but stale `smoke_failure.*` may remain from an earlier attempt because capture skips non-target windows; never treat them as the latest failure window. Possible QA creation titles start `08C_QA_`; do not delete arbitrary entries.

Actual SDK show/impression/callback ledger and scoped logs for latest completed runner still need collection. Do not simply claim native impressions from attribution screenshots. No exhaustive App Open/interstitial/Hand/Face/recording/permission/privacy regression proof yet. No owner listening UAT. No locales/layout modes executed yet. Java runner includes `locales` (real Settings chooser; restores original app locale) and `layouts` (activity-local overrides 360/393dp x font1.0/1.3; no global OS changes). These modes remain unverified.

## Keystore state at checkpoint

At preflight the preferred key did not exist. After providing the local helper command to owner, read-only checkpoint inspection now detects `D:\SECURE_ANDROID_KEYS\KINETIC_PENDULUM\kinetic_pendulum_upload.jks` (nonzero) and the corresponding public PEM. **FILE_PRESENT_NOT_VERIFIED**: do not overwrite, rotate or create another key. This session has not observed successful interactive alias/entry/algorithm verification or upload signing. Inspect only the PEM public certificate without passwords when resuming, then complete secure local JKS verification/signing. Owner secure credential input is still required for signing. Never copy private JKS into workspace, DELTA, reports or chat. Backup status OWNER_ACTION_PENDING. The development certificate below is not this upload key.

## Existing artifacts (outside any DELTA)

All paths below are relative to workspace `handover/phase_08c/`:

| File | Bytes | SHA-256 | Status |
|---|---:|---|---|
| Kinetic_Music_Pendulum_08C_NOT_UPLOAD_DEMO_QA_DEBUG_CERT.apk | 93923391 | 9c3b51a9374ded1c2a7f34a7100a5e6e1d86bf78831bbd7649ffd159280505a3 | Installed optimized demo; existing debug cert; NOT_UPLOAD |
| Kinetic_Music_Pendulum_08C_UNSIGNED_NOT_UPLOAD_DEMO.aab | 55911821 | 3f5e62ee7029c9313a9e5bfa1fb5ad6fd841ede877b29f10d827fc90f2e0abca | Unsigned demo; NOT_UPLOAD |
| Kinetic_Music_Pendulum_08C_debug_testOnly.apk | 147399817 | a7e8a630c68418d2ee39a257f4f2af778a689cc9d76ba1ce795256ad716e16a3 | Debug build only; not installed as optimized proof |

Install-only QA certificate SHA256: `3fccc7d6cdf548cb3338f66d8b637438da565cb9e256fd002be91e9c61af3ba7`, CN=Android Debug, RSA2048, APK v3 verified. This is explicitly **not** the requested RSA4096 upload certificate. `qa_signature.txt` contains public verification only.

## Resume order / remaining delivery

1. Re-read this checkpoint, root AGENTS, invoked owner prompt, current source and actual key metadata. Existing owner authorization remains scoped to08C. Do not rerun `scripts/phase_08c/configure_release.py`: it is a **one-time baseline migration script**, non-idempotent, not a build step. Remove this newly-created migration helper from final deliverables or replace with a safe explanation.
2. Resolve the Java harness latest Save/navigation/window state; collect real scoped callback evidence on the exact APK hash. Do not alter product behavior to make a harness pass. Complete optimized smoke including Room save/reopen, WAV30, MP415, camera/MediaPipe initialization, ad protections, Settings/privacy. Record precise skipped/blocked cases. Physical user interaction may be required for optical input.
3. Execute localization/layout samples and review actual screenshots. Static `04_LOCALIZATION_SETTINGS_BRANDING_AUDIT.csv` exists; its UI status is placeholder `SEE_POCO_MATRIX`, requiring honest final updates. Proofreading remains owner pending.
4. Verify existing upload key/public certificate using safe local owner entry; never overwrite. Build/sign only if concealed local credentials available. Otherwise report signing BLOCKED precisely; unsigned AAB already exists. No production IDs need be requested for this phase.
5. Complete required reports01/02/03/05/06/07, scoped authorization ADR, Indonesian owner UAT, evidence index, changed/new/deleted manifest, **one lean DELTA ZIP** and separate DELIVERY_INTEGRITY.json. **These final deliverables are not yet produced.** Include only changed/new nonsecret source/reports/scripts. Exclude .jks/.pem/private Google config/APK/AAB/raw evidence/mapping/caches/builds. Verify all baseline protected hashes; snapshot exists.
6. Final categorical technical gates PASS/BLOCKED/NOT_TESTED and overall PASS/PARTIAL/FAIL; owner gate stays PENDING. STOP at owner08C review, no successor phase.

Scripts currently available: `audit_resources.py`, `inspect_artifacts.py`, `verify_native.py`, `Owner-Secure-Upload.ps1`, plus the one-time migration helper described above. Bundletool1.18.3 official JAR downloaded into `evidence_optional/` only; not DELTA. No new runtime/build dependencies or SDK/JDK/Gradle upgrades.

At checkpoint, no phase build/test/install work is intentionally left running. Existing unrelated Java processes were not stopped. This is a resumable checkpoint, **not a completed phase handover**.
