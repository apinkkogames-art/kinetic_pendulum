package com.kineticmusic.pendulum

import android.app.Instrumentation
import android.os.Bundle
import androidx.lifecycle.SavedStateHandle
import com.kineticmusic.pendulum.audio.ExportStage
import com.kineticmusic.pendulum.data.*
import com.kineticmusic.pendulum.music.*
import com.kineticmusic.pendulum.ui.PendulumViewModel
import com.kineticmusic.pendulum.video.*
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.flow.first
import org.json.JSONObject
import java.io.File
import java.io.ByteArrayOutputStream
import java.util.concurrent.atomic.AtomicBoolean

/** Executes real VM, saved-state, AudioTrack, Room and production media controllers. */
class EditorVerification: Instrumentation() {
    override fun onCreate(arguments: Bundle?) { super.onCreate(arguments);start() }
    private fun await(seconds: Int=300,condition: ()->Boolean) {
        val end=System.nanoTime()+seconds*1_000_000_000L
        while(!condition()) { check(System.nanoTime()<end) { "Timed out" };Thread.sleep(25) }
    }
    override fun onStart() {
        val app=targetContext.applicationContext as PendulumApplication
        val out=File(app.filesDir,"03b_r1_qa").apply { mkdirs() }
        val report=JSONObject();val created=mutableListOf<String>()
        var vm: PendulumViewModel?=null
        try {
            startActivitySync(android.content.Intent(targetContext,MainActivity::class.java).addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK))
            val song=SongCatalog.entries.first();val original=SongScoreCodec.encode(song.score)
            val handle=SavedStateHandle()
            runOnMainSync { vm=PendulumViewModel(app,handle);vm!!.useSong(song,"03B_R1_QA");vm!!.openArrangement() }
            val model=vm!!;val states=mutableListOf(model.state.value.composition)
            repeat(40) { i -> runOnMainSync {
                model.scoreEdit { s -> val n=s.notes.first { it.midi>=0 };ScoreEdits.replace(s,n,n.copy(velocity=40+i)) }
                states+=model.state.value.composition
            } }
            check(model.canUndoScore)
            for(i in 39 downTo 0) { runOnMainSync { model.undoScore() };check(states[i]==model.state.value.composition) }
            for(i in 1..40) { runOnMainSync { model.redoScore() };check(states[i]==model.state.value.composition) }
            runOnMainSync { model.undoScore();model.scoreEdit { s -> ScoreEdits.transpose(s,s.notes.filter { it.midi>=0 },1) } }
            check(!model.canRedoScore)
            val before=model.state.value.composition
            runOnMainSync { model.scoreEdit { ScoreEdits.add(it,SongNote(-120,120,60)) } }
            check(before==model.state.value.composition && model.scoreMessage.value!=null)
            runOnMainSync {
                val s=model.state.value.composition.arrangement!!
                val p=ScoreEdits.copy(s,s.sections.first().start,s.sections.first().end)
                model.scoreEdit { ScoreEdits.paste(it,p,it.sections[1].start,true) }
            }
            val pasted=model.state.value.composition
            runOnMainSync { model.undoScore() };check(before==model.state.value.composition)
            runOnMainSync { model.redoScore() };check(pasted==model.state.value.composition)
            runOnMainSync { model.edit(pasted.copy(bpm=91,timbre=Timbre.HARP,pattern="heart",palette="laser_cyan"));model.auditionScore() }
            val edited=model.state.value.composition
            await(20) { model.engine.playing && model.engine.positionNanos()>1_000_000_000L }
            runOnMainSync { model.engine.pause() };await(10) { !model.engine.playing }
            report.put("fortyExactUndoRedoBranchInvalidPaste",true).put("realAudioTrackEditedAudition",true)
            val completed=AtomicBoolean()
            runOnMainSync { model.save("03B_R1_QA",false) { completed.set(true) } };await { completed.get() }
            val id=checkNotNull(model.state.value.id);created+=id
            val row=runBlocking { app.repository.creations.first { list -> list.any { it.id==id } } }.first { it.id==id }
            check(CompositionCodec.decode(row.compositionJson)==edited)
            runOnMainSync { model.reopen(row);model.openArrangement() };check(!model.canUndoScore)
            completed.set(false)
            runOnMainSync { model.save("03B_R1_QA_COPY",true) { completed.set(true) } };await { completed.get() }
            val copy=checkNotNull(model.state.value.id);created+=copy;check(copy!=id)
            var restored: PendulumViewModel?=null
            runOnMainSync { restored=PendulumViewModel(app,handle) }
            check(restored!!.state.value.composition==edited && restored!!.state.value.route=="arrangement")
            check(!restored!!.canUndoScore);restored!!.engine.close()
            check(SongScoreCodec.encode(song.score)==original)
            val old=runBlocking { app.repository.creations.first() }
            for(r in old) check(CompositionCodec.decode(CompositionCodec.encode(CompositionCodec.decode(r.compositionJson)))==CompositionCodec.decode(r.compositionJson))
            report.put("roomSaveReopenCopySavedState",true).put("catalogImmutable",true).put("allRowsReadable",old.size)
            val originalOut=ByteArrayOutputStream();val editedOut=ByteArrayOutputStream()
            val a=OfflineWavRenderer().render(song.defaults,30,originalOut)
            val b=OfflineWavRenderer(4096).render(edited,30,editedOut)
            check(a.sha256!=b.sha256)
            report.put("sourceWavSha256",a.sha256).put("editedWavSha256",b.sha256)
            val wav=app.wavExports;val video=app.mp4Exports
            await { !wav.state.value.recovering && !video.state.value.recovering }
            runOnMainSync { wav.open("03B_R1_Edited",edited);wav.duration(30);model.exportWav();video.start(edited) }
            check(video.state.value.stage!=ExportStage.RENDERING)
            await { wav.state.value.stage in listOf(ExportStage.SUCCESS,ExportStage.ERROR) }
            check(wav.state.value.stage==ExportStage.SUCCESS && wav.state.value.result!!.sha256==b.sha256)
            app.contentResolver.openInputStream(wav.state.value.uri!!)!!.use { input -> File(out,"edited_30s.wav").outputStream().use { input.copyTo(it) } }
            await { !app.exportGate.active }
            runOnMainSync { video.open("03B_R1_Edited",edited);video.duration(15);model.exportMp4();wav.start(edited) }
            check(wav.state.value.stage!=ExportStage.RENDERING)
            await { video.state.value.stage in listOf(ExportStage.SUCCESS,ExportStage.ERROR) }
            check(video.state.value.stage==ExportStage.SUCCESS)
            val uri=video.state.value.uri!!
            app.contentResolver.openInputStream(uri)!!.use { input -> File(out,"edited_15s.mp4").outputStream().use { input.copyTo(it) } }
            report.put("mp4",video.state.value.result).put("editedMp4Sync",AvSyncMeasurement.measure(app,uri,edited,15))
            report.put("wav30sExactAndMp415sEdited",true).put("globalGateBothDirections",true)
            await { !app.exportGate.active }
            runOnMainSync { video.open("03B_R1_cancel",edited);video.duration(120);video.start(edited) }
            await { video.state.value.progress.videoFrames>2 };runOnMainSync { video.cancel() }
            await { video.state.value.stage==ExportStage.CANCELLED };check(!video.state.value.cleanupIncomplete)
            report.put("videoCancel",true).put("status","PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING")
        } catch(e: Throwable) { report.put("status","FAIL").put("error",android.util.Log.getStackTraceString(e)) }
        finally {
            vm?.engine?.close()
            runBlocking { for(id in created) app.repository.delete(id) }
            report.put("isolatedQaRowsRemoved",created.size)
            File(out,"VALIDATION.json").writeText(report.toString(2))
        }
        finish(if(report.optString("status").startsWith("PASS")) 0 else 1,Bundle().apply { putString("stream",report.toString()) })
    }
}
