# PHASE 08B — build, native QA and performance

2026-11-14, Asia/Jakarta. **PARTIAL · OWNER UAT PENDING.** Source/build/JVM/lint passed. Current physical UMP/creative/UX tests are **BLOCKED by installation**, not passed.

## Final executed build

```powershell
.\gradlew.bat :app:assembleFirebaseQa :app:assembleFirebaseQaAndroidTest :app:testFirebaseQaUnitTest :app:lintFirebaseQa :music:test -PkineticFirebaseVariant=firebaseQa '-Pkotlin.incremental=false' '-Pkotlin.compiler.execution.strategy=in-process' --console=plain
```

Actual: BUILD SUCCESSFUL,36s,94tasks (20executed/74up-to-date). **191 distinct JVM tests,0failures** across app/music. `AdPolicyTest` has31cases, including consent eligibility, privacy generations, timing/caps/dedup, clock restoration, demo-only/release/single-identity guards and8locale attribution/policy-link coverage. Lint **0errors/109warnings**. Debug-signed firebaseQa app and instrumentation APK actually built. No release/AAB/signing/upload task executed. Dependency versions stayed pinned: Next-Gen1.6.0,UMP4.0.0,Firebase BoM35.2.0,CameraX1.6.2,MediaPipe1.2.3,Kotlin2.3.21,AGP8.13.2,JDK17,Gradle8.14.3,compile/target36,min29.

Final output: `handover/phase_08b/Kinetic_Music_Pendulum_08B_Firebase_QA_testOnly.apk`, **147,722,510bytes**, SHA-256 **99d270c5eebeb11f8e34179e76aba7b1d4a237da0ec63cfb71a795e96222dcab**. Package com.kineticmusic.pendulum;version0.1.0-08b-firebase-qa;debuggable=true;testOnly=true. Existing debug certificate SHA-256 **3fccc7d6cdf548cb3338f66d8b637438da565cb9e256fd002be91e9c61af3ba7**. One APK delivered; no alternative product package.

The final App ID is identical between local configuration, generated BuildConfig and manifest; actual form lookup/SDK execution on final APK remains untested. Firebase configuration is real/local and excluded from ZIP; backend receipts were not retested. Analytics/diagnostics remain independent/defaultOFF. GMA's GENERAL audience setting uses UNSPECIFIED age treatment per owner instruction.

## Physical POCO — current gate

Verified USB serial df286ab3,model24069PC21G,API36,physical user0. Main com.kineticmusic.pendulum and old .debug product packages were absent on both checked profiles; historical80-file08A hashes cannot be newly verified. Existing instrumentation APK signer matched the expected debug certificate and could be updated safely.

Main APK install: initial attempt and one retry both returned **INSTALL_FAILED_USER_RESTRICTED: Install canceled by user**. Following the owner's efficiency directive, no further retry, emulator fallback or global security/USB setting change. No app data clear/uninstall was performed, despite new permission to reset dummy data if needed. Attempted instrumentation consequently reported **Unable to find instrumentation target package: com.kineticmusic.pendulum**; that is not a UMP test result. No final app launch, actual EEA/US form, ad creative, export or listening UAT occurred on this phone.

Owner confirms European/US messages PUBLISHED/ENABLED and GENERAL audience. This closes configuration facts, not runtime acceptance. Official registered-test-device/geography code and UmpRuntimeVerification are compiled. Actual hashed physical test ID could not be obtained from a running final app; none was guessed. Delivered geography is NONE and contains no forced test-device hash.

Privacy Policy HTTPS fetch independently returned200,91,333bytes,with PalapaDevStudio/contact present. The in-app Privacy & Data button compiles and points to that exact URL. Actual browser opening on POCO remains blocked/pending.

## Earlier executed emulator evidence — before physical-only directive

These are earlier-candidate results, **not final physical QA**. No further emulator calls followed the owner's physical-only instruction.

- POCO_F5_PRO AVD,emulator-5554,API36; GLES Google/NVIDIA RTX3060 OpenGL ES Translator,ES3.1. It was never described as POCO physical hardware. No global display/network/audio/AVD setting change, wipe or owner app reinstall.
- AdMobVerification ran16Home/Songs/Face/Hand layout captures at360/393dp×font1.0/1.3. Screenshot spot-review/contact sheet show existing controls/scrolling with no blank ad area. This does not validate actual ad creative geometry, expanded banner or TalkBack. All captures are outside DELTA.
- At that earlier time UMP returned publisher-misconfiguration/no forms; SDK canRequestAds=true,form calls0,init0,requests0 because audience was thenUNKNOWN. This precedes the owner's publication/GENERAL update and is not the current Console status.
- The UI runner's initial audio observation had0blocks/0trackStarts and is **invalid as audio evidence**. Its runner was corrected to wait for real blocks; corrected code compiled, but final physical execution is blocked. No acoustic PASS is derived from it.
- A separate actual PrivacyRegressionVerification PASS measured373live audio blocks,1track start,renderp95 **7.255475ms**,max17.807127ms,1.8767%over10.666667ms budget;writep95 **75.552827ms**;underruns0/writeErrors0;peak0.453186/rms0.104847. These are a bounded emulator/no-ad candidate probe, not physical/no-regression/listening proof.
- That regression genuinely rendered/verified WAV30s (1,440,000frames) and Composer MP415s,720×1280,30fps,450AVCvideo samples+AAC,15.0213s inspected container. Its two identified QA media rows were removed; no arbitrary media cleanup. It did not exercise an actual interstitial or final Hand/Face recording path.
- Read-only old emulator .debug inventory recorded3creations and329private files before QA. Creation-row hash4682bb014b5e7ca8d58d521a522189f060e97ace17841664d310fc4b08372022. No final after-inventory was taken once emulator use was prohibited; do not claim a full before/after owner-data verification.

## Remaining measurements / limits

Actual Google demo creative request/load/render/show/impression/dismiss for all4formats: **not executed on final APK**. Native AdChoices/media and collapsible expanded state are source/API implemented, runtime pending. No fill/impressions/revenue/PA/NPA/LTD outcome is inferred. No representative matched ad/no-ad startup/PSS/jank/presentation-FPS regression was measured; no claim of no performance regression. Historical08A physical renderp95 **11.48ms>10.67ms** remains open. Owner listening, full-volume distortion, camera/gesture/recording,19pattern/20instrument/8palette final-device sweep,save/reopen,rotation/SDK lifecycle,60/120smedia,thermal,opticalAVsync,16KB/R8/accessibility and native-language proof remain unclosed.

Known tooling recoveries: an early Gradle-script Properties qualification error was fixed; a new instrumentation declaration placed first was replaced by AGP's configured default runner, then moved after it; disconnected Kotlin incremental state became corrupt and was bypassed using scoped nonincremental/in-process flags; one policy-link Compose resource lookup lint error was corrected with stringResource. Final build/test/lint pass is after these fixes. Warnings include existing/dependency update suggestions, supported deprecated SDK branches and Compose configuration/SharedPreferences suggestions; pins were retained.

The final UI fix replaces an unreachable fixed scroll threshold for collapsible eligibility with the measured bottom of the last real CTA plus500dp of spare-space allowance. Ordinary adaptive is the phone fallback; actual expanded geometry still requires creative/owner inspection. This source change is why the final36s validation rebuilt the app; no suite was repeated without a source/tooling reason.

Raw build/native/manifest/signer/HTTP/media-inspection evidence and16screenshots live under `handover/phase_08b/evidence_optional/`, never inside DELTA. Per-file index and delivery integrity are adjacent. **NO_GIT_REPO**; read-only status probe only, no Git mutation. STOP — AWAIT OWNER REVIEW.
