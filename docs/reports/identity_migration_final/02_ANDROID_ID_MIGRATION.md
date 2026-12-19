# Android identity migration — PASS

Actual applicationId for normal debug, firebaseQa and release: `com.arkhdev.kineticpendulum`, no suffix. Retained namespace and Kotlin packages: `com.kineticmusic.pendulum`. VersionCode2 / versionName0.1.0; minSdk29 / compileSdk36 / targetSdk36 / build-tools36.0.0. Modules :app and :music; no product flavors. firebaseQa remains a testOnly debug-derived build type; its versionName suffix identifies local QA. The legacy opt-in isolated QA suffix is not used for this delivery.

Gradle8.14.3, AGP8.13.2, Kotlin2.3.21, Compose compiler2.3.21, KSP2.3.10, JDK17.0.20.8 remain pinned. Release minifyEnabled=true / shrinkResources=true / optimized ProGuard retained.

Changes: applicationId, Firebase expected-package guard, QA test package/target placeholders, affected package assertions/old test launch URI; no broad namespace rename. Retained Room schema v1, Composition schema/IDs, DataStore file/keys, icons/app label/locale configuration. Fully qualified legacy class names resolve correctly: native MainActivity launch, Room operations and live renderer tests ran on the new app.

Manifest provider authority was already `${applicationId}.recordings`. RecordingShare already uses `context.packageName + ".recordings"`; both remain unchanged and now resolve `com.arkhdev.kineticpendulum.recordings`. Native URI read test passed. MediaStore exports still publish via platform content URIs and immutable composition snapshots. No hardcoded old installed-package authority, old Play/share/deep link, custom old-package permission, notification/shortcut or Privacy Filter runtime route was found. Native manifest merger supplies the expected SDK providers/activities under the new app package; AdActivity remains SDK-owned.

Evidence: actual bundle release manifest, BuildConfig for all build types, APK public resource audit, AGP output metadata and `artifact_audit.json`; release package checked from bundletool, not only source grep. Physical debug install/launch and the test manifest target new package. Namespace-related package/import/R/BuildConfig/Room class references are intentional, not old-app runtime links. No schema migration or owner-data transfer.

`RUN_POCO_F5_PRO_KINETIC.ps1` in this copy now installs only the verified new debug APK on a physical USB serial, never starts an emulator or uses the old archived APK. README documents current build/install scope; historical phase scripts are not active migration instructions.
