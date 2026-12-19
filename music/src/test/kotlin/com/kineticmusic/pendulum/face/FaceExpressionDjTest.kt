package com.kineticmusic.pendulum.face

import com.kineticmusic.pendulum.music.*
import org.junit.Assert.*
import org.junit.Test
import java.io.File
import java.security.MessageDigest
import java.nio.ByteBuffer
import java.nio.ByteOrder
import kotlin.math.abs

class FaceExpressionDjTest {
    private fun e(t: Long,k: FaceCommandKind,v: Float=0f)=FaceMusicCommand(t,k,v)
    private fun calibration(m: FaceGestureMachine) { for(t in 0L..1_500_000L step 100_000L) m.accept(FaceObservation(t)) }
    private fun started(): FaceGestureMachine=FaceGestureMachine(FaceMix()).also { m->calibration(m);for(t in 1_600_000L..2_000_000L step 100_000L) m.accept(FaceObservation(t,smile=.9f)) }
    @Test fun catalogLockedIdentitiesAndFourCompleteSections() {
        val c=FacePresetScoreCatalog.entries
        assertEquals(listOf(76,124,112,68,108,92,84,138,74,62),c.map { it.bpm })
        assertEquals(10,c.size);assertEquals(3,c[8].meter)
        assertEquals(10,c.map { it.fingerprint() }.distinct().size)
        assertEquals(10,c.map { it.fingerprint(true) }.distinct().size)
        c.forEach { p->
            assertEquals(3,p.branches.size)
            p.branches.forEach { parts->assertEquals(FacePart.entries,parts.map { it.part })
                parts.forEach { phrase->assertEquals(4*p.meter*480,phrase.ticks)
                    (0..2).forEach { stem->assertTrue(phrase.notes.any { it.stem==stem && it.midi>=0 && !it.liftOnly }) }
                }
            }
            assertEquals(4,p.branches[1].map { FacePreset.digest(it.notes.toString()) }.distinct().size)
            assertEquals(3,p.branches.map { FacePreset.digest(it.toList().flatMap { p->p.notes }.toString()) }.distinct().size)
        }
    }
    @Test fun initialNeutralAndNonSmileGesturesNeverStart() {
        val m=FaceGestureMachine(FaceMix());calibration(m)
        val all=(1_600_000L..61_600_000L step 50_000L).flatMap { t->m.accept(FaceObservation(t,jaw=if(t%1_000_000<500_000) .8f else 0f,brow=.7f,yaw=25f,eyeLeft=.95f,eyeRight=.95f)).commands }
        assertFalse(m.active);assertFalse(all.any { it.kind==FaceCommandKind.MUSIC_START })
        val silent=FaceArrangementRenderer(FaceMix());val b=FloatArray(48000);repeat(60) { silent.render(b);assertTrue(b.all { it.toRawBits()==0 }) }
    }
    @Test fun deliberateSmileOneStartAndNeutralRelease() {
        val m=FaceGestureMachine(FaceMix());calibration(m)
        val all=ArrayList<FaceMusicCommand>()
        for(t in 1_600_000L..21_600_000L step 50_000L) all+=m.accept(FaceObservation(t,smile=.9f)).commands
        assertEquals(1,all.count { it.kind==FaceCommandKind.MUSIC_START });assertTrue(m.active)
        for(t in 21_650_000L..22_500_000L step 50_000L) all+=m.accept(FaceObservation(t)).commands
        assertEquals(1,all.count { it.kind==FaceCommandKind.MUSIC_STOP });assertFalse(m.active)
    }
    @Test fun jawBrowsAndBilateralClosureDoNotStopPerformance() {
        val m=started();val all=ArrayList<FaceMusicCommand>()
        for(t in 2_100_000L..6_000_000L step 50_000L) all+=m.accept(FaceObservation(t,smile=.8f,jaw=.8f,brow=.7f,eyeLeft=.95f,eyeRight=.95f)).commands
        assertTrue(m.active);assertFalse(all.any { it.kind==FaceCommandKind.MUSIC_STOP })
        assertTrue(all.any { it.kind==FaceCommandKind.REGISTER_LIFT });assertTrue(all.any { it.kind==FaceCommandKind.ENERGY_CHANGE && it.value>.8f })
        assertEquals(1,all.count { it.kind==FaceCommandKind.FILL_REQUEST })
    }
    @Test fun ordinaryBlinksIgnoredAndIntentionalClosureRearmsWithCooldown() {
        val m=started();val all=ArrayList<FaceMusicCommand>()
        for(t in 2_100_000L..8_500_000L step 50_000L) {
            val closed=t in 2_200_000L..2_350_000L || t in 3_000_000L..4_500_000L || t in 6_500_000L..8_000_000L
            all+=m.accept(FaceObservation(t,smile=.9f,eyeLeft=if(closed) .95f else 0f,eyeRight=if(closed) .95f else 0f)).commands
        }
        assertEquals(2,all.count { it.kind==FaceCommandKind.FILL_REQUEST });assertTrue(all.filter { it.kind==FaceCommandKind.FILL_REQUEST }.first().timeUs>=3_650_000)
    }
    @Test fun headTurnsWithReducedSmileScoreKeepArrangementAndNeutralStillStops() {
        val m=started();val all=ArrayList<FaceMusicCommand>()
        for(t in 2_100_000L..5_000_000L step 50_000L) all+=m.accept(FaceObservation(t,smile=.08f,yaw=25f)).commands
        for(t in 5_050_000L..8_000_000L step 50_000L) all+=m.accept(FaceObservation(t,smile=.08f,yaw=-25f)).commands
        assertTrue(m.active);assertTrue(all.none { it.kind==FaceCommandKind.MUSIC_STOP })
        assertEquals(listOf(-1f,1f),all.filter { it.kind==FaceCommandKind.BRANCH_SET }.map { it.value })
        for(t in 8_050_000L..9_000_000L step 50000) all+=m.accept(FaceObservation(t)).commands
        assertFalse(m.active);assertEquals(1,all.count { it.kind==FaceCommandKind.MUSIC_STOP })
        assertEquals(1,m.diagnostics()["neutralStops"]);assertEquals(0,m.diagnostics()["faceLostStops"])
    }
    @Test fun calibrationLearnsNaturalBrowJawBaselineAndReadinessMeansCanStart() {
        val m=FaceGestureMachine(FaceMix());assertFalse(m.readyToPerform)
        for(t in 0L..1_500_000L step 100000) m.accept(FaceObservation(t,smile=.12f,jaw=.26f,brow=.58f,
            eyeLeft=if(t==500000L) .95f else 0f,eyeRight=if(t==500000L) .95f else 0f))
        assertEquals(FaceMusicState.SILENT_NEUTRAL,m.state);assertTrue(m.readyToPerform);assertFalse(m.active)
        val commands=(1_600_000L..2_100_000L step 100000).flatMap { m.accept(FaceObservation(it,smile=.95f,jaw=.26f,brow=.58f)).commands }
        assertEquals(1,commands.count { it.kind==FaceCommandKind.MUSIC_START });assertTrue(m.active)
        m.stop(2200000);assertFalse(m.readyToPerform)
    }
    @Test fun unstableOrSmilingCalibrationNeverPretendsReady() {
        val m=FaceGestureMachine(FaceMix())
        for(t in 0L..3_000_000L step 100000) m.accept(FaceObservation(t,smile=.9f))
        assertFalse(m.readyToPerform);assertFalse(m.active)
        for(t in 3_100_000L..5_000_000L step 100000) m.accept(FaceObservation(t,brow=if(t%200000==0L) .7f else .1f))
        assertFalse(m.readyToPerform)
        for(t in 5_100_000L..6_600_000L step 100000) m.accept(FaceObservation(t,brow=.45f))
        assertTrue(m.readyToPerform);assertFalse(m.active)
    }
    @Test fun timeDwellIndependentOfFrameCountAndBatchSize() {
        val times=listOf(10,15,24,30).map { fps->
            val m=FaceGestureMachine(FaceMix());val all=ArrayList<FaceMusicCommand>()
            val observations=(0..fps*6).map { n->val t=n*1_000_000L/fps;FaceObservation(t,smile=if(t>=2_000_000 && t<4_500_000) .9f else 0f) }
            observations.chunked(7).forEach { batch->batch.forEach { all+=m.accept(it).commands } }
            assertEquals(1,all.count { it.kind==FaceCommandKind.MUSIC_START });assertEquals(1,all.count { it.kind==FaceCommandKind.MUSIC_STOP })
            all.first { it.kind==FaceCommandKind.MUSIC_START }.timeUs
        }
        assertTrue(times.max()-times.min()<=100_000)
    }
    @Test fun staleAndOutOfOrderCannotTriggerAndLostFaceStops() {
        val m=started()
        assertTrue(m.accept(FaceObservation(1_700_000,smile=.99f),2_100_000).commands.isEmpty())
        assertTrue(m.tick(2_450_000).any { it.kind==FaceCommandKind.MUSIC_STOP });assertFalse(m.active)
        assertTrue(m.accept(FaceObservation(2_500_000,smile=.99f)).commands.none { it.kind==FaceCommandKind.MUSIC_START })
        val cold=FaceGestureMachine(FaceMix());cold.accept(FaceObservation(0));cold.tick(600_000)
        for(t in 700_000L..2_000_000L step 100000) cold.accept(FaceObservation(t,smile=.9f))
        assertFalse(cold.active)
    }
    @Test fun manualStopLatchAndDisabledGestures() {
        val m=started();m.stop(2_100_000)
        for(t in 2_200_000L..3_500_000L step 100000) assertTrue(m.accept(FaceObservation(t,smile=.9f)).commands.isEmpty())
        assertFalse(m.active)
        val disabled=FaceGestureMachine(FaceMix(gestures=0));calibration(disabled)
        val commands=(1_600_000L..5_000_000L step 100000).flatMap { disabled.accept(FaceObservation(it,smile=.9f,brow=.9f,jaw=.9f,yaw=25f,eyeLeft=if(it>2_000_000) .9f else 0f,eyeRight=if(it>2_000_000) .9f else 0f)).commands }
        assertTrue(commands.none { it.kind in listOf(FaceCommandKind.BRANCH_SET,FaceCommandKind.REGISTER_LIFT,FaceCommandKind.FILL_REQUEST) })
    }
    private val ledger=listOf(e(1_000_000,FaceCommandKind.MUSIC_START),e(2_100_000,FaceCommandKind.BRANCH_SET,-1f),
        e(3_200_000,FaceCommandKind.ENERGY_CHANGE,1f),e(3_500_000,FaceCommandKind.REGISTER_LIFT,1f),e(4_000_000,FaceCommandKind.FILL_REQUEST),
        e(6_000_000,FaceCommandKind.MUSIC_STOP),e(7_000_000,FaceCommandKind.MUSIC_START),e(9_000_000,FaceCommandKind.MUSIC_STOP))
    private fun render(mix: FaceMix,block: Int,total: Int=480000,commands: List<FaceMusicCommand> = ledger): FloatArray {
        val r=FaceArrangementRenderer(mix,commands);val all=FloatArray(total);var at=0
        while(at<total) { val b=FloatArray(minOf(block,total-at));r.render(b);b.copyInto(all,at);at+=b.size };return all
    }
    @Test fun pcmIndependentOfChunkSizeAndTwoNeutralCycles() {
        val a=render(FaceMix(),127);val b=render(FaceMix(),1024)
        assertArrayEquals(a,b,0f);assertTrue(a.take(48000).all { it==0f })
        assertTrue(a.sliceArray(294000 until 336000).all { it==0f })
        assertTrue(a.sliceArray(437000 until 480000).all { it==0f })
        assertTrue(a.sliceArray(48000 until 288000).any { abs(it)>.01 })
    }
    @Test fun branchesQuantizeToBarAndDoNotRestart() {
        val mix=FaceMix(factoryId="velvet_heart");val r=FaceArrangementRenderer(mix)
        r.apply(e(0,FaceCommandKind.MUSIC_START));r.apply(e(100000,FaceCommandKind.BRANCH_SET,-1f))
        val boundary=(3*48000L*60+73)/74
        for(t in 0 until boundary) r.sample(t)
        assertEquals(0,r.harmonyBranch);r.sample(boundary);assertEquals(-1,r.harmonyBranch);assertEquals(1,r.branchChanges)
    }
    @Test fun energyDensityAndHarmonyLiftChangeActualPCM() {
        val start=listOf(e(0,FaceCommandKind.MUSIC_START))
        val quiet=render(FaceMix(factoryId="neon_dj_club"),1024,commands=start)
        val rich=render(FaceMix(factoryId="neon_dj_club"),1024,commands=start+listOf(e(100000,FaceCommandKind.ENERGY_CHANGE,1f),e(200000,FaceCommandKind.REGISTER_LIFT,1f)))
        assertFalse(quiet.contentEquals(rich));assertTrue(rich.count { abs(it)>.0001f }>0)
    }
    @Test fun maximumMixAllPresetsIsFiniteBoundedAndProduceRealPreviews() {
        val out=File("../handover/phase_07/evidence_optional/catalog").apply { mkdirs() }
        val rows=ArrayList<String>()
        for(p in FacePresetScoreCatalog.entries) {
            val mix=FaceMix(factoryId=p.id,volume=100,gains=listOf(100,100,100))
            val commands=listOf(e(0,FaceCommandKind.MUSIC_START),e(0,FaceCommandKind.ENERGY_CHANGE,1f),e(0,FaceCommandKind.REGISTER_LIFT,1f),e(2_000_000,FaceCommandKind.FILL_REQUEST))
            val pcm=render(mix,1024,commands=commands)
            val peak=pcm.maxOf { abs(it) };assertTrue(pcm.all { it.isFinite() && abs(it)<.93f });assertTrue(peak>.01f)
            val data=ByteBuffer.allocate(pcm.size*4).order(ByteOrder.LITTLE_ENDIAN)
            pcm.forEach { val s=WavFormat.pcm16(it).toShort();data.putShort(s).putShort(s) }
            val header=ByteBuffer.allocate(44).order(ByteOrder.LITTLE_ENDIAN).put("RIFF".toByteArray()).putInt(36+data.capacity()).put("WAVEfmt ".toByteArray()).putInt(16)
                .putShort(1).putShort(2).putInt(48000).putInt(192000).putShort(4).putShort(16).put("data".toByteArray()).putInt(data.capacity())
            val file=File(out,"${p.id}_10s.wav");file.outputStream().use { it.write(header.array());it.write(data.array()) }
            val sha=MessageDigest.getInstance("SHA-256").digest(file.readBytes()).joinToString("") { "%02x".format(it) }
            val counts=p.branches[1].map { phrase->"{\"part\":\"${phrase.part}\",\"notes\":[${(0..2).joinToString { stem->phrase.notes.count { it.stem==stem && it.midi>=0 }.toString() }}],\"rests\":[${(0..2).joinToString { stem->phrase.notes.count { it.stem==stem && it.midi<0 }.toString() }}]}" }
            rows+="{\"id\":\"${p.id}\",\"bpm\":${p.bpm},\"meter\":${p.meter},\"programs\":[${p.programs.joinToString { "\"$it\"" }}],\"progression\":\"${p.progression}\",\"groove\":\"${p.groove}\",\"sections\":[${counts.joinToString()}],\"melodyFingerprint\":\"${p.fingerprint(true)}\",\"arrangementFingerprint\":\"${p.fingerprint()}\",\"scoreDurationSeconds\":${16*60.0*p.meter/p.bpm},\"previewPeak\":$peak,\"wavSha256\":\"$sha\"}"
        }
        File(out,"catalog.json").writeText("[${rows.joinToString(",\n")}]")
    }
    @Test fun snapshotValidationAndFactoryImmutability() {
        val original=FacePresetScoreCatalog.entries.first().fingerprint()
        val gains=mutableListOf(20,30,40);val frozen=FaceMix(gains=gains).frozen();gains[0]=100
        assertEquals(20,frozen.gains[0]);assertEquals(original,FacePresetScoreCatalog.entries.first().fingerprint())
        assertThrows(IllegalArgumentException::class.java) { FaceMix(schema=2) }
        assertThrows(IllegalArgumentException::class.java) { FaceMix(factoryId="unknown") }
        assertThrows(IllegalArgumentException::class.java) { FaceMix(bpm=200) }
    }
    @Test fun fullMinuteMaximumDensityAcrossAllProgressionBanks() {
        val rows=ArrayList<String>()
        for(p in FacePresetScoreCatalog.entries) {
            val commands=listOf(e(0,FaceCommandKind.MUSIC_START),e(0,FaceCommandKind.ENERGY_CHANGE,1f),e(0,FaceCommandKind.REGISTER_LIFT,1f),
                e(12_000_000,FaceCommandKind.BRANCH_SET,-1f),e(28_000_000,FaceCommandKind.BRANCH_SET,1f),e(44_000_000,FaceCommandKind.BRANCH_SET,0f))
            val r=FaceArrangementRenderer(FaceMix(factoryId=p.id,volume=100,gains=listOf(100,100,100)),commands)
            val block=FloatArray(1024);var count=0L;var squares=0.0;var peak=0f
            while(count<60L*48000) {
                r.render(block)
                for(sample in block) { assertTrue(sample.isFinite() && abs(sample)<.93f);peak=maxOf(peak,abs(sample));squares+=sample*sample }
                count+=block.size
            }
            assertTrue("Overload duty ${p.id}: ${r.guardSamples}",r.guardSamples<count*.02)
            rows+="{\"id\":\"${p.id}\",\"frames\":$count,\"peak\":$peak,\"rms\":${kotlin.math.sqrt(squares/count)},\"preGuardPeak\":${r.preGuardPeak},\"guardSamples\":${r.guardSamples},\"branchChanges\":${r.branchChanges}}"
        }
        File("../handover/phase_07/evidence_optional/catalog/HEADROOM.json").writeText("[${rows.joinToString()}]")
    }
}
