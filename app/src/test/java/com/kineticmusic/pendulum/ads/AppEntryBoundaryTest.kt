package com.kineticmusic.pendulum.ads

import org.junit.Assert.*
import org.junit.Test

class AppEntryBoundaryTest {
    @Test fun interruptedAppOpenKeepsHistoryWithoutAnHourQuarantineForFreshEntry() {
        var time=10_000_000L;val clock=object:AdClock {override fun now()=time}
        val p=AdPolicy(clock,interruptedRecoveryMs=0)
        val m=AdMoment(true,true,time,loading=true,coldStart=true,firstLaunch=false,entries=2)
        assertEquals(AdSkip.NONE,p.begin("entry2",FullscreenPlacement.APP_OPEN,m));p.impression("entry2")
        time+=4_000
        val restored=AdPolicy(clock,p.snapshot,interruptedRecoveryMs=0)
        assertFalse(restored.snapshot.inFlight)
        assertEquals(10_000_000L,restored.snapshot.appOpenEnded)
        assertTrue("entry2" in restored.snapshot.consumed)
        assertEquals(AdSkip.NONE,restored.reason(FullscreenPlacement.APP_OPEN,m.copy(cachedAt=time,entries=3)))
        assertEquals(AdSkip.CLOCK,AdPolicy(clock,p.snapshot).reason(FullscreenPlacement.EXPORT,m.copy(natural=true)))
    }
    private fun entry(first: Boolean=false)=AppEntryBoundary().apply {prepare(first,10_000);onboarding(true);firstFrame(10_100)}
    @Test fun firstInstallRemainsExcluded() {
        val b=entry(true);assertFalse(b.canLoad(11_000));assertFalse(b.claim(true,true,true,14_100))
    }
    @Test fun readyAdWaitsFourSecondsFromFirstVisibleFrame() {
        val b=entry();assertFalse(b.claim(true,true,true,14_099));assertTrue(b.claim(true,true,true,14_100))
        assertFalse(b.claim(true,true,true,14_101))
    }
    @Test fun preparationIsNotVisibleLottieTime() {
        val b=AppEntryBoundary();b.prepare(false,1_000);b.onboarding(true);b.firstFrame(5_000)
        assertFalse(b.claim(true,true,true,8_999));assertTrue(b.claim(true,true,true,9_000))
    }
    @Test fun rotationCannotRestartBudget() {
        val b=entry();assertFalse(b.firstFrame(13_999));assertFalse(b.prepare(false,13_999))
        assertEquals(1L,b.remaining(14_099));assertTrue(b.claim(true,true,true,14_100))
    }
    @Test fun onlyExplicitFreshEntryReopensWindowInSameProcess() {
        val b=entry();assertTrue(b.claim(true,true,true,14_100));b.close()
        repeat(3) {assertFalse(b.claim(true,true,true,20_000));assertFalse(b.firstFrame(20_000))}
        assertTrue(b.prepare(false,20_000));assertTrue(b.firstFrame(20_100))
        assertFalse(b.claim(true,true,true,24_099));assertTrue(b.claim(true,true,true,24_100))
    }
    @Test fun consentUnavailableAdOrUnsafeDoesNotClaim() {
        val b=entry();assertFalse(b.claim(false,true,true,14_100));assertFalse(b.claim(true,false,true,14_100))
        assertFalse(b.claim(true,true,false,14_100));b.close();assertFalse(b.claim(true,true,true,20_000))
    }
    @Test fun lateCreativeIsOnlyUsableOnNextEntry() {
        val b=entry();assertFalse(b.claim(true,false,true,14_100));b.close()
        assertFalse(b.claim(true,true,true,15_000));b.prepare(false,20_000);b.firstFrame(20_000)
        assertTrue(b.claim(true,true,true,24_000))
    }
    @Test fun incompleteOnboardingBlocksClaim() {
        val b=AppEntryBoundary();b.prepare(false,10_000);b.firstFrame(10_000)
        assertFalse(b.canLoad(11_000));assertFalse(b.claim(true,true,true,14_000))
    }
    @Test fun preloadingWindowEndsAtDecision() {
        val b=entry();assertTrue(b.canLoad(14_099));assertFalse(b.canLoad(14_100))
    }
    @Test fun resumeWithoutFreshEntryRemainsRejected() {
        val c=object:AdClock {override fun now()=10_000_000L};val p=AdPolicy(c)
        val m=AdMoment(true,true,c.now(),loading=true,firstLaunch=false,entries=2)
        assertEquals(AdSkip.WARM_PROCESS,p.reason(FullscreenPlacement.APP_OPEN,m))
        assertEquals(AdSkip.NONE,p.reason(FullscreenPlacement.APP_OPEN,m.copy(coldStart=true)))
        assertEquals(AdSkip.NOT_LOADING,p.reason(FullscreenPlacement.APP_OPEN,m.copy(coldStart=true,loading=false)))
    }
    @Test fun distinctEntriesHaveNoFifteenSecondAppOpenGap() {
        var time=10_000_000L;val c=object:AdClock {override fun now()=time};val p=AdPolicy(c)
        fun ready()=AdMoment(true,true,c.now(),loading=true,coldStart=true,firstLaunch=false,entries=2)
        assertEquals(AdSkip.NONE,p.begin("entry2",FullscreenPlacement.APP_OPEN,ready()))
        p.impression("entry2");p.end("entry2");time+=4_000
        assertEquals(AdSkip.NONE,p.begin("entry3",FullscreenPlacement.APP_OPEN,ready().copy(entries=3)))
        p.impression("entry3");p.end("entry3")
        assertEquals(AdSkip.DUPLICATE,p.begin("entry3",FullscreenPlacement.APP_OPEN,ready()))
    }
}
