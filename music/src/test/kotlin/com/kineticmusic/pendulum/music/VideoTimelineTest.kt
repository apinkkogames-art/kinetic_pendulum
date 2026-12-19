package com.kineticmusic.pendulum.music

import org.junit.Assert.*
import org.junit.Test
import java.io.ByteArrayOutputStream

class VideoTimelineTest {
    @Test fun allDurationsHaveExactCadenceAndCommonOrigin() {
        for(seconds in WavFormat.durations) {
            val frames=VideoTimeline.frameCount(seconds)
            assertEquals(seconds*30,frames)
            assertEquals(0L,VideoTimeline.frameNanos(0))
            for(i in 0 until frames) {
                assertEquals(i*1_000_000_000L/30,VideoTimeline.frameNanos(i.toLong()))
                assertEquals(i*1_000_000L/30,VideoTimeline.sampleMicros(i*1600L))
            }
            assertEquals(seconds*1_000_000L,VideoTimeline.sampleMicros(seconds*48000L))
        }
    }
    @Test fun snapshotAndAllPatternsShareTheSameEventOrigin() {
        for(p in AnimationPattern.entries) {
            val original=Composition(pattern=p.id,bpm=107)
            val frozen=original.copy(); val edit=original.copy(bpm=30)
            assertNotEquals(edit,frozen)
            val phase=PhaseSnapshot(frozen)
            for(t in listOf(0L,7_500_000_000L,14_966_666_666L))
                for(ball in 0 until frozen.balls)
                    assertEquals(TempoPolicy.angle(frozen,ball,t),phase.angle(ball,t),1e-12)
        }
    }
    @Test fun sharedGateRejectsOtherFormatWithoutReleasingOwner() {
        val gate=ExportGate(); assertTrue(gate.tryAcquire()); assertFalse(gate.tryAcquire())
        assertTrue(gate.active); gate.release(); assertTrue(gate.tryAcquire()); gate.release()
    }
    @Test fun developmentPcmPathPreservesProductionWavPayload() {
        val c=Composition(timbre=Timbre.KOTO,masterVolume=37)
        val raw=ByteArrayOutputStream()
        OfflinePcmRenderer().renderFrames(c,15*48000L,RenderCancellation(),sink={ b,n -> raw.write(b,0,n) })
        val wav=ByteArrayOutputStream(); OfflineWavRenderer().render(c,15,wav)
        assertArrayEquals(raw.toByteArray(),wav.toByteArray().copyOfRange(44,wav.size()))
    }
}
