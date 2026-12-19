package com.kineticmusic.pendulum

import android.app.*
import android.content.Intent
import android.os.*
import android.view.KeyEvent
import androidx.lifecycle.ViewModelProvider
import com.kineticmusic.pendulum.ui.PendulumViewModel
import org.json.JSONObject
import java.io.File

/** Only real Activities, SDK creatives, elapsed time and real song playback. No injected policy state. */
class ReentryPhysicalVerification: Instrumentation() {
    private var mode="entry"
    @Volatile private var current: MainActivity?=null
    override fun onCreate(arguments: Bundle?) { super.onCreate(arguments); mode=arguments?.getString("mode") ?: mode; start() }
    private val output by lazy { File(targetContext.getExternalFilesDir(null),"phase08br2").apply { mkdirs() } }
    private fun await(seconds: Int=45, condition: ()->Boolean) {
        val until=SystemClock.elapsedRealtime()+seconds*1000L
        while(!condition()) { check(SystemClock.elapsedRealtime()<until) { "Timeout $mode" }; Thread.sleep(100) }
    }
    private fun key(code: Int) { uiAutomation.injectInputEvent(KeyEvent(0,code),true);uiAutomation.injectInputEvent(KeyEvent(1,code),true) }
    private fun capture(name: String) {
        uiAutomation.takeScreenshot()?.let { b -> File(output,"$name.png").outputStream().use { b.compress(android.graphics.Bitmap.CompressFormat.PNG,100,it) }; b.recycle() }
    }
    override fun onStart() {
        val out=JSONObject().put("mode",mode); val bundle=Bundle()
        val app=targetContext.applicationContext as PendulumApplication
        val callbacks=object: Application.ActivityLifecycleCallbacks {
            override fun onActivityResumed(a: Activity) { if(a is MainActivity) current=a }
            override fun onActivityCreated(a: Activity,b: Bundle?) {}
            override fun onActivityStarted(a: Activity) {}
            override fun onActivityPaused(a: Activity) {}
            override fun onActivityStopped(a: Activity) {}
            override fun onActivitySaveInstanceState(a: Activity,b: Bundle) {}
            override fun onActivityDestroyed(a: Activity) {}
        }
        try {
            check(BuildConfig.DEBUG && targetContext.packageName=="com.arkhdev.kineticpendulum")
            app.registerActivityLifecycleCallbacks(callbacks)
            startActivitySync(Intent(targetContext,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            await { current!=null }
            fun model(): PendulumViewModel { var v: PendulumViewModel?=null;runOnMainSync { v=ViewModelProvider(checkNotNull(current))[PendulumViewModel::class.java] };return checkNotNull(v) }
            var vm=model();await { vm.state.value.route!="loading" }
            if(vm.state.value.route=="onboarding") runOnMainSync { vm.completeOnboarding() }
            await { app.privacy.consent.state.value.updates>0 && !app.privacy.consent.state.value.formOpen }
            // QA observes a genuine ready SDK cache on interactive Home before leaving it.
            // This does not delay product startup or inject a creative.
            await(60) { app.privacy.ads.javaClass.getDeclaredField("openAd").apply { isAccessible=true }.get(app.privacy.ads)!=null }
            out.put("actual_sdk_cache_observed_before_departure",true)
            if(mode=="engage") {
                runOnMainSync { vm.navigate("songs"); vm.previewSong(com.kineticmusic.pendulum.music.SongCatalog.entries.first()) }
                await { vm.engine.playing }; Thread.sleep(6500)
                runOnMainSync { vm.previewSong(com.kineticmusic.pendulum.music.SongCatalog.entries.first()) }
                await { !vm.engine.playing }; Thread.sleep(500)
                runOnMainSync { vm.navigate("home") }
                var captured=false
                await(120) {
                    if(app.privacy.ads.fullscreen) { if(!captured) { capture("completion_interstitial");captured=true };Thread.sleep(6000);key(KeyEvent.KEYCODE_BACK) }
                    vm.state.value.route=="home" && !app.privacy.ads.fullscreen
                }
                out.put("real_song_playback_ms",6500).put("completion_fullscreen_observed",captured)
            } else {
                runOnMainSync { vm.navigate("home") }
                Thread.sleep(1500)
                val before=app.privacy.ads.impressionCount
                when(mode) {
                    "task" -> {
                        val old=checkNotNull(current);runOnMainSync { old.finish() };await { old.isDestroyed }
                        startActivitySync(Intent(targetContext,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                        await { current!==old };vm=model()
                    }
                    "recreate" -> { val old=current;runOnMainSync { current!!.recreate() };await { current!==old };vm=model() }
                    "protected" -> {
                        runOnMainSync { vm.navigate("composer");vm.engine.play() };await { vm.engine.playing }
                        key(KeyEvent.KEYCODE_HOME);Thread.sleep(4500)
                        targetContext.startActivity(Intent(targetContext,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP))
                    }
                    else -> {
                        key(KeyEvent.KEYCODE_HOME);Thread.sleep(if(mode=="bounce") 1000 else 4500)
                        targetContext.startActivity(Intent(targetContext,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP))
                    }
                }
                var captured=false
                val until=SystemClock.elapsedRealtime()+120_000
                while(SystemClock.elapsedRealtime()<until) {
                    if(app.privacy.ads.fullscreen) { if(!captured) { capture("${mode}_fullscreen");captured=true };Thread.sleep(6000);capture("${mode}_close_ready");key(KeyEvent.KEYCODE_BACK) }
                    if(!app.privacy.ads.fullscreen && (captured || SystemClock.elapsedRealtime()>=until-95_000)) break
                    Thread.sleep(150)
                }
                check(!app.privacy.ads.fullscreen) { "Official ad dismissal not observed; no PASS_DISPLAY" }
                capture("${mode}_destination")
                out.put("sdk_impressions_delta_all_formats",app.privacy.ads.impressionCount-before).put("fullscreen_observed",captured)
                    .put("route",vm.state.value.route).put("gma_initializations",app.privacy.ads.initializeCount)
                if(mode in listOf("recreate","bounce","protected")) check(!captured) { "Unexpected fullscreen $mode" }
            }
            out.put("result","PASS_EXECUTED_ASSERTIONS_CALLBACK_LEDGER_REQUIRED")
        } catch(e: Throwable) { out.put("result","FAIL").put("error",e.javaClass.simpleName).put("detail",e.message) }
        finally { app.unregisterActivityLifecycleCallbacks(callbacks) }
        File(output,"${mode}_result.json").writeText(out.toString(2));bundle.putString("08br2",out.toString())
        finish(if(out.optString("result").startsWith("PASS")) Activity.RESULT_OK else Activity.RESULT_CANCELED,bundle)
    }
}
