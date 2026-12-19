package com.kineticmusic.pendulum

import android.app.Activity
import android.app.Application
import android.app.Instrumentation
import android.content.Intent
import android.content.res.Configuration
import android.os.Bundle
import android.os.SystemClock
import android.view.KeyEvent
import android.view.accessibility.AccessibilityNodeInfo
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModelProvider
import com.airbnb.lottie.LottieCompositionFactory
import com.kineticmusic.pendulum.ui.*
import org.json.JSONArray
import org.json.JSONObject
import java.io.File

/** R7 only: layout constraints and decorative loadability. No DB/prefs inspection,
 * save/delete/export, camera activation, audio playback or global setting changes. */
class R7VisualVerification: Instrumentation() {
    @Volatile private var activity: MainActivity?=null
    override fun onCreate(arguments: Bundle?) { super.onCreate(arguments); start() }
    private fun await(test: ()->Boolean) {
        val end=SystemClock.elapsedRealtime()+40000
        while(!test()) { check(SystemClock.elapsedRealtime()<end) { "R7 UI readiness timeout" }; Thread.sleep(100) }
    }
    override fun onStart() {
        val app=targetContext.applicationContext as PendulumApplication
        val output=File(targetContext.getExternalFilesDir(null),"arkhdev_r7_visual").apply { mkdirs() }
        val report=JSONObject();val cases=JSONArray();val result=Bundle()
        val callbacks=object: Application.ActivityLifecycleCallbacks {
            override fun onActivityResumed(a: Activity) { if(a is MainActivity) activity=a }
            override fun onActivityCreated(a: Activity,b: Bundle?) {}
            override fun onActivityStarted(a: Activity) {}
            override fun onActivityPaused(a: Activity) {}
            override fun onActivityStopped(a: Activity) {}
            override fun onActivitySaveInstanceState(a: Activity,b: Bundle) {}
            override fun onActivityDestroyed(a: Activity) {}
        }
        fun capture(name: String) {
            Thread.sleep(800)
            val bitmap=checkNotNull(uiAutomation.takeScreenshot())
            File(output,"$name.png").outputStream().use { bitmap.compress(android.graphics.Bitmap.CompressFormat.PNG,100,it) }
            bitmap.recycle()
        }
        fun nodes(n: AccessibilityNodeInfo): List<AccessibilityNodeInfo> = buildList {
            add(n);repeat(n.childCount) { n.getChild(it)?.let { addAll(nodes(it)) } }
        }
        try {
            check(BuildConfig.DEBUG && BuildConfig.ADMOB_DEMO_ONLY)
            for(resource in listOf(R.raw.export_loading_premium,R.raw.export_success_premium))
                checkNotNull(LottieCompositionFactory.fromRawResSync(targetContext,resource).value)
            report.put("lottie_native_parse",2)
            app.registerActivityLifecycleCallbacks(callbacks)
            startActivitySync(Intent(targetContext,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            await { activity!=null }
            val host=checkNotNull(activity);var m: PendulumViewModel?=null
            runOnMainSync { m=ViewModelProvider(host)[PendulumViewModel::class.java] }
            val model=checkNotNull(m)
            await { model.state.value.route !in listOf("loading","onboarding") && !app.privacy.ads.fullscreen }
            for(width in listOf(360,393)) for(font in listOf(1f,1.3f)) {
                val density=host.resources.displayMetrics.widthPixels.toFloat()/width
                val config=Configuration(host.resources.configuration).apply {
                    screenWidthDp=width;fontScale=font
                    screenHeightDp=(host.resources.displayMetrics.heightPixels/density).toInt()
                }
                runOnMainSync { host.setContent {
                    CompositionLocalProvider(LocalConfiguration provides config,LocalDensity provides Density(density,font)) {
                        Box(Modifier.fillMaxSize()) { PendulumApp(model) {} }
                    }
                } }
                for(route in listOf("home","composer","face","hand","settings")) {
                    runOnMainSync { if(route=="composer") model.openNew() else model.navigate(route) }
                    await { model.state.value.route==route && !app.privacy.ads.fullscreen }
                    capture("layout_${width}_${font}_$route")
                    if(route=="composer") {
                        var found: AccessibilityNodeInfo?=null
                        await {
                            uiAutomation.clearCache()
                            found=uiAutomation.rootInActiveWindow?.let(::nodes)?.firstOrNull {
                                it.isVisibleToUser && it.packageName?.toString()==targetContext.packageName &&
                                    it.contentDescription?.toString()==host.getString(R.string.save)
                            }
                            found!=null && !app.privacy.ads.fullscreen
                        }
                        var node=checkNotNull(found)
                        while(!node.isClickable && node.parent!=null) node=node.parent
                        check(node.performAction(AccessibilityNodeInfo.ACTION_CLICK))
                        capture("layout_${width}_${font}_popup")
                        // Explicit Cancel closes this QA popup even if Back first
                        // hides IME. Never activate a Save confirmation.
                        uiAutomation.clearCache()
                        var cancel=checkNotNull(uiAutomation.rootInActiveWindow).let(::nodes).first {
                            it.packageName?.toString()==targetContext.packageName &&
                                it.text?.toString()==host.getString(R.string.cancel)
                        }
                        while(!cancel.isClickable && cancel.parent!=null) cancel=cancel.parent
                        check(cancel.performAction(AccessibilityNodeInfo.ACTION_CLICK))
                        await {
                            uiAutomation.clearCache()
                            uiAutomation.rootInActiveWindow?.let(::nodes)?.none {
                                it.text?.toString()==host.getString(R.string.save_title)
                            }==true
                        }
                    }
                }
                cases.put(JSONObject().put("width_dp",width).put("font_scale",font).put("screens",6))
            }
            for(success in listOf(false,true)) {
                runOnMainSync { host.setContent {
                    MaterialTheme(colorScheme=darkColorScheme(primary=Highlight,background=AppBackground,onBackground=White)) {
                        Surface(color=AppBackground) { ExportMotionHero(success,Modifier.fillMaxSize()) }
                    }
                } }
                capture(if(success) "lottie_success_native" else "lottie_loading_native")
            }
            runOnMainSync { model.navigate("home");host.setContent { PendulumApp(model) {} } }
            report.put("status","PASS_EXECUTED_RENDER_AND_CAPTURE_OWNER_VISUAL_REVIEW_PENDING")
                .put("cases",cases).put("screenshots",26).put("global_settings_changed",false)
                .put("owner_data_accessed",false).put("saved_data_written",false)
        } catch(e: Throwable) {
            report.put("status","PARTIAL").put("error",e.javaClass.simpleName).put("detail",e.message?.take(240)).put("cases",cases)
        } finally { app.unregisterActivityLifecycleCallbacks(callbacks) }
        File(output,"result.json").writeText(report.toString(2))
        result.putString("r7",report.toString())
        finish(if(report.optString("status").startsWith("PASS")) Activity.RESULT_OK else Activity.RESULT_CANCELED,result)
    }
}
