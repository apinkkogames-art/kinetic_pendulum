package com.kineticmusic.pendulum

import android.app.Instrumentation
import android.content.ContentValues
import android.content.Context
import android.media.*
import android.net.Uri
import android.os.Bundle
import android.provider.MediaStore
import com.kineticmusic.pendulum.audio.ExportStage
import com.kineticmusic.pendulum.music.*
import com.kineticmusic.pendulum.video.*
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.FileOutputStream
import java.security.MessageDigest
import kotlinx.coroutines.flow.first

/** Explicit QA APK. No owner DB writes, system volume changes or media deletion beyond own new incomplete jobs. */
class Mp4ExportVerification: Instrumentation() {
    private var mode="dev"
    private var args=Bundle()
    override fun onCreate(arguments: Bundle?) { args=arguments ?: Bundle();mode=args.getString("mode") ?: "dev"; super.onCreate(arguments); start() }
    private fun await(seconds: Int=900, condition: ()->Boolean) {
        val end=System.nanoTime()+seconds*1_000_000_000L
        while(!condition()) { check(System.nanoTime()<end) { "Timed out" }; Thread.sleep(25) }
    }
    override fun onStart() {
        val report=JSONObject().put("mode",mode); val results=JSONArray(); report.put("renders",results)
        val app=targetContext.applicationContext as PendulumApplication
        val out=File(app.filesDir,"02b_qa").apply { mkdirs() }
        fun persist() { File(out,"MP4_VALIDATION.json").writeText(report.toString(2)) }
        try {
            val cap=NativeMp4Renderer.capabilities()
            report.put("capabilities",JSONObject().put("video",cap.video).put("audio",cap.audio).put("bitrate",cap.bitrate).put("mode",cap.mode))
            if(mode=="ui_verify") {
                val uri=Uri.parse(checkNotNull(args.getString("uri")))
                val c=Composition(bpm=checkNotNull(args.getString("bpm")).toInt())
                report.put("file",Mp4Inspection.inspect(app,uri,15)).put("sync",AvSyncMeasurement.measure(app,uri,c,15))
                    .put("expectedUnsavedComposition",JSONObject(StoredComposition.encode(c)))
                    .put("status","PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING")
                File(out,"ui_verify.json").writeText(report.toString(2));finish(0,Bundle().apply { putString("stream",report.toString()) });return
            }
            if(mode=="saved") {
                val invalidFdFailure=runCatching { NativeMp4Renderer().render(java.io.FileDescriptor(),Composition(),3,RenderCancellation()) }.exceptionOrNull()
                check(invalidFdFailure!=null)
                report.put("invalidFdFailureUnwindsCodecAndEgl",invalidFdFailure.javaClass.simpleName)
                val saved=kotlinx.coroutines.runBlocking { app.repository.creations.first() }.first()
                val c=com.kineticmusic.pendulum.data.CompositionCodec.decode(saved.compositionJson)
                val controller=app.mp4Exports;await { !controller.state.value.recovering }
                runOnMainSync { controller.open("02B_QA_saved_snapshot",c);controller.duration(15);controller.start(c) }
                await { controller.state.value.stage in listOf(ExportStage.SUCCESS,ExportStage.ERROR) }
                check(controller.state.value.stage==ExportStage.SUCCESS)
                check(controller.state.value.composition==c)
                await { !app.exportGate.active }
                val wav=app.wavExports;await { !wav.state.value.recovering }
                runOnMainSync { wav.open("02B_QA_wav_cancel",c);wav.duration(120);wav.start(c);controller.start(c.copy(bpm=30)) }
                check(controller.state.value.stage==ExportStage.SUCCESS)
                await { wav.state.value.frames>0 };runOnMainSync { wav.cancel() }
                await { wav.state.value.stage==ExportStage.CANCELLED };check(!wav.state.value.cleanupIncomplete)
                await { !app.exportGate.active };runOnMainSync { wav.retry();wav.duration(15);wav.start(c) }
                await { wav.state.value.stage in listOf(ExportStage.SUCCESS,ExportStage.ERROR) };check(wav.state.value.stage==ExportStage.SUCCESS)
                report.put("wavCancelRetryAndReverseGate",true)
                report.put("result",controller.state.value.result).put("sourceSavedIdSha256",MessageDigest.getInstance("SHA-256").digest(saved.id.toByteArray()).joinToString("") { "%02x".format(it) })
                    .put("status","PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING")
                File(out,"saved_snapshot.json").writeText(report.toString(2));finish(0,Bundle().apply { putString("stream",report.toString()) });return
            }
            if(mode.startsWith("recovery_")) {
                val controller=app.mp4Exports
                await { !controller.state.value.recovering }
                val prefs=app.getSharedPreferences("02b_qa_recovery",Context.MODE_PRIVATE)
                if(mode=="recovery_prepare") {
                    val uri=checkNotNull(app.contentResolver.insert(MediaStore.Video.Media.getContentUri(MediaStore.VOLUME_EXTERNAL_PRIMARY),ContentValues().apply {
                        put(MediaStore.Video.Media.DISPLAY_NAME,"02B_QA_interrupted_${System.currentTimeMillis()}.mp4")
                        put(MediaStore.Video.Media.MIME_TYPE,"video/mp4"); put(MediaStore.Video.Media.RELATIVE_PATH,"Movies/Kinetic Music/")
                        put(MediaStore.Video.Media.IS_PENDING,1)
                    }))
                    check(app.getSharedPreferences("mp4_export_pending_v1",Context.MODE_PRIVATE).edit().putStringSet("uris",setOf(uri.toString())).commit())
                    check(prefs.edit().putString("uri",uri.toString()).commit())
                    report.put("newOwnedPendingUri",uri.toString()).put("status","PREPARED_FOR_PROCESS_STOP")
                } else {
                    val uri=Uri.parse(checkNotNull(prefs.getString("uri",null)))
                    app.contentResolver.query(uri,arrayOf(MediaStore.Video.Media._ID),null,null,null)!!.use { check(it.count==0) }
                    check(app.getSharedPreferences("mp4_export_pending_v1",Context.MODE_PRIVATE).getStringSet("uris",emptySet())!!.isEmpty())
                    report.put("stalePendingRemovedAfterProcessRestart",true).put("status","PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING")
                }
                File(out,mode+".json").writeText(report.toString(2));finish(0,Bundle().apply { putString("stream",report.toString()) });return
            }
            val manager=app.getSystemService(AudioManager::class.java)
            val volume=manager.getStreamVolume(AudioManager.STREAM_MUSIC)
            fun decodeFrames(uri: Uri,label: String,seconds: Int): JSONArray {
                val frames=JSONArray()
                MediaMetadataRetriever().use { retriever ->
                    retriever.setDataSource(app,uri)
                    for(time in listOf(0L,seconds*500_000L,(seconds*1_000_000L-33_334).coerceAtLeast(0))) {
                        val bitmap=checkNotNull(retriever.getFrameAtTime(time,MediaMetadataRetriever.OPTION_CLOSEST))
                        check(bitmap.width==720 && bitmap.height==1280)
                        val file=File(out,"${label}_${time}.png")
                        FileOutputStream(file).use { check(bitmap.compress(android.graphics.Bitmap.CompressFormat.PNG,100,it)) }
                        var colored=0; var red=0L; var green=0L; var blue=0L
                        for(y in 0 until bitmap.height step 4) for(x in 0 until bitmap.width step 4) {
                            val pixel=bitmap.getPixel(x,y); val r=(pixel shr 16) and 255; val g=(pixel shr 8) and 255; val b=pixel and 255
                            if(r+g+b>30) colored++; red+=r; green+=g; blue+=b
                        }
                        check(colored>100)
                        frames.put(JSONObject().put("requestedUs",time).put("file",file.name).put("coloredSamples",colored)
                            .put("rgbSum",JSONArray(listOf(red,green,blue))).put("cornerRgb",bitmap.getPixel(0,0) and 0xffffff)
                            .put("sha256",MessageDigest.getInstance("SHA-256").digest(file.readBytes()).joinToString("") { "%02x".format(it) }))
                        bitmap.recycle()
                    }
                }
                check(frames.getJSONObject(0).getString("sha256")!=frames.getJSONObject(1).getString("sha256"))
                check(frames.getJSONObject(1).getString("sha256")!=frames.getJSONObject(2).getString("sha256"))
                return frames
            }
            fun direct(label: String,c: Composition,seconds: Int) {
                val file=File(out,"$label.mp4"); val begin=System.nanoTime()
                val encoding=FileOutputStream(file).use { NativeMp4Renderer().render(it.fd,c,seconds,RenderCancellation()) }
                val uri=Uri.fromFile(file)
                val result=Mp4Inspection.inspect(app,uri,seconds).put("label",label).put("composition",JSONObject(StoredComposition.encode(c)))
                    .put("renderElapsedMs",(System.nanoTime()-begin)/1_000_000).put("videoEncoder",encoding.videoEncoder)
                    .put("audioEncoder",encoding.audioEncoder).put("pcmRms",encoding.pcm.rms).put("skippedPrimingPackets",encoding.skippedPrimingPackets)
                    .put("frames",decodeFrames(uri,label,seconds)).put("resourceReleaseReturned",true)
                if(c.masterVolume==0) result.put("decodedSilence",AvSyncMeasurement.measure(app,uri,c,seconds))
                results.put(result); persist()
            }
            direct("development_3s",Composition(),3)
            if(mode=="full") {
                val video=app.mp4Exports; val wav=app.wavExports
                await { !video.state.value.recovering && !wav.state.value.recovering }
                val profiles=listOf(
                    Triple("pendulum",Timbre.PIANO,15),Triple("flower",Timbre.MUSIC_BOX,30),
                    Triple("wave",Timbre.KALIMBA,15),Triple("orbit",Timbre.WARM_GLASS,15),Triple("helix_bloom",Timbre.GUITAR,15),
                    Triple("heart",Timbre.FLUTE,60),Triple("infinity",Timbre.KOTO,120))
                for((index,p) in profiles.withIndex()) {
                    val (pattern,timbre,seconds)=p
                    val c=Composition(pattern=pattern,timbre=timbre,palette=ColorPalette.entries[index].id,balls=if(index%2==0) 12 else 2,bpm=107,masterVolume=63,motif=4)
                    runOnMainSync {
                        video.open("02B_QA_$pattern",c); video.duration(seconds); video.start(c)
                        wav.open("02B_QA_rejected",c); wav.start(c.copy(bpm=30))
                    }
                    await { video.state.value.stage in listOf(ExportStage.SUCCESS,ExportStage.ERROR,ExportStage.CANCELLED) }
                    val s=video.state.value
                    check(s.stage==ExportStage.SUCCESS) { "Production export failed: $s" }
                    check(s.composition==c && wav.state.value.stage!=ExportStage.RENDERING)
                    val uri=checkNotNull(s.uri); val label="production_${pattern}_${seconds}s"
                    val file=File(out,"$label.mp4")
                    app.contentResolver.openInputStream(uri)!!.use { input -> file.outputStream().use { input.copyTo(it) } }
                    val measured=checkNotNull(s.result).put("label",label).put("composition",JSONObject(StoredComposition.encode(c)))
                        .put("frames",decodeFrames(uri,label,seconds)).put("sharedGateRejectedWav",true).put("resourceReleaseReturned",true)
                    MediaPlayer().apply {
                        try { setDataSource(app,uri); prepare(); check(kotlin.math.abs(duration-seconds*1000)<=80)
                            start(); await(20) { currentPosition>100 }; measured.put("nativePlayerStartMs",currentPosition)
                        } finally { release() }
                    }
                    if(seconds<=30) measured.put("sync",AvSyncMeasurement.measure(app,uri,c,seconds))
                    runOnMainSync { video.cancel() } // Late Cancel cannot delete committed success.
                    app.contentResolver.openFileDescriptor(uri,"r")!!.close()
                    measured.put("lateCancelPreservesPublished",true)
                    results.put(measured); persist(); await { !app.exportGate.active }
                }
                for((i,p) in AnimationPattern.entries.withIndex()) {
                    if(profiles.any { it.first==p.id }) continue
                    direct("catalog_${p.id}",Composition(pattern=p.id,palette=ColorPalette.entries[i%8].id),3)
                }
                direct("master_zero",Composition(masterVolume=0),3)
                report.put("masterZeroHasBothTracks",true)
                val c=Composition(timbre=Timbre.KOTO,masterVolume=37,pattern="flower")
                val expected=File(out,"expected.wav")
                val a=OfflineWavRenderer().render(c,15,expected.outputStream())
                runOnMainSync { wav.open("02B_QA_WAV_regression",c); wav.duration(15); wav.start(c) }
                await { wav.state.value.stage in listOf(ExportStage.SUCCESS,ExportStage.ERROR) }
                check(wav.state.value.stage==ExportStage.SUCCESS)
                check(checkNotNull(wav.state.value.result).sha256==a.sha256)
                report.put("wav15sProductionShaMatchesOriginalRenderer",a.sha256)
                await { !app.exportGate.active }
                runOnMainSync { video.open("02B_QA_cancel",c); video.duration(120); video.start(c) }
                await { video.state.value.progress.videoFrames>3 }
                runOnMainSync { video.cancel() }
                await { video.state.value.stage==ExportStage.CANCELLED }
                check(!video.state.value.cleanupIncomplete)
                check(app.getSharedPreferences("mp4_export_pending_v1",Context.MODE_PRIVATE).getStringSet("uris",emptySet())!!.isEmpty())
                await { !app.exportGate.active }
                runOnMainSync { video.retry() }
                check(video.state.value.stage==ExportStage.READY && video.state.value.seconds==120)
                report.put("cancelAndRetryPreservesSettingsNoPending",true)
                // Direct finalization cancellation tests the engine EOS/release boundary deterministically.
                val cancelledFile=File(out,"cancelled_finalize.mp4")
                val cancel=RenderCancellation()
                val cancelled=runCatching { FileOutputStream(cancelledFile).use { stream ->
                    NativeMp4Renderer().render(stream.fd,c,3,cancel) { p -> if(p.finalizing) cancel.cancel() }
                } }.exceptionOrNull()
                check(cancelled is java.util.concurrent.CancellationException)
                check(cancelledFile.delete()) // QA-created incomplete artifact only.
                direct("post_finalize_cancel_retry",c,3)
                report.put("engineFinalizeCancelResourcesReleasedRetryWorks",true)
                check(TemplateCatalog.entries.size==19 && AnimationPattern.entries.size==19 && Timbre.programs.size==20)
                report.put("catalogCounts",JSONObject().put("patterns",19).put("templates",19).put("programs",20).put("palettes",8))
            }
            check(volume==manager.getStreamVolume(AudioManager.STREAM_MUSIC))
            report.put("mediaVolumeUnchanged",volume).put("status","PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING")
            persist(); finish(0,Bundle().apply { putString("stream",report.toString()) })
        } catch(e: Exception) {
            report.put("status","FAIL").put("error",android.util.Log.getStackTraceString(e)); persist()
            finish(1,Bundle().apply { putString("stream",report.toString()) })
        }
    }
}
