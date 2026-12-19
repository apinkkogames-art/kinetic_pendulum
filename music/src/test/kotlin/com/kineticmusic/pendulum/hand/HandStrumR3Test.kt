package com.kineticmusic.pendulum.hand

import com.kineticmusic.pendulum.music.*
import org.junit.Assert.*
import org.junit.Test
import kotlin.math.*

/** Current owner override: 1–4 stable fingers play without touch or mandatory motion. */
class HandStrumR3Test {
    private fun frame(t: Long,count: Int=4,side: PhysicalHand=PhysicalHand.LEFT,id: Int=side.ordinal,
        transform: ImageTransform=ImageTransform(previewMirrored=false)): HandFrame {
        val h=HandFixtures.observation(count,t,hand=side)
        val points=h.landmarks.map { p -> when(transform.rotationDegrees) {
            90->Vec3(p.y,1-p.x);180->Vec3(1-p.x,1-p.y);270->Vec3(1-p.y,p.x);else->p
        } }
        return HandFrame(t,7,listOf(HandObservation(t,7,side,.99f,points,transform,id)))
    }
    private fun feed(m: StableGestureStateMachine,t: Long,count: Int=4,side: PhysicalHand=PhysicalHand.LEFT)=
        m.accept(frame(t,count,side),t).commands
    private fun pose(m: StableGestureStateMachine,count: Int=4,base: Long=0,side: PhysicalHand=PhysicalHand.LEFT)=
        (0..5).flatMap { feed(m,base+it*50_000L,count,side) }
    private fun chords(events: List<MusicCommand>)=events.count { it.kind==CommandKind.CHORD }
    @Test fun eachStaticOneToFourPlaysOnceWithoutTouchOrMotionAndSustains() {
        for(count in 1..4) {
            val m=StableGestureStateMachine(7,HandSettings())
            val events=(0..240).flatMap { feed(m,it*50_000L,count) }
            assertEquals(1,chords(events));assertEquals(Chords.triad(count,m.settings),m.heldChord)
            val r=HandPcmRenderer(events);val b=FloatArray(480);repeat(1200) { r.render(b) }
            assertEquals(1,r.synth.attacks);assertTrue(b.any { abs(it)>.001f })
        }
    }
    @Test fun stationaryFingerSequenceChangesChordsWithoutAnIntermediateRelease() {
        val m=StableGestureStateMachine(7,HandSettings());val all=ArrayList<MusicCommand>()
        for((i,count) in listOf(1,2,3,4,3,1).withIndex()) {
            all+=pose(m,count,i*300_000L)
            assertEquals(Chords.triad(count,m.settings),m.heldChord)
        }
        assertEquals(6,chords(all));assertFalse(all.any { it.kind==CommandKind.RELEASE })
        val r=HandPcmRenderer(all);val b=FloatArray(480)
        repeat(200) { r.render(b);if(it>20) assertTrue(b.any { abs(it)>.0001f }) }
    }
    @Test fun countChangeKeepsPreviousChordUntilNewPoseIsStable() {
        val m=StableGestureStateMachine(7,HandSettings());pose(m,1)
        assertEquals(0,chords(feed(m,300_000,3)))
        assertEquals(Chords.triad(1,m.settings),m.heldChord)
        assertEquals(0,chords(feed(m,350_000,3)))
        val events=feed(m,450_000,3)
        assertEquals(1,chords(events));assertFalse(events.any { it.kind==CommandKind.RELEASE })
        assertEquals(Chords.triad(3,m.settings),m.heldChord)
    }
    @Test fun oneFrameClassificationJitterDoesNotInterruptOrReattack() {
        val m=StableGestureStateMachine(7,HandSettings());pose(m,4)
        val events=feed(m,300_000,3)+feed(m,350_000,4)+pose(m,4,400_000)
        assertTrue(events.isEmpty());assertEquals(Chords.triad(4,m.settings),m.heldChord)
    }
    @Test fun fiveOpenImmediatelyStopsAndCannotTouchOrMotionPlay() {
        val m=StableGestureStateMachine(7,HandSettings());pose(m,3)
        assertTrue(feed(m,300_000,5).any { it.kind==CommandKind.RELEASE })
        assertNull(m.heldChord);assertNull(m.readyChord);assertTrue(m.touchPlay(310_000).isEmpty())
        assertEquals(0,chords((7..240).flatMap { feed(m,it*50_000L,5) }))
    }
    @Test fun initialOpenFiveIsSilentInSynthAndLedger() {
        val m=StableGestureStateMachine(7,HandSettings());val events=(0..240).flatMap { feed(m,it*50_000L,5) }
        assertEquals(0,chords(events));assertNull(m.readyChord)
        val r=HandPcmRenderer(events);val b=FloatArray(512);repeat(1200) { r.render(b);assertTrue(b.all { it==0f }) }
        assertEquals(0,chords(HandTimebase.recording(events,0,1_000_000)))
    }
    @Test fun openThenFistPlaysFifthOnceThenOneToFourContinueAutomatically() {
        val m=StableGestureStateMachine(7,HandSettings());pose(m,5)
        assertEquals(1,chords(pose(m,0,300_000)));assertEquals(Chords.triad(5,m.settings),m.heldChord)
        assertEquals(0,chords(pose(m,0,600_000)))
        val transition=pose(m,2,900_000)
        assertEquals(1,chords(transition));assertFalse(transition.any { it.kind==CommandKind.RELEASE })
        assertEquals(Chords.triad(2,m.settings),m.heldChord)
    }
    @Test fun closedFistEntryWithoutFreshOpenStaysSafeAndOpenStopsAgain() {
        val m=StableGestureStateMachine(7,HandSettings());assertEquals(0,chords(pose(m,0)))
        pose(m,5,300_000);assertEquals(1,chords(pose(m,0,600_000)))
        assertTrue(feed(m,900_000,5).any { it.kind==CommandKind.RELEASE })
    }
    @Test fun touchReleaseLatchesUntilPoseChangesAndTouchPlayRemainsOptional() {
        val m=StableGestureStateMachine(7,HandSettings());pose(m,3)
        assertTrue(m.touchRelease(300_000).any { it.kind==CommandKind.RELEASE })
        assertEquals(0,chords(pose(m,3,350_000)));assertNull(m.heldChord)
        assertEquals(1,chords(m.touchPlay(610_000)));assertNotNull(m.heldChord)
        m.touchRelease(620_000);assertEquals(1,chords(pose(m,2,650_000)))
    }
    @Test fun briefFiveGlitchStopsThenSameStablePoseCanResumeWithoutTouch() {
        val m=StableGestureStateMachine(7,HandSettings());pose(m,4)
        assertTrue(feed(m,300_000,5).any { it.kind==CommandKind.RELEASE })
        assertEquals(1,chords(pose(m,4,350_000)))
    }
    @Test fun cameraGapAndStaleResultCannotLatchAutomaticPoseOff() {
        for(stale in listOf(false,true)) {
            val m=StableGestureStateMachine(7,HandSettings());pose(m,4)
            if(stale) assertEquals(0,chords(m.accept(frame(260_000,4),450_000).commands))
            assertEquals(0,chords(pose(m,4,500_000)));assertNotNull(m.heldChord)
            assertEquals(1,chords(pose(m,3,800_000)))
        }
    }
    @Test fun lossReleasesThenFreshStableOneToFourResumesWithoutTouch() {
        val m=StableGestureStateMachine(7,HandSettings());pose(m,2)
        assertTrue(m.tick(600_001).any { it.kind==CommandKind.RELEASE })
        assertEquals(1,chords(pose(m,2,700_000)));assertNotNull(m.heldChord)
        assertTrue(m.stop(1_000_000).any { it.kind==CommandKind.STOP })
        assertEquals(0,chords(pose(m,4,1_100_000)))
    }
    @Test fun bothPhysicalHandsPlayWithoutMotionInOneHandAcrossRotationAndMirror() {
        for(side in listOf(PhysicalHand.LEFT,PhysicalHand.RIGHT)) for(mirror in listOf(false,true)) for(rotation in listOf(0,90,180,270)) {
            val m=StableGestureStateMachine(7,HandSettings());val tr=ImageTransform(rotation,previewMirrored=mirror)
            val events=(0..8).flatMap { n -> val t=n*50_000L;m.accept(frame(t,3,side,transform=tr),t).commands }
            assertEquals(1,chords(events));assertNotNull(m.heldChord)
        }
    }
    @Test fun twoHandsLeftPlaysAtNeutralGainAndRightOnlyNeverAttacks() {
        for(side in listOf(PhysicalHand.LEFT,PhysicalHand.RIGHT)) {
            val m=StableGestureStateMachine(7,HandSettings(mode=HandMode.TWO));val events=pose(m,3,side=side)
            assertEquals(if(side==PhysicalHand.LEFT) 1 else 0,chords(events))
            if(side==PhysicalHand.LEFT) assertEquals(1f,events.single { it.kind==CommandKind.CHORD }.expression.volume,0f)
        }
    }
    @Test fun rightExpressionIsBoundedAndCannotSwitchLeftChord() {
        val m=StableGestureStateMachine(7,HandSettings(mode=HandMode.TWO));pose(m,3);val events=ArrayList<MusicCommand>()
        for(n in 6..60) {
            val t=n*50_000L;val left=frame(t,3).hands.single();val right=frame(t,5,PhysicalHand.RIGHT).hands.single()
            events+=m.accept(HandFrame(t,7,listOf(left,right)),t).commands
        }
        assertEquals(0,chords(events));assertNotNull(m.heldChord)
        assertTrue(events.any { it.kind==CommandKind.EXPRESSION });assertTrue(events.all { it.expression.volume>=.25f })
    }
    @Test fun musicalSettingsCrossfadeHeldChordAndDoNotUnmuteTouchRelease() {
        val m=StableGestureStateMachine(7,HandSettings());pose(m,3)
        val events=m.configure(m.settings.copy(root=5,program=Timbre.WARM_GLASS),300_000)
        assertEquals(1,chords(events));assertFalse(events.any { it.kind==CommandKind.RELEASE })
        assertEquals(Chords.triad(3,m.settings),m.heldChord)
        m.touchRelease(350_000);assertEquals(0,chords(m.configure(m.settings.copy(root=7),400_000)))
        assertEquals(0,chords(pose(m,3,450_000)))
    }
    @Test fun modeChangeReleasesAndRequiresNewEligibleStablePose() {
        val m=StableGestureStateMachine(7,HandSettings());pose(m,3,side=PhysicalHand.RIGHT)
        assertTrue(m.configure(m.settings.copy(mode=HandMode.TWO),300_000).any { it.kind==CommandKind.RELEASE })
        assertEquals(0,chords(pose(m,3,350_000,PhysicalHand.RIGHT)))
        assertEquals(1,chords(pose(m,3,700_000)))
    }
    @Test fun invalidOldFutureAndOutOfOrderFramesCannotAttack() {
        val m=StableGestureStateMachine(7,HandSettings())
        assertEquals(0,chords(m.accept(frame(1_000_000),0).commands))
        assertEquals(0,chords(m.accept(frame(0),500_000).commands))
        val h=frame(600_000).hands.single();assertEquals(0,chords(m.accept(HandFrame(600_000,8,listOf(h)),600_000).commands))
        pose(m,3,700_000);assertEquals(0,chords(m.accept(frame(710_000,4),1_000_000).commands))
    }
    @Test fun duplicateAndAnatomicalSwapCannotInventChord() {
        val m=StableGestureStateMachine(7,HandSettings());pose(m,3)
        val h=frame(300_000).hands.single();assertEquals(0,chords(m.accept(HandFrame(300_000,7,listOf(h,h)),300_000).commands))
        assertEquals(0,chords(m.accept(frame(350_000,4,PhysicalHand.RIGHT,id=0),350_000).commands));assertNull(m.heldChord)
    }
    @Test fun shortPoseDisagreementsRemainSilentBeforeFirstStableSelection() {
        val m=StableGestureStateMachine(7,HandSettings())
        val events=(0..99).flatMap { feed(m,it*50_000L,it%4+1) }
        assertEquals(0,chords(events));assertNull(m.heldChord)
    }
    @Test fun automaticCommandsRecordThroughTheSameLedgerAndQuantizedSynth() {
        val m=StableGestureStateMachine(7,HandSettings());val commands=pose(m,1)+pose(m,2,300_000)+feed(m,600_000,5)+m.stop(700_000)
        val ledger=MusicLedger();commands.forEach(ledger::add);assertEquals(commands,MusicLedger.decode(ledger.encode()).snapshot())
        assertEquals(2,chords(commands));val r=HandPcmRenderer(commands);val b=FloatArray(480)
        repeat(100) { r.render(b) };assertEquals(2,r.synth.attacks);assertEquals(0,r.synth.voices)
    }
    @Test fun allProgramsRapidIntentionalCommandsHaveFiniteHeadroomAndExactBlockParity() {
        for(program in Timbre.programs) for(volume in listOf(60,70,100)) {
            val s=HandSettings(program=program,volume=volume)
            val events=(0..8).map { n -> MusicCommand(n*220_000L,CommandKind.CHORD,n%5+1,Chords.triad(n%5+1,s),s) }+MusicCommand(2_000_000,CommandKind.STOP)
            fun render(blockSize: Int): FloatArray {
                val renderer=HandPcmRenderer(events);val result=FloatArray(105_600)
                var i=0;while(i<result.size) { val b=FloatArray(minOf(blockSize,result.size-i));renderer.render(b);b.copyInto(result,i);i+=b.size }
                assertEquals(0,renderer.synth.voices);return result
            }
            val pcm=render(512);assertTrue(pcm.all { it.isFinite() && abs(it)<=.92f })
            assertTrue(pcm.any { abs(it)>.01f });assertArrayEquals(pcm,render(137),0f)
        }
    }
}
