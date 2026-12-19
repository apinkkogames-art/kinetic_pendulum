import java.util.Properties
import java.security.KeyStore
import java.security.MessageDigest
import java.security.cert.X509Certificate

plugins {
    id("com.android.application")
    kotlin("android")
    id("org.jetbrains.kotlin.plugin.compose")
    id("com.google.devtools.ksp")
}
val kineticApplicationId = "com.arkhdev.kineticpendulum"
val ownerKeyFile = file("D:/KINEKTIC MUSIC PENDULUM AKRH DEV/KEYSTORES/kinetic_arkhdev_upload.jks")
val ownerKeyAlias = "kinetic_arkhdev_upload"
val ownerStorePassword = providers.environmentVariable("KINETIC_UPLOAD_STORE_PASSWORD").orNull
val ownerKeyPassword = providers.environmentVariable("KINETIC_UPLOAD_KEY_PASSWORD").orNull
val uploadReady = ownerKeyFile.isFile && !ownerStorePassword.isNullOrBlank() && !ownerKeyPassword.isNullOrBlank()
val expectedCertificate = "0329A5C23BA828FBEB921F5464FC740391CBEF52AE00565F2FABFA3B43EE91F9"
val playBuildTypes = setOf("release", "standard", "closedTest")
val isolatedQa = providers.gradleProperty("kineticIsolatedQa").getOrElse("false") == "true"
val consentQa = providers.gradleProperty("kineticConsentQa").getOrElse("false") == "true"
val optimizedQa = providers.gradleProperty("kineticOptimizedQa").getOrElse("false") == "true"
val ownerDebugApk = providers.gradleProperty("kineticOwnerDebugApk").getOrElse("false") == "true"
val externalTestTarget = providers.gradleProperty("kineticExternalTestTarget").orNull
require(externalTestTarget == null || externalTestTarget == kineticApplicationId)
require(!consentQa || isolatedQa) { "Consent QA must use its isolated package" }
require(!ownerDebugApk || isolatedQa) { "Manually installable owner QA must use its isolated package" }
val qaSuffix = if (ownerDebugApk) ".fixr3qa" else if (consentQa) ".consentqa" else ".monetizationqa"
val productionUnits = mapOf(
    "APP_OPEN" to "ca-app-pub-2977279147214946/2201231191",
    "NATIVE" to "ca-app-pub-2977279147214946/4288338489",
    "INTERSTITIAL" to "ca-app-pub-2977279147214946/9477085987")
val demoUnits = mapOf("APP_OPEN" to "ca-app-pub-3940256099942544/9257395921",
    "NATIVE" to "ca-app-pub-3940256099942544/2247696110",
    "INTERSTITIAL" to "ca-app-pub-3940256099942544/1033173712")
// Local owner audience declaration remains unchanged; ad IDs are public configuration.
val adLocal = Properties().apply {
    rootProject.file("local.properties").takeIf { it.isFile }?.inputStream()?.use { load(it) }
}
val sampleAdmobAppId = "ca-app-pub-3940256099942544~3347511713"
val ownerAdmobAppId = "ca-app-pub-2977279147214946~7758690533"
val adAudience = providers.gradleProperty("kineticAdsAudience").orNull ?: adLocal.getProperty("kineticAdsAudience", "UNKNOWN")
require(adAudience in listOf("UNKNOWN", "GENERAL", "CHILD", "UNDER_AGE"))
val umpGeography = providers.gradleProperty("kineticUmpGeography").getOrElse("NONE")
require(umpGeography in listOf("NONE", "EEA", "US", "OTHER"))
val umpDevices = providers.gradleProperty("kineticUmpTestDevices").getOrElse("")
require(umpDevices.isEmpty() || Regex("[A-Fa-f0-9,]+").matches(umpDevices))

android {
    // Kotlin, R, Room models and saved composition schemas keep their existing names.
    namespace = "com.kineticmusic.pendulum"
    compileSdk = 36
    buildToolsVersion = "36.0.0"
    defaultConfig {
        applicationId = kineticApplicationId
        minSdk = 29
        targetSdk = 36
        versionCode = 4
        versionName = "2.4.9"
        buildConfigField("String", "PLAY_APPLICATION_ID", "\"$kineticApplicationId\"")
        testInstrumentationRunner = providers.gradleProperty("kineticTestRunner")
            .getOrElse("com.kineticmusic.pendulum.EndpointCalibration")
        if (externalTestTarget != null) testApplicationId = "$kineticApplicationId.releasecheck"
        manifestPlaceholders["qaTestOnly"] = "false"
        manifestPlaceholders["applicationLabel"] = "@string/app_name"
        manifestPlaceholders["testTargetPackage"] = externalTestTarget ?: when {
            optimizedQa -> "$kineticApplicationId.appopenqa"
            isolatedQa -> "$kineticApplicationId$qaSuffix"
            else -> kineticApplicationId
        }
    }
    signingConfigs {
        if (uploadReady) create("upload") {
            storeFile = ownerKeyFile
            storeType = "JKS"
            keyAlias = ownerKeyAlias
            storePassword = ownerStorePassword
            keyPassword = ownerKeyPassword
        }
    }
    buildTypes {
        debug {
            if (isolatedQa) applicationIdSuffix = qaSuffix
            manifestPlaceholders["qaTestOnly"] = (!ownerDebugApk).toString()
            if(ownerDebugApk) versionNameSuffix = "-appopen-r4"
            manifestPlaceholders["applicationLabel"] = "Kinetic: Pendulum Music QA"
            // Consent QA uses the owner's App ID to fetch its real message, with demo units.
            val qaAppId = if (consentQa) ownerAdmobAppId else sampleAdmobAppId
            buildConfigField("String", "ADMOB_APP_ID", "\"$qaAppId\"")
            manifestPlaceholders["admobAppId"] = qaAppId
            buildConfigField("boolean", "ADS_TEST_ENABLED", "true")
            buildConfigField("boolean", "ADMOB_DEMO_ONLY", "true")
            buildConfigField("String", "ADS_AUDIENCE", "\"$adAudience\"")
            buildConfigField("String", "UMP_DEBUG_GEOGRAPHY", "\"$umpGeography\"")
            buildConfigField("String", "UMP_TEST_DEVICES", "\"$umpDevices\"")
        }
        release {
            isDebuggable = false
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
            if (uploadReady) signingConfig = signingConfigs.getByName("upload")
            buildConfigField("String", "ADMOB_APP_ID", "\"$ownerAdmobAppId\"")
            manifestPlaceholders["admobAppId"] = ownerAdmobAppId
            buildConfigField("boolean", "ADS_TEST_ENABLED", "false")
            buildConfigField("boolean", "ADMOB_DEMO_ONLY", "false")
            buildConfigField("String", "ADS_AUDIENCE", "\"$adAudience\"")
            buildConfigField("String", "UMP_DEBUG_GEOGRAPHY", "\"NONE\"")
            buildConfigField("String", "UMP_TEST_DEVICES", "\"\"")
        }
        create("standard") {
            initWith(getByName("release"))
            matchingFallbacks += listOf("release")
        }
        create("closedTest") {
            initWith(getByName("release"))
            versionNameSuffix = "-closed"
            matchingFallbacks += listOf("release")
            buildConfigField("boolean", "ADS_TEST_ENABLED", "true")
            buildConfigField("boolean", "ADMOB_DEMO_ONLY", "true")
        }
        create("qaOptimized") {
            initWith(getByName("debug"))
            applicationIdSuffix = ".appopenqa"
            versionNameSuffix = "-appopen-r4"
            // Match release R8 optimization/obfuscation, using an isolated demo
            // package and debug certificate. Framework-only runners target it.
            isDebuggable = false
            isMinifyEnabled = true
            isShrinkResources = true
            signingConfig = signingConfigs.getByName("debug")
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
            matchingFallbacks += listOf("debug")
            manifestPlaceholders["testTargetPackage"] = "$kineticApplicationId.appopenqa"
            manifestPlaceholders["qaTestOnly"] = "true"
        }
    }
    testBuildType = if (optimizedQa) "qaOptimized" else "debug"
    buildFeatures { compose = true; buildConfig = true }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}
androidComponents.onVariants { variant ->
    val versionCode = when (variant.buildType) {
        "closedTest" -> 3
        "release" -> null
        else -> 2
    }
    if (versionCode != null) variant.outputs.forEach { it.versionCode.set(versionCode) }
}
android.buildTypes.configureEach {
    val units = if (name in setOf("release", "standard")) productionUnits else demoUnits
    buildConfigField("boolean", "ADS_ENABLED", "true")
    buildConfigField("boolean", "ADS_QA_DIAGNOSTICS", (name !in playBuildTypes).toString())
    units.forEach { (format, value) -> buildConfigField("String", "AD_UNIT_$format", "\"$value\"") }
}
val verifyQaIsolation by tasks.registering {
    doLast {
        demoUnits.forEach { (format, value) ->
            check(android.buildTypes.getByName("debug").buildConfigFields["AD_UNIT_$format"]?.value == "\"$value\"")
        }
    }
}
tasks.matching { it.name == "preDebugBuild" }.configureEach { dependsOn(verifyQaIsolation) }
val verifyReleaseMode by tasks.registering {
    doLast {
        check(!isolatedQa && !consentQa && !optimizedQa && externalTestTarget==null) { "Isolated QA cannot build release" }
        check(adAudience == "GENERAL") { "Release requires the existing GENERAL audience declaration" }
        check(umpGeography == "NONE" && umpDevices.isEmpty()) { "Release cannot force UMP test settings" }
        check(productionUnits.values.toSet().size == 3)
        playBuildTypes.forEach { name ->
            val demo = name == "closedTest"
            val fields = android.buildTypes.getByName(name).buildConfigFields
            check(fields["ADMOB_DEMO_ONLY"]?.value == demo.toString())
            val units = if (demo) demoUnits else productionUnits
            units.forEach { (format, value) ->
                check(fields["AD_UNIT_$format"]?.value == "\"$value\"")
            }
        }
        check(uploadReady) {
            "Arkh Dev upload key and KINETIC_UPLOAD_STORE_PASSWORD / KINETIC_UPLOAD_KEY_PASSWORD are required"
        }
        val store = KeyStore.getInstance("JKS")
        ownerKeyFile.inputStream().use { store.load(it, checkNotNull(ownerStorePassword).toCharArray()) }
        check(store.isKeyEntry(ownerKeyAlias))
        check(store.getKey(ownerKeyAlias, checkNotNull(ownerKeyPassword).toCharArray()) != null)
        val certificate = store.getCertificate(ownerKeyAlias) as X509Certificate
        certificate.checkValidity()
        val fingerprint = MessageDigest.getInstance("SHA-256").digest(certificate.encoded).joinToString("") { "%02X".format(it) }
        check(fingerprint == expectedCertificate) { "Certificate does not match the Arkh Dev upload certificate" }
        logger.lifecycle("Arkh Dev upload certificate verified.")
    }
}
val playSigningTasks = playBuildTypes.flatMap {
    val variant = it.replaceFirstChar(Char::uppercaseChar)
    listOf("pre${variant}Build", "validateSigning$variant")
}
tasks.matching { it.name in playSigningTasks }.configureEach { dependsOn(verifyReleaseMode) }
kotlin { jvmToolchain(17) }
ksp { arg("room.schemaLocation", "$projectDir/schemas") }
dependencies {
    implementation("com.google.android.libraries.ads.mobile.sdk:ads-mobile-sdk:1.6.0")
    implementation("com.google.android.ump:user-messaging-platform:4.0.0")
    testImplementation("junit:junit:4.13.2")
    implementation(project(":music"))
    implementation(platform("androidx.compose:compose-bom:2026.06.01"))
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.ui:ui-tooling-preview")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.activity:activity-compose:1.12.4")
    implementation("androidx.appcompat:appcompat:1.7.1")
    implementation("androidx.lifecycle:lifecycle-viewmodel-compose:2.10.0")
    implementation("androidx.lifecycle:lifecycle-runtime-compose:2.10.0")
    implementation("androidx.room:room-runtime:2.8.5")
    implementation("androidx.room:room-ktx:2.8.5")
    ksp("androidx.room:room-compiler:2.8.5")
    implementation("androidx.datastore:datastore-preferences:1.2.1")
    implementation("com.airbnb.android:lottie-compose:6.7.1")
    // PHASE 06-R1 only; explicit stable pins, bundled offline Hand Landmarker model.
    implementation("androidx.camera:camera-camera2:1.6.2")
    implementation("androidx.camera:camera-lifecycle:1.6.2")
    implementation("androidx.camera:camera-view:1.6.2")
    implementation("androidx.camera:camera-video:1.6.2")
    implementation("androidx.camera:camera-effects:1.6.2")
    implementation("com.google.mediapipe:tasks-vision:1.2.3")
}
