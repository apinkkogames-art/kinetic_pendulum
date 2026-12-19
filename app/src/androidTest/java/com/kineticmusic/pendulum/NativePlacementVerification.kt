package com.kineticmusic.pendulum

import android.app.*
import android.content.Intent
import android.content.res.Configuration
import android.graphics.Rect
import android.os.*
import android.view.*
import android.view.accessibility.AccessibilityNodeInfo
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.unit.*
import androidx.lifecycle.ViewModelProvider
import com.google.android.libraries.ads.mobile.sdk.nativead.*
import com.kineticmusic.pendulum.ui.*
import com.kineticmusic.pendulum.music.*
import org.json.*
import java.io.File
import kotlin.math.abs

/** Real SDK views/scroll/input. Local layout constraints only; no OS density/font changes. */
class NativePlacementVerification: Instrumentation() {
    private var mode="browse"
    private lateinit var activity: MainActivity
    private lateinit var model: PendulumViewModel
    private lateinit var app: PendulumApplication
    private val output by lazy { File(targetContext.getExternalFilesDir(null),"phase08br2_native").apply { mkdirs() } }
    override fun onCreate(arguments: Bundle?) { super.onCreate(arguments);mode=arguments?.getString("mode") ?: mode;start() }
    private fun await(seconds: Int=45, test: ()->Boolean) {
        val until=SystemClock.elapsedRealtime()+seconds*1000L
        while(!test()) { check(SystemClock.elapsedRealtime()<until) { "Timeout native $mode" };Thread.sleep(100) }
    }
    private fun nodes(n: AccessibilityNodeInfo): List<AccessibilityNodeInfo> = buildList { add(n);repeat(n.childCount) { n.getChild(it)?.let { addAll(nodes(it)) } } }
    private fun root(): AccessibilityNodeInfo? { uiAutomation.clearCache();return uiAutomation.rootInActiveWindow }
    private fun dismissValidator() {
        val all=root()?.let(::nodes) ?: return
        if(all.none { it.text?.toString()?.contains("AdMob native ad validator")==true }) return
        all.firstOrNull { it.text?.toString()=="Dismiss" && it.isVisibleToUser }?.let { node ->
            val rect=Rect();node.getBoundsInScreen(rect)
            if(rect.width()>0) {
                val now=SystemClock.uptimeMillis()
                uiAutomation.injectInputEvent(MotionEvent.obtain(now,now,MotionEvent.ACTION_DOWN,rect.centerX().toFloat(),rect.centerY().toFloat(),0),true)
                uiAutomation.injectInputEvent(MotionEvent.obtain(now,now+80,MotionEvent.ACTION_UP,rect.centerX().toFloat(),rect.centerY().toFloat(),0),true)
            }
        }
    }
    private fun views(v: View): List<View> = buildList { add(v);if(v is ViewGroup) repeat(v.childCount) { addAll(views(v.getChildAt(it))) } }
    private fun measure(id: String): JSONObject? {
        var result: JSONObject?=null
        runOnMainSync {
            val v=views(activity.window.decorView).firstOrNull { it is NativeAdView && it.tag?.toString()?.startsWith("native:$id:")==true } ?: return@runOnMainSync
            val rect=Rect()
            if(!v.getGlobalVisibleRect(rect) || rect.height()<v.height*.6f) return@runOnMainSync
            val media=views(v).filterIsInstance<MediaView>().firstOrNull { it.visibility==View.VISIBLE }
            result=JSONObject().put("id",id).put("width_px",v.width).put("height_px",v.height)
                .put("visible_height_px",rect.height()).put("density",activity.resources.displayMetrics.density)
                .put("media_width_px",media?.width ?: 0).put("media_height_px",media?.height ?: 0)
            if(v.tag.toString().endsWith("COMPACT")) { check(v.height<=180*activity.resources.displayMetrics.density) { "Compact native too tall" };check(v.height<v.width) { "Native is not compact horizontal" };check(media==null) { "Unexpected main media in compact native" } }
            if(media!=null) check(media.width>=120*activity.resources.displayMetrics.density-1 && media.height>=120*activity.resources.displayMetrics.density-1) { "Native media below 120dp" }
            val native=v as NativeAdView
            for(asset in listOfNotNull(native.headlineView,native.callToActionView,native.adChoicesView,native.iconView)) {
                val bounds=Rect(0,0,asset.width,asset.height);native.offsetDescendantRectToMyCoords(asset,bounds)
                check(bounds.left>=0 && bounds.top>=0 && bounds.right<=native.width+1 && bounds.bottom<=native.height+1) { "Native asset outside card bounds" }
            }
            result!!.put("registered_asset_bounds_checked",true)
        }
        return result
    }
    private fun capture(name: String) {
        uiAutomation.takeScreenshot()?.let { b -> File(output,"$name.png").outputStream().use { b.compress(android.graphics.Bitmap.CompressFormat.PNG,100,it) };b.recycle() }
    }
    private fun route(name: String) { runOnMainSync { model.navigate(name) };await { model.state.value.route==name };Thread.sleep(600) }
    private fun scrollSmall() {
        val node=root()?.let(::nodes)?.firstOrNull { it.isScrollable && it.isVisibleToUser } ?: return
        val rect=Rect();node.getBoundsInScreen(rect)
        val density=activity.resources.displayMetrics.density
        // Native validator is an SDK QA popup near the left side. Scroll in the
        // list's right padding, outside registered ad asset/call-to-action bounds.
        val x=rect.right-4*density
        val startY=(rect.bottom-60*density).coerceAtLeast(rect.top+200*density)
        val distance=(150*density).coerceAtMost((rect.height()*.45f))
        val now=SystemClock.uptimeMillis()
        uiAutomation.injectInputEvent(MotionEvent.obtain(now,now,MotionEvent.ACTION_DOWN,x,startY,0),true)
        for(i in 1..8) uiAutomation.injectInputEvent(MotionEvent.obtain(now,now+i*25,MotionEvent.ACTION_MOVE,x,startY-distance*i/8,0),true)
        uiAutomation.injectInputEvent(MotionEvent.obtain(now,now+225,MotionEvent.ACTION_UP,x,startY-distance,0),true)
    }
    private fun scan(id: String, label: String): JSONObject {
        repeat(45) {
            dismissValidator()
            measure(id)?.let { row -> Thread.sleep(1200);capture(label);return row }
            // Real small viewport scrolls; wait in interactive content for real network fill.
            scrollSmall()
            Thread.sleep(2000)
        }
        error("Native view not observed $id")
    }
    private fun auditionGuard(out: JSONObject) {
        fun auditionButton(): AccessibilityNodeInfo? {
            val adRects=mutableListOf<Rect>()
            runOnMainSync { views(activity.window.decorView).filterIsInstance<NativeAdView>().forEach { v ->
                val r=Rect();if(v.getGlobalVisibleRect(r)) adRects.add(r)
            } }
            return root()?.let(::nodes)?.firstOrNull { n ->
                val r=Rect();n.getBoundsInScreen(r)
                n.text?.toString()=="1" && n.isVisibleToUser && adRects.none { it.contains(r.centerX(),r.centerY()) }
            }
        }
        var button: AccessibilityNodeInfo?=null
        repeat(15) { if(button==null) { button=auditionButton();if(button==null) { scrollSmall();Thread.sleep(300) } } }
        val rect=Rect();checkNotNull(button) { "Actual Hand audition button missing" }.getBoundsInScreen(rect)
        out.put("audition_button_bounds",rect.toShortString())
        val before=app.privacy.ads.requestCount
        val now=SystemClock.uptimeMillis()
        uiAutomation.injectInputEvent(MotionEvent.obtain(now,now,MotionEvent.ACTION_DOWN,rect.centerX().toFloat(),rect.centerY().toFloat(),0),true)
        uiAutomation.injectInputEvent(MotionEvent.obtain(now,now+60,MotionEvent.ACTION_UP,rect.centerX().toFloat(),rect.centerY().toFloat(),0),true)
        val observedAt=SystemClock.elapsedRealtime();var playingSamples=0
        while(SystemClock.elapsedRealtime()-observedAt<2000) {
            if(model.engine.playing) {
                playingSamples++
                check(!app.privacy.ads.embeddedAllowed) { "Native eligible during observed Hand audio" }
            }
            check(app.privacy.ads.requestCount==before) { "New request after Hand audition command" }
            Thread.sleep(10)
        }
        var nativeMounted=false
        runOnMainSync { nativeMounted=views(activity.window.decorView).any { it is NativeAdView && it.tag?.toString()?.startsWith("native:NA-08:")==true } }
        check(!nativeMounted) { "Hand native stayed mounted after audition command" }
        check(!model.engine.status.value.error) { "Audio error" }
        out.put("actual_hand_button_tapped",true).put("native_removed_after_audition_command",true).put("new_requests_during_command_window",0)
            .put("actual_playing_samples",playingSamples).put("observation_window_ms",SystemClock.elapsedRealtime()-observedAt)
            .put("short_pcm_start_requires_actual_log",true)
    }

    private fun cameraOrPermission(out: JSONObject, permissionOnly: Boolean) {
        fun startButton(): AccessibilityNodeInfo? = root()?.let(::nodes)?.firstOrNull { it.isVisibleToUser && it.text?.toString()==targetContext.getString(R.string.hand_start_camera) }
        var button: AccessibilityNodeInfo?=null
        repeat(20) { if(button==null) { button=startButton();if(button==null) { scrollSmall();Thread.sleep(250) } } }
        val rect=Rect();checkNotNull(button) { "Start Camera button unavailable" }.getBoundsInScreen(rect)
        val now=SystemClock.uptimeMillis()
        uiAutomation.injectInputEvent(MotionEvent.obtain(now,now,MotionEvent.ACTION_DOWN,rect.centerX().toFloat(),rect.centerY().toFloat(),0),true)
        uiAutomation.injectInputEvent(MotionEvent.obtain(now,now+60,MotionEvent.ACTION_UP,rect.centerX().toFloat(),rect.centerY().toFloat(),0),true)
        if(permissionOnly) {
            await(20) { root()?.packageName?.toString()?.let { it!=targetContext.packageName }==true && !app.privacy.ads.embeddedAllowed }
            out.put("official_permission_package",root()?.packageName?.toString())
        } else await(30) {
            var preview=false
            runOnMainSync { preview=views(activity.window.decorView).any { it is androidx.camera.view.PreviewView && it.isAttachedToWindow } }
            preview && !app.privacy.ads.embeddedAllowed
        }
        Thread.sleep(500);val before=app.privacy.ads.requestCount
        Thread.sleep(2000);check(app.privacy.ads.requestCount==before && !app.privacy.ads.embeddedAllowed && !app.privacy.ads.fullscreen)
        uiAutomation.injectInputEvent(KeyEvent(KeyEvent.ACTION_DOWN,KeyEvent.KEYCODE_BACK),true)
        uiAutomation.injectInputEvent(KeyEvent(KeyEvent.ACTION_UP,KeyEvent.KEYCODE_BACK),true)
        Thread.sleep(1000);check(!app.privacy.ads.fullscreen)
        out.put(if(permissionOnly) "actual_permission_overlay_no_ads" else "actual_camerax_preview_no_ads",true)
            .put("new_requests_during_protected_flow",0).put("no_fullscreen_on_return",true)
    }
    override fun onStart() {
        val out=JSONObject().put("mode",mode);val bundle=Bundle()
        try {
            check(BuildConfig.DEBUG && targetContext.packageName=="com.arkhdev.kineticpendulum")
            app=targetContext.applicationContext as PendulumApplication
            activity=startActivitySync(Intent(targetContext,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) as MainActivity
            runOnMainSync { model=ViewModelProvider(activity)[PendulumViewModel::class.java] }
            await { model.state.value.route!="loading" }
            if(model.state.value.route=="onboarding") runOnMainSync { model.completeOnboarding() }
            await { app.privacy.ads.embeddedAllowed }
            val rows=JSONArray()
            out.put("views",rows)
            if(mode=="layouts" || mode=="hand_layouts") {
                val density=activity.resources.displayMetrics.density
                for(width in listOf(360,393)) for(font in listOf(1f,1.3f)) {
                    route("home")
                    val config=Configuration(activity.resources.configuration).apply { screenWidthDp=width;fontScale=font }
                    runOnMainSync { activity.setContent {
                        CompositionLocalProvider(LocalConfiguration provides config,LocalDensity provides Density(density,font)) {
                            Box(Modifier.width(width.dp).fillMaxHeight()) { PendulumApp(model) {} }
                        }
                    } }
                    for(name in if(mode=="hand_layouts") listOf("hand") else listOf("templates","songs","hand")) {
                        route(name)
                        val id=when(name) { "templates"->"NA-06:"+TemplateCatalog.entries[3].id;"songs"->"NA-02:"+SongCatalog.entries[3].id;else->"NA-08" }
                        rows.put(scan(id,"${width}_${font}_$name").put("width_dp",width).put("font_scale",font).put("route",name))
                    }
                }
            } else if(mode=="camera" || mode=="permission") {
                route("hand");rows.put(scan("NA-08","hand_before_$mode"));cameraOrPermission(out,mode=="permission")
            } else if(mode=="audio") {
                route("hand");rows.put(scan("NA-08","hand_before_actual_audition"));auditionGuard(out)
            } else {
                for(name in listOf("templates","songs")) {
                    route(name)
                    for(index in listOf(3,7)) {
                        val id=if(name=="templates") "NA-06:"+TemplateCatalog.entries[index].id else "NA-02:"+SongCatalog.entries[index].id
                        rows.put(scan(id,"${name}_after_${index+1}").put("organic_position",index+1).put("route",name))
                    }
                }
                route("hand");rows.put(scan("NA-08","hand_accompaniment").put("route","hand"))
                auditionGuard(out)
            }
            out.put("views",rows).put("result","PASS_EXECUTED_ASSERTIONS_CALLBACK_LEDGER_REQUIRED")
        } catch(e: Throwable) {
            out.put("result","FAIL").put("error",e.javaClass.simpleName).put("detail",e.message)
            if(::model.isInitialized) out.put("audio_playing_at_failure",model.engine.playing).put("audio_error_at_failure",model.engine.status.value.error)
        }
        File(output,"${mode}_result.json").writeText(out.toString(2));bundle.putString("08br2_native",out.toString())
        finish(if(out.optString("result").startsWith("PASS")) Activity.RESULT_OK else Activity.RESULT_CANCELED,bundle)
    }
}
