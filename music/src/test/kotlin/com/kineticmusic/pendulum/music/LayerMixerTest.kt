package com.kineticmusic.pendulum.music

import org.junit.Assert.*
import org.junit.Test
import kotlin.math.abs
import java.io.ByteArrayOutputStream
import java.io.File
import java.security.MessageDigest
import kotlin.math.sqrt

class LayerMixerTest {
    private val mix=LayerMixer(MixerMode.LAYERED,InstrumentLayer(Timbre.PIANO),
        InstrumentLayer(Timbre.FLUTE),InstrumentLayer(Timbre.WARM_GLASS))
    private fun signal(c: Composition, size: Int=96000, block: Int=512): FloatArray {
        val result=FloatArray(size);val synth=PcmSynth(c,48000);var frame=0
        while(frame<size) { val b=FloatArray(minOf(block,size-frame));synth.render(frame.toLong(),b);b.copyInto(result,frame);frame+=b.size }
        return result
    }
    private fun score(): SongArrangement {
        val s=SongCatalog.entries.first().score
        val notes=s.sections.flatMap { section -> (0..2).map { SongNote(section.start,480,60+it*4,88,it) } }
        return SongArrangement(s.songId,1,s.meter,s.sourceRoot,s.sourceScale,s.totalTicks,s.sections,notes)
    }
    @Test fun missingOptionalFieldAndAliasesPreserveLegacyMapsAndSound() {
        for(t in Timbre.entries) {
            val c=Composition(timbre=t);val fields=StoredComposition.encode(c)
            assertFalse(fields.containsKey("mixer"));assertEquals(c,StoredComposition.decode(fields))
            assertArrayEquals(signal(c),signal(c.copy(mixer=LayerMixer.inherit(t))),0f)
        }
    }
    @Test fun codecRoundtripRetainsSingleDormantSettingsAndRejectsMalformedInput() {
        val c=Composition(mixer=mix.withLayer(1,InstrumentLayer(Timbre.FLUTE,37,true,true)))
        assertEquals(c,StoredComposition.decode(StoredComposition.encode(c)))
        val single=c.copy(mixer=c.mixer!!.copy(mode=MixerMode.SINGLE))
        assertEquals(single,StoredComposition.decode(StoredComposition.encode(single)))
        val raw=LayerMixerCodec.encode(mix)
        assertEquals(Timbre.HARP,LayerMixerCodec.decode(raw.replace("FLUTE","UNKNOWN"),Timbre.HARP)[1].program)
        assertEquals(MixerMode.SINGLE,LayerMixerCodec.decode(raw.replace("1|","9|"),Timbre.HARP).mode)
        assertEquals(MixerMode.SINGLE,LayerMixerCodec.decode(raw.replace("LAYERED","UNKNOWN"),Timbre.HARP).mode)
        for(bad in listOf("x".repeat(257),raw.replace(",100,",",101,"),raw.replace(",0,0",",2,0"),"1|LAYERED|",raw+";PIANO,100,0,0",raw+"\n")) {
            assertThrows(IllegalArgumentException::class.java) { LayerMixerCodec.decode(bad,Timbre.PIANO) }
        }
    }
    @Test fun explicitSongLayerSurvivesTwoBallVisualMappingAndProceduralTimingIsUnchanged() {
        val c=Composition(balls=2,arrangement=score())
        val events=EventTimeline(c).events(0,1000000)
        assertEquals(listOf(0,1,2),events.map { it.layerIndex });assertEquals(listOf(0,1,0),events.map { it.ballIndex })
        for(pattern in listOf("pendulum","wave","orbit","flower")) {
            val old=Composition(pattern=pattern,balls=12,bpm=180,delta=4)
            val layered=old.copy(mixer=mix)
            val a=EventTimeline(old).events(0,5000000000);val b=EventTimeline(layered).events(0,5000000000)
            assertEquals(a,b);assertTrue(b.all { it.layerIndex==it.ballIndex%3 })
            for(i in 0..11) assertEquals(PhaseSnapshot(old).angle(i,1234567890),PhaseSnapshot(layered).angle(i,1234567890),0.0)
        }
    }
    @Test fun simultaneousDifferentProgramsEqualThreeIsolatedContributions() {
        val c=Composition(masterVolume=20,arrangement=score(),mixer=mix)
        val together=signal(c)
        val separate=(0..2).map { layer -> signal(c.copy(mixer=mix.withLayer(layer,mix[layer].copy(solo=true)))) }
        for(i in together.indices) assertEquals(separate.sumOf { it[i].toDouble() },together[i].toDouble(),1e-6)
        val changed=c.copy(mixer=mix.withLayer(1,mix[1].copy(program=Timbre.TABLA)))
        assertFalse(together.contentEquals(signal(changed)))
        for(layer in listOf(0,2)) {
            val solo=mix.withLayer(layer,mix[layer].copy(solo=true))
            assertArrayEquals(signal(c.copy(mixer=solo)),signal(changed.copy(mixer=solo.withLayer(1,changed.mixer!![1]))),0f)
        }
    }
    @Test fun levelsAndMuteSoloPolicyHaveRealSignalBehavior() {
        val base=Composition(masterVolume=20,arrangement=score(),mixer=mix)
        for(layer in 0..2) {
            val solo=mix.withLayer(layer,mix[layer].copy(solo=true))
            val full=signal(base.copy(mixer=solo))
            val half=signal(base.copy(mixer=solo.withLayer(layer,solo[layer].copy(volume=50))))
            val zero=signal(base.copy(mixer=solo.withLayer(layer,solo[layer].copy(volume=0))))
            assertTrue(full.any { abs(it)>.001 });assertTrue(zero.all { it==0f })
            for(i in full.indices) assertEquals(full[i]*.5,half[i].toDouble(),1e-7)
        }
        var muted=mix;for(i in 0..2) muted=muted.withLayer(i,muted[i].copy(muted=true,solo=true))
        assertTrue(signal(base.copy(mixer=muted)).all { it==0f })
        val multi=mix.copy(melody=mix.melody.copy(solo=true),harmony=mix.harmony.copy(solo=true,muted=true))
        assertEquals(1.0,multi.gain(0),0.0);assertEquals(0.0,multi.gain(1),0.0);assertEquals(0.0,multi.gain(2),0.0)
        val both=multi.copy(harmony=multi.harmony.copy(muted=false));assertEquals(1.0,both.gain(1),0.0)
        assertTrue(signal(base.copy(masterVolume=0)).all { it==0f })
        val master50=signal(base.copy(masterVolume=10));val master100=signal(base)
        for(i in master50.indices) assertEquals(master100[i]*.5,master50[i].toDouble(),1e-7)
    }
    @Test fun differentBlocksAndFrozenSeekMatchForLayeredSongsAndProcedural() {
        for(c in listOf(Composition(mixer=mix,balls=12,bpm=180,delta=4),Composition(mixer=mix,arrangement=score()))) {
            val expected=signal(c,240000,512)
            assertArrayEquals(expected,signal(c,240000,128),0f);assertArrayEquals(expected,signal(c,240000,4096),0f)
            val b=FloatArray(4096);PcmSynth(c,48000,96000).render(96000,b)
            assertArrayEquals(expected.copyOfRange(96000,100096),b,0f)
        }
    }
    @Test fun liveMuteRampStopsTailsAndProgramChangePreservesExistingPatch() {
        val c=Composition(arrangement=score(),mixer=mix)
        val synth=PcmSynth(c,48000);val reference=PcmSynth(c,48000)
        val initial=FloatArray(10000);synth.render(0,initial);reference.render(0,FloatArray(10000))
        synth.update(c.copy(mixer=mix.withLayer(1,mix[1].copy(program=Timbre.KOTO))),10000)
        val a=FloatArray(2048);val b=FloatArray(2048);synth.render(10000,a);reference.render(10000,b)
        assertArrayEquals(b,a,0f)
        var muted=mix;for(i in 0..2) muted=muted.withLayer(i,muted[i].copy(muted=true))
        synth.update(c.copy(mixer=muted),12048);synth.render(12048,a)
        assertTrue(a.takeLast(1024).all { it==0f });assertTrue(a.all { it.isFinite() })
        assertTrue((1 until 576).maxOf { abs(a[it]-a[it-1]) }<.1f)
    }
    @Test fun threeSongsAndAllLegacyTemplatesRemainRoundtrippable() {
        val songs=SongCatalog.entries.groupBy { it.score.meter }.values.map { it.first() }+SongCatalog.entries.take(3)
        assertTrue(songs.map { it.score.meter }.containsAll(listOf(3,4)))
        for(song in songs) {
            val encoded=SongScoreCodec.encode(song.score);val c=song.defaults.copy(mixer=mix)
            assertEquals(c,StoredComposition.decode(StoredComposition.encode(c)))
            assertEquals(encoded,SongScoreCodec.encode(c.arrangement!!))
            assertTrue(signal(c).any { abs(it)>.001 })
        }
        for(t in TemplateCatalog.entries) assertEquals(t.composition,StoredComposition.decode(StoredComposition.encode(t.composition)))
    }
    @Test fun wavUsesCompleteFrozenMixerSnapshotAndDenseHeadroom() {
        val c=Composition(masterVolume=100,balls=12,bpm=180,delta=4,mixer=mix)
        val a=ByteArrayOutputStream();val b=ByteArrayOutputStream()
        assertEquals(OfflineWavRenderer(256).render(c,30,a).sha256,OfflineWavRenderer(4096).render(c,30,b).sha256)
        assertArrayEquals(a.toByteArray(),b.toByteArray())
        val samples=signal(c,480000);assertTrue(samples.all { it.isFinite() && abs(it)<.921f })
        assertTrue(samples.any { abs(it)>.1f })
    }
    @Test fun denseMixerHeadroomAndSharedOfflinePcmAcrossLongRender() {
        val s=SongCatalog.entries.first().score
        val dense=SongArrangement(s.songId,1,s.meter,s.sourceRoot,s.sourceScale,s.totalTicks,s.sections,
            (0 until s.totalTicks step 960).flatMap { tick -> (0..2).flatMap { layer ->
                listOf(0,4,7).map { p -> SongNote(tick,minOf(1440,s.totalTicks-tick),48+layer*12+p,127,layer) }
            } })
        val folder=File("build/phase03c").apply { mkdirs() }
        val csv=StringBuilder("case,frames,peak,rms,fullScaleClips,softGuardSamples,pcmSha256\n")
        for((label,c) in listOf("single_dense" to Composition(arrangement=dense,masterVolume=100),
            "layered_dense" to Composition(arrangement=dense,masterVolume=100,mixer=mix),
            "layered_procedural" to Composition(balls=12,bpm=180,delta=4,masterVolume=100,mixer=mix))) {
            val values=signal(c,480000)
            assertArrayEquals(values,signal(c,480000,128),0f);assertArrayEquals(values,signal(c,480000,4096),0f)
            val peak=values.maxOf { abs(it) };val rms=sqrt(values.sumOf { it.toDouble()*it }/values.size)
            val clips=values.count { abs(it)>=.999f };assertEquals(0,clips);assertTrue(peak<.921f && rms>.01)
            val digest=MessageDigest.getInstance("SHA-256")
            for(v in values) { val n=v.toRawBits();repeat(4) { digest.update((n ushr (it*8)).toByte()) } }
            csv.append("$label,${values.size},$peak,$rms,$clips,${values.count { abs(it)>.8f }},${digest.digest().joinToString("") { "%02x".format(it) }}\n")
            if(label=="single_dense") assertArrayEquals(values,signal(c.copy(mixer=LayerMixer.inherit(c.timbre).copy(mode=MixerMode.LAYERED)),480000),0f)
        }
        File(folder,"signal_metrics.csv").writeText(csv.toString())
        val c=Composition(arrangement=dense,masterVolume=100,mixer=mix)
        val wav=File(folder,"layered_dense_60s.wav")
        val rendered=OfflineWavRenderer(4096).render(c,60,wav.outputStream())
        val data=wav.readBytes().copyOfRange(WavFormat.HEADER_BYTES,wav.length().toInt())
        val digest=MessageDigest.getInstance("SHA-256")
        OfflinePcmRenderer(512).renderFrames(c,60L*48000,RenderCancellation(),sink={ bytes,count -> digest.update(bytes,0,count) })
        assertArrayEquals(MessageDigest.getInstance("SHA-256").digest(data),digest.digest())
        File(folder,"long_wav.txt").writeText("frames=${rendered.pcm.frames}\nbytes=${rendered.bytes}\nsha256=${rendered.sha256}\nsharedMp4PcmExact=true\n")
    }
}
