package com.kineticmusic.pendulum.music

import org.junit.Assert.*
import org.junit.Test
import java.io.ByteArrayOutputStream
import java.io.File

class SongArrangementTest {
    @Test fun twelveCompleteScoresAndFullPcmEvidence() {
        assertEquals(12,SongCatalog.entries.size)
        assertEquals(19,TemplateCatalog.entries.size);assertEquals(19,AnimationPattern.entries.size)
        assertEquals(20,Timbre.programs.size);assertEquals(8,ColorPalette.entries.size)
        val folder=File("build/song-evidence").apply { mkdirs() }
        val catalog=StringBuilder("id\tcategory\tbpm\tmeter\troot\tscale\tinstrument\tpattern\tpalette\ttotalTicks\tframes\tpeak\trms\tfingerprint\tscore\n")
        for(song in SongCatalog.entries) {
            val c=song.defaults;val s=song.score
            assertEquals(4,s.sections.size)
            val total=ScoreTime(s.totalTicks.toLong(),0,0,c.bpm).frame(48000)
            val header=WavFormat.header(15)
            fun le(offset: Int,n: Long) { repeat(4) { header[offset+it]=(n ushr (8*it)).toByte() } }
            le(4,total*4+36);le(40,total*4)
            val result=File(folder,song.id+"_complete.wav").outputStream().use { stream ->
                stream.write(header)
                OfflinePcmRenderer().renderFrames(c,total,RenderCancellation(),sink={b,n->stream.write(b,0,n)})
            }
            assertTrue(result.rms>.005 && result.peak<.921)
            catalog.append(listOf(song.id,song.category,c.bpm,s.meter,c.root,c.scale,c.timbre,c.pattern,c.palette,
                s.totalTicks,total,result.peak,result.rms,s.fingerprint(),SongScoreCodec.encode(s)).joinToString("\t")).append('\n')
        }
        File(folder,"score_catalog.tsv").writeText(catalog.toString())
    }
    @Test fun completeSnapshotsRoundTripAndRejectUnknownSchema() {
        for(song in SongCatalog.entries) {
            val c=song.defaults
            assertEquals(c,StoredComposition.decode(StoredComposition.encode(c)))
            assertEquals(song.score,SongScoreCodec.decode(SongScoreCodec.encode(song.score)))
            assertTrue(SongScoreCodec.encode(song.score).length<SongScoreCodec.MAX_BYTES)
            val invalid=SongScoreCodec.encode(song.score).replaceFirst("1|","99|")
            assertTrue(runCatching { SongScoreCodec.decode(invalid) }.isFailure)
        }
        val c=Composition()
        assertFalse(StoredComposition.encode(c).containsKey("arrangement"))
        assertEquals(c,StoredComposition.decode(StoredComposition.encode(c)))
        assertTrue(runCatching { StoredComposition.decode(StoredComposition.encode(c)+("arrangement" to "broken")) }.isFailure)
    }
    @Test fun authoredSectionsHaveDistinctRhythmsAndTranspositionIndependentFingerprints() {
        val fingerprints=SongCatalog.entries.map { it.score.fingerprint() }
        assertEquals(fingerprints.size,fingerprints.distinct().size)
        val melodies=SongCatalog.entries.map { song ->
            val lead=song.score.notes.filter { it.layer==0 && it.midi>=0 };val root=lead.first().midi
            lead.map { it.tick to it.midi-root }
        }
        assertEquals(12,melodies.distinct().size) // Ignores timbre, tempo, palette, gate, velocity and transposition.
        for(song in SongCatalog.entries) {
            val s=song.score
            val a=s.sections[1];val b=s.sections[2]
            assertNotEquals(s.fingerprint(a),s.fingerprint(b))
            fun rhythm(section: SongSection)=s.notes.filter { it.layer==0 && it.midi>=0 && it.tick in section.start until section.end }.map { (it.tick-section.start) to it.length }
            assertNotEquals(rhythm(a),rhythm(b))
            assertTrue(s.notes.any { it.midi==-1 })
            assertTrue(s.durationNanos(song.defaults.bpm) in 24_000_000_000L..80_000_000_000L)
        }
    }
    @Test fun halfOpenEdgesSimultaneousOrderingAndLoopHaveNoDuplicates() {
        for(song in SongCatalog.entries) {
            val c=song.defaults;val p=PhaseSnapshot(c);val end=song.score.durationNanos(c.bpm)*2
            val all=p.events(0,end)
            val slices=mutableListOf<MusicEvent>();var at=0L
            while(at<end) { val to=minOf(at+137_123_456,end);slices+=p.events(at,to);at=to }
            assertEquals(all,slices);assertEquals(all.size,all.distinct().size)
            assertEquals(all,all.sortedWith(compareBy<MusicEvent> { it.timeNanos }.thenBy { it.order }))
            for(rate in listOf(44100,48000)) assertTrue(all.all { it.frameAt(rate)>=0 && it.scoreEnd!!.frame(rate)>it.frameAt(rate) })
        }
    }
    @Test fun pcmBlocksSeekResumeAndRestartAreBitIdentical() {
        for(song in SongCatalog.entries) {
            val c=song.defaults;val total=48000*6
            fun render(block: Int): FloatArray {
                val all=FloatArray(total);val s=PcmSynth(c,48000);var f=0
                while(f<total) { val out=FloatArray(minOf(block,total-f));s.render(f.toLong(),out);out.copyInto(all,f);f+=out.size }
                return all
            }
            val all=render(128)
            assertArrayEquals(all,render(512),0f);assertArrayEquals(all,render(4096),0f)
            assertTrue(all.any { kotlin.math.abs(it)>.005f });assertTrue(all.all { it.isFinite() && kotlin.math.abs(it)<.921f })
            val at=48000L*5+177;val out=FloatArray(512)
            PcmSynth(c,48000,at).render(at,out)
            assertArrayEquals(all.copyOfRange(at.toInt(),at.toInt()+512),out,0f)
            val synth=PcmSynth(c,48000);synth.render(0,FloatArray(20000));synth.seek(at);synth.render(at,out)
            assertArrayEquals(all.copyOfRange(at.toInt(),at.toInt()+512),out,0f)
        }
    }
    @Test fun tempoTransitionsPreserveTickOriginAndPitchEditsAffectRealNotes() {
        val c=SongCatalog.entries.first().defaults;val p=PhaseSnapshot(c)
        val ns=3_123_456_789L;val changed=p.transition(c.copy(bpm=144,root=0,register=12),ns)
        assertEquals(p.phase(0,ns),changed.phase(0,ns),0.0)
        val events=changed.events(ns,ns+3_000_000_000)
        assertTrue(events.isNotEmpty());assertTrue(events.all { it.timeNanos>=ns })
        assertEquals(events,changed.events(ns,ns+1_000_000_000)+changed.events(ns+1_000_000_000,ns+3_000_000_000))
        assertNotEquals(p.events(ns,ns+3_000_000_000).map { it.midi },events.map { it.midi })
    }
    @Test fun pcmExportMatchesLiveSynthWithOnlyFinalExportFade() {
        val c=SongCatalog.entries.first().defaults;val raw=ByteArrayOutputStream()
        OfflinePcmRenderer(512).renderFrames(c,48000*3L,RenderCancellation(),sink={b,n->raw.write(b,0,n)})
        val out=FloatArray(48000*3);PcmSynth(c,48000).render(0,out)
        val bytes=raw.toByteArray()
        for(i in out.indices) {
            val fade=((out.size-1-i).toDouble()/(WavFormat.FADE_FRAMES-1)).coerceIn(0.0,1.0)
            val n=WavFormat.pcm16((out[i]*fade).toFloat())
            assertEquals(n.toByte(),bytes[i*4]);assertEquals((n shr 8).toByte(),bytes[i*4+1])
        }
        assertTrue(SongCatalog.safeFavorites(setOf("missing")).isEmpty())
    }
    @Test fun seekAcrossEverySectionAndDenseLiveEditsRemainBounded() {
        val c=SongCatalog.find("electric_bloom")!!.defaults
        val s=checkNotNull(c.arrangement)
        val total=ScoreTime(s.totalTicks.toLong(),0,0,c.bpm).frame(48000).toInt()
        val all=FloatArray(total);PcmSynth(c,48000).render(0,all)
        for(section in s.sections) {
            val at=ScoreTime(section.start.toLong(),0,0,c.bpm).frame(48000)+177
            val out=FloatArray(512);PcmSynth(c,48000,at).render(at,out)
            assertArrayEquals(all.copyOfRange(at.toInt(),at.toInt()+512),out,0f)
        }
        val synth=PcmSynth(c,48000);val block=FloatArray(512);var frame=0L
        repeat(200) { i ->
            synth.update(c.copy(bpm=30+i%151,balls=2+i%11,root=i%12,
                timbre=InstrumentPrograms.entries[i%20].timbre),frame)
            synth.render(frame,block);frame+=block.size
            assertTrue(block.all { it.isFinite() && kotlin.math.abs(it)<.921f })
        }
    }
}
