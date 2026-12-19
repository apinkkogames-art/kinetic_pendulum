package com.kineticmusic.pendulum.ads

import org.junit.Assert.*
import org.junit.Test

class RevisionOpportunityTest {
    @Test fun ownerRepeatedNativeFollowsVisibleOrganicGroupsOfFour() {
        assertEquals(listOf(3,7,11,15),(0 until 19).filter { AdOpportunities.nativeEveryFourth(it,19) })
        assertEquals(listOf(3,7,11),(0 until 12).filter { AdOpportunities.nativeEveryFourth(it,12) })
        assertFalse(AdOpportunities.nativeEveryFourth(-1,12))
        assertFalse(AdOpportunities.nativeEveryFourth(2,2))
        assertFalse(AdOpportunities.nativeEveryFourth(2,3));assertTrue(AdOpportunities.nativeEveryFourth(3,4))
        // Other approved catalogs keep their prior cadence.
        assertEquals(listOf(3),(0 until 12).filter { AdOpportunities.nativeAfter(it,12) })
    }
    @Test fun repeatedNativeGroupsHaveSeparateStableCallbackIdentities() {
        assertEquals("NA-02",AdOpportunities.embeddedId("SONGS_NATIVE"))
        assertNotEquals(AdOpportunities.embeddedId("SONGS_NATIVE","song3"),AdOpportunities.embeddedId("SONGS_NATIVE","song6"))
        assertEquals("NA-08",AdOpportunities.embeddedId("HAND_ACCOMPANIMENT_NATIVE"))
    }
    private class Clock(var time: Long=10_000_000): AdClock { override fun now()=time }
    @Test fun recordingDoesNotWaitForSessionCooldownAndDoesNotResetIt() {
        val c=Clock();val p=AdPolicy(c);p.completed("saved-session")
        fun m()=AdMoment(true,true,c.time,natural=true)
        assertEquals(AdSkip.NONE,p.begin("back",FullscreenPlacement.NORMAL,m()))
        p.impression("back");p.end("back");c.time+=30_000
        // Observed Start + manual Stop, counted only after verified successful MP4 finalization.
        p.completed("verified-capture",2)
        assertEquals(AdSkip.SHARED_GAP,p.reason(FullscreenPlacement.NORMAL,m()))
        assertEquals(AdSkip.NONE,p.begin("record",FullscreenPlacement.RECORDING,m()))
        p.impression("record");p.end("record")
        assertEquals(10_000_000L,p.snapshot.sessionEnded)
        c.time+=60_000;p.completed("next",2)
        assertEquals(AdSkip.NONE,p.reason(FullscreenPlacement.RECORDING,m()))
        assertEquals(AdSkip.NONE,p.reason(FullscreenPlacement.NORMAL,m()))
        c.time+=30_000;assertEquals(AdSkip.NONE,p.reason(FullscreenPlacement.RECORDING,m()))
    }
    @Test fun recordingStillCannotStackWithAnotherAdOrBypassConsentCapOrReadiness() {
        val c=Clock();val p=AdPolicy(c);p.completed("first")
        fun m()=AdMoment(true,true,c.time,natural=true)
        p.begin("n",FullscreenPlacement.NORMAL,m());p.impression("n")
        assertEquals(AdSkip.ALREADY_SHOWING,p.reason(FullscreenPlacement.RECORDING,m()))
        p.end("n");p.completed("capture",2)
        c.time+=14_999;assertEquals(AdSkip.FULLSCREEN_15S,p.reason(FullscreenPlacement.RECORDING,m()))
        c.time+=1;assertEquals(AdSkip.NONE,p.reason(FullscreenPlacement.RECORDING,m()))
        assertEquals(AdSkip.CONSENT,p.reason(FullscreenPlacement.RECORDING,m().copy(eligible=false)))
        assertEquals(AdSkip.NOT_READY,p.reason(FullscreenPlacement.RECORDING,m().copy(cachedAt=null)))
        val capped=AdPolicy(c,p.snapshot.copy(impressions=List(8) { c.time-30_000 },actions=2))
        assertEquals(AdSkip.CAP,capped.reason(FullscreenPlacement.RECORDING,m()))
    }
    @Test fun automaticRecordingStopDoesNotInventASecondUserAction() {
        val c=Clock();val p=AdPolicy(c,AdHistory(engaged=true,impressions=listOf(c.time-100_000)))
        p.completed("auto-recording",1)
        assertEquals(AdSkip.NONE,p.reason(FullscreenPlacement.RECORDING,AdMoment(true,true,c.time,natural=true)))
        p.completed("auto-recording",2);assertEquals(1,p.snapshot.actions)
    }
    @Test fun crashRecoverySurvivesSecondProcessWithoutExtendingPenalty() {
        val c=Clock();val crashed=AdHistory(checkpoint=c.time,inFlight=true,actions=2,engaged=true)
        val first=AdPolicy(c,crashed);val until=first.snapshot.blockedUntil
        c.time+=100_000
        val second=AdPolicy(c,first.snapshot)
        assertEquals(until,second.snapshot.blockedUntil)
        val m=AdMoment(true,true,c.time,natural=true)
        assertEquals(AdSkip.CLOCK,second.reason(FullscreenPlacement.EXPORT,m))
        c.time=until;second.completed("new1");second.completed("new2")
        assertEquals(AdSkip.NONE,second.reason(FullscreenPlacement.EXPORT,m.copy(cachedAt=c.time)))
    }
    @Test fun secondEntryNeedsReadyCacheButNoMusicalEngagement() {
        val c=Clock(); val p=AdPolicy(c)
        val m=AdMoment(true,true,c.time,loading=true,coldStart=true,firstLaunch=false,entries=3)
        assertEquals(AdSkip.NONE,p.reason(FullscreenPlacement.APP_OPEN,m))
        assertEquals(AdSkip.FIRST_LAUNCH,p.reason(FullscreenPlacement.APP_OPEN,m.copy(entries=1)))
        assertEquals(AdSkip.NONE,p.reason(FullscreenPlacement.APP_OPEN,m.copy(entries=2)))
        assertEquals(AdSkip.NONE,p.reason(FullscreenPlacement.APP_OPEN,m))
        assertEquals(AdSkip.NOT_READY,p.reason(FullscreenPlacement.APP_OPEN,m.copy(cachedAt=null)))
        assertEquals(AdSkip.NOT_LOADING,p.reason(FullscreenPlacement.APP_OPEN,m.copy(loading=false)))
        assertEquals(AdSkip.WARM_PROCESS,p.reason(FullscreenPlacement.APP_OPEN,m.copy(coldStart=false,awayMs=4_000)))
        assertEquals(AdSkip.WARM_PROCESS,p.reason(FullscreenPlacement.APP_OPEN,m.copy(coldStart=false,awayMs=1_800_000)))
    }
    @Test fun ordinarySessionGapMeasuredFromOfficialImpressionIncludingLongAd() {
        val c=Clock();val p=AdPolicy(c);p.completed("first")
        fun ready()=AdMoment(true,true,c.time,natural=true)
        assertEquals(AdSkip.NONE,p.begin("ad",FullscreenPlacement.NORMAL,ready()))
        p.impression("ad");c.time+=30_000;p.end("ad")
        p.completed("second");p.completed("third")
        c.time+=59_000;assertEquals(AdSkip.SHARED_GAP,p.reason(FullscreenPlacement.NORMAL,ready()))
        c.time+=1000;assertEquals(AdSkip.NONE,p.reason(FullscreenPlacement.NORMAL,ready()))
        assertEquals(90_000L,AdPolicy.NORMAL)
    }
    @Test fun performanceNeedsMusicDurationAndCommandsAndOnlyOneBoundary() {
        val s=PerformanceOpportunity();s.start("idle");assertNull(s.take())
        s.start("short");s.music(0);s.music(100);s.music(500);assertNull(s.take())
        s.start("valid");s.music(0);s.music(2_000_000);s.music(5_000_000)
        assertEquals("valid",s.take());assertNull(s.take())
    }
    @Test fun verifiedOrCancelledRecordingConsumesThePerformance() {
        for(output in listOf(true,false)) {
            val s=PerformanceOpportunity();s.start("performance");s.music(0);s.music(3_000_000);s.music(6_000_000)
            if(output) s.output() else s.cancel()
            assertNull(s.take())
        }
    }
    @Test fun explicitRoutesAndSlotsNeverTurnOrdinaryBackIntoWork() {
        for(route in listOf("composer","songs","song","hand","face")) assertTrue(AdOpportunities.normalAllowed(route,"home"))
        for(route in listOf("home","settings","loading","onboarding","creations")) assertFalse(AdOpportunities.normalAllowed(route,"home"))
        assertFalse(AdOpportunities.normalAllowed("hand","face"))
        for(size in 0..3) for(i in 0..size) assertFalse(AdOpportunities.nativeAfter(i,size))
        assertEquals(listOf(3),(0..11).filter { AdOpportunities.nativeAfter(it,12) })
    }
    @Test fun skippedOutputDoesNotReplayAfterCooldown() {
        val c=Clock();val p=AdPolicy(c);p.completed("recording")
        assertEquals(AdSkip.NOT_READY,p.begin("verified",FullscreenPlacement.EXPORT,AdMoment(true,true,null,natural=true)))
        c.time+=120_000
        assertEquals(AdSkip.DUPLICATE,p.begin("verified",FullscreenPlacement.EXPORT,AdMoment(true,true,c.time,natural=true)))
        assertEquals(1,p.snapshot.actions)
    }
}
