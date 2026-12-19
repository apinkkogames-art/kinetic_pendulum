package com.kineticmusic.pendulum.ads

import org.junit.Assert.*
import org.junit.Test

class FinalMonetizationTest {
    private class Clock(var time: Long=10_000_000): AdClock { override fun now()=time }
    private fun moment(c: Clock)=AdMoment(true,true,c.time,natural=true)
    private fun impression(p: AdPolicy,c: Clock,id: String,kind: FullscreenPlacement=FullscreenPlacement.RECORDING) {
        p.completed("work:$id",2)
        assertEquals(AdSkip.NONE,p.begin(id,kind,moment(c).copy(loading=true,coldStart=true,firstLaunch=false,entries=2)))
        p.impression(id); p.end(id)
    }
    @Test fun everyHandFaceCombinationAt16And89SecondsBypassesAll90SecondClocks() {
        for(a in listOf("hand","face")) for(b in listOf("hand","face")) for(gap in listOf(16_000L,89_000L)) {
            val c=Clock(); val p=AdPolicy(c)
            impression(p,c,"$a:first"); c.time+=gap
            assertEquals("$a->$b at $gap",AdSkip.NONE,p.begin("$b:second",FullscreenPlacement.RECORDING,moment(c)))
        }
    }
    @Test fun priorAppOpenSessionOrExportAt16And89NeverSuppressesRecording() {
        for(kind in FullscreenPlacement.entries) for(gap in listOf(16_000L,89_000L)) {
            val c=Clock(); val p=AdPolicy(c); impression(p,c,"prior",kind); c.time+=gap
            assertEquals(AdSkip.NONE,p.begin("new",FullscreenPlacement.RECORDING,moment(c)))
        }
    }
    @Test fun outputFloorRemainsIndependentOfFreshAppOpenEntries() {
        for(a in FullscreenPlacement.entries) for(b in FullscreenPlacement.entries) {
            val c=Clock(); val p=AdPolicy(c); impression(p,c,"prior",a); c.time+=14_999
            if(b==FullscreenPlacement.APP_OPEN) assertEquals(AdSkip.NONE,p.reason(b,
                moment(c).copy(loading=true,coldStart=true,firstLaunch=false,entries=3)))
            else assertEquals(AdSkip.FULLSCREEN_15S,p.reason(b,moment(c)))
        }
    }
    @Test fun dismissalDoesNotStartAnotherFloorOrRecordingCooldown() {
        val c=Clock(); val p=AdPolicy(c)
        assertEquals(AdSkip.NONE,p.begin("ad",FullscreenPlacement.RECORDING,moment(c))); p.impression("ad")
        c.time+=20_000; p.end("ad")
        assertEquals(AdSkip.NONE,p.reason(FullscreenPlacement.RECORDING,moment(c)))
    }
    @Test fun exact15SecondsAllowedButNever90SecondRecordingBlock() {
        val c=Clock(); val p=AdPolicy(c); impression(p,c,"prior"); c.time+=15_000
        assertEquals(AdSkip.NONE,p.reason(FullscreenPlacement.RECORDING,moment(c)))
    }
    @Test fun capSurvivesProcessAndModuleChangeAndCountsOnlyImpressions() {
        val c=Clock(); var p=AdPolicy(c)
        repeat(8) { impression(p,c,"event:$it"); c.time+=16_000; p=AdPolicy(c,p.snapshot) }
        assertEquals(8,p.snapshot.impressions.size)
        assertEquals(AdSkip.CAP,p.reason(FullscreenPlacement.RECORDING,moment(c)))
        c.time+=AdPolicy.HOUR
        assertEquals(AdSkip.NONE,p.reason(FullscreenPlacement.RECORDING,moment(c)))
    }
    @Test fun failureNeverPretendsImpressionOrStarts90SecondClock() {
        val c=Clock(); val p=AdPolicy(c)
        assertEquals(AdSkip.NONE,p.begin("failed",FullscreenPlacement.RECORDING,moment(c))); p.end("failed")
        assertTrue(p.snapshot.impressions.isEmpty()); assertEquals(0L,p.snapshot.lastFullscreenImpression)
        assertEquals(0L,p.snapshot.recordingEnded); assertEquals(AdSkip.FAILED_ATTEMPT,p.reason(FullscreenPlacement.RECORDING,moment(c)))
        c.time+=1_000; assertEquals(AdSkip.NONE,p.reason(FullscreenPlacement.RECORDING,moment(c)))
    }
    @Test fun noFillIsConsumedAndNextNewEventNeedsNo90SecondWait() {
        val c=Clock(); val p=AdPolicy(c)
        assertEquals(AdSkip.NOT_READY,p.begin("file1",FullscreenPlacement.RECORDING,moment(c).copy(cachedAt=null)))
        assertEquals(AdSkip.DUPLICATE,p.begin("file1",FullscreenPlacement.RECORDING,moment(c)))
        assertEquals(AdSkip.NONE,p.begin("file2",FullscreenPlacement.RECORDING,moment(c)))
    }
    @Test fun autoStopVerifiedRecordingDoesNotNeedFictitiousManualAction() {
        val c=Clock(); val p=AdPolicy(c); impression(p,c,"first"); c.time+=16_000
        p.completed("auto",1)
        assertEquals(AdSkip.NONE,p.begin("auto",FullscreenPlacement.RECORDING,moment(c)))
    }
    @Test fun unsafeConsentRevokedExpiredAndDuplicateRemainBlocking() {
        val c=Clock(); val p=AdPolicy(c)
        assertEquals(AdSkip.CONSENT,p.begin("revoked",FullscreenPlacement.RECORDING,moment(c).copy(eligible=false)))
        assertEquals(AdSkip.UNSAFE,p.begin("camera",FullscreenPlacement.RECORDING,moment(c).copy(safe=false)))
        assertEquals(AdSkip.UNSAFE,p.begin("result_already_open",FullscreenPlacement.RECORDING,moment(c).copy(natural=false)))
        assertEquals(AdSkip.EXPIRED,p.begin("expired",FullscreenPlacement.RECORDING,moment(c).copy(cachedAt=c.time-AdPolicy.HOUR)))
        assertEquals(AdSkip.NONE,p.begin("valid",FullscreenPlacement.RECORDING,moment(c)))
        assertEquals(AdSkip.ALREADY_SHOWING,p.begin("another",FullscreenPlacement.RECORDING,moment(c)))
        repeat(5) { p.impression("valid") }; assertEquals(1,p.snapshot.impressions.size)
        p.end("valid"); c.time+=16_000
        val restored=AdPolicy(c,p.snapshot)
        assertEquals(AdSkip.DUPLICATE,restored.begin("valid",FullscreenPlacement.RECORDING,moment(c)))
    }
    @Test fun legacyRecordingClockDoesNotGateNewPolicyAndUnknownHistoryRemainsConservative() {
        val c=Clock()
        val p=AdPolicy(c,AdHistory(recordingEnded=c.time-16_000,sessionEnded=c.time-16_000,appOpenEnded=c.time-16_000))
        assertEquals(AdSkip.NONE,p.reason(FullscreenPlacement.RECORDING,moment(c)))
        assertEquals(AdSkip.CLOCK,AdPolicy(c,AdHistory(checkpoint=Long.MAX_VALUE)).reason(FullscreenPlacement.RECORDING,moment(c)))
    }
    @Test fun persistedCapTakesPriorityOverMissingCreative() {
        val c=Clock(); val p=AdPolicy(c,AdHistory(impressions=List(8) { c.time-16_000 }))
        assertEquals(AdSkip.CAP,p.reason(FullscreenPlacement.RECORDING,moment(c).copy(cachedAt=null)))
    }
}
