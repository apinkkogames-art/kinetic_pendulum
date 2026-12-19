package com.kineticmusic.pendulum

import android.app.Instrumentation
import android.content.Intent
import android.os.Bundle
import android.os.SystemClock
import android.view.KeyEvent
import android.widget.FrameLayout
import androidx.camera.view.PreviewView
import androidx.lifecycle.ViewModelProvider
import com.kineticmusic.pendulum.ads.*
import com.kineticmusic.pendulum.hand.*
import com.kineticmusic.pendulum.face.*
import com.kineticmusic.pendulum.ui.PendulumViewModel
import org.json.JSONArray
import org.json.JSONObject
import java.io.File

/** DEMO ONLY: real CameraX/AudioTrack/mux/SDK callbacks; explicit synthetic musical
 * controls. This is NOT evidence of optical hand/face recognition or owner UAT. */
class FinalMonetizationVerification: Instrumentation() {
    private var mode="recordings"
    private lateinit var app: PendulumApplication
    private lateinit var activity: MainActivity
    private lateinit var vm: PendulumViewModel
    private val out=JSONObject().put("optical_gesture_qa","NOT_TESTED_SYNTHETIC_CONTROLS")
    private val rows=JSONArray()
    override fun onCreate(arguments: Bundle?) { super.onCreate(arguments); mode=arguments?.getString("mode") ?: mode; start() }
    private fun await(seconds: Int=60, condition: ()->Boolean) {
        val end=SystemClock.elapsedRealtime()+seconds*1000L
        while(!condition()) { check(SystemClock.elapsedRealtime()<end) { "Timeout $mode" }; Thread.sleep(100) }
    }
    private fun main(block: ()->Unit)=runOnMainSync(block)
    private fun cached(): Boolean = app.privacy.ads.javaClass.getDeclaredField("interstitial").apply { isAccessible=true }.get(app.privacy.ads)!=null
    private fun back() {
        uiAutomation.injectInputEvent(KeyEvent(KeyEvent.ACTION_DOWN,KeyEvent.KEYCODE_BACK),true)
        uiAutomation.injectInputEvent(KeyEvent(KeyEvent.ACTION_UP,KeyEvent.KEYCODE_BACK),true)
    }
    private fun persist() {
        File(targetContext.getExternalFilesDir(null),"monetization_final/$mode.json").apply { parentFile!!.mkdirs() }.writeText(out.toString(2))
    }
    private fun inventory() {
        main { vm.navigate("home"); app.privacy.ads.surface("home",true,false,false) }
        await(55) { cached() }
        Thread.sleep(650) // Observe the real route animation completing before CameraX.
    }
    private fun preview(): PreviewView {
        lateinit var p: PreviewView
        main {
            p=PreviewView(activity).apply { implementationMode=PreviewView.ImplementationMode.COMPATIBLE }
            activity.setContentView(FrameLayout(activity).apply { addView(p,FrameLayout.LayoutParams(-1,-1)) })
        }
        await(10) { p.isAttachedToWindow && p.width>0 }
        return p
    }
    private fun finalizeWait(complete: ()->Boolean): Boolean {
        var shown=false; var at=0L
        await(130) {
            if(app.privacy.ads.fullscreen) {
                if(!shown) { shown=true; at=SystemClock.elapsedRealtime() }
                // Official Back dismissal only, never a tap on creative content.
                if(SystemClock.elapsedRealtime()-at>8_000) back()
            }
            complete()
        }
        return shown
    }
    private fun hand(index: Int, noReady: Boolean = false) {
        inventory()
        lateinit var c: HandStudioController
        val p=preview()
        main {
            vm.navigate("hand"); app.privacy.ads.surface("hand",false,false,false)
            c=HandStudioController(app,vm.engine); c.start(activity,p)
        }
        try {
            await(65) { c.state.value.stage in listOf(HandStage.LIVE,HandStage.ERROR) }
            check(c.state.value.stage==HandStage.LIVE)
            Thread.sleep(1500)
            val before=app.privacy.ads.impressionCount
            main { c.startRecording() }
            await(30) { c.state.value.stage==HandStage.RECORDING }
            // Instrumentation-only fixture through the existing command pipeline.
            val submit=c.javaClass.getDeclaredMethod("submit",List::class.java).apply { isAccessible=true }
            main { val settings=c.state.value.settings
                submit.invoke(c,listOf(MusicCommand(c.elapsedUs,CommandKind.CHORD,1,Chords.triad(1,settings),settings))) }
            Thread.sleep(4200)
            if(noReady) main {
                // QA-only controlled no-ready: remove this loaded DEMO creative,
                // never alter consent, policy clocks, caps or persisted history.
                val field=app.privacy.ads.javaClass.getDeclaredField("interstitial").apply { isAccessible=true }
                @Suppress("UNCHECKED_CAST")
                val cached=field.get(app.privacy.ads) as? Pair<FullscreenCreative,Long>
                cached?.first?.destroy(); field.set(app.privacy.ads,null)
            }
            main { c.stopRecording() }
            val shown=finalizeWait { c.state.value.stage in listOf(HandStage.DESTINATION,HandStage.ERROR) }
            check(c.state.value.stage==HandStage.DESTINATION) { "Hand finalization status=${c.state.value.status}" }
            val proof=checkNotNull(c.lastProof)
            rows.put(JSONObject().put("module","hand").put("index",index).put("duration_us",proof.durationUs)
                .put("video_samples",proof.videoSamples).put("audio_samples",proof.audioSamples).put("peak",proof.pcmPeak)
                .put("fullscreen_observed",shown).put("sdk_impression_delta",app.privacy.ads.impressionCount-before)
                .put("controlled_no_ready",noReady).put("save_share_destination_available",c.state.value.stage==HandStage.DESTINATION)
                .put("input","SYNTHETIC_COMMAND_REAL_CAMERA_AND_MUX"))
            check(proof.pcmPeak>0 && proof.audioSamples>0 && proof.videoSamples>1)
            persist()
        } finally { main { c.close() } }
    }
    private fun face(index: Int) {
        inventory()
        lateinit var c: FaceStudioController
        val p=preview()
        main {
            vm.navigate("face"); app.privacy.ads.surface("face",false,false,false)
            c=FaceStudioController(app,vm.engine); c.syntheticInput=true; c.start(activity,p)
        }
        try {
            await(65) { c.state.value.stage in listOf(FaceStage.LIVE,FaceStage.ERROR,FaceStage.INTERRUPTED) }
            check(c.state.value.stage==FaceStage.LIVE) { "Face startup stage=${c.state.value.stage}; status=${c.state.value.status}" }
            val calibration=SystemClock.elapsedRealtime()+1900
            while(SystemClock.elapsedRealtime()<calibration) { main { c.fixture(FaceObservation(c.elapsedUs)) }; Thread.sleep(67) }
            val before=app.privacy.ads.impressionCount
            main { c.startRecording() }; await(30) { c.state.value.stage==FaceStage.RECORDING }
            val end=SystemClock.elapsedRealtime()+5200
            while(SystemClock.elapsedRealtime()<end) { main { c.fixture(FaceObservation(c.elapsedUs,smile=.95f)) }; Thread.sleep(67) }
            main { c.stopRecording() }
            val shown=finalizeWait { c.state.value.stage in listOf(FaceStage.DESTINATION,FaceStage.ERROR) }
            check(c.state.value.stage==FaceStage.DESTINATION) { "Face finalization status=${c.state.value.status}" }
            val proof=checkNotNull(c.lastProof)
            rows.put(JSONObject().put("module","face").put("index",index).put("duration_us",proof.durationUs)
                .put("video_samples",proof.videoSamples).put("audio_samples",proof.audioSamples).put("peak",proof.pcmPeak)
                .put("fullscreen_observed",shown).put("sdk_impression_delta",app.privacy.ads.impressionCount-before)
                .put("input","SYNTHETIC_OBSERVATION_REAL_CAMERA_AND_MUX"))
            check(proof.pcmPeak>0 && proof.audioSamples>0 && proof.videoSamples>1)
            persist()
        } finally {
            out.put("face_last_stage",c.state.value.stage.name)
            main { c.close() }
            out.put("face_camera",JSONObject(c.lastCameraDiagnostics))
            main { vm.engine.pause() }; await(10) { !vm.engine.playing }
            out.put("audio",JSONObject(vm.engine.diagnosticsJson()))
        }
    }
    override fun onStart() {
        try {
            check(BuildConfig.DEBUG && BuildConfig.ADS_TEST_ENABLED && BuildConfig.ADMOB_DEMO_ONLY)
            check(targetContext.packageName=="com.arkhdev.kineticpendulum")
            check(GoogleDemoAds.INTERSTITIAL=="ca-app-pub-3940256099942544/1033173712")
            activity=startActivitySync(Intent(targetContext,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) as MainActivity
            app=activity.application as PendulumApplication
            main { vm=ViewModelProvider(activity)[PendulumViewModel::class.java] }
            // A genuine cold App Open may be on top. Let its official dismissal
            // finish startup before ending instrumentation; killing it in-flight
            // legitimately creates the persisted one-hour recovery guard.
            finalizeWait { vm.state.value.route!="loading" }
            main { if(vm.state.value.route=="onboarding") vm.completeOnboarding() }
            await(20) { vm.state.value.route=="home" }
            out.put("pid",android.os.Process.myPid()).put("model",android.os.Build.MODEL).put("api",android.os.Build.VERSION.SDK_INT)
                .put("package",targetContext.packageName).put("cases",rows)
            if(mode=="r6_minimal") {
                uiAutomation.grantRuntimePermission(targetContext.packageName,android.Manifest.permission.CAMERA)
                Thread.sleep(16_000) // Real anti-sandwich floor, QA only.
                hand(0)
                Thread.sleep(16_000)
                face(1)
                Thread.sleep(16_000)
                hand(2,noReady=true)
            } else if(mode=="recordings" || mode=="face_pairs") {
                uiAutomation.grantRuntimePermission(targetContext.packageName,android.Manifest.permission.CAMERA)
                val sequence=if(mode=="face_pairs") listOf("face","face","hand","hand") else listOf("hand","hand","face","face","hand")
                for((index,module) in sequence.withIndex()) {
                    if(index>0) Thread.sleep(16_000) // QA observation interval; NEVER product pacing.
                    if(module=="hand") hand(index) else face(index)
                }
            } else if(mode=="hand_once") {
                uiAutomation.grantRuntimePermission(targetContext.packageName,android.Manifest.permission.CAMERA)
                hand(0)
            }
            out.put("status","PASS_PIPELINE_ASSERTIONS_CHECK_CALLBACK_LEDGER")
        } catch(e: Throwable) { out.put("status","FAIL").put("error",android.util.Log.getStackTraceString(e)) }
        finally { persist() }
        finish(if(out.optString("status").startsWith("PASS")) 0 else 1,Bundle().apply { putString("stream",out.toString()) })
    }
}
