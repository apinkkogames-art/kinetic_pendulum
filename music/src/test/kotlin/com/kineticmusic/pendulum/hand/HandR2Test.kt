package com.kineticmusic.pendulum.hand

import com.kineticmusic.pendulum.music.*
import org.junit.Assert.*
import org.junit.Test
import kotlin.math.abs

class HandR2Test {
    @Test fun duplicateInitialLabelsRecoverFromConsistentModelEvidenceAndTwoHandsBecomeAudible() {
        val tracker=HandTrackStabilizer();val machine=StableGestureStateMachine(7,HandSettings(mode=HandMode.TWO))
        val commands=ArrayList<MusicCommand>()
        repeat(9) { n ->
            val t=n*50_000L
            fun observation(side: PhysicalHand,shift: Float): HandObservation {
                val h=HandFixtures.observation(2,t)
                return HandObservation(t,7,side,.99f,h.landmarks.map { it.copy(x=it.x+shift) })
            }
            val raw=listOf(observation(PhysicalHand.LEFT,-.2f),observation(if(n==0) PhysicalHand.LEFT else PhysicalHand.RIGHT,.2f))
            val stable=tracker.accept(raw,t)
            if(n>=3) assertEquals(setOf(PhysicalHand.LEFT,PhysicalHand.RIGHT),stable.map { it.physical }.toSet())
            commands+=machine.accept(HandFrame(t,7,stable),t).commands
        }
        assertEquals(1,commands.count { it.kind==CommandKind.CHORD })
        assertNotNull(machine.readyChord)
        assertFalse(commands.any { it.kind==CommandKind.RELEASE })
    }
    @Test fun tasksAnatomyTruthTableIsIndependentOfCameraPreviewAndUprightRotation() {
        for(front in listOf(false,true)) for(mirrored in listOf(false,true)) for(rotation in listOf(0,90,180,270)) {
            for(side in listOf(PhysicalHand.LEFT,PhysicalHand.RIGHT)) {
                val transform=ImageTransform(rotation,mirrored,front)
                val label=if(!mirrored) side else if(side==PhysicalHand.LEFT) PhysicalHand.RIGHT else PhysicalHand.LEFT
                assertEquals(side,HandednessResolver.physical(label,transform))
                assertEquals(PhysicalHand.UNKNOWN,HandednessResolver.physical(PhysicalHand.UNKNOWN,transform))
            }
        }
    }
    @Test fun allThirtyTwoFingerSubsetsAreClassifiedInPortraitAndLandscapePixelGeometry() {
        val open=HandFixtures.observation(5);val folded=HandFixtures.observation(0)
        for(mask in 0..31) for(aspect in listOf(.6f,.75f,1f)) {
            val points=folded.landmarks.toMutableList()
            if(mask and 1!=0) for(i in 1..4) points[i]=open.landmarks[i]
            for(n in 0..3) if(mask and (2 shl n)!=0) for(i in 5+n*4..8+n*4) points[i]=open.landmarks[i]
            val normalized=points.map { it.copy(y=it.y*aspect) }
            val result=FingerExtensionClassifier.classify(HandObservation(0,1,PhysicalHand.RIGHT,.99f,normalized,
                imageAspectRatio=aspect))
            assertFalse("mask=$mask aspect=$aspect",result.ambiguous)
            assertEquals(Integer.bitCount(mask),result.count)
        }
    }
    @Test fun labelJitterKeepsTrackAndCrossingDoesNotCreateNewRoleFromScreenPosition() {
        val tracker=HandTrackStabilizer()
        fun hand(side: PhysicalHand,t: Long,shift: Float): HandObservation {
            val h=HandFixtures.observation(3,t,hand=side)
            return HandObservation(t,7,side,.99f,h.landmarks.map { it.copy(x=it.x+shift) })
        }
        val first=tracker.accept(listOf(hand(PhysicalHand.LEFT,0,-.2f),hand(PhysicalHand.RIGHT,0,.2f)),0)
        val next=tracker.accept(listOf(hand(PhysicalHand.RIGHT,33_333,-.18f),hand(PhysicalHand.LEFT,33_333,.18f)),33_333)
        assertEquals(first.map { it.physical },next.map { it.physical })
        assertEquals(first.map { it.trackId },next.map { it.trackId })
        val renewed=tracker.accept(listOf(hand(PhysicalHand.RIGHT,500_000,-.2f)),500_000)
        assertEquals(PhysicalHand.RIGHT,renewed.single().physical)
        assertNotEquals(first[0].trackId,renewed[0].trackId)
    }
    @Test fun oneHandHandoverAndLiveRevoiceDoNotMuteOrRetriggerHeldChords() {
        val machine=StableGestureStateMachine(7,HandSettings())
        val events=ArrayList<MusicCommand>()
        repeat(100) { n -> val t=n*33_333L;events+=machine.accept(HandFixtures.frame(3,t),t).commands }
        assertEquals(1,events.count { it.kind==CommandKind.CHORD })
        events+=machine.touchPlay(3_333_000)
        events+=machine.configure(HandSettings(root=9,scale=ChordScale.MINOR,bank=ChordBank.B,program=Timbre.SYNTH),3_400_000)
        events+=machine.tick(3_700_000)
        repeat(5) { n -> val t=4_000_000L+n*50_000;events+=machine.accept(HandFixtures.frame(5,t,PhysicalHand.RIGHT),t).commands }
        assertEquals(3,events.count { it.kind==CommandKind.CHORD })
        assertTrue(events.zipWithNext().all { (a,b)->a.timeUs<=b.timeUs })
        events+=machine.stop(4_500_000)
        val renderer=HandPcmRenderer(events);val pcm=FloatArray(480)
        repeat(500) { renderer.render(pcm);assertTrue(pcm.all { it.isFinite() && abs(it)<=.92f }) }
        assertEquals(0,renderer.synth.voices)
    }
    @Test fun twentyProgramsReleaseAndSwitchWithoutSilentHeldChordOrClipping() {
        for(program in Timbre.programs) {
            val settings=HandSettings(program=program,volume=100)
            val synth=HandPcmSynth()
            synth.apply(MusicCommand(0,CommandKind.CHORD,5,Chords.triad(5,settings),settings),0)
            var max=0f
            repeat(24_000) { max=maxOf(max,abs(synth.sample(it.toLong()))) }
            assertTrue("$program",max>.001f && max<=.92f)
            synth.apply(MusicCommand(500_000,CommandKind.RELEASE,settings=settings),24_000)
            repeat(5000) { synth.sample(24_000L+it) }
            assertEquals(0,synth.voices)
        }
    }
}
