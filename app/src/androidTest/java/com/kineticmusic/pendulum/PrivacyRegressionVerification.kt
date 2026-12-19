package com.kineticmusic.pendulum

import android.app.Instrumentation
import android.content.Intent
import android.os.Bundle
import com.kineticmusic.pendulum.audio.AudioEngine
import com.kineticmusic.pendulum.audio.ExportStage
import com.kineticmusic.pendulum.music.Composition
import com.kineticmusic.pendulum.music.Timbre
import org.json.JSONObject
import java.util.UUID

/** Bounded native smoke; only the two freshly created QA export URIs may be removed.
 * No composition/preset/favorite writes, global settings, camera gesture or acoustic claims. */
class PrivacyRegressionVerification : Instrumentation() {
    override fun onCreate(arguments: Bundle?) { super.onCreate(arguments); start() }
    private fun await(seconds: Int=120, condition: ()->Boolean) {
        val until=System.nanoTime()+seconds*1_000_000_000L
        while(!condition()) { check(System.nanoTime()<until) { "regression timeout" }; Thread.sleep(50) }
    }
    override fun onStart() {
        val out=JSONObject(); val result=Bundle()
        val owned=mutableListOf<android.net.Uri>()
        var engine: AudioEngine?=null
        try {
            val activity=startActivitySync(Intent(targetContext,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) as MainActivity
            val app=activity.application as PendulumApplication
            val composition=Composition(bpm=107,timbre=Timbre.KOTO,masterVolume=37,pattern="helix_bloom")
            engine=AudioEngine(app)
            engine.configure(composition); engine.play()
            val playingEngine=engine
            await(30) { playingEngine.playing }
            Thread.sleep(4000); engine.pause(); await { !playingEngine.playing }
            val audio=JSONObject(engine.diagnosticsJson())
            check(audio.getLong("blocks")>0 && audio.getInt("trackStarts")>0) { "Audio smoke has no live samples" }
            check(audio.getInt("writeErrors")==0) { "Audio write failure" }
            out.put("audio",audio)
            engine.close(); engine=null
            val nonce=UUID.randomUUID().toString().take(8)
            val wav=app.wavExports
            await { !wav.state.value.recovering }
            runOnMainSync { wav.open("08A_QA_WAV_$nonce",composition); wav.duration(30); wav.start(composition) }
            await { wav.state.value.stage in listOf(ExportStage.SUCCESS,ExportStage.ERROR) }
            check(wav.state.value.stage==ExportStage.SUCCESS) { "WAV export error" }
            owned+=checkNotNull(wav.state.value.uri)
            out.put("wav_frames",wav.state.value.result!!.pcm.frames).put("wav_seconds",30)
            await { !app.exportGate.active }
            val mp4=app.mp4Exports
            await { !mp4.state.value.recovering }
            runOnMainSync { wav.dismiss(); mp4.open("08A_QA_MP4_$nonce",composition); mp4.duration(15); mp4.start(composition) }
            await(240) { mp4.state.value.stage in listOf(ExportStage.SUCCESS,ExportStage.ERROR) }
            check(mp4.state.value.stage==ExportStage.SUCCESS) { "MP4 export error" }
            owned+=checkNotNull(mp4.state.value.uri)
            out.put("mp4_verified",mp4.state.value.result).put("mp4_seconds",15)
            runOnMainSync { mp4.dismiss(); activity.finish() }
            out.put("result","PASS")
        } catch(e: Throwable) { out.put("result","FAIL").put("error_type",e.javaClass.simpleName).put("detail",e.message?.take(180)) }
        finally {
            engine?.close()
            var removed=0
            owned.forEach { uri -> if(targetContext.contentResolver.delete(uri,null,null)==1) removed++ }
            out.put("qa_exports_created",owned.size).put("qa_exports_removed",removed)
        }
        result.putString("privacy_regression",out.toString())
        finish(if(out.optString("result")=="PASS") android.app.Activity.RESULT_OK else android.app.Activity.RESULT_CANCELED,result)
    }
}
