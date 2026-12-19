package com.kineticmusic.pendulum

import android.app.Instrumentation
import android.content.Intent
import android.graphics.Rect
import android.os.Bundle
import android.os.SystemClock
import android.view.KeyEvent
import android.view.View
import android.view.ViewGroup
import android.view.accessibility.AccessibilityNodeInfo
import androidx.lifecycle.ViewModelProvider
import com.kineticmusic.pendulum.ui.PendulumViewModel
import org.json.JSONArray
import org.json.JSONObject
import java.io.File

/** Isolated demo QA; actual UMP/GMA callbacks only. Never resets consent/history. */
class FixR3Verification : Instrumentation() {
    private var mode="ads"
    private lateinit var activity: MainActivity
    private lateinit var model: PendulumViewModel
    private val rows=JSONArray()
    private val out=JSONObject()
    private var nativeServed=0
    private val dir by lazy { File(targetContext.getExternalFilesDir(null),"fix_r3/$mode-${System.currentTimeMillis()}").apply { mkdirs() } }
    override fun onCreate(args: Bundle?) {super.onCreate(args);mode=args?.getString("mode") ?: mode;start()}
    private fun nodes(n: AccessibilityNodeInfo): List<AccessibilityNodeInfo> = buildList {
        add(n);repeat(n.childCount) { n.getChild(it)?.let { addAll(nodes(it)) } }
    }
    private fun all(): List<AccessibilityNodeInfo> {uiAutomation.clearCache();return uiAutomation.rootInActiveWindow?.let(::nodes) ?: emptyList()}
    private fun click(text: String): Boolean {
        val found=all().firstOrNull { it.isVisibleToUser && (it.text?.toString()==text || it.contentDescription?.toString()==text) } ?: return false
        if(text in setOf("Close","Close ad","Continue to app","Do not consent")) {
            // Official SDK WebView virtual buttons may expose ACTION_CLICK but
            // ignore it. Tap only the located close/consent control, never an ad.
            val box=Rect();found.getBoundsInScreen(box)
            if(box.isEmpty)return false
            val now=SystemClock.uptimeMillis()
            val down=android.view.MotionEvent.obtain(now,now,android.view.MotionEvent.ACTION_DOWN,box.exactCenterX(),box.exactCenterY(),0)
            val up=android.view.MotionEvent.obtain(now,now+40,android.view.MotionEvent.ACTION_UP,box.exactCenterX(),box.exactCenterY(),0)
            down.source=android.view.InputDevice.SOURCE_TOUCHSCREEN;up.source=android.view.InputDevice.SOURCE_TOUCHSCREEN
            return try {uiAutomation.injectInputEvent(down,true) && uiAutomation.injectInputEvent(up,true)} finally {down.recycle();up.recycle()}
        }
        var current=found
        repeat(8) {
            if(current.isClickable && current.performAction(AccessibilityNodeInfo.ACTION_CLICK)) return true
            current.parent?.let { current=it }
        }
        return found.performAction(AccessibilityNodeInfo.ACTION_CLICK)
    }
    private fun waitFor(label: String, seconds: Int=40, test: ()->Boolean) {
        val end=SystemClock.elapsedRealtime()+seconds*1000L
        while(!test()) {check(SystemClock.elapsedRealtime()<end) {"Timeout: $label"};Thread.sleep(200)}
    }
    private fun capture(name: String) {
        uiAutomation.takeScreenshot()?.let { bitmap ->
            File(dir,"$name.png").outputStream().use {bitmap.compress(android.graphics.Bitmap.CompressFormat.PNG,100,it)};bitmap.recycle()
        }
    }
    private fun journal()=targetContext.getSharedPreferences("ads_08b_safety",0)
    private fun history(key: String)=JSONObject(journal().getString(key,"{}")!!)
    private fun views(view: View): List<View> = buildList {add(view);if(view is ViewGroup)repeat(view.childCount) {addAll(views(view.getChildAt(it)))}}
    private fun native(page: Int): View? {
        var result: View?=null
        val read={ result=views(activity.window.decorView).firstOrNull {it.tag=="native:NA-09:page-$page:COMPACT" && it.width>0 && it.height>0} }
        if(android.os.Looper.myLooper()==android.os.Looper.getMainLooper())read() else runOnMainSync(read)
        return result
    }
    private fun scrollForward()=all().firstOrNull {it.isScrollable && it.isVisibleToUser}?.performAction(AccessibilityNodeInfo.ACTION_SCROLL_FORWARD)==true
    private fun dismissFullscreen(app: PendulumApplication) {
        val until=SystemClock.elapsedRealtime()+45_000
        while(app.privacy.ads.fullscreen) {
            check(SystemClock.elapsedRealtime()<until) {"Demo fullscreen close unavailable"}
            click("Close") || click("Close ad") || click("Continue to app")
            Thread.sleep(700)
        }
        Thread.sleep(800)
    }
    private fun back() {
        val now=SystemClock.uptimeMillis()
        uiAutomation.injectInputEvent(KeyEvent(now,now,KeyEvent.ACTION_DOWN,KeyEvent.KEYCODE_BACK,0),true)
        uiAutomation.injectInputEvent(KeyEvent(now,now+30,KeyEvent.ACTION_UP,KeyEvent.KEYCODE_BACK,0),true)
    }
    override fun onStart() {
        try {
            check(BuildConfig.DEBUG && BuildConfig.ADMOB_DEMO_ONLY && targetContext.packageName.endsWith(".fixr3qa"))
            val app=targetContext.applicationContext as PendulumApplication
            activity=startActivitySync(Intent(targetContext,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) as MainActivity
            runOnMainSync {model=ViewModelProvider(activity)[PendulumViewModel::class.java]}
            waitFor("startup") {model.state.value.route!="loading"}
            // Actual published consent form if required; never substitutes an app flag.
            waitFor("UMP eligibility",60) {
                click("Do not consent")
                app.privacy.consent.state.value.canRequestAds && !app.privacy.consent.state.value.formOpen
            }
            dismissFullscreen(app)
            out.put("ump",JSONObject().put("stage",app.privacy.consent.state.value.stage.name)
                .put("sdk_can_request_ads",app.privacy.consent.state.value.canRequestAds))
            if(mode=="ads") {
                if(model.state.value.route!="onboarding") runOnMainSync {model.replayOnboarding()}
                waitFor("introduction") {model.state.value.route=="onboarding"}
                for(page in 1..3) {
                    val end=SystemClock.elapsedRealtime()+12_000
                    while(native(page)==null && SystemClock.elapsedRealtime()<end)Thread.sleep(200)
                    val loaded=native(page)!=null
                    if(loaded)nativeServed++
                    repeat(4) {
                        var shown=false
                        runOnMainSync {
                            val view=native(page);val visible=Rect()
                            shown=view!=null && view.getGlobalVisibleRect(visible) && visible.height()>=view.height*.6f
                        }
                        if(!shown) {scrollForward();Thread.sleep(350)}
                    }
                    Thread.sleep(1300);capture("intro_$page")
                    rows.put(JSONObject().put("case","native_intro_$page").put("sdk_view_bound",loaded))
                    // On a no-fill, the app remains usable; retain a partial serving
                    // result and continue checking the other two real placements.
                    var advanced=false
                    repeat(4) { if(!advanced) {
                        advanced=click(targetContext.getString(if(page==3) R.string.get_started else R.string.continue_action))
                        if(!advanced) {scrollForward();Thread.sleep(300)}
                    } }
                    check(advanced) {"Introduction CTA $page"}
                    Thread.sleep(700)
                }
                runOnMainSync {model.navigate("home")}
                waitFor("home") {model.state.value.route=="home"};Thread.sleep(1800)
                val start=journal().getLong("back_exits",0)
                val first=3-(start%3).toInt()
                val old=history("navigation_history").optLong("normal")
                val cooldown=90_000-(System.currentTimeMillis()-old)
                if(old>0 && cooldown>0)Thread.sleep(cooldown+1000)
                var firstImpression=0L
                for(i in 1..first+3) {
                    check(click(targetContext.getString(R.string.settings))) {"Settings forward $i"}
                    waitFor("settings") {model.state.value.route=="settings"};Thread.sleep(700)
                    back();Thread.sleep(1200);dismissFullscreen(app)
                    waitFor("Back destination") {model.state.value.route=="home"}
                    if(i==first)firstImpression=history("navigation_history").optLong("normal")
                }
                val after=history("navigation_history").optLong("normal")
                check(after>old) {"Expected official navigation impression"}
                check(after==firstImpression) {"Unexpected second navigation impression inside 90s"}
                check(journal().getLong("back_exits",0)==start+first+3)
                rows.put(JSONObject().put("case","navigation_third_back_and_90s_skip")
                    .put("count_before",start).put("count_after",journal().getLong("back_exits",0))
                    .put("official_impression_epoch",after))
                capture("navigation_home")
            }
            out.put("status",if(mode=="ads" && nativeServed<3) "PARTIAL_NATIVE_NOT_SERVED" else "PASS_EXECUTED_SDK_AND_UI_ASSERTIONS")
        } catch(t: Throwable) {out.put("status","FAIL").put("error",t.stackTraceToString());runCatching {capture("failure")}}
        out.put("mode",mode).put("cases",rows).put("evidence",dir.absolutePath)
        File(dir,"result.json").writeText(out.toString(2))
        finish(0,Bundle().apply {putString("stream",out.toString())})
    }
}
