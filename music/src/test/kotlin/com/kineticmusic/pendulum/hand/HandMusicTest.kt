package com.kineticmusic.pendulum.hand

import com.kineticmusic.pendulum.music.*
import org.junit.Assert.*
import org.junit.Test
import kotlin.math.*

object HandFixtures {
    fun observation(count: Int,time: Long=0,session: Long=7,hand: PhysicalHand=PhysicalHand.LEFT,confidence: Float=.99f,rotation: Double=0.0): HandObservation {
        val p=MutableList(21) { Vec3(.5f,.85f) }
        p[0]=Vec3(.5f,.85f);p[1]=Vec3(.32f,.77f);p[2]=Vec3(.25f,.70f)
        p[3]=if(count==5) Vec3(.20f,.63f) else Vec3(.30f,.66f)
        p[4]=if(count==5) Vec3(.12f,.52f) else Vec3(.37f,.69f)
        listOf(5,9,13,17).forEachIndexed { n,m ->
            val x=.35f+n*.10f;p[m]=Vec3(x,.60f);p[m+1]=Vec3(x,.48f)
            p[m+2]=Vec3(x,if(n<min(count,4)) .36f else .57f)
            p[m+3]=Vec3(x,if(n<min(count,4)) .24f else .64f)
        }
        val rotated=p.map { val x=it.x-.5;val y=it.y-.5;Vec3((.5+x*cos(rotation)-y*sin(rotation)).toFloat(),(.5+x*sin(rotation)+y*cos(rotation)).toFloat()) }
        return HandObservation(time,session,hand,confidence,rotated,ImageTransform(inputMirrored=false,previewMirrored=false))
    }
    fun frame(count: Int,time: Long,hand: PhysicalHand=PhysicalHand.LEFT,session: Long=7)=HandFrame(time,session,listOf(observation(count,time,session,hand)))
}
class HandMusicTest {
    @Test fun cMajorBanksAreExactTriadsWithOctaveWrap() {
        val s=HandSettings()
        val expected=listOf(listOf(48,52,55),listOf(50,53,57),listOf(52,55,59),listOf(53,57,60),listOf(55,59,62))
        for(n in 1..5) assertEquals(expected[n-1],Chords.triad(n,s)!!.pitches)
        assertEquals(listOf(57,60,64),Chords.triad(1,s.copy(bank=ChordBank.B))!!.pitches)
        val b=Chords.triad(2,s.copy(bank=ChordBank.B))!!
        assertEquals(listOf(59,62,65),b.pitches);assertEquals("vii°",b.roman)
        assertEquals("ii",Chords.triad(2,s)!!.roman)
    }
    @Test fun minorBanksAllKeysAndQualities() {
        val minor=listOf(listOf(48,51,55),listOf(50,53,56),listOf(51,55,58),listOf(53,56,60),listOf(55,58,62))
        for(root in 0..11) for(bank in ChordBank.entries) for(scale in ChordScale.entries) for(n in 1..5) {
            val s=HandSettings(root,scale,bank)
            val c=Chords.triad(n,s)!!;val zero=Chords.triad(n,s.copy(root=0))!!
            assertEquals(zero.pitches.map { it+root },c.pitches)
            assertEquals(3,c.pitches.distinct().size);assertTrue(c.b>c.a && c.c>c.b)
            assertTrue(c.b-c.a in 3..4 && c.c-c.a in 6..7)
            if(scale==ChordScale.MINOR && bank==ChordBank.A) assertEquals(minor[n-1].map { it+root },c.pitches)
        }
        assertEquals(listOf(56,60,63),Chords.triad(1,HandSettings(scale=ChordScale.MINOR,bank=ChordBank.B))!!.pitches)
        assertEquals(listOf(58,62,65),Chords.triad(2,HandSettings(scale=ChordScale.MINOR,bank=ChordBank.B))!!.pitches)
        assertNull(Chords.triad(0,HandSettings()));assertNull(Chords.triad(6,HandSettings()))
    }
    @Test fun jointGeometryCountsZeroThroughFiveIncludingRotationAndThumb() {
        for(count in 0..5) for(rotation in listOf(0.0,PI/2,PI,-PI/2)) {
            val c=FingerExtensionClassifier.classify(HandFixtures.observation(count,rotation=rotation))
            assertFalse("count $count rotation $rotation",c.ambiguous);assertEquals(count,c.count)
        }
    }
    @Test fun lowConfidenceClippedDegenerateAndNaNJointsAreAmbiguous() {
        assertTrue(FingerExtensionClassifier.classify(HandFixtures.observation(5,confidence=.5f)).ambiguous)
        for(point in listOf(Vec3(Float.NaN,0f),Vec3(-.2f,.4f),Vec3(.5f,.5f))) {
            val h=HandObservation(0,7,PhysicalHand.LEFT,.99f,List(21) { point })
            assertTrue(FingerExtensionClassifier.classify(h).ambiguous)
        }
    }
    @Test fun thumbAloneIsOneAndInputListsCannotBeMutatedAfterSubmission() {
        val full=HandFixtures.observation(5);val folded=HandFixtures.observation(0)
        val points=folded.landmarks.toMutableList();for(i in 1..4) points[i]=full.landmarks[i]
        val hand=HandObservation(0,7,PhysicalHand.LEFT,.99f,points,ImageTransform(inputMirrored=false,previewMirrored=false))
        assertEquals(FingerCount(1,false),FingerExtensionClassifier.classify(hand))
        points[4]=Vec3(Float.NaN,0f);assertEquals(1,FingerExtensionClassifier.classify(hand).count)
        val list=mutableListOf(hand);val frame=HandFrame(0,7,list);list.clear();assertEquals(1,frame.hands.size)
    }
    @Test fun twoHandRightExpressionReallyChangesWhileLeftChordContinues() {
        val m=StableGestureStateMachine(7,HandSettings(mode=HandMode.TWO));val all=ArrayList<MusicCommand>()
        activate(m).also { all+=it }
        repeat(100) { n ->
            val t=300_000+n*50_000L
            val left=HandFixtures.observation(1,t)
            val right=HandFixtures.observation(0,t,hand=PhysicalHand.RIGHT)
            all+=m.accept(HandFrame(t,7,listOf(left,right)),t).commands
        }
        assertEquals(1,all.count { it.kind==CommandKind.CHORD })
        assertTrue(all.any { it.kind==CommandKind.EXPRESSION && it.expression.volume<.8f })
        assertFalse(all.any { it.kind==CommandKind.RELEASE })
    }
    @Test fun physicalIdentityIsIndependentOfPreviewAndScreenPosition() {
        for(preview in listOf(false,true)) for(rotation in listOf(0,90,180,270)) {
            assertEquals(PhysicalHand.LEFT,HandednessResolver.physical(PhysicalHand.LEFT,ImageTransform(rotation,false,preview)))
            assertEquals(PhysicalHand.RIGHT,HandednessResolver.physical(PhysicalHand.LEFT,ImageTransform(rotation,true,preview)))
        }
    }
    private fun activate(m: StableGestureStateMachine,count: Int=1,base: Long=0,hand: PhysicalHand=PhysicalHand.LEFT): List<MusicCommand> {
        val out=(0..5).flatMap { m.accept(HandFixtures.frame(count,base+it*50_000L,hand),base+it*50_000L).commands }
        return out
    }
    @Test fun tenThousandHeldFramesHaveExactlyOneAutomaticAttack() {
        val m=StableGestureStateMachine(7,HandSettings());val all=ArrayList<MusicCommand>()
        repeat(10_000) { i -> val t=i*33_333L;all+=m.accept(HandFixtures.frame(3,t),t).commands }
        assertEquals(1,all.count { it.kind==CommandKind.CHORD })
    }
    @Test fun changeDebouncedZeroAndStaleReleaseStopAreSafe() {
        val m=StableGestureStateMachine(7,HandSettings());assertEquals(1,activate(m).size)
        assertEquals(CommandKind.RELEASE,m.accept(HandFixtures.frame(5,300_000),300_000).commands.single().kind)
        activate(m,4,400_000);assertEquals(CommandKind.RELEASE,m.tick(1_000_001).first().kind)
        assertEquals(CommandKind.STOP,m.stop(1_100_000).last().kind);assertTrue(m.stop(1_150_000).isEmpty())
        assertTrue(activate(m,4,1_200_000).isEmpty())
    }
    @Test fun oldSessionsAndStaleFutureOrOutOfOrderCallbacksCannotAttack() {
        val m=StableGestureStateMachine(7,HandSettings())
        assertTrue(m.accept(HandFixtures.frame(5,0,session=8),0).commands.isEmpty())
        assertTrue(m.accept(HandFixtures.frame(5,500_000),0).commands.isEmpty())
        assertTrue(m.accept(HandFixtures.frame(5,0),500_000).commands.isEmpty())
        activate(m);assertTrue(m.accept(HandFixtures.frame(5,0),110_000).commands.isEmpty())
    }
    @Test fun bankKeyProgramRevoiceContinuouslyAndModeChangeReleases() {
        val m=StableGestureStateMachine(7,HandSettings());activate(m)
        val commands=m.configure(HandSettings(bank=ChordBank.B),300_000)
        assertEquals(listOf(CommandKind.CHORD,CommandKind.EXPRESSION),commands.map { it.kind })
        assertEquals(listOf(57,60,64),m.readyChord!!.pitches)
        assertFalse(m.configure(m.settings.copy(mode=HandMode.TWO),350_000).any { it.kind==CommandKind.CHORD })
    }
    @Test fun oneHandEitherHandTwoHandsOnlyPhysicalLeftAndNoRoleSwap() {
        assertTrue(activate(StableGestureStateMachine(7,HandSettings()),hand=PhysicalHand.RIGHT).any { it.kind==CommandKind.CHORD })
        val two=StableGestureStateMachine(7,HandSettings(mode=HandMode.TWO))
        assertFalse(activate(two,hand=PhysicalHand.RIGHT).any { it.kind==CommandKind.CHORD })
        assertTrue(activate(two,base=300_000).any { it.kind==CommandKind.CHORD })
        val right=HandFixtures.observation(5,610_000,hand=PhysicalHand.RIGHT)
        assertFalse(two.accept(HandFrame(610_000,7,listOf(right)),610_000).commands.any { it.kind==CommandKind.RELEASE })
        assertTrue(two.tick(920_001).any { it.kind==CommandKind.RELEASE })
    }
    @Test fun duplicateIdentitySuppressesAttacksAndExpiresSafely() {
        val m=StableGestureStateMachine(7,HandSettings());activate(m)
        val t=300_000L;val h=HandFixtures.observation(5,t)
        assertFalse(m.accept(HandFrame(t,7,listOf(h,h)),t).commands.any { it.kind==CommandKind.CHORD })
        assertEquals(CommandKind.RELEASE,m.tick(600_001).first().kind)
    }
    @Test fun expressionAxesSmoothBoundedAndLossReturnsAfterFreeze() {
        val e=ExpressionMapper()
        repeat(100) { e.update(it*33_333L,Vec3(0f,1f)) }
        assertTrue(e.value.volume<.26 && e.value.brightness<.01)
        val low=e.value;e.update(3_400_000,null);assertEquals(low,e.value)
        repeat(100) { e.update(3_700_000+it*33_333L,null) }
        assertTrue(e.value.volume>.99 && abs(e.value.brightness-.65)<.01)
        repeat(100) { e.update(7_100_000+it*33_333L,Vec3(1f,0f)) }
        assertTrue(e.value.volume<=1 && e.value.brightness>.99)
    }
    @Test fun ledgerRoundtripIsImmutableBoundedAndRejectsReplay() {
        val l=MusicLedger(2);l.add(MusicCommand(0,CommandKind.START));val snap=l.snapshot()
        l.add(MusicCommand(100,CommandKind.STOP));assertEquals(1,snap.size)
        assertEquals(l.snapshot(),MusicLedger.decode(l.encode()).snapshot())
        assertThrows(IllegalArgumentException::class.java) { l.add(MusicCommand(200,CommandKind.STOP)) }
        val other=MusicLedger();other.add(MusicCommand(100,CommandKind.START))
        assertThrows(IllegalArgumentException::class.java) { other.add(MusicCommand(0,CommandKind.STOP)) }
        assertFalse(l.encode().contains("landmark"));assertFalse(l.encode().contains("image"))
    }
    private fun events(brightness: Float=.65f): List<MusicCommand> {
        val s=HandSettings(program=Timbre.SYNTH,brightness=brightness)
        return listOf(MusicCommand(0,CommandKind.START,settings=s),
            MusicCommand(100_000,CommandKind.CHORD,1,Chords.triad(1,s),s,Expression(brightness=brightness)),
            MusicCommand(900_000,CommandKind.RELEASE,settings=s),MusicCommand(1_100_000,CommandKind.STOP,settings=s))
    }
    private fun pcm(events: List<MusicCommand>,block: Int=512): FloatArray {
        val r=HandPcmRenderer(events);val out=FloatArray(72_000);var index=0
        while(index<out.size) { val b=FloatArray(minOf(block,out.size-index));r.render(b);b.copyInto(out,index);index+=b.size }
        assertEquals(0,r.synth.voices);return out
    }
    @Test fun brightnessChangesRealPcmWithNoNaNClippingAndExactRepeatability() {
        val a=pcm(events(0f));val b=pcm(events(1f))
        assertTrue(a.indices.sumOf { abs(a[it]-b[it]).toDouble() }/a.size>.002)
        assertArrayEquals(b,pcm(events(1f),137),0f)
        assertTrue(b.all { it.isFinite() && abs(it)<=.92f });assertTrue(b.sliceArray(55_000 until 72_000).all { it==0f })
    }
    @Test fun heldChordSustainsBeyondFourSecondsWithoutAnotherAttack() {
        val s=HandSettings();val r=HandPcmRenderer(listOf(MusicCommand(0,CommandKind.CHORD,1,Chords.triad(1,s),s)))
        val block=FloatArray(480);repeat(600) { r.render(block) }
        assertEquals(1,r.synth.attacks);assertEquals(3,r.synth.voices);assertTrue(block.any { abs(it)>.001f })
    }
    @Test fun rapidChangesCannotOverflowVoiceSlotsAndStopClears() {
        val r=HandPcmSynth();val s=HandSettings();var frame=0L
        repeat(100) { n ->
            r.apply(MusicCommand(HandTimebase.timeUs(frame),CommandKind.CHORD,n%5+1,Chords.triad(n%5+1,s),s),frame)
            repeat(100) { r.sample(frame++) };assertTrue(r.voices<=12)
        }
        r.apply(MusicCommand(HandTimebase.timeUs(frame),CommandKind.STOP),frame)
        repeat(5000) { r.sample(frame++) };assertEquals(0,r.voices)
    }
    @Test fun recordingSliceCarriesHeldChordExpressionAndQuantizesClock() {
        val original=events();val slice=HandTimebase.recording(original,200_000,1_000_000)
        assertEquals(CommandKind.CHORD,slice[1].kind);assertEquals(0,slice[1].timeUs)
        assertEquals(700_000,slice.first { it.kind==CommandKind.RELEASE }.timeUs)
        assertEquals(48_000,HandTimebase.frame(1_000_000));assertEquals(1,HandTimebase.frame(1))
        assertTrue(slice.zipWithNext().all { (a,b)->a.timeUs<=b.timeUs })
    }
    @Test fun templatesAreMateriallyDifferentAndCanonicalCatalogsRemain() {
        assertEquals(3,HandPresets.entries.map { it.settings.program }.distinct().size)
        assertEquals(20,Timbre.programs.size);assertEquals(12,SongCatalog.entries.size)
        assertEquals(3,HandPresets.entries.map { it.settings.root }.distinct().size)
    }
}
