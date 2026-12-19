package com.kineticmusic.pendulum

import android.app.Instrumentation
import android.os.Bundle
import android.media.MediaMetadataRetriever
import android.net.Uri
import androidx.lifecycle.SavedStateHandle
import com.kineticmusic.pendulum.audio.ExportStage
import com.kineticmusic.pendulum.data.*
import com.kineticmusic.pendulum.music.*
import com.kineticmusic.pendulum.ui.PendulumViewModel
import com.kineticmusic.pendulum.video.*
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.flow.first
import org.json.JSONObject
import org.json.JSONArray
import java.io.File
import java.io.FileOutputStream
import java.util.concurrent.atomic.AtomicBoolean

/** Actual app domain/VM/AudioTrack/Room/controllers/codecs. Only deletes IDs this run creates. */
class SongVerification: Instrumentation() {
    private var args=Bundle()
    override fun onCreate(arguments: Bundle?) { args=arguments ?: Bundle();super.onCreate(arguments);start() }
    private fun await(seconds: Int=300, condition: ()->Boolean) {
        val end=System.nanoTime()+seconds*1_000_000_000L
        while(!condition()) { check(System.nanoTime()<end) { "Timed out" };Thread.sleep(25) }
    }
    override fun onStart() {
        val app=targetContext.applicationContext as PendulumApplication
        val out=File(app.filesDir,"03a_qa").apply { mkdirs() }
        val report=JSONObject();val created=mutableListOf<String>()
        var vm: PendulumViewModel?=null
        try {
            startActivitySync(android.content.Intent(targetContext,MainActivity::class.java).addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK))
            if(args.getString("song")=="legacy") {
                val c=Composition();val file=File(out,"legacy_15s.mp4")
                val encoding=FileOutputStream(file).use { NativeMp4Renderer().render(it.fd,c,15,RenderCancellation()) }
                val uri=Uri.fromFile(file)
                report.put("mp4",Mp4Inspection.inspect(app,uri,15)).put("sync",AvSyncMeasurement.measure(app,uri,c,15))
                    .put("pcmRms",encoding.pcm.rms).put("status","PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING")
                File(out,"legacy_VALIDATION.json").writeText(report.toString(2))
                finish(0,Bundle().apply { putString("stream",report.toString()) });return
            }
            val song=SongCatalog.find(args.getString("song") ?: "neon_nocturne")!!
            val c=song.defaults
            check(CompositionCodec.decode(CompositionCodec.encode(c))==c)
            val damaged=CompositionCodec.encode(c).replaceFirst("1|","77|")
            check(runCatching { CompositionCodec.decode(damaged) }.isFailure)
            val old=runBlocking { app.repository.creations.first() }
            for(row in old) check(CompositionCodec.decode(CompositionCodec.encode(CompositionCodec.decode(row.compositionJson)))==CompositionCodec.decode(row.compositionJson))
            report.put("legacyRowsReadable",old.size)
            val handle=SavedStateHandle()
            runOnMainSync { vm=PendulumViewModel(app,handle);vm!!.useSong(song,"03A_QA_"+song.id);vm!!.engine.play() }
            val model=vm!!
            await(15) { model.engine.playing && model.engine.positionNanos()>1_000_000_000L }
            runOnMainSync { model.engine.pause() };await(10) { !model.engine.playing }
            val paused=model.engine.positionNanos();Thread.sleep(100);check(model.engine.positionNanos()==paused)
            report.put("realAudioTrackStartedAndPaused",true).put("pausedNanos",paused)
            runOnMainSync { model.edit(model.state.value.composition.copy(bpm=91,timbre=Timbre.HARP,pattern="heart",palette="laser_cyan")) }
            val edited=model.state.value.composition
            val savedDone=AtomicBoolean()
            runOnMainSync { model.save("03A_QA_"+song.id,false) { savedDone.set(true) } }
            await { savedDone.get() }
            val id=checkNotNull(model.state.value.id);created+=id
            val row=runBlocking { app.repository.creations.first { list -> list.any { it.id==id } } }.first { it.id==id }
            check(CompositionCodec.decode(row.compositionJson)==edited)
            runOnMainSync { model.reopen(row) };check(model.state.value.composition==edited)
            savedDone.set(false)
            runOnMainSync { model.save("03A_QA_copy_"+song.id,true) { savedDone.set(true) } };await { savedDone.get() }
            val copy=checkNotNull(model.state.value.id);created+=copy;check(copy!=id)
            report.put("saveReopenSaveAsNew",true).put("scorePayloadBytes",CompositionCodec.encode(edited).toByteArray().size)
            var restored: PendulumViewModel?=null
            runOnMainSync { restored=PendulumViewModel(app,handle) }
            check(restored!!.state.value.composition==edited)
            restored!!.engine.close();report.put("savedStateRestoresCompleteSnapshot",true)
            val prior=runBlocking { app.preferences.songFavorites.first() }
            runBlocking {
                app.preferences.toggleSongFavorite(song.id)
                check((song.id in app.preferences.songFavorites.first())!=(song.id in prior))
                app.preferences.toggleSongFavorite(song.id)
                check(app.preferences.songFavorites.first()==prior)
            }
            report.put("datastoreFavoriteRoundTrip",true)
            val wav=app.wavExports;val video=app.mp4Exports
            await { !wav.state.value.recovering && !video.state.value.recovering }
            runOnMainSync { wav.open("03A_QA_"+song.id,c);wav.duration(30);wav.start(c);video.open("rejected",c);video.start(c) }
            check(video.state.value.stage!=ExportStage.RENDERING)
            await { wav.state.value.stage in listOf(ExportStage.SUCCESS,ExportStage.ERROR) }
            check(wav.state.value.stage==ExportStage.SUCCESS)
            val wavUri=checkNotNull(wav.state.value.uri)
            app.contentResolver.openInputStream(wavUri)!!.use { input -> File(out,song.id+"_30s.wav").outputStream().use { input.copyTo(it) } }
            val expected=File(out,"expected.wav")
            val expectedResult=OfflineWavRenderer(4096).render(c,30,expected.outputStream())
            check(expectedResult.sha256==wav.state.value.result!!.sha256)
            report.put("wav",JSONObject().put("uri",wavUri).put("frames",expectedResult.pcm.frames).put("sha256",expectedResult.sha256).put("rms",expectedResult.pcm.rms))
            check(expected.delete())
            await { !app.exportGate.active }
            runOnMainSync { video.open("03A_QA_"+song.id,c);video.duration(15);video.start(c);wav.start(c) }
            check(wav.state.value.stage!=ExportStage.RENDERING)
            await { video.state.value.stage in listOf(ExportStage.SUCCESS,ExportStage.ERROR) }
            check(video.state.value.stage==ExportStage.SUCCESS)
            val uri=checkNotNull(video.state.value.uri)
            app.contentResolver.openInputStream(uri)!!.use { input -> File(out,song.id+"_15s.mp4").outputStream().use { input.copyTo(it) } }
            report.put("mp4",video.state.value.result).put("sync",AvSyncMeasurement.measure(app,uri,c,15))
            MediaMetadataRetriever().use { r ->
                r.setDataSource(app,uri)
                val hashes=mutableListOf<Int>()
                for(t in listOf(0L,7_500_000L,14_000_000L)) {
                    val image=checkNotNull(r.getFrameAtTime(t,MediaMetadataRetriever.OPTION_CLOSEST))
                    hashes+=image.getPixel(360,640)
                    FileOutputStream(File(out,"${song.id}_frame_$t.png")).use { image.compress(android.graphics.Bitmap.CompressFormat.PNG,100,it) };image.recycle()
                }
            }
            report.put("globalGateBothDirections",true)
            await { !app.exportGate.active }
            runOnMainSync { video.open("03A_QA_cancel",c);video.duration(120);video.start(c) }
            await { video.state.value.progress.videoFrames>2 };runOnMainSync { video.cancel() }
            await { video.state.value.stage==ExportStage.CANCELLED };check(!video.state.value.cleanupIncomplete)
            await { !app.exportGate.active };runOnMainSync { video.retry() };check(video.state.value.stage==ExportStage.READY)
            report.put("songVideoCancelRetry",true)
            await { !app.exportGate.active }
            runOnMainSync { wav.open("03A_QA_cancel",c);wav.duration(120);wav.start(c) }
            await { wav.state.value.frames>0 };runOnMainSync { wav.cancel() }
            await { wav.state.value.stage==ExportStage.CANCELLED };check(!wav.state.value.cleanupIncomplete)
            report.put("songWavCancel",true)
            report.put("noteEvents",JSONArray(PhaseSnapshot(c).events(0,song.score.durationNanos(c.bpm)).map { e ->
                JSONObject().put("nanos",e.timeNanos).put("frame48k",e.frameAt(48000)).put("midi",e.midi).put("velocity",e.velocity) }))
            report.put("songId",song.id).put("status","PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING")
        } catch(e: Throwable) {
            report.put("status","FAIL").put("error",android.util.Log.getStackTraceString(e))
        } finally {
            vm?.engine?.close()
            runBlocking { for(id in created) app.repository.delete(id) }
            report.put("isolatedQaRowsRemoved",created.size)
            File(out,"${args.getString("song") ?: "neon_nocturne"}_VALIDATION.json").writeText(report.toString(2))
        }
        finish(if(report.optString("status").startsWith("PASS")) 0 else 1,Bundle().apply { putString("stream",report.toString()) })
    }
}
