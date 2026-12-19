package com.kineticmusic.pendulum.music

import org.junit.Assert.*
import org.junit.Test
import kotlin.math.*

class RealtimeAudioTest {
    @Test fun normalLevelSineAvoidsBaselineAddedHarmonics() {
        val n=4800
        fun harmonic(h: Int,stage: (Double)->Double): Double {
            var a=0.0;var b=0.0
            repeat(n) { i ->
                val phase=2*PI*1000*i/48000
                val value=stage(.75*sin(phase))
                a+=value*cos(h*phase);b+=value*sin(h*phase)
            }
            return hypot(a,b)*2/n
        }
        val old: (Double)->Double={ .92*tanh(it) }
        val current: (Double)->Double={ OutputGain.sample(it).toDouble() }
        val oldThd=sqrt((2..9).sumOf { harmonic(it,old).pow(2) })/harmonic(1,old)
        val newThd=sqrt((2..9).sumOf { harmonic(it,current).pow(2) })/harmonic(1,current)
        assertTrue("baseline THD diagnostic",oldThd>.02)
        assertTrue("normal-level stage must remain linear",newThd<1e-6)
        assertTrue(harmonic(1,current)>.5) // Not a silence/inaudible-gain workaround.
    }
    @Test fun overloadHasHeadroomAndNoFullScaleClipping() {
        var previous=0f
        repeat(20001) { i ->
            val input=i/1000.0
            val output=OutputGain.sample(input)
            assertTrue(output.isFinite() && output>=previous && output<=.920001f)
            assertEquals(-output,OutputGain.sample(-input),0f)
            previous=output
        }
        assertEquals(.8f,OutputGain.sample(1.0),0f)
        assertTrue(abs(OutputGain.sample(1.000001)-OutputGain.sample(.999999))<.00001)
    }
    @Test fun denseThreeLayerScoreKeepsSampleExactBlockAndSeekParity() {
        val original=SongCatalog.entries.first().score
        val notes=(0 until original.totalTicks step 120).flatMap { tick ->
            (0..2).map { layer -> SongNote(tick,60,48+layer*7,127,layer) }
        }.take(384)
        // Spread the bounded stress events across every section.
        val distributed=notes.mapIndexed { index,n -> n.copy(tick=(index/3)*240) }.filter { it.tick+it.length<=original.totalTicks }
        val score=SongArrangement("dense_r2",1,original.meter,original.sourceRoot,original.sourceScale,original.totalTicks,original.sections,distributed)
        val c=SongCatalog.entries.first().defaults.copy(arrangement=score,timbre=Timbre.SITAR,masterVolume=100,bpm=180)
        val frames=48000*6
        fun render(size: Int): FloatArray {
            val synth=PcmSynth(c,48000);val all=FloatArray(frames);var start=0
            while(start<frames) { val block=FloatArray(minOf(size,frames-start));synth.render(start.toLong(),block);block.copyInto(all,start);start+=block.size }
            return all
        }
        val expected=render(512)
        assertArrayEquals(expected,render(4096),0f)
        val at=240177L;val actual=FloatArray(512)
        PcmSynth(c,48000,at).render(at,actual)
        assertArrayEquals(expected.copyOfRange(at.toInt(),at.toInt()+512),actual,0f)
        assertTrue(expected.any { abs(it)>.05f })
    }
    @Test fun mutePreservesPhaseAndUnmuteUsesCurrentNoteAges() {
        val c=Composition(balls=12,bpm=180,delta=4,timbre=Timbre.TABLA,masterVolume=0)
        val synth=PcmSynth(c,48000);val silent=FloatArray(48000)
        synth.render(0,silent);assertTrue(silent.all { it==0f })
        val transition=synth.update(c.copy(masterVolume=100),48000)
        assertEquals(PhaseSnapshot(c).phase(3,1_000_000_000),transition.phase(3,1_000_000_000),0.0)
        val next=FloatArray(48000);synth.render(48000,next)
        assertTrue(next.any { abs(it)>.01f });assertTrue(next.all { it.isFinite() && abs(it)<.921f })
    }
}
