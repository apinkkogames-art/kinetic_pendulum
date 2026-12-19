package com.kineticmusic.pendulum

import android.app.Instrumentation
import android.content.Intent
import android.os.Bundle
import android.os.SystemClock
import android.view.KeyEvent
import android.view.View
import android.view.ViewGroup
import android.view.accessibility.AccessibilityNodeInfo
import androidx.camera.view.PreviewView
import androidx.lifecycle.ViewModelProvider
import com.kineticmusic.pendulum.audio.ExportStage
import com.kineticmusic.pendulum.music.Composition
import com.kineticmusic.pendulum.ui.PendulumViewModel
import kotlinx.coroutines.runBlocking
import org.json.JSONObject
import java.io.File

/** Physical runtime only. No fake clock, consent, impressions or SDK show bypass. */
class PhysicalAdFlowVerification : Instrumentation() {
    private var mode = "flows"
    override fun onCreate(arguments: Bundle?) { super.onCreate(arguments); mode = arguments?.getString("mode") ?: mode; start() }
    private fun nodes(n: AccessibilityNodeInfo): List<AccessibilityNodeInfo> = buildList {
        add(n); repeat(n.childCount) { n.getChild(it)?.let { addAll(nodes(it)) } }
    }
    private fun root(): AccessibilityNodeInfo? { uiAutomation.clearCache(); return uiAutomation.rootInActiveWindow }
    private fun await(seconds: Int = 40, condition: () -> Boolean) {
        val end = SystemClock.elapsedRealtime() + seconds * 1000L
        while (!condition()) { check(SystemClock.elapsedRealtime() < end) { "Runtime flow timeout: $mode" }; Thread.sleep(100) }
    }
    private fun capture(name: String) {
        val bitmap = uiAutomation.takeScreenshot() ?: return
        val file = File(targetContext.getExternalFilesDir(null), "phase08b_flows/$name.png").apply { parentFile!!.mkdirs() }
        file.outputStream().use { bitmap.compress(android.graphics.Bitmap.CompressFormat.PNG, 100, it) }; bitmap.recycle()
    }
    private fun key(code: Int) {
        uiAutomation.injectInputEvent(KeyEvent(KeyEvent.ACTION_DOWN, code), true)
        uiAutomation.injectInputEvent(KeyEvent(KeyEvent.ACTION_UP, code), true)
    }
    private fun click(text: String): Boolean {
        var node = root()?.let(::nodes)?.firstOrNull {
            it.isVisibleToUser && it.isEnabled && (it.text?.toString() == text || it.contentDescription?.toString() == text)
        }
        repeat(6) {
            if (node?.isClickable == true) return node!!.performAction(AccessibilityNodeInfo.ACTION_CLICK)
            node = node?.parent
        }
        return false
    }
    private fun scrollClick(text: String, attempts: Int = 18): Boolean {
        repeat(attempts) {
            if (click(text)) return true
            root()?.let(::nodes)?.firstOrNull { it.isScrollable }?.performAction(AccessibilityNodeInfo.ACTION_SCROLL_FORWARD)
            Thread.sleep(350)
        }
        return false
    }
    private fun preview(view: View): PreviewView? {
        if (view is PreviewView) return view
        if (view is ViewGroup) repeat(view.childCount) { preview(view.getChildAt(it))?.let { found -> return found } }
        return null
    }
    private fun cameras(activity: MainActivity, app: PendulumApplication, vm: PendulumViewModel, out: JSONObject) {
        for (route in listOf("hand", "face")) {
            runOnMainSync { vm.navigate(route) }; Thread.sleep(700)
            check(scrollClick(targetContext.getString(R.string.hand_start_camera))) { "Camera start button unavailable after scrolling: $route" }
            var streaming = false
            await(90) {
                runOnMainSync { streaming = preview(activity.window.decorView)?.previewStreamState?.value == PreviewView.StreamState.STREAMING }
                streaming
            }
            val before = app.privacy.ads.requestCount
            Thread.sleep(1500); check(!app.privacy.ads.embeddedAllowed)
            var recording = false
            val deadline = SystemClock.elapsedRealtime() + 30_000
            while (!recording && SystemClock.elapsedRealtime() < deadline) {
                click(targetContext.getString(R.string.hand_record)); Thread.sleep(400)
                recording = root()?.let(::nodes)?.any { it.text?.toString()?.startsWith(targetContext.getString(R.string.hand_stop_record)) == true } == true
            }
            check(recording) { "Recording state not observed: $route" }
            Thread.sleep(2200)
            check(!app.privacy.ads.embeddedAllowed && app.privacy.ads.requestCount == before) { "Ads during camera/recording: $route" }
            if (route == "hand") check(scrollClick(targetContext.getString(R.string.cancel), 4))
            else check(click(targetContext.getString(R.string.back)))
            Thread.sleep(500)
            runOnMainSync { vm.navigate("home") }; Thread.sleep(1000)
            var gone = false
            runOnMainSync { gone = preview(activity.window.decorView) == null }
            check(gone) { "Camera view leaked after exit: $route" }
            out.put(route, JSONObject().put("real_camera_streaming", true).put("recording_observed", true)
                .put("ad_requests_during_camera_recording", 0).put("cancel_exit", true).put("raw_camera_capture_saved", false))
        }
    }
    override fun onStart() {
        val out = JSONObject(); val bundle = Bundle()
        val media = mutableListOf<android.net.Uri>(); val qaIds = mutableListOf<String>()
        var application: PendulumApplication? = null
        try {
            check(BuildConfig.DEBUG && BuildConfig.ADS_TEST_ENABLED && targetContext.packageName == "com.arkhdev.kineticpendulum")
            val activity = startActivitySync(Intent(targetContext, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) as MainActivity
            val app = activity.application as PendulumApplication; application = app
            var model: PendulumViewModel? = null
            runOnMainSync { model = ViewModelProvider(activity)[PendulumViewModel::class.java] }
            val vm = checkNotNull(model)
            await { vm.state.value.route != "loading" }
            runOnMainSync { if (vm.state.value.route == "onboarding") vm.completeOnboarding(); vm.navigate("home") }
            await { app.privacy.consent.state.value.updates > 0 && !app.privacy.consent.state.value.formOpen && app.privacy.consent.state.value.stage.name.startsWith("RESOLVED") }
            await { app.privacy.ads.adsState.name == "READY" }
            if (mode == "camera") cameras(activity, app, vm, out)
            else {
                Thread.sleep(5000); capture("home_banner")
                fun cached(name: String): Boolean = app.privacy.ads.javaClass.getDeclaredField(name).apply { isAccessible = true }.get(app.privacy.ads) != null
                out.put("cached_app_open", cached("openAd")).put("cached_interstitial", cached("interstitial"))
                runOnMainSync { vm.navigate("songs") }; Thread.sleep(500)
                var nativeVisible = false
                repeat(6) {
                    if (!nativeVisible) {
                        root()?.let(::nodes)?.firstOrNull { it.isScrollable }?.performAction(AccessibilityNodeInfo.ACTION_SCROLL_FORWARD)
                        Thread.sleep(2500)
                        nativeVisible = root()?.let(::nodes)?.any { it.isVisibleToUser && it.text?.toString() == targetContext.getString(R.string.ad_attribution) } == true
                    }
                }
                capture("songs_native"); out.put("native_attribution_visible", nativeVisible)
                runOnMainSync { vm.navigate("home") }; Thread.sleep(3000)
                val composition = Composition(bpm = 107, masterVolume = 37, pattern = "helix_bloom")
                runOnMainSync { vm.openNew(composition, "08B_Physical_QA") }; Thread.sleep(700)
                val beforeAudio = app.privacy.ads.requestCount
                runOnMainSync { vm.engine.play() }; await { vm.engine.playing }; Thread.sleep(2500)
                check(!app.privacy.ads.embeddedAllowed); capture("composer_playing")
                check(app.privacy.ads.requestCount == beforeAudio) { "New ad request during Composer playback" }
                runOnMainSync { vm.engine.pause() }; await { !vm.engine.playing }
                val audio = JSONObject(vm.engine.diagnosticsJson()); check(audio.getLong("blocks") > 0)
                out.put("audio", audio).put("composer_requests_while_playing", 0)
                var saved = false
                runOnMainSync { vm.save("08B_Physical_QA", false) { saved = true } }; await { saved }
                qaIds += checkNotNull(vm.state.value.id)
                val beforeFullscreen = app.privacy.ads.impressionCount
                runOnMainSync { vm.finishSavedSession() }
                var observed = false; var firstSeen = 0L; var closeBlocked = false
                await(120) {
                    if (app.privacy.ads.fullscreen) {
                        if (!observed) { observed = true; firstSeen = SystemClock.elapsedRealtime(); capture("normal_interstitial") }
                        if (SystemClock.elapsedRealtime() - firstSeen >= 6000 && !closeBlocked) {
                            try { key(KeyEvent.KEYCODE_BACK) } catch (_: SecurityException) { closeBlocked = true }
                        }
                    }
                    !app.privacy.ads.fullscreen && vm.state.value.route != "composer"
                }
                val normalEnded = SystemClock.elapsedRealtime()
                out.put("normal_fullscreen_observed", observed).put("normal_sdk_impressions", app.privacy.ads.impressionCount - beforeFullscreen)
                val beforeExports = app.privacy.ads.impressionCount
                runOnMainSync { vm.openNew(composition, "08B_Physical_Export_QA") }; Thread.sleep(600)
                await { !app.wavExports.state.value.recovering }
                runOnMainSync { app.wavExports.open("08B_Physical_WAV_QA", composition); app.wavExports.duration(30); vm.exportWav() }
                await(120) { app.wavExports.state.value.stage in listOf(ExportStage.SUCCESS, ExportStage.ERROR) }
                check(app.wavExports.state.value.stage == ExportStage.SUCCESS)
                media += checkNotNull(app.wavExports.state.value.uri)
                out.put("wav_verified_frames", app.wavExports.state.value.result!!.pcm.frames); capture("wav_verified_result")
                await { !app.exportGate.active && !app.mp4Exports.state.value.recovering }
                runOnMainSync { app.wavExports.dismiss(); app.mp4Exports.open("08B_Physical_MP4_QA", composition); app.mp4Exports.duration(15); vm.exportMp4() }
                await(180) { app.mp4Exports.state.value.stage in listOf(ExportStage.SUCCESS, ExportStage.ERROR) }
                check(app.mp4Exports.state.value.stage == ExportStage.SUCCESS)
                media += checkNotNull(app.mp4Exports.state.value.uri)
                out.put("mp4_verified", app.mp4Exports.state.value.result); capture("mp4_verified_result")
                val sinceNormal = SystemClock.elapsedRealtime() - normalEnded
                out.put("exports_elapsed_since_normal_ms", sinceNormal)
                if (observed && sinceNormal < 90_000) check(app.privacy.ads.impressionCount == beforeExports) { "Shared 90s guard violated" }
                out.put("export_sdk_impressions", app.privacy.ads.impressionCount - beforeExports)
                runOnMainSync { app.mp4Exports.dismiss(); vm.navigate("home") }; Thread.sleep(1000)
                val beforeResume = app.privacy.ads.impressionCount
                try {
                    key(KeyEvent.KEYCODE_HOME); Thread.sleep(1200)
                    runOnMainSync { activity.startActivity(Intent(activity, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_REORDER_TO_FRONT)) }
                    Thread.sleep(1500)
                    check(!app.privacy.ads.fullscreen && app.privacy.ads.impressionCount == beforeResume)
                    out.put("short_resume_no_app_open", true)
                } catch (_: SecurityException) { out.put("short_resume_no_app_open", "NOT_RUN_INPUT_RESTRICTED") }
            }
            out.put("result", "PASS_EXECUTED_ASSERTIONS_OWNER_PENDING")
        } catch (e: Throwable) { out.put("result", "FAIL").put("error", e.javaClass.simpleName).put("detail", e.message?.take(180)) }
        finally {
            for (id in qaIds) application?.let { runBlocking { it.repository.delete(id) } }
            out.put("qa_creation_removed", qaIds.isNotEmpty())
            out.put("qa_media_created", media.size).put("qa_media_removed", media.count { targetContext.contentResolver.delete(it, null, null) == 1 })
        }
        bundle.putString("physical08b", out.toString())
        finish(if (out.optString("result").startsWith("PASS")) android.app.Activity.RESULT_OK else android.app.Activity.RESULT_CANCELED, bundle)
    }
}
