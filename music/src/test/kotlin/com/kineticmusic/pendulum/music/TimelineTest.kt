package com.kineticmusic.pendulum.music

import org.junit.Assert.*
import org.junit.Test

class TimelineTest {
    @Test fun adjacentWindowsAndTieOrder() {
        for (c in listOf(Composition(), Composition(balls=12,bpm=180,delta=4))) {
            val t = EventTimeline(c)
            val all = t.events(0, 10_000_000_000)
            assertEquals(all, (0 until 100).flatMap { t.events(it * 100_000_000L, (it+1) * 100_000_000L) })
            assertEquals(all.distinct(), all)
            val crossing = all[10].timeNanos
            assertEquals(all, t.events(0,crossing) + t.events(crossing,10_000_000_000))
            assertTrue(all.zipWithNext().all { (a,b) -> a.timeNanos < b.timeNanos ||
                (a.timeNanos == b.timeNanos && a.ballIndex < b.ballIndex) })
        }
    }
    @Test fun pauseResumeReset() {
        var now = 100L
        val t = MonotonicTransport { now }
        t.play(); now += 500; assertEquals(500L,t.positionNanos())
        t.pause(); now += 1000; assertEquals(500L,t.positionNanos())
        t.play(); now += 200; assertEquals(700L,t.positionNanos())
        t.reset(); assertFalse(t.playing); assertEquals(0L,t.positionNanos())
    }
    @Test fun pcmBlockBoundariesAndAudibleSignal() {
        val c = Composition(balls=12,bpm=180,delta=4)
        val whole=FloatArray(96_000); PcmSynth(c,48_000).render(0,whole)
        val split=FloatArray(96_000); val synth=PcmSynth(c,48_000)
        var start=0
        while (start<split.size) {
            val block=FloatArray(minOf(257,split.size-start)); synth.render(start.toLong(),block)
            block.copyInto(split,start); start+=block.size
        }
        assertArrayEquals(whole,split,0f)
        assertTrue(whole.any { kotlin.math.abs(it)>0.01f })
        assertTrue(whole.all { it.isFinite() && kotlin.math.abs(it)<1 })
        val resumed=FloatArray(800); PcmSynth(c,48000,64000).render(64000,resumed)
        assertArrayEquals(whole.copyOfRange(64000,64800),resumed,0f)
        val other=FloatArray(96_000); PcmSynth(c.copy(timbre=Timbre.CRYSTAL_BELL),48000).render(0,other)
        assertFalse(whole.contentEquals(other))
    }
}
