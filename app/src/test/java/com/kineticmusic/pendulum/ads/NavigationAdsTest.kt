package com.kineticmusic.pendulum.ads

import org.junit.Assert.*
import org.junit.Test

class NavigationAdsTest {
    private class Clock(var time: Long = 10_000_000) : AdClock { override fun now() = time }
    @Test fun thirdConfirmedBackPersistsAcrossRestartAndSkipsNonRoutes() {
        var saved=0L
        var counter=BackTransitionCounter { saved=it }
        assertNull(counter.exit("settings","settings"))
        assertNull(counter.exit("onboarding","home"))
        assertNull(counter.exit("dialog","home"))
        assertEquals(0L,saved)
        assertNull(counter.exit("settings","home"))
        assertNull(counter.exit("song","songs"))
        counter=BackTransitionCounter(saved) { saved=it }
        assertEquals("navigation:3",counter.exit("songs","home"))
        assertNull(counter.exit("composer","home"))
        assertNull(counter.exit("hand","home"))
        assertEquals("navigation:6",counter.exit("face","home"))
    }
    @Test fun navigationUsesItsOwnNinetySecondClockAndNoLateOpportunity() {
        val clock=Clock();val navigation=AdPolicy(clock)
        fun moment()=AdMoment(true,true,clock.time,natural=true)
        navigation.completed("third",2)
        assertEquals(AdSkip.NONE,navigation.begin("navigation:3",FullscreenPlacement.NORMAL,moment()))
        navigation.impression("navigation:3");navigation.end("navigation:3")
        navigation.completed("sixth",2);clock.time+=89_999
        assertEquals(AdSkip.SHARED_GAP,navigation.begin("navigation:6",FullscreenPlacement.NORMAL,moment()))
        clock.time++
        assertEquals(AdSkip.DUPLICATE,navigation.begin("navigation:6",FullscreenPlacement.NORMAL,moment()))
        navigation.completed("ninth",2)
        assertEquals(AdSkip.NONE,navigation.begin("navigation:9",FullscreenPlacement.NORMAL,moment()))
    }
    @Test fun navigationOutputAndAppOpenHaveIndependentCountersAndImpressionClocks() {
        val clock=Clock();val navigation=AdPolicy(clock);val output=AdPolicy(clock);val appOpen=AdPolicy(clock)
        val ready=AdMoment(true,true,clock.time,natural=true)
        output.completed("verified-output",2);navigation.completed("third",2)
        assertEquals(AdSkip.NONE,appOpen.begin("entry",FullscreenPlacement.APP_OPEN,
            ready.copy(loading=true,firstLaunch=false,coldStart=true,entries=2)))
        appOpen.impression("entry");appOpen.end("entry")
        assertEquals(AdSkip.NONE,navigation.begin("navigation:3",FullscreenPlacement.NORMAL,ready))
        navigation.impression("navigation:3");navigation.end("navigation:3")
        assertEquals(2,output.snapshot.actions)
        assertEquals(0L,output.snapshot.sessionEnded)
        assertEquals(AdSkip.NONE,output.begin("export",FullscreenPlacement.EXPORT,ready))
        output.impression("export");output.end("export")
        val ownClock=navigation.snapshot.normal
        clock.time+=90_000
        output.completed("verified-next-output",2)
        assertEquals(AdSkip.NONE,output.begin("export-next",FullscreenPlacement.EXPORT,ready.copy(cachedAt=clock.time)))
        output.impression("export-next");output.end("export-next")
        assertEquals(ownClock,navigation.snapshot.normal)
        navigation.completed("sixth",2)
        assertEquals(AdSkip.NONE,navigation.begin("navigation:6",FullscreenPlacement.NORMAL,ready.copy(cachedAt=clock.time)))
    }
    @Test fun noConsentOrUnavailableCreativeConsumesOnlyCurrentOpportunity() {
        val clock=Clock();val navigation=AdPolicy(clock);navigation.completed("third",2)
        assertEquals(AdSkip.CONSENT,navigation.begin("navigation:3",FullscreenPlacement.NORMAL,AdMoment(false,true,clock.time,natural=true)))
        assertEquals(AdSkip.NOT_READY,navigation.begin("navigation:6",FullscreenPlacement.NORMAL,AdMoment(true,true,null,natural=true)))
        assertEquals(0L,navigation.snapshot.normal)
        assertFalse(navigation.isShowing)
    }
}
