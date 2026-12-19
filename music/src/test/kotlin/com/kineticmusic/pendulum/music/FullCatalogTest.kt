package com.kineticmusic.pendulum.music

import org.junit.Assert.*
import org.junit.Test
import java.io.File
import java.security.MessageDigest
import javax.sound.sampled.*
import kotlin.math.*

class FullCatalogTest {
    private val out=File(System.getProperty("user.dir"),"build/r3r1-evidence").apply { mkdirs() }
    @Test fun nineteenMovingGeometriesAreFiniteBoundedAndDifferent() {
        assertEquals(19,AnimationPattern.entries.size)
        for(count in listOf(2,8,12)) {
            val starts=(0 until count).map { i ->
                val pt=PatternGeometry.position(AnimationPattern.DISC,i,count,0.0,KineticPoint())
                "%.7f,%.7f".format(java.util.Locale.ROOT,pt.x,pt.y)
            }
            assertEquals("Disc starts need one distinct phase per marker",count,starts.distinct().size)
        }
        val signatures=mutableListOf<DoubleArray>()
        val csv=StringBuilder("pattern,balls,maxAbs,travel\n")
        for(p in AnimationPattern.entries) {
            val signature=ArrayList<Double>()
            for(count in listOf(2,8,12)) {
                var bound=0.0;var travel=0.0
                val point=KineticPoint()
                for(i in 0 until count) {
                    var lastX=0.0;var lastY=0.0
                    for(step in 0..240) {
                        PatternGeometry.position(p,i,count,step*.037*(1+i/16.0),point)
                        assertTrue("$p finite",point.x.isFinite() && point.y.isFinite())
                        bound=max(bound,max(abs(point.x),abs(point.y)))
                        if(step>0) travel+=hypot(point.x-lastX,point.y-lastY)
                        lastX=point.x;lastY=point.y
                        if(count==8 && step%6==0) { signature+=point.x;signature+=point.y }
                    }
                }
                assertTrue("$p bounds=$bound",bound<.90)
                assertTrue("$p frozen",travel>1.0)
                csv.append("${p.id},$count,$bound,$travel\n")
            }
            signatures+=signature.toDoubleArray()
        }
        var minDistance=Double.MAX_VALUE
        for(a in signatures.indices) for(b in 0 until a) {
            val distance=sqrt(signatures[a].indices.sumOf { (signatures[a][it]-signatures[b][it]).pow(2) }/signatures[a].size)
            minDistance=min(minDistance,distance)
            assertTrue("Duplicate trajectories ${AnimationPattern.entries[a]} / ${AnimationPattern.entries[b]}",distance>.06)
        }
        File(out,"geometry.csv").writeText(csv.toString())
        File(out,"geometry_min_pair_distance.txt").writeText(minDistance.toString())
    }
    @Test fun catalogAndNonDestructiveCodecContracts() {
        val templates=TemplateCatalog.entries
        assertEquals(19,templates.size);assertEquals(19,templates.map { it.id }.distinct().size)
        assertEquals(AnimationPattern.entries.map { it.id }.toSet(),templates.map { it.composition.pattern }.toSet())
        assertEquals(listOf("pendulum","flower","wave","orbit"),templates.take(4).map { it.composition.pattern })
        assertEquals(19,templates.map { it.composition }.distinct().size)
        for(t in templates) assertEquals(t.composition,StoredComposition.decode(StoredComposition.encode(t.composition)))
        val legacy=StoredComposition.encode(Composition(timbre=Timbre.NEON_PLUCK,masterVolume=37))-
            setOf("pattern","palette","register","motif","masterVolume")
        val decoded=StoredComposition.decode(legacy)
        assertEquals("pendulum",decoded.pattern);assertEquals("hyper_magenta",decoded.palette)
        assertEquals(80,decoded.masterVolume);assertEquals(Timbre.NEON_PLUCK,decoded.timbre)
        val future=StoredComposition.decode(legacy+mapOf("pattern" to "future_path_42","palette" to "future_color_9"))
        assertEquals(AnimationPattern.PENDULUM,AnimationPattern.resolve(future.pattern))
        assertEquals(ColorPalette.HYPER_MAGENTA,ColorPalette.resolve(future.palette))
        assertEquals(future,StoredComposition.decode(StoredComposition.encode(future)))
        for(p in AnimationPattern.entries) {
            val c=Composition(pattern=p.id,palette="rainbow_spectrum")
            assertEquals(EventTimeline(Composition()).events(0,8_000_000_000L),EventTimeline(c).events(0,8_000_000_000L))
        }
        File(out,"templates.csv").writeText("id,category,pattern,palette,instrument,balls,bpm,delta,root,scale,register,motif\n"+
            templates.joinToString("\n") { t -> val c=t.composition;"${t.id},${t.category},${c.pattern},${c.palette},${c.timbre},${c.balls},${c.bpm},${c.delta},${c.root},${c.scale},${c.register},${c.motif}" })
    }
    @Test fun palettesHaveStableDistinctColorAssignments() {
        assertEquals(8,ColorPalette.entries.size)
        val colors=ColorPalette.entries.map { p ->
            (0..11).map { i -> assertEquals(p.rgb(i,12),p.rgb(i,12));p.rgb(i,12) }
        }
        assertEquals(8,colors.distinct().size)
        File(out,"palettes.csv").writeText("id,colors\n"+ColorPalette.entries.joinToString("\n") { p -> p.id+","+(0..11).joinToString(" ") { "%06X".format(p.rgb(it,12)) } })
    }
    @Test fun allTwentyProgramsHaveUniquePcmAndSafeRepresentativeLevels() {
        assertEquals(20,InstrumentPrograms.entries.size)
        assertEquals(Timbre.programs.toSet(),InstrumentPrograms.entries.map { it.timbre }.toSet())
        val fingerprints=HashSet<String>();val csv=StringBuilder("instrument,seconds,rmsDbfs,peakDbfs,clips,pcmSha256,heardByOwner\n")
        for((idx,p) in InstrumentPrograms.entries.withIndex()) {
            val c=Composition(timbre=p.timbre,bpm=84,masterVolume=80)
            val rate=16000;val all=FloatArray(rate*6);val synth=PcmSynth(c,rate)
            var frame=0
            while(frame<all.size) {
                val block=FloatArray(min(256,all.size-frame));synth.render(frame.toLong(),block);block.copyInto(all,frame);frame+=block.size
            }
            assertTrue("${p.timbre} finite",all.all { it.isFinite() && abs(it)<.921f })
            val rms=sqrt(all.sumOf { it.toDouble()*it }/all.size);val peak=all.maxOf { abs(it) }
            val db=20*log10(rms);assertTrue("${p.timbre} RMS=$db",db in -32.0..-6.0)
            val bytes=ByteArray(all.size*2)
            all.forEachIndexed { i,v -> val n=(v*32767).roundToInt();bytes[i*2]=n.toByte();bytes[i*2+1]=(n shr 8).toByte() }
            val hash=MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }
            assertTrue("Duplicate signal ${p.timbre}",fingerprints.add(hash))
            csv.append("${p.timbre},6,$db,${20*log10(peak)},0,$hash,PENDING\n")
            AudioSystem.write(AudioInputStream(bytes.inputStream(),AudioFormat(rate.toFloat(),16,1,true,false),all.size.toLong()),
                AudioFileFormat.Type.WAVE,File(out,"model_${p.timbre}.wav"))
            // A distinct original phrase for each family, used by audition/preset QA.
            val demo=InstrumentPrograms.demonstration(p.timbre)
            assertTrue(EventTimeline(demo).events(0,6_000_000_000L).isNotEmpty())
        }
        File(out,"program_measurements.csv").writeText(csv.toString())
    }
    @Test fun extremeControlsSilenceAndLiveVisualEditsAreSafe() {
        val rate=16000
        for(t in Timbre.programs) for(balls in listOf(2,8,12)) for(bpm in listOf(30,180)) {
            val c=Composition(balls=balls,bpm=bpm,delta=4,timbre=t,masterVolume=100)
            val base=rate*2L
            val synth=PcmSynth(c,rate,base);val block=FloatArray(2000)
            synth.render(base,block);synth.update(c.copy(masterVolume=50,pattern="heart",palette="pastel_dream"),base+2000)
            synth.render(base+2000,block);assertTrue(block.any { abs(it)>.00001f })
            assertTrue(block.all { it.isFinite() && abs(it)<.921f })
            synth.update(c.copy(masterVolume=0),base+4000);synth.render(base+4000,block);synth.render(base+6000,block)
            assertTrue("$t zero must be silence",block.all { it==0f })
        }
        val a=PcmSynth(Composition(),rate);val b=PcmSynth(Composition(),rate)
        val x=FloatArray(rate);val y=FloatArray(rate)
        a.render(0,x);b.render(0,y);assertArrayEquals(x,y,0f)
        a.update(Composition(pattern="helix_bloom",palette="rainbow_spectrum"),rate.toLong())
        a.render(rate.toLong(),x);b.render(rate.toLong(),y);assertArrayEquals(x,y,0f)
    }
}
