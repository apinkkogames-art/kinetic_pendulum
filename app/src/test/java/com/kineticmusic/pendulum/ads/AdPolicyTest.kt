package com.kineticmusic.pendulum.ads

import org.junit.Assert.*
import org.junit.Test
import com.kineticmusic.pendulum.privacy.*
import kotlinx.coroutines.runBlocking
import java.io.File

class AdPolicyTest {
    private class Clock(var time: Long = 10_000_000): AdClock { override fun now() = time }
    private val clock = Clock()
    private fun ready() = AdMoment(true, true, clock.time, natural = true)
    private fun policy() = AdPolicy(clock).apply { completed("genuine_work") }
    private fun show(p: AdPolicy, id: String, kind: FullscreenPlacement = FullscreenPlacement.EXPORT) {
        assertEquals(AdSkip.NONE, p.begin(id, kind, ready())); p.presented(id); p.impression(id); p.end(id)
    }
    private fun work(p: AdPolicy, id: String) { p.completed("$id:one"); p.completed("$id:two") }
    @Test fun unknownConsentHasZeroInitialization() = runBlocking {
        var count = 0
        val sdk = AdSdkInitializationCoordinator(object: AdsSdkGateway { override suspend fun initialize() { count++ } })
        val gate = AdConsentGate()
        gate.update(false, false, true, 0); sdk.update(true, gate.eligible, true)
        assertEquals(0, count)
    }
    @Test fun requiredFormPendingHasZeroInitialization() = runBlocking {
        var count = 0
        val sdk = AdSdkInitializationCoordinator(object: AdsSdkGateway { override suspend fun initialize() { count++ } })
        val gate = AdConsentGate(); gate.update(true, true, true, 1); sdk.update(true, gate.eligible, true)
        assertEquals(0, count)
    }
    @Test fun refusalButSdkEligibleCanRequestWithoutServingClassification() {
        val gate = AdConsentGate(); gate.update(true, false, true, 1)
        assertTrue(gate.eligible); assertEquals("SERVING_MODE_UNVERIFIED", gate.servingMode)
        assertEquals(AdSkip.NONE, policy().reason(FullscreenPlacement.EXPORT, ready().copy(eligible = gate.eligible)))
    }
    @Test fun refusalAndSdkIneligibleHasZeroInitializationAndAllShows() = runBlocking {
        var count = 0
        val sdk = AdSdkInitializationCoordinator(object: AdsSdkGateway { override suspend fun initialize() { count++ } })
        val gate = AdConsentGate(); gate.update(true, false, false, 1); sdk.update(true, gate.eligible, true)
        assertEquals(0, count)
        FullscreenPlacement.entries.forEach { assertEquals(AdSkip.CONSENT, policy().reason(it, ready().copy(eligible = gate.eligible))) }
    }
    @Test fun revokeChangesCacheGenerationAndRegrantRequiresRealUpdate() {
        val gate = AdConsentGate(); gate.update(true, false, true, 1); val cached = gate.generation
        gate.update(true, true, true, 2); assertFalse(gate.eligible); assertNotEquals(cached, gate.generation)
        gate.update(true, false, false, 2); assertFalse(gate.eligible)
        gate.update(true, false, true, 3); assertTrue(gate.eligible)
    }
    @Test fun duplicateCallbacksInitializeOnlyOnce() = runBlocking {
        var count = 0
        val sdk = AdSdkInitializationCoordinator(object: AdsSdkGateway { override suspend fun initialize() { count++ } })
        repeat(5) { sdk.update(true, true, true) }
        assertEquals(1, count)
    }
    @Test fun refreshErrorWithRealPriorEligibilityCanResolve() {
        val gate = AdConsentGate(); gate.update(true, false, true, 1); assertTrue(gate.eligible)
        gate.update(true, false, false, 2); assertFalse(gate.eligible)
    }
    @Test fun normal89Skips90Considers() {
        val p = policy(); show(p, "n", FullscreenPlacement.NORMAL); work(p, "next")
        clock.time += 89_000; assertEquals(AdSkip.SHARED_GAP, p.reason(FullscreenPlacement.NORMAL, ready()))
        clock.time += 1_000; assertEquals(AdSkip.NONE, p.reason(FullscreenPlacement.NORMAL, ready()))
    }
    @Test fun recentExportDoesNotResetNormalClockButSharedGapStillApplies() {
        val p = policy(); show(p, "n", FullscreenPlacement.NORMAL); work(p, "a")
        clock.time += 90_000; show(p, "e"); work(p, "b")
        clock.time += 30_000; assertEquals(AdSkip.SHARED_GAP, p.reason(FullscreenPlacement.NORMAL, ready()))
        assertEquals(10_000_000L, p.snapshot.normal)
        clock.time += 60_000; assertEquals(AdSkip.NONE, p.reason(FullscreenPlacement.NORMAL, ready()))
    }
    @Test fun normalToExport30Skips90CanShowDespiteNormal120() {
        val p = policy(); show(p, "n", FullscreenPlacement.NORMAL); work(p, "a")
        clock.time += 30_000; assertEquals(AdSkip.SHARED_GAP, p.reason(FullscreenPlacement.EXPORT, ready()))
        clock.time += 60_000; assertEquals(AdSkip.NONE, p.reason(FullscreenPlacement.EXPORT, ready()))
    }
    @Test fun exportToExport10Skips90AndTwoActionsAllows() {
        val p = policy(); show(p, "e1"); work(p, "a")
        clock.time += 10_000; assertEquals(AdSkip.FULLSCREEN_15S, p.reason(FullscreenPlacement.EXPORT, ready()))
        clock.time += 80_000; show(p, "e2")
    }
    @Test fun appOpenToExportCannotSandwich() {
        val p = policy(); val moment = ready().copy(loading = true, coldStart = true, entries = 3, awayMs = 1_800_000, firstLaunch = false)
        assertEquals(AdSkip.NONE, p.begin("open", FullscreenPlacement.APP_OPEN, moment)); p.impression("open"); p.end("open")
        clock.time += 20_000; assertEquals(AdSkip.SHARED_GAP, p.reason(FullscreenPlacement.EXPORT, ready()))
        assertTrue(p.snapshot.impressions.isEmpty())
    }
    @Test fun firstEngagedBoundaryNeedsWorkAndNaturalBreak() {
        val p = AdPolicy(clock)
        assertEquals(AdSkip.ACTIONS, p.reason(FullscreenPlacement.NORMAL, ready()))
        p.completed("genuine"); assertEquals(AdSkip.NONE, p.reason(FullscreenPlacement.NORMAL, ready()))
        assertEquals(AdSkip.UNSAFE, p.reason(FullscreenPlacement.NORMAL, ready().copy(natural = false)))
    }
    @Test fun rootBackHelpExitAndOpenFeatureAreNotNaturalBoundaries() {
        listOf("root_back", "back", "help", "exit", "open_feature", "permission", "cancel").forEach {
            assertEquals(it, AdSkip.UNSAFE, policy().reason(FullscreenPlacement.NORMAL, ready().copy(natural = false)))
        }
    }
    @Test fun exportResultOnceAndNoLateRetryAfterSkip() {
        val p = policy()
        assertEquals(AdSkip.NOT_READY, p.begin("media1", FullscreenPlacement.EXPORT, ready().copy(cachedAt = null)))
        assertEquals(AdSkip.DUPLICATE, p.begin("media1", FullscreenPlacement.EXPORT, ready()))
    }
    @Test fun failedCancelledUnverifiedOrLateExportNotNatural() {
        repeat(5) { assertEquals(AdSkip.UNSAFE, policy().reason(FullscreenPlacement.EXPORT, ready().copy(natural = false))) }
    }
    @Test fun eightTrueImpressionsCapNotLoads() {
        val p = policy()
        repeat(8) { i -> work(p, "work$i"); show(p, "ad$i"); clock.time += 90_000 }
        work(p, "last"); assertEquals(8, p.snapshot.impressions.size)
        assertEquals(AdSkip.CAP, p.reason(FullscreenPlacement.EXPORT, ready()))
        clock.time += AdPolicy.HOUR; assertEquals(AdSkip.NONE, p.reason(FullscreenPlacement.EXPORT, ready()))
    }
    @Test fun twoDistinctCompletedActionsRequiredAfterImpression() {
        val p = policy(); show(p, "ad"); clock.time += 90_000
        p.completed("one"); p.completed("one")
        assertEquals(AdSkip.ACTIONS, p.reason(FullscreenPlacement.EXPORT, ready()))
        p.completed("two"); assertEquals(AdSkip.NONE, p.reason(FullscreenPlacement.EXPORT, ready()))
    }
    @Test fun appOpenFirstLaunchAwayAndInteractiveHome() {
        val p = policy(); val m = ready().copy(loading = true, coldStart = true, entries = 3, awayMs = 1_800_000)
        assertEquals(AdSkip.FIRST_LAUNCH, p.reason(FullscreenPlacement.APP_OPEN, m))
        assertEquals(AdSkip.NONE, p.reason(FullscreenPlacement.APP_OPEN, m.copy(firstLaunch = false, awayMs = 4_000)))
        assertEquals(AdSkip.NOT_LOADING, p.reason(FullscreenPlacement.APP_OPEN, m.copy(firstLaunch = false, loading = false)))
        assertEquals(AdSkip.NONE, p.reason(FullscreenPlacement.APP_OPEN, m.copy(firstLaunch = false)))
    }
    @Test fun expiredOpenFourHoursAndInterstitialOneHour() {
        val p = policy()
        assertEquals(AdSkip.EXPIRED, p.reason(FullscreenPlacement.APP_OPEN, ready().copy(cachedAt = clock.time - AdPolicy.FOUR_HOURS)))
        assertEquals(AdSkip.EXPIRED, p.reason(FullscreenPlacement.EXPORT, ready().copy(cachedAt = clock.time - AdPolicy.HOUR)))
    }
    @Test fun noFillOfflineTimeoutHaveNoCacheAndNeverWait() {
        repeat(3) { assertEquals(AdSkip.NOT_READY, policy().reason(FullscreenPlacement.EXPORT, ready().copy(cachedAt = null))) }
    }
    @Test fun allUnsafeStatesSuppressAllFullscreenFormats() {
        listOf("editor", "audio", "camera", "SAF", "export", "UMP", "background", "dialog", "unknown").forEach { state ->
            FullscreenPlacement.entries.forEach { assertEquals(state, AdSkip.UNSAFE, policy().reason(it, ready().copy(safe = false))) }
        }
    }
    @Test fun duplicateCallbacksDoNotDoubleImpressOrEnd() {
        val p = policy(); assertEquals(AdSkip.NONE, p.begin("id", FullscreenPlacement.EXPORT, ready()))
        repeat(4) { p.impression("id") }; assertEquals(1, p.snapshot.impressions.size)
        assertEquals(AdSkip.ALREADY_SHOWING, p.reason(FullscreenPlacement.NORMAL, ready()))
        repeat(4) { p.end("id") }; assertFalse(p.isShowing)
    }
    @Test fun persistedHistoryProtectsProcessRecreationAndMediaDeduplication() {
        val p = policy(); show(p, "saved_uri_hash")
        val restored = AdPolicy(clock, p.snapshot)
        assertEquals(AdSkip.DUPLICATE, restored.begin("saved_uri_hash", FullscreenPlacement.EXPORT, ready()))
        assertEquals(AdSkip.FULLSCREEN_15S, restored.reason(FullscreenPlacement.EXPORT, ready()))
    }
    @Test fun crashDuringFullscreenBlocksConservativelyForHour() {
        val p = policy(); p.begin("ad", FullscreenPlacement.EXPORT, ready())
        val restored = AdPolicy(clock, p.snapshot); clock.time += 120_000
        assertEquals(AdSkip.CLOCK, restored.reason(FullscreenPlacement.EXPORT, ready()))
    }
    @Test fun recoveryExpiresWithoutErasingHistoryOrExtendingOnCleanProcessDeath() {
        val p = policy()
        show(p, "previous", FullscreenPlacement.RECORDING)
        clock.time += 16_000
        p.begin("interrupted", FullscreenPlacement.RECORDING, ready())
        var persisted = p.snapshot
        AdPolicy(clock, persisted) { persisted = it }
        val deadline = persisted.blockedUntil
        clock.time += 1_000
        val cleanRestart = AdPolicy(clock, persisted)
        assertEquals(deadline, cleanRestart.snapshot.blockedUntil)
        assertEquals(AdSkip.CLOCK, cleanRestart.reason(FullscreenPlacement.RECORDING, ready()))
        clock.time = deadline
        assertEquals(AdSkip.NONE, cleanRestart.reason(FullscreenPlacement.RECORDING, ready()))
        assertEquals(AdSkip.DUPLICATE, cleanRestart.begin("interrupted", FullscreenPlacement.RECORDING, ready()))
        assertEquals(listOf(10_000_000L), cleanRestart.snapshot.impressions)
    }
    @Test fun dismissedSdkFullscreenAllowsNextColdProcessAfterRealFloor() {
        val p = policy()
        val open = ready().copy(loading=true, coldStart=true, firstLaunch=false, entries=2)
        assertEquals(AdSkip.NONE, p.begin("cold2", FullscreenPlacement.APP_OPEN, open))
        p.presented("cold2"); p.impression("cold2"); p.end("cold2")
        clock.time += 14_999
        val restored = AdPolicy(clock, p.snapshot)
        assertEquals(AdSkip.FULLSCREEN_15S, restored.reason(FullscreenPlacement.RECORDING, ready()))
        clock.time++
        assertEquals(AdSkip.NONE, restored.reason(FullscreenPlacement.RECORDING, ready()))
        assertEquals(AdSkip.NONE, restored.reason(FullscreenPlacement.APP_OPEN, open.copy(cachedAt=clock.time, entries=3)))
        assertFalse(restored.snapshot.inFlight)
        assertEquals(0L, restored.snapshot.blockedUntil)
    }
    @Test fun clockRollbackDoesNotShortenCooldown() {
        val history = policy().snapshot.copy(checkpoint = clock.time + 60_000)
        val restored = AdPolicy(clock, history)
        assertEquals(AdSkip.CLOCK, restored.reason(FullscreenPlacement.EXPORT, ready()))
    }
    @Test fun privacyOptionsInvalidatesEvenIfEligibilityRemainsTrue() {
        val gate = AdConsentGate(); gate.update(true, false, true, 1); val before = gate.generation
        gate.update(true, true, true, 2); assertFalse(gate.eligible)
        gate.update(true, false, true, 2); assertTrue(gate.eligible); assertNotEquals(before, gate.generation)
    }
    @Test fun firebasePermissionIndependentFromAdEligibility() {
        val gate = AdConsentGate(); gate.update(true, false, true, 1)
        val telemetry = TelemetryGateway(DisabledTelemetry, true)
        telemetry.collection(TelemetryChoice(false, false)); assertTrue(gate.eligible)
        telemetry.collection(TelemetryChoice(true, true)); gate.update(true, false, false, 2); assertFalse(gate.eligible)
    }
    @Test fun sourcePreservesDemoOnlyAndReleaseGuardAndNoForgedConsent() {
        val app = File(".").canonicalFile.let { if(File(it,"src/main").exists()) it else File(it,"app") }
        val ads = File(app, "src/main/java/com/kineticmusic/pendulum/ads").walkTopDown().filter { it.extension == "kt" }.joinToString("\n") { it.readText() }
        listOf("gad_has_consent_for_cookies", "IABTCF_", "putString(\"npa\"", "recordManualImpression()", "performClick(").forEach { assertFalse(it, ads.contains(it)) }
        assertTrue(ads.contains("BuildConfig.ADS_ENABLED")); assertTrue(ads.contains("BuildConfig.ADS_QA_DIAGNOSTICS"))
        assertTrue(ads.contains("SERVING_MODE_UNVERIFIED"))
    }
    @Test fun newIdentityUsesDemoInventoryAndNeverBindsOldReleaseKey() {
        val app = File(".").canonicalFile.let { if(File(it,"src/main").exists()) it else File(it,"app") }
        val gradle = File(app, "build.gradle.kts").readText()
        assertEquals("aulorganization.pendulum.music", com.kineticmusic.pendulum.BuildConfig.PLAY_APPLICATION_ID)
        assertFalse(gradle.contains("applicationIdSuffix = \".debug\""))
        assertFalse(gradle.contains("applicationIdSuffix = \".adsqa\""))
        assertTrue(gradle.contains("val kineticApplicationId = \"aulorganization.pendulum.music\""))
        assertTrue(gradle.contains("demoUnits.forEach { (format, value) -> buildConfigField"))
        assertFalse(gradle.contains("productionUnits"))
        assertFalse(gradle.contains("ownerAdmobAppId"))
        assertFalse(gradle.contains("kinetic_arkhdev_upload"))
        assertFalse(gradle.contains("com.google.firebase:"))
        assertFalse(File(app, "google-services.json").exists())
    }
    @Test fun allEightAdAttributionsAndPublicPolicyLinkArePresent() {
        val app = File(".").canonicalFile.let { if(File(it,"src/main").exists()) it else File(it,"app") }
        listOf("values","values-de","values-fr","values-es","values-pt-rBR","values-ja","values-ko","values-b+zh+Hant").forEach { folder ->
            val text = File(app,"src/main/res/$folder/strings_ads.xml").readText()
            assertTrue(folder, text.contains("name=\"ad_attribution\""))
            assertTrue(folder, text.contains("name=\"privacy_link_unavailable\""))
        }
        assertTrue(File(app,"src/main/res/values/strings_ads.xml").readText().contains("https://sites.google.com/view/kineticmelody"))
    }
}
