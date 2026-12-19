package com.kineticmusic.pendulum

import android.Manifest
import android.app.Instrumentation
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Bundle
import android.view.View
import android.view.ViewGroup
import android.view.accessibility.AccessibilityNodeInfo
import androidx.camera.view.PreviewView
import androidx.lifecycle.ViewModelProvider
import com.kineticmusic.pendulum.music.*
import com.kineticmusic.pendulum.ui.PendulumViewModel
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.runBlocking
import org.json.JSONArray
import org.json.JSONObject
import java.io.File

/** Listing-only capture. No owner camera pixels or persistent owner records are saved. */
class ListingVioletCapture : Instrumentation() {
    private var cameraOnly=false
    private var landmarksOnly=false
    override fun onCreate(arguments: Bundle?) {
        super.onCreate(arguments);cameraOnly=arguments?.getString("mode")=="camera"
        landmarksOnly=arguments?.getString("mode")=="landmarks";start()
    }
    private fun detectIllustrativeSubjects() {
        val result=JSONObject()
        try {
            check(BuildConfig.DEBUG && targetContext.packageName=="com.arkhdev.kineticpendulum.consentqa")
            val baseHand=com.google.mediapipe.tasks.core.BaseOptions.builder().setModelAssetPath("hand_landmarker.task")
                .setDelegate(com.google.mediapipe.tasks.core.Delegate.CPU).build()
            val handOptions=com.google.mediapipe.tasks.vision.handlandmarker.HandLandmarker.HandLandmarkerOptions.builder()
                .setBaseOptions(baseHand).setRunningMode(com.google.mediapipe.tasks.vision.core.RunningMode.IMAGE).setNumHands(1).build()
            com.google.mediapipe.tasks.vision.handlandmarker.HandLandmarker.createFromOptions(targetContext,handOptions).use { detector ->
                val bitmap=android.graphics.BitmapFactory.decodeFile(File(targetContext.cacheDir,"listing_violet_hand.png").path)
                val input=com.google.mediapipe.framework.image.BitmapImageBuilder(bitmap).build()
                val detected=detector.detect(input);check(detected.landmarks().size==1)
                val points=detected.landmarks()[0];check(points.size==21)
                result.put("hand",JSONArray().apply { points.forEach { put(JSONArray(listOf(it.x(),it.y(),it.z()))) } })
                input.close();bitmap.recycle()
            }
            val baseFace=com.google.mediapipe.tasks.core.BaseOptions.builder().setModelAssetPath("face_landmarker.task")
                .setDelegate(com.google.mediapipe.tasks.core.Delegate.CPU).build()
            val faceOptions=com.google.mediapipe.tasks.vision.facelandmarker.FaceLandmarker.FaceLandmarkerOptions.builder()
                .setBaseOptions(baseFace).setRunningMode(com.google.mediapipe.tasks.vision.core.RunningMode.IMAGE).setNumFaces(1).build()
            com.google.mediapipe.tasks.vision.facelandmarker.FaceLandmarker.createFromOptions(targetContext,faceOptions).use { detector ->
                val bitmap=android.graphics.BitmapFactory.decodeFile(File(targetContext.cacheDir,"listing_violet_face.png").path)
                val input=com.google.mediapipe.framework.image.BitmapImageBuilder(bitmap).build()
                val detected=detector.detect(input);check(detected.faceLandmarks().size==1)
                val points=detected.faceLandmarks()[0];check(points.size>=468)
                result.put("face",JSONArray().apply { points.forEach { put(JSONArray(listOf(it.x(),it.y(),it.z()))) } })
                input.close();bitmap.recycle()
            }
            result.put("status","PASS").put("input","Generated subjects only; no camera permission or frame")
                .put("models","Same bundled Hand/Face models as production; CPU IMAGE mode")
        } catch(e: Throwable) { result.put("status","FAIL").put("error",android.util.Log.getStackTraceString(e)) }
        File(targetContext.cacheDir,"listing_violet_landmarks.json").writeText(result.toString(2))
        finish(if(result.optString("status")=="PASS")0 else 1,Bundle().apply {
            putString("stream",JSONObject().put("status",result.optString("status")).put("hand_points",result.optJSONArray("hand")?.length()).put("face_points",result.optJSONArray("face")?.length()).toString())
        })
    }
    private fun nodes(n: AccessibilityNodeInfo): List<AccessibilityNodeInfo> = buildList {
        add(n);repeat(n.childCount) { n.getChild(it)?.let { addAll(nodes(it)) } }
    }
    private fun all(): List<AccessibilityNodeInfo> {
        uiAutomation.clearCache();return uiAutomation.rootInActiveWindow?.let(::nodes) ?: emptyList()
    }
    private fun click(text: String): Boolean {
        var n=all().firstOrNull { it.isVisibleToUser && (it.text?.toString()==text || it.contentDescription?.toString()==text) } ?: return false
        repeat(8) { if(n.isClickable)return n.performAction(AccessibilityNodeInfo.ACTION_CLICK);n=n.parent ?: return false };return false
    }
    private fun press(key: Int) {
        val title=targetContext.getString(key)
        repeat(20) { if(click(title))return;Thread.sleep(150) };error("Unavailable: $title")
    }
    private fun scrollPress(key: Int) {
        repeat(12) {
            if(click(targetContext.getString(key)))return
            all().firstOrNull { it.isScrollable }?.performAction(AccessibilityNodeInfo.ACTION_SCROLL_FORWARD)
            Thread.sleep(250)
        };error("Unavailable after scrolling: ${targetContext.getString(key)}")
    }
    private fun await(label: String, block: ()->Boolean) {
        val until=android.os.SystemClock.elapsedRealtime()+25_000
        while(!block()) { check(android.os.SystemClock.elapsedRealtime()<until) { label };Thread.sleep(100) }
    }
    private val captures=JSONArray()
    private fun capture(name: String) {
        Thread.sleep(400)
        val image=checkNotNull(uiAutomation.takeScreenshot())
        val file=File(targetContext.cacheDir,"listing_violet/$name.png").apply { parentFile!!.mkdirs() }
        file.outputStream().use { image.compress(android.graphics.Bitmap.CompressFormat.PNG,100,it) }
        captures.put(JSONObject().put("name",name).put("width",image.width).put("height",image.height))
        image.recycle()
    }
    override fun onStart() {
        if(landmarksOnly) { detectIllustrativeSubjects();return }
        val result=JSONObject();val ids=mutableListOf<String>()
        var app: PendulumApplication?=null;var activity: MainActivity?=null
        var originalIds: Set<String>?=null
        val handler=android.os.Handler(android.os.Looper.getMainLooper())
        var hidePreview=false
        fun hide(v: View) {
            if(v is PreviewView)v.alpha=0f
            if(v is ViewGroup)for(i in 0 until v.childCount)hide(v.getChildAt(i))
        }
        val hideTask=object: Runnable { override fun run() { if(hidePreview)activity?.window?.decorView?.let(::hide);handler.postDelayed(this,16) } }
        try {
            check(BuildConfig.DEBUG && BuildConfig.ADMOB_DEMO_ONLY && targetContext.packageName=="aulorganization.pendulum.music.consentqa")
            app=targetContext.applicationContext as PendulumApplication
            runOnMainSync { app.privacy.settingsSafe(false) }
            activity=startActivitySync(Intent(targetContext,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) as MainActivity
            lateinit var vm: PendulumViewModel
            runOnMainSync { vm=ViewModelProvider(activity!!)[PendulumViewModel::class.java] }
            await("startup") { vm.state.value.route!="loading" }
            runOnMainSync { if(vm.state.value.route=="onboarding")vm.completeOnboarding() }
            val before=runBlocking { app.repository.creations.first().map { it.id }.toSet() }
            originalIds=before
            if(!cameraOnly) {
            val c=Composition(balls=10,bpm=96,palette="laser_cyan",pattern="pendulum",masterVolume=15)
            runOnMainSync { vm.openNew(c,"Cyan Nocturne");vm.engine.play() };Thread.sleep(1700)
            runOnMainSync { vm.engine.pause() };Thread.sleep(200)
            capture("composer")
            runOnMainSync { vm.tab(2) };Thread.sleep(400)
            press(R.string.r3r1_animation);capture("motion_styles");press(R.string.r3r1_done)
            runOnMainSync { vm.tab(1) };Thread.sleep(400)
            // Native instrument chooser belongs to the first layer row.
            press(R.string.r3r1_instrument);capture("instruments");press(R.string.r3r1_done)
            press(R.string.mixer_layered);Thread.sleep(300)
            capture("layer_mixer")
            press(R.string.export_action);Thread.sleep(500)
            press(R.string.video_choice);capture("export")
            runOnMainSync { vm.exports.dismiss();vm.videoExports.dismiss();vm.leaveEditor() };Thread.sleep(250)
            runBlocking {
                for((title,pattern) in listOf("Cyan Nocturne" to "pendulum","Violet Horizon" to "spiral","Orbit Study" to "disc")) {
                    ids+=app.repository.save(null,title,c.copy(pattern=pattern)).id
                }
            }
            runOnMainSync { vm.navigate("creations") };Thread.sleep(600);capture("saved_creations")
            }
            check(targetContext.checkSelfPermission(Manifest.permission.CAMERA)==PackageManager.PERMISSION_GRANTED)
            runOnMainSync { handler.post(hideTask) };hidePreview=true
            for(route in listOf("hand","face")) {
                runOnMainSync { vm.navigate(route) };Thread.sleep(700)
                capture(route+"_hub")
                scrollPress(R.string.hand_start_camera);Thread.sleep(1600)
                press(R.string.hand_full_stage);Thread.sleep(600)
                runOnMainSync { activity!!.window.decorView.let(::hide) }
                capture(route+"_fullscreen")
                runOnMainSync { vm.navigate("home") };Thread.sleep(400)
            }
            runBlocking { for(id in ids)app.repository.delete(id);ids.clear()
                check(app.repository.creations.first().map { it.id }.toSet()==before) }
            result.put("status","PASS").put("captures",captures).put("qa_records_restored",true)
                .put("camera_preview_suppressed",true).put("owner_photo_saved",false)
                .put("production_app_changed",false)
        } catch(e: Throwable) { result.put("status","FAIL").put("error",android.util.Log.getStackTraceString(e)) }
        finally {
            runOnMainSync { handler.removeCallbacks(hideTask) }
            app?.let { a -> runBlocking { for(id in ids)a.repository.delete(id)
                result.put("qa_records_restored",a.repository.creations.first().map { it.id }.toSet()==originalIds) } }
            result.put("captures",captures)
            runOnMainSync { activity?.finish() }
        }
        File(targetContext.cacheDir,"listing_violet_result.json").writeText(result.toString(2))
        finish(if(result.optString("status")=="PASS")0 else 1,Bundle().apply { putString("stream",result.toString()) })
    }
}
