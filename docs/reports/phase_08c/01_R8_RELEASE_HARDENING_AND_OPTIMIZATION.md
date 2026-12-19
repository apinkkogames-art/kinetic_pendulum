# PHASE 08C — PARTIAL · OWNER UAT PENDING

Owner-authorized R8/release/signing hardening on the current 08B-R2 workspace, plus the later direct App Open revision in ADR09. NO_GIT_REPO. No dependency, SDK/JDK/Gradle upgrade, account change, live ad test, Play upload or successor phase. Root evergreen contract and current owner instruction supersede historical README/08B execution locks; protected authority was preserved.

## Result and implementation

Release now uses minifyEnabled=true, shrinkResources=true, proguard-android-optimize.txt and app/proguard-rules.pro. Main package com.kineticmusic.pendulum; minSdk29/targetSdk36; versionCode2/versionName0.1.0; actual release manifest debuggable=false/testOnly=false. Native export profile remains720x1280/30fps. Music/GL/export/camera algorithms, Room schema1, original catalogs/assets and deterministic synthesis are unchanged.

Production is the default build mode and fails closed without three distinct owner production units and upload credentials. Explicit `-PkineticReleaseMode=qa` selects only the three official demo units with the real local owner AdMob App ID. SDK and manifest use the same configured App ID. Google Services validates the existing main-package client and runs for release. Firebase optional collection remains defaultOFF; real UMP canRequestAds and post-consent SDK initialization remain effective. Crashlytics mapping uploads are disabled; mapping stays local. No PA/NPA/limited-serving or revenue claim.

Owner follow-up: App Open begins at entry2, without music-engagement or a three-second background minimum; safe stopped/resumed Home/Songs/Templates/My creations are eligible. App Open loads are prioritized. Settings/editor/audio/camera/recording/export/consent/fullscreen protections and cross-format guards remain. Every entry evaluation can skip for a real SDK or safety reason. A killed process loses its in-memory creative; there is no fake loading or late load-callback ad over Home. See ADR09 and physical matrix.

## Precise R8 compatibility fixes

Physical optimized camera testing exposed actual failures. Flogger0.6 lost stack frames needed by forEnclosingClass; preserve that factory and the two stack-based caller-finder methods. MediaPipe JNI directly reads SerializedMessage.typeName/value and calls PacketListCallback.process(List) plus Packet.create(long); preserve these exact contracts, including the interface so generated lambda implementations retain the method. No package-wide keep-all, dontwarn workaround, disabled R8 or missing-class suppression was added. Failed candidates and native aborts remain classified separately from final evidence.

Primary contract references: [Flogger factory](https://github.com/google/flogger/blob/master/api/src/main/java/com/google/common/flogger/FluentLogger.java), [MediaPipe callback lookup](https://raw.githubusercontent.com/google-ai-edge/mediapipe/master/mediapipe/java/com/google/mediapipe/framework/jni/graph.cc), [Packet factory lookup](https://raw.githubusercontent.com/google-ai-edge/mediapipe/master/mediapipe/java/com/google/mediapipe/framework/jni/packet_context_jni.cc). These explain the local measured failures; the pinned installed bytecode and actual POCO runs are the validation authority.

## Executed commands and evidence

`gradlew.bat :app:prepareOptimizedQaApk :app:bundleRelease :app:assembleDebug :app:assembleDebugAndroidTest :app:testDebugUnitTest :app:testReleaseUnitTest :app:lintRelease :app:lintDebug -PkineticReleaseMode=qa --no-daemon --console=plain`

Final validation provenance: `handover/phase_08c/evidence_optional/final_native_app_open_validation.log`. Targeted R8 rebuilds were required by measured native failures. Music131 was explicitly rerun earlier in this same phase and its source/toolchain hashes stayed unchanged. Final JVM results: `{"debug": {"tests": 83, "failures": 0, "errors": 0}, "release": {"tests": 83, "failures": 0, "errors": 0}, "music": {"tests": 131, "failures": 0, "errors": 0}}`. Debug and release app suites repeat the same cases; do not double-count them as unique tests. Lint: `{"debug": {"Error": 0, "Fatal": 0, "Warning": 113}, "release": {"Error": 0, "Fatal": 0, "Warning": 113}}`. Compiler warnings include pinned SDK deprecations/parameter names; no unreviewed upgrade was used to silence them.

Actual R8 mapping/configuration/seeds/usage/resources outputs exist under app/build/outputs/mapping/release. Resource conversion/optimization tasks executed; resources.txt marks reachable/unreachable resources and optimized_processed_res/release contains the optimized resource archive. This proves execution beyond APK-size inference. Some unused legacy strings can remain conservatively reachable; production UI code no longer exposes obsolete disabled Store/Terms placeholders or Firebase QA branding.

Release signing uses transient environment credentials through the owner-local concealed terminal helper; no credential file or debug fallback in release signingConfig. An explicitly labelled development-certificate APK was used for early optimized QA. Reports03/05 identify exactly which binary was tested; early signed artifacts are superseded baseline evidence.

## Actual limits

- OWNER UAT PENDING; final acceptance is separate from implementation authorization.
- No production unit IDs; signed QA AAB remains NOT_UPLOAD_DEMO. No Play upload or account change.
- 16KB_RUNTIME_NOT_TESTED: physical POCO uses4096-byte pages; static ELF/ZIP/bundle checks passed.
- Complete EEA accept/reject/manage and US opt-out matrix, all native placements and natural Hand/Face/recording interstitials were not rerun on final binary.
- Static localization coverage is complete; every visible state in8languages, native proofreading, accessibility and all360/393/font1.0/1.3 combinations are not fully verified. Final layout harness recorded360/1.0 only before navigation failure; earlier optimized360/1.3 evidence exists.
- Camera model readiness passed, but actual optical musical performance/recording/save/share and long-duration behavior were not proven.
- Speaker/headphone listening, full frame-pacing/jank measurement, large exports and all-device compatibility remain unverified.
- Upload-key backups remain OWNER_ACTION_PENDING; no backups claimed.

No owner acceptance is inferred from compilation, tests, screenshot review or SDK impressions. STOP at08C owner review.
