package com.kineticmusic.pendulum

import android.app.Instrumentation
import android.os.Bundle
import com.kineticmusic.pendulum.audio.ExportStage
import com.kineticmusic.pendulum.music.*
import org.json.JSONObject
import java.io.File

/** Unedited procedural regression through both production controllers; no Room writes. */
class LegacyVerification: Instrumentation() {
    override fun onCreate(arguments: Bundle?) { super.onCreate(arguments);start() }
    private fun await(condition: ()->Boolean) {
        val end=System.nanoTime()+300_000_000_000L
        while(!condition()) { check(System.nanoTime()<end);Thread.sleep(25) }
    }
    override fun onStart() {
        val app=targetContext.applicationContext as PendulumApplication
        val out=File(app.filesDir,"03b_r1_legacy").apply { mkdirs() };val report=JSONObject()
        try {
            startActivitySync(android.content.Intent(targetContext,MainActivity::class.java).addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK))
            val c=Composition(bpm=107,timbre=Timbre.KOTO,masterVolume=37,pattern="helix_bloom")
            val wav=app.wavExports;val video=app.mp4Exports
            await { !wav.state.value.recovering && !video.state.value.recovering }
            runOnMainSync { wav.open("03B_R1_LEGACY_WAV",c);wav.duration(30);wav.start(c) }
            await { wav.state.value.stage in listOf(ExportStage.SUCCESS,ExportStage.ERROR) };check(wav.state.value.stage==ExportStage.SUCCESS)
            val expected=File(out,"expected.wav");val result=OfflineWavRenderer(4096).render(c,30,expected.outputStream())
            check(result.sha256==wav.state.value.result!!.sha256)
            report.put("legacyWav30Frames",result.pcm.frames).put("legacyWavSha256",result.sha256)
            await { !app.exportGate.active }
            runOnMainSync { video.open("03B_R1_LEGACY_MP4",c);video.duration(15);video.start(c) }
            await { video.state.value.stage in listOf(ExportStage.SUCCESS,ExportStage.ERROR) };check(video.state.value.stage==ExportStage.SUCCESS)
            report.put("legacyMp415",video.state.value.result).put("sync",AvSyncMeasurement.measure(app,video.state.value.uri!!,c,15))
            report.put("status","PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING")
        } catch(e: Throwable) { report.put("status","FAIL").put("error",android.util.Log.getStackTraceString(e)) }
        File(out,"VALIDATION.json").writeText(report.toString(2))
        finish(if(report.optString("status").startsWith("PASS")) 0 else 1,Bundle().apply { putString("stream",report.toString()) })
    }
}
