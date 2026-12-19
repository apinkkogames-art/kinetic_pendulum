# Native QA matrix — PARTIAL · OWNER UAT PENDING

All executed device checks: physical POCO 24069PC21G, API36,4096-byte pages. Emulator QA not run per owner steering. PASS labels describe the bounded executed assertion only.

| Scenario | Status | Evidence / limits |
|---|---|---|
|Cold start / first-run | PASS/PARTIAL | Native launch/onboarding observed; identity runner completed onboarding; App Open first-launch skip logged. Full manual onboarding UAT pending.|
|New identity / Firebase / provider | PASS | IdentityMigrationVerification on physical POCO: exact package/project/app ID, defaultOFF, provider read, save/reopen/rename/delete.|
|Composer Play/Pause + save/reopen | PASS | OptimizedUiVerification core UI assertions, exact debug APK hash recorded.|
|WAV30 / MP415 | PASS | Core UI plus PrivacyRegression: WAV1,440,000 frames; MP4720x1280/30fps/450frames AVC+AAC48kHz stereo; only two regression QA exports removed.|
|Hand first/second + Face first/second recordings | PASS PIPELINE / PARTIAL OPTICAL | Real CameraX/models/mux outputs; synthetic control/observation input, not proof of optical gesture recognition. All outputs verified.|
|Camera permission grant | PASS | New app camera permission granted by QA and real models/capture ran. Other apps untouched.|
|Camera permission deny/revoke UI | SKIP | Not executed; report as separate owner UAT gap.|
|App Open cold / warm | PASS BOUNDED | Official demo SDK cold impression; same-PID warm SKIP_WARM_PROCESS, zero App Open impressions.|
|Interstitial completion /15s /8hr | PARTIAL | Recording opportunities logged CLOCK skip; actual interstitial show/impression not proven. Policy15s/cap tests executed; no journal reset.|
|Native Home | PASS | Request/load/render and official SDK impression callback. Lists beyond observed slots not all executed.|
|UMP EEA reject / consent / privacy options | PASS BOUNDED | Official device/geography QA; visible Google form and both choices; options reopened via Settings; no reset.|
|UMP US / all regions / revoke matrix | SKIP/PARTIAL | US not forced; EEA choices/options covered. No blanket regional compliance claim.|
|Physical network-off/reconnect | SKIP | No global network setting mutation; offline source guards/deterministic unit tests inspected/executed, not a substitute for device offline run.|
|Policy click / About / mailto | PASS | Exact intent data, Chrome destination, visible About identity; mail intercepted to prevent sending.|
|8 locales | PASS SWITCHING | Actual en/de/fr/es/pt-BR/ja/ko/zh-Hant switches executed; full translation proofreading pending.|
|360/393dp font1.0/1.3 | PASS BOUNDED | Actual activity configurations and Settings UI assertions/screenshots. All-screen accessibility proofing pending.|
|FPS/audio | PASS BOUNDED | 8s physical sample480 GL callbacks /59.9609fps; p95 interval22.0265ms;9/479 intervals>1.5period; no presentedFPS claim; underrunDelta0/writeErrors0; listening pending.|
|Native16KB | PASS STATIC / SKIP RUNTIME | 20 .so ELF alignment checked, bundle PAGE_ALIGNMENT_16K, APK zipalign-P16; physical page size4096, no16KB runtime claim.|
|JVM tests | PASS | 96 app tests per debug/firebaseQa/release +131 music =419 invocations /227 unique cases, no failures/errors/skips.|
|Lint/build | PASS prior completed build | debug/release lint0 errors,113 warnings each; R8/shrink/bundle successful. Latest owner signing guard intentionally blocks absent owner credentials.|
|Crash/ANR | PASS BOUNDED | No target crash in successful smoke traces; not an exhaustive stability soak.|
|Owner apps/data | PASS PRESERVATION | No uninstall/clear/old-app install/data transfer; old main absent before; Privacy Filter remains installed; package evidence retained.|
|Final owner signing | PASS | Owner-controlled key receipt/build verified.|
|Play/ad serving/account eligibility | NOT AUTHORIZED / UNVERIFIED | No upload or Console change; store association/serving not inferred.|

Commands: gradlew.bat assembleDebug assembleDebugAndroidTest test lint assembleRelease bundleRelease; lintRelease; :app:dependencies --configuration releaseRuntimeClasspath; native `adb -s df286ab3 shell am instrument -w -r com.arkhdev.kineticpendulum.test/com.kineticmusic.pendulum.<runner>` with recorded modes/arguments. `physical_performance.json` records 8s/pendulum/FPS_60. All raw results are outside DELTA. Instrumentation shell exit alone is not a PASS; JSON assertions were inspected.

Initial QA harness failures are disclosed: the new runner was first replaced by AGP's first-instrumentation declaration and moved after the default declaration; early UI tests missed onboarding/cold App Open. Test helpers were corrected, successful exact-APK reruns retained. One new Compose lint error in the first build was fixed with composable stringResource; final lint has0 errors without suppression/baseline changes. The successful full build client log was later overwritten by a follow-up helper; the same daemon's successful2m54s/196-task excerpt, fresh test XML/lint/R8/artifacts remain as execution evidence. No prior failure is labeled PASS.

Final UTF-8 correction:5 existing localized values in4 locales were restored byte-for-text to the baseline;16 existing ad/browser strings across8 sets and compiled debug/release values are verified. No blanket professional-translation claim. Earlier core/export/camera/layout/FPS assertions used APK SHA-256 `8106c574d2b10329ed020a80f4d56163690a08422d7b59dfeec24f723f4f7433`. All34 DEX/native payload entries are hash-identical to the corrected final APK `ffbdd08e31872e97ca6abb5564f1c1bec1375b4f205187432332dc3f537ba34b`; these bounded functional/performance results are reused on that explicit basis. Fresh exact-APK identity-link/About/mailto and all8 locale-switch tests passed after correction. Localized final release resources were rebuilt and signed again using the same owner-controlled key. The combined unsigned debug/lint command reached the expected release signing guard and was not treated as a successful combined build; separate final debug lint/tests and owner-credential release/lint results are retained.
