package com.kineticmusic.pendulum

import android.app.Instrumentation
import android.content.Intent
import android.os.Bundle
import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.ViewModelProvider
import com.kineticmusic.pendulum.audio.ExportStage
import com.kineticmusic.pendulum.data.*
import com.kineticmusic.pendulum.music.*
import com.kineticmusic.pendulum.ui.PendulumViewModel
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.runBlocking
import org.json.JSONArray
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.io.File
import java.util.concurrent.atomic.AtomicBoolean

/** Production VM/Room/AudioTrack/media integration. Only deletes UUIDs created here.
 * Raw media remain in app QA files; no data clear, OS volume or display mutation. */
class LayerMixerVerification: Instrumentation() {
    private var mode="core"
    private val mixer=LayerMixer(MixerMode.LAYERED,InstrumentLayer(Timbre.PIANO,100),
        InstrumentLayer(Timbre.FLUTE,77),InstrumentLayer(Timbre.WARM_GLASS,65))
    private val app get()=targetContext.applicationContext as PendulumApplication
    private val out get()=File(app.filesDir,"03c_qa").apply { mkdirs() }
    override fun onCreate(arguments: Bundle?) { super.onCreate(arguments);mode=arguments?.getString("mode") ?: mode;start() }
    private fun await(seconds: Int=180,condition: ()->Boolean) {
        val deadline=System.nanoTime()+seconds*1_000_000_000L
        while(!condition()) { check(System.nanoTime()<deadline) { "Timeout $mode" };Thread.sleep(25) }
    }
    override fun onStart() {
        val report=JSONObject().put("mode",mode);val created=mutableListOf<String>()
        var vm: PendulumViewModel?=null
        val before=runBlocking { app.repository.creations.first() }.sortedBy { it.id }
        try {
            val activity=startActivitySync(Intent(targetContext,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            runOnMainSync { vm=ViewModelProvider(activity as androidx.lifecycle.ViewModelStoreOwner)[PendulumViewModel::class.java] }
            val model=vm!!
            if(mode=="core") core(model,report,created) else if(mode=="exports") exports(model,report) else error("Unknown mode")
            report.put("status","PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING")
        } catch(e: Throwable) { report.put("status","FAIL").put("error",android.util.Log.getStackTraceString(e)) }
        finally {
            vm?.engine?.pause();vm?.let { await(15) { !it.engine.playing } }
            runBlocking { for(id in created) app.repository.delete(id) }
            val after=runBlocking { app.repository.creations.first() }.sortedBy { it.id }
            report.put("knownQaRowsRemoved",created.size).put("originalRowsExact",before==after).put("originalRowCount",before.size)
            if(before!=after) report.put("status","FAIL").put("rowError","Original rows changed")
            File(out,"$mode.json").writeText(report.toString(2))
        }
        finish(if(report.optString("status").startsWith("PASS")) 0 else 1,Bundle().apply { putString("stream",report.toString()) })
    }
    private fun core(model: PendulumViewModel,report: JSONObject,created: MutableList<String>) {
        val old=CompositionCodec.encode(Composition(timbre=Timbre.NEON_PLUCK))
        check(!JSONObject(old).has("mixer") && CompositionCodec.decode(old).mixer==null)
        val rows=JSONArray();report.put("threeSongs",rows)
        val songs=listOf(SongCatalog.entries.first { it.score.meter==3 },SongCatalog.entries.first { it.score.meter==4 },SongCatalog.entries.last())
        for(song in songs) {
            val original=SongScoreCodec.encode(song.score)
            runOnMainSync { model.useSong(song,"03C_QA");model.edit(model.state.value.composition.copy(mixer=mixer));model.openArrangement() }
            val baseline=model.state.value.composition
            runOnMainSync { model.scoreEdit { s -> val n=s.notes.first { it.midi>=0 };ScoreEdits.replace(s,n,n.copy(layer=(n.layer+1)%3)) } }
            val edited=model.state.value.composition
            runOnMainSync { model.undoScore() };check(model.state.value.composition==baseline)
            runOnMainSync { model.redoScore() };check(model.state.value.composition==edited)
            runOnMainSync { model.auditionScore() };await(20) { model.engine.playing && model.engine.positionNanos()>500000000 }
            val startsField=model.engine.javaClass.getDeclaredField("trackStarts").apply { isAccessible=true }
            val starts=startsField.getInt(model.engine);val position=model.engine.positionNanos()
            repeat(30) { level ->
                runOnMainSync { val c=model.state.value.composition;val m=c.mixer!!;model.preview(c.copy(mixer=m.withLayer(1,m[1].copy(volume=level*3)))) }
                Thread.sleep(20)
            }
            for(i in 0..2) {
                runOnMainSync { val c=model.state.value.composition;val m=c.mixer!!;model.edit(c.copy(mixer=m.withLayer(i,m[i].copy(program=Timbre.KOTO,muted=true,solo=true)))) }
                Thread.sleep(100)
            }
            runOnMainSync { val c=model.state.value.composition;model.edit(c.copy(mixer=mixer));model.engine.auditionLayer(1) }
            Thread.sleep(350)
            for(mode in listOf(MixerMode.SINGLE,MixerMode.LAYERED)) {
                runOnMainSync { val c=model.state.value.composition;model.edit(c.copy(mixer=c.mixer!!.copy(mode=mode))) }
                Thread.sleep(100)
            }
            check(model.engine.playing && model.engine.positionNanos()>position)
            check(startsField.getInt(model.engine)==starts) { "Mixer churned AudioTrack" }
            runOnMainSync { model.undoScore() };check(model.state.value.composition.arrangement==baseline.arrangement)
            check(model.state.value.composition.mixer==mixer)
            runOnMainSync { model.redoScore() };check(model.state.value.composition.arrangement==edited.arrangement)
            check(model.state.value.composition.mixer==mixer)
            check(SongScoreCodec.encode(song.score)==original)
            runOnMainSync { model.engine.pause() };await(15) { !model.engine.playing }
            rows.put(JSONObject().put("song",song.id).put("meter",song.score.meter).put("undoRedoLayers",true)
                .put("mixerEditsAndAuditionNoTrackRestart",true).put("undoRedoAfterMixerAndModeEdits",true)
                .put("audio",JSONObject(model.engine.diagnosticsJson())))
        }
        for(mode in MixerMode.entries) {
            val c=model.state.value.composition.copy(mixer=mixer.copy(mode=mode,
                harmony=mixer.harmony.copy(muted=true,solo=true),atmosphere=mixer.atmosphere.copy(solo=true)))
            runOnMainSync { model.edit(c) };check(model.state.value.dirty)
            val saved=AtomicBoolean()
            runOnMainSync { model.save("03C_QA_$mode",true) { saved.set(true) } };await { saved.get() }
            val id=model.state.value.id!!;created+=id
            val row=runBlocking { app.repository.creations.first { list -> list.any { it.id==id } } }.first { it.id==id }
            check(CompositionCodec.decode(row.compositionJson)==c)
            runOnMainSync { model.reopen(row) };check(model.state.value.composition==c && !model.state.value.dirty)
            saved.set(false);runOnMainSync { model.save("03C_QA_COPY_$mode",true) { saved.set(true) } };await { saved.get() }
            created+=model.state.value.id!!;check(model.state.value.id!=id)
        }
        val c=model.state.value.composition
        val handle=SavedStateHandle(mapOf("editor" to JSONObject().put("route","composer").put("composition",CompositionCodec.encode(c))
            .put("title","03C_RESTORE").put("id","").put("dirty",true).put("tab",1).put("returnRoute","home").put("origin","home").toString()))
        runOnMainSync { val restored=PendulumViewModel(app,handle);check(restored.state.value.composition==c);restored.engine.close() }
        report.put("legacyJsonOptional",true).put("singleLayeredRoomCopyReopen",true).put("savedStateRestored",true)
    }
    private fun exports(model: PendulumViewModel,report: JSONObject) {
        val song=SongCatalog.entries.first { it.score.meter==3 };val edited=song.defaults.copy(mixer=mixer,masterVolume=100)
        runOnMainSync { model.openNew(edited,"03C_EXPORT_QA") }
        val wav=app.wavExports;val video=app.mp4Exports
        await { !wav.state.value.recovering && !video.state.value.recovering }
        val expected=OfflineWavRenderer(4096).render(edited,30,ByteArrayOutputStream())
        runOnMainSync { wav.open("03C_layered",song.defaults);wav.duration(30);model.exportWav();video.start(edited) }
        check(video.state.value.stage!=ExportStage.RENDERING)
        // Editing after acquisition must leave the export's frozen source unchanged.
        runOnMainSync { model.edit(edited.copy(mixer=mixer.copy(melody=mixer.melody.copy(muted=true)))) }
        await { wav.state.value.stage in listOf(ExportStage.SUCCESS,ExportStage.ERROR) }
        check(wav.state.value.stage==ExportStage.SUCCESS && wav.state.value.result!!.sha256==expected.sha256)
        val wavUri=wav.state.value.uri!!
        app.contentResolver.openInputStream(wavUri)!!.use { input -> File(out,"layered_30s.wav").outputStream().use { input.copyTo(it) } }
        report.put("layeredWav30s",JSONObject().put("sha256",expected.sha256).put("peak",expected.pcm.peak).put("rms",expected.pcm.rms))
        await { !app.exportGate.active }
        runOnMainSync { model.edit(edited);video.open("03C_layered",song.defaults);video.duration(15);model.exportMp4();wav.start(edited) }
        check(wav.state.value.stage!=ExportStage.RENDERING)
        runOnMainSync { model.edit(edited.copy(timbre=Timbre.TABLA,mixer=null)) }
        await { video.state.value.stage in listOf(ExportStage.SUCCESS,ExportStage.ERROR) }
        check(video.state.value.stage==ExportStage.SUCCESS)
        val uri=video.state.value.uri!!
        app.contentResolver.openInputStream(uri)!!.use { input -> File(out,"layered_15s.mp4").outputStream().use { input.copyTo(it) } }
        report.put("layeredMp415s",video.state.value.result).put("layeredDecodedAudioSync",AvSyncMeasurement.measure(app,uri,edited,15))
        await { !app.exportGate.active }
        runOnMainSync { video.open("03C_cancel",edited);video.duration(120);video.start(edited) }
        await { video.state.value.progress.videoFrames>2 };runOnMainSync { video.cancel() }
        await { video.state.value.stage==ExportStage.CANCELLED };check(!video.state.value.cleanupIncomplete)
        await { !app.exportGate.active }
        runOnMainSync { video.retry();video.duration(15);video.start(edited) }
        await { video.state.value.stage in listOf(ExportStage.SUCCESS,ExportStage.ERROR) }
        check(video.state.value.stage==ExportStage.SUCCESS)
        // Only remove this runner's known published QA media URIs.
        app.contentResolver.delete(wavUri,null,null);app.contentResolver.delete(uri,null,null)
        video.state.value.uri?.let { app.contentResolver.delete(it,null,null) }
        report.put("unsavedMixerFrozenAfterAcquisition",true).put("exportGateBothDirections",true).put("cancelRetry",true)
    }
}
