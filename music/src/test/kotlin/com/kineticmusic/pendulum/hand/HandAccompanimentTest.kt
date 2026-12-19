package com.kineticmusic.pendulum.hand

import com.kineticmusic.pendulum.music.*
import org.junit.Assert.*
import org.junit.Test
import kotlin.math.abs

class HandAccompanimentTest {
    private fun settings(style: AccompanimentStyle=AccompanimentStyle.PAD,program: Timbre=Timbre.WARM_GLASS)=
        HandSettings(accompaniment=AccompanimentSettings(true,style,program))
    private fun chord(s: HandSettings,t: Long=0,count: Int=1)=MusicCommand(t,CommandKind.CHORD,count,Chords.triad(count,s),s)
    private fun render(events: List<MusicCommand>,frames: Int=144_000,block: Int=512): FloatArray {
        val r=HandPcmRenderer(events);val out=FloatArray(frames);var i=0
        while(i<frames) { val b=FloatArray(minOf(block,frames-i));r.render(b);b.copyInto(out,i);i+=b.size }
        return out
    }
    @Test fun optionalDefaultsAreLowerAndLegacyPreferenceAndLedgerRemainReadable() {
        val defaults=AccompanimentSettings();assertFalse(defaults.enabled);assertEquals(30,defaults.volume);assertEquals(-12,defaults.octave)
        val legacy="0|MAJOR|A|ONE|PIANO|70|0.65"
        assertEquals(HandSettings(),HandSettingsCodec.decode(legacy))
        val s=settings(AccompanimentStyle.ARPEGGIO,Timbre.HARP)
        assertEquals(s,HandSettingsCodec.decode(HandSettingsCodec.encode(s)))
        val l=MusicLedger();l.add(chord(s));assertEquals(l.snapshot(),MusicLedger.decode(l.encode()).snapshot())
        val old="HAND1\n0|CHORD|1|0|48|52|55|MAJOR|0|MAJOR|A|ONE|PIANO|70|0.65|1.0|0.65"
        assertFalse(MusicLedger.decode(old).snapshot().single().settings.accompaniment.enabled)
        val unknown=HandSettingsCodec.encode(s).replace("ARPEGGIO","FUTURE_STYLE")
        assertFalse(HandSettingsCodec.decode(unknown).accompaniment.enabled)
    }
    @Test fun allRootsBanksScalesAndRegistersUseOnlyExactChordPitches() {
        for(root in 0..11) for(scale in ChordScale.entries) for(bank in ChordBank.entries) for(register in listOf(-24,-12,0)) for(n in 1..5) {
            val s=settings().copy(root=root,scale=scale,bank=bank,accompaniment=settings().accompaniment.copy(octave=register))
            val synth=HandPcmSynth();synth.apply(chord(s,count=n),0)
            assertEquals(Chords.triad(n,s)!!.pitches.map { it+register },synth.accompanimentNotes)
            assertEquals(3,synth.accompanimentVoices)
        }
    }
    @Test fun enabledStylesAreAudibleDifferentDeterministicAndShareExactBlockSchedule() {
        val waves=ArrayList<FloatArray>()
        for(style in AccompanimentStyle.entries) {
            val s=settings(style);val events=listOf(chord(s),MusicCommand(2_500_000,CommandKind.STOP))
            val a=render(events);assertArrayEquals(a,render(events,block=137),0f)
            val off=render(events.map { it.copy(settings=it.settings.copy(accompaniment=AccompanimentSettings())) })
            assertTrue(a.indices.sumOf { abs(a[it]-off[it]).toDouble() }/a.size>.001)
            assertTrue(a.all { it.isFinite() && abs(it)<=.92f });assertTrue(a.takeLast(10_000).all { it==0f });waves+=a
        }
        assertFalse(waves[0].contentEquals(waves[1]));assertFalse(waves[1].contentEquals(waves[2]))
    }
    @Test fun pulseAndArpeggioHaveExactRationalSampleOnsetsWithoutCumulativeDrift() {
        for(style in listOf(AccompanimentStyle.PULSE,AccompanimentStyle.ARPEGGIO)) for(bpm in listOf(60,96,127,160)) {
            val s=settings(style).let { it.copy(accompaniment=it.accompaniment.copy(bpm=bpm)) }
            val r=HandPcmSynth();r.apply(chord(s),0);val denominator=bpm*(if(style==AccompanimentStyle.ARPEGGIO) 2 else 1)
            var expectedIndex=1L
            for(frame in 0L until 288_000) {
                val previous=r.accompanimentAttacks;r.sample(frame)
                if(r.accompanimentAttacks>previous) {
                    assertEquals((expectedIndex*48_000*60+denominator-1)/denominator,frame);expectedIndex++
                }
            }
            assertTrue(expectedIndex>5)
        }
    }
    @Test fun silenceAndOpenStopAlwaysApplyToBothParts() {
        for(style in AccompanimentStyle.entries) {
            val s=settings(style);val m=StableGestureStateMachine(7,s)
            val idle=(0..220).flatMap { val t=it*50_000L;m.accept(HandFixtures.frame(5,t),t).commands }
            assertTrue(render(idle).all { it==0f });assertTrue(m.touchPlay(11_000_000).isEmpty())
            val events=ArrayList<MusicCommand>();events+=chord(s)
            events+=MusicCommand(1_000_000,CommandKind.RELEASE,settings=s)
            val renderer=HandPcmRenderer(events);val b=FloatArray(480);repeat(150) { renderer.render(b) }
            assertEquals(0,renderer.synth.voices);assertEquals(0,renderer.synth.accompanimentVoices);assertTrue(b.all { it==0f })
        }
    }
    @Test fun liveSettingsCannotStartAccompanimentUntilNextRealChord() {
        val off=HandSettings();val on=settings(AccompanimentStyle.ARPEGGIO)
        val r=HandPcmSynth();r.apply(chord(off),0);r.apply(MusicCommand(100_000,CommandKind.EXPRESSION,settings=on),4800)
        for(frame in 0L until 48_000) r.sample(frame)
        assertEquals(0,r.accompanimentAttacks)
        r.apply(chord(on,1_000_000),48_000);assertTrue(r.accompanimentAttacks>0)
        r.apply(MusicCommand(1_100_000,CommandKind.EXPRESSION,settings=off),52_800)
        for(frame in 48_000L until 60_000) r.sample(frame)
        assertEquals(0,r.accompanimentVoices)
    }
    @Test fun carriedRecordingPreservesArpeggioPhaseAndDoesNotStartPendingEnabledPart() {
        val s=settings(AccompanimentStyle.ARPEGGIO)
        val source=listOf(chord(s))
        val cut=HandTimebase.recording(source,1_000_000,1_000_000)
        assertEquals(1_000_000,cut.single { it.kind==CommandKind.CHORD }.carriedAgeUs)
        val whole=render(source,frames=96_000).copyOfRange(48_000,96_000)
        val slice=render(cut,frames=48_000)
        for(i in 2000 until 48_000) assertEquals("frame $i",whole[i],slice[i],.00001f)
        val off=HandSettings();val pending=listOf(chord(off),MusicCommand(500_000,CommandKind.EXPRESSION,settings=s))
        val pendingCut=HandTimebase.recording(pending,1_000_000,1_000_000)
        assertFalse(pendingCut.single { it.kind==CommandKind.CHORD }.settings.accompaniment.enabled)
    }
    @Test fun everyAccompanimentProgramRetainsHeadroomAndClearsOnStop() {
        for(program in Timbre.programs) for(style in AccompanimentStyle.entries) {
            val s=settings(style,program).let { it.copy(volume=100,accompaniment=it.accompaniment.copy(volume=100,bpm=160)) }
            val renderer=HandPcmRenderer(listOf(chord(s),chord(s,400_000,4),MusicCommand(900_000,CommandKind.STOP)))
            val b=FloatArray(480);var peak=0f
            repeat(120) { renderer.render(b);assertTrue(b.all { it.isFinite() && abs(it)<=.92f });peak=maxOf(peak,b.maxOf { abs(it) });assertTrue(renderer.synth.voices<=24) }
            assertTrue(peak>.01f);assertEquals(0,renderer.synth.voices)
        }
    }
}
