package com.kineticmusic.pendulum.music

import org.junit.Assert.*
import org.junit.Test
import java.io.File
import javax.sound.sampled.*
import kotlin.math.*

class RemediationTest {
    @Test fun continuousPhaseAndHalfOpenLiveBoundary() {
        val old=PhaseSnapshot(Composition())
        assertEquals(EventTimeline(Composition()).events(0,10_000_000_000L),old.events(0,10_000_000_000L))
        val boundary=1_234_567_890L
        val next=old.transition(Composition(balls=12,bpm=180,delta=4),boundary)
        for(i in 0..11) assertEquals(old.angle(i,boundary),next.angle(i,boundary),1e-12)
        val events=next.events(boundary,boundary+2_000_000_000L)
        val split=next.events(boundary,boundary+1_000_000_000L)+next.events(boundary+1_000_000_000L,boundary+2_000_000_000L)
        assertEquals(events,split)
        assertEquals(events.size,events.distinct().size)
        for(e in events) assertEquals(0.0,next.angle(e.ballIndex,e.timeNanos),1e-7)
        assertTrue(next.phase(0,boundary+100_000_000)>old.phase(0,boundary+100_000_000))
    }
    @Test fun legacyFieldsRemainReadable() {
        val fields=mapOf("balls" to "10","bpm" to "119","delta" to "30","root" to "0",
            "scale" to "MAJOR","timbre" to "NEON_PLUCK","intensity" to "91","schemaVersion" to "1")
        val legacy=StoredComposition.decode(fields)
        assertEquals(Timbre.NEON_PLUCK,legacy.timbre)
        assertEquals(80,legacy.masterVolume)
        assertEquals(Timbre.CRYSTAL_BELL,StoredComposition.decode(fields+("timbre" to "CRYSTAL_BELL")).timbre)
        assertEquals(37,StoredComposition.decode(fields+("masterVolume" to "37")).masterVolume)
        for(root in 0..11) for(scale in Scale.entries) for(ball in 0..11) for(strike in 0L..7L) {
            val c=Composition(root=root,scale=scale)
            val note=c.melodicMidi(ball,strike)
            assertTrue("Register $note",note in 36..78)
            assertTrue(Math.floorMod(note-root,12) in scale.intervals)
        }
    }
    @Test fun livePcmRemainsFiniteAcrossRapidEditsAndResume() {
        val synth=PcmSynth(Composition(),48000)
        val block=FloatArray(256)
        var frame=0L
        repeat(500) { i ->
            if(i%9==0) synth.update(Composition(balls=2+i%11,bpm=30+i%151,delta=4+i%29,
                timbre=Timbre.entries[i%Timbre.entries.size]),frame)
            synth.render(frame,block)
            assertTrue(block.all { it.isFinite() && abs(it)<.921f })
            frame+=block.size
        }
        synth.seek(frame-2048)
        synth.update(Composition(bpm=120),frame-2048)
        synth.render(frame-2048,block)
        assertTrue(block.all { it.isFinite() })
    }
    @Test fun fourTemplatesHaveAudibleHeadroomAndDistinctPrograms() {
        // Targets set before acceptance: 12 s RMS -26..-8 dBFS, peak < -0.7 dBFS,
        // no full-scale samples. Native captured levels are measured separately.
        val compositions=listOf(Composition(),Composition(6,64,24,0,Scale.MAJOR,Timbre.MUSIC_BOX,55),
            Composition(10,112,12,2,Scale.NATURAL_MINOR,Timbre.KALIMBA,85),
            Composition(12,96,8,7,Scale.MINOR_PENTATONIC,Timbre.WARM_GLASS,75))
        val output=File(System.getProperty("user.dir"),"build/r2-audio").apply { mkdirs() }
        val measurements=StringBuilder("instrument,bpm,scale,balls,seconds,peak,rms,dbfs,clips\n")
        for(c in compositions) {
            val synth=PcmSynth(c,48000); val all=FloatArray(48000*12)
            var start=0
            while(start<all.size) {
                val block=FloatArray(min(256,all.size-start)); synth.render(start.toLong(),block)
                block.copyInto(all,start); start+=block.size
            }
            val peak=all.maxOf { abs(it) }; val rms=sqrt(all.sumOf { it.toDouble()*it }/all.size)
            val db=20*log10(rms); val clips=all.count { abs(it)>=.999f }
            assertTrue("${c.timbre} RMS=$db",db in -26.0..-8.0)
            assertTrue(peak<.923f); assertEquals(0,clips)
            val bytes=ByteArray(all.size*2)
            all.forEachIndexed { i,v -> val n=(v*32767).roundToInt(); bytes[2*i]=n.toByte(); bytes[2*i+1]=(n shr 8).toByte() }
            val name="${c.timbre}_${c.bpm}_${c.scale}_${c.balls}"
            AudioSystem.write(AudioInputStream(bytes.inputStream(),AudioFormat(48000f,16,1,true,false),all.size.toLong()),
                AudioFileFormat.Type.WAVE,File(output,"$name.wav"))
            measurements.append("${c.timbre},${c.bpm},${c.scale},${c.balls},12,$peak,$rms,$db,$clips\n")
        }
        File(output,"measurements.csv").writeText(measurements.toString())
        val signals=listOf(Timbre.PIANO,Timbre.MUSIC_BOX,Timbre.KALIMBA,Timbre.WARM_GLASS).map {
            FloatArray(48000).also { b -> PcmSynth(Composition(timbre=it),48000).render(0,b) }
        }
        for(a in signals.indices) for(b in 0 until a) assertFalse(signals[a].contentEquals(signals[b]))
    }
}
