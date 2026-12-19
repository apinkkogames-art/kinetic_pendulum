package com.kineticmusic.pendulum

import android.app.Activity
import android.app.Instrumentation
import android.content.ActivityNotFoundException
import android.content.ContextWrapper
import android.content.Intent
import android.content.res.Configuration
import android.os.Bundle
import android.os.LocaleList
import android.view.accessibility.AccessibilityNodeInfo
import androidx.activity.compose.setContent
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.unit.Density
import androidx.lifecycle.ViewModelProvider
import com.google.android.ump.*
import com.kineticmusic.pendulum.privacy.*
import com.kineticmusic.pendulum.ui.*
import org.json.JSONArray
import org.json.JSONObject
import java.io.File

/** TestOnly consent sandbox. Never touches the owner's production package or consent. */
class RepackR2Verification : Instrumentation() {
    private var mode="inspect"
    private var testHash=""
    override fun onCreate(arguments: Bundle?) {
        super.onCreate(arguments);mode=arguments?.getString("mode") ?: mode
        testHash=arguments?.getString("testDeviceHash") ?: "";start()
    }
    private fun await(seconds: Int=30, condition: ()->Boolean) {
        val end=android.os.SystemClock.elapsedRealtime()+seconds*1000
        while(!condition()) { check(android.os.SystemClock.elapsedRealtime()<end) { "Timed out $mode" };Thread.sleep(100) }
    }
    private fun nodes(n: AccessibilityNodeInfo): List<AccessibilityNodeInfo> = buildList {
        add(n);repeat(n.childCount) { n.getChild(it)?.let { addAll(nodes(it)) } }
    }
    private fun all(): List<AccessibilityNodeInfo> {
        uiAutomation.clearCache();return uiAutomation.rootInActiveWindow?.let(::nodes) ?: emptyList()
    }
    private fun click(label: String): Boolean {
        var node=all().firstOrNull { it.isVisibleToUser &&
            (it.text?.toString()?.trim().equals(label,true) || it.contentDescription?.toString()?.trim().equals(label,true)) } ?: return false
        val bounds=android.graphics.Rect();node.getBoundsInScreen(bounds)
        if(!label.contains("consent",true)) {
            repeat(7) {
                if(node.isClickable && node.performAction(AccessibilityNodeInfo.ACTION_CLICK))return true
                node.parent?.let { node=it }
            }
        }
        // Some official consent WebView virtual buttons do not implement ACTION_CLICK.
        if(bounds.isEmpty)return false
        val now=android.os.SystemClock.uptimeMillis()
        val down=android.view.MotionEvent.obtain(now,now,android.view.MotionEvent.ACTION_DOWN,bounds.exactCenterX(),bounds.exactCenterY(),0)
        val up=android.view.MotionEvent.obtain(now,now+50,android.view.MotionEvent.ACTION_UP,bounds.exactCenterX(),bounds.exactCenterY(),0)
        down.source=android.view.InputDevice.SOURCE_TOUCHSCREEN;up.source=android.view.InputDevice.SOURCE_TOUCHSCREEN
        return try { uiAutomation.injectInputEvent(down,true) && uiAutomation.injectInputEvent(up,true) }
        finally { down.recycle();up.recycle() }
    }
    private fun scrollClick(label: String): Boolean {
        repeat(10) {
            if(click(label))return true
            all().firstOrNull { it.isScrollable }?.performAction(AccessibilityNodeInfo.ACTION_SCROLL_FORWARD)
            Thread.sleep(200)
        };return false
    }
    private fun capture(name: String) {
        val bitmap=uiAutomation.takeScreenshot() ?: return
        File(targetContext.cacheDir,"repack_r2_$name.png").outputStream().use { bitmap.compress(android.graphics.Bitmap.CompressFormat.PNG,100,it) }
        bitmap.recycle()
    }
    override fun onStart() {
        val out=JSONObject().put("mode",mode)
        try {
            check(BuildConfig.DEBUG && BuildConfig.ADMOB_DEMO_ONLY)
            check(targetContext.packageName=="com.arkhdev.kineticpendulum.consentqa")
            check(BuildConfig.ADMOB_APP_ID=="ca-app-pub-3940256099942544~3347511713")
            check(listOf(BuildConfig.AD_UNIT_NATIVE,BuildConfig.AD_UNIT_APP_OPEN,BuildConfig.AD_UNIT_INTERSTITIAL)
                .all { it.startsWith("ca-app-pub-3940256099942544/") })
            val app=targetContext.applicationContext as PendulumApplication
            runOnMainSync { app.privacy.settingsSafe(false) }
            val activity=startActivitySync(Intent(targetContext,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) as MainActivity
            var sdkErrorCode: Int?=null;var sdkErrorMessage: String?=null
            if(mode=="ump") {
                check(testHash.matches(Regex("[A-Fa-f0-9]{32}")))
                val info=UserMessagingPlatform.getConsentInformation(targetContext)
                val debug=ConsentDebugSettings.Builder(activity).addTestDeviceHashedId(testHash)
                    .setDebugGeography(ConsentDebugSettings.DebugGeography.DEBUG_GEOGRAPHY_EEA).build()
                val params=ConsentRequestParameters.Builder().setConsentDebugSettings(debug).build()
                val coordinator=app.privacy.consent
                val field=coordinator.javaClass.getDeclaredField("driver").apply { isAccessible=true }
                val original=field.get(coordinator) as ConsentDriver
                val wrapper=object: ConsentDriver {
                    override fun eligible()=original.eligible()
                    override fun privacyRequired()=original.privacyRequired()
                    override fun requiresForm()=original.requiresForm()
                    override fun form(options: Boolean,done: (Boolean)->Unit)=original.form(options,done)
                    override fun update(done: (Boolean)->Unit) = info.requestConsentInfoUpdate(activity,params,
                        { done(true) },{ sdkErrorCode=it.errorCode;sdkErrorMessage=it.message;done(false) })
                }
                runOnMainSync { field.set(coordinator,wrapper) }
                out.put("official_debug_geography","EEA").put("official_test_device_registered",true)
            }
            lateinit var vm: PendulumViewModel
            runOnMainSync { vm=ViewModelProvider(activity)[PendulumViewModel::class.java] }
            await { vm.state.value.route!="loading" }
            runOnMainSync { if(vm.state.value.route=="onboarding")vm.completeOnboarding() }
            await { vm.state.value.route=="home" }
            if(mode=="ui") {
                // This path audits only Settings and intents; leave consent untouched.
                val translations=mapOf("en" to "Rate us","de-DE" to "Bewerte uns","fr-FR" to "Évaluez-nous",
                    "es-ES" to "Valóranos","ja-JP" to "アプリを評価","ko-KR" to "평가하기",
                    "pt-BR" to "Avalie-nos","zh-Hant" to "為我們評分")
                val localeResults=JSONObject()
                for((tag,expected) in translations) {
                    val config=Configuration(targetContext.resources.configuration).apply { setLocales(LocaleList.forLanguageTags(tag)) }
                    val localized=targetContext.createConfigurationContext(config)
                    check(localized.getString(R.string.rate_app)==expected) { "Rating translation $tag" }
                    check(localized.getString(R.string.privacy_policy_url)=="https://sites.google.com/view/kineticmelody")
                    localeResults.put(tag,expected)
                }
                out.put("rating_locales",localeResults)
                var market: String?=null
                val monitor=object: ActivityMonitor() {
                    override fun onStartActivity(intent: Intent): ActivityResult? {
                        if(intent.action==Intent.ACTION_VIEW && intent.data?.scheme=="market") {
                            market=intent.dataString;check(intent.`package`=="com.android.vending")
                            return ActivityResult(Activity.RESULT_CANCELED,null)
                        };return null
                    }
                }
                addMonitor(monitor)
                val cases=JSONArray()
                try {
                    for(width in listOf(360,393))for(scale in listOf(1f,1.3f)) {
                        runOnMainSync {
                            vm.navigate("settings")
                            val c=Configuration(activity.resources.configuration).apply { screenWidthDp=width;fontScale=scale }
                            val density=activity.resources.displayMetrics.widthPixels.toFloat()/width
                            activity.setContent {
                                CompositionLocalProvider(LocalConfiguration provides c,LocalDensity provides Density(density,scale)) { PendulumApp(vm) {} }
                            }
                        }
                        Thread.sleep(400)
                        check(scrollClick(targetContext.getString(R.string.rate_app))) { "Rate us row $width/$scale" }
                        check(market=="market://details?id=com.arkhdev.kineticpendulum")
                        check(all().none { it.text?.toString()==targetContext.getString(R.string.developer_contact) })
                        capture("settings_${width}_$scale")
                        cases.put(JSONObject().put("width_dp",width).put("font_scale",scale))
                        runOnMainSync { vm.navigate("home") }
                    }
                } finally { removeMonitor(monitor) }
                var fallback: String?=null
                val noPlay=object: ContextWrapper(activity) {
                    override fun startActivity(intent: Intent) {
                        if(intent.data?.scheme=="market") throw ActivityNotFoundException()
                        fallback=intent.dataString
                    }
                }
                check(openAppRating(noPlay) && fallback=="https://play.google.com/store/apps/details?id=com.arkhdev.kineticpendulum")
                val noHandler=object: ContextWrapper(activity) { override fun startActivity(intent: Intent) { throw ActivityNotFoundException() } }
                check(!openAppRating(noHandler))
                out.put("ui_cases",cases).put("market_intent",market).put("browser_fallback",fallback)
                    .put("no_handler_returns_false",true).put("status","PASS_UI_RATE_AND_LOCALES")
            } else {
                runOnMainSync { app.privacy.settingsSafe(true) }
                await(40) { app.privacy.consent.state.value.formOpen || app.privacy.consent.state.value.stage !in
                    listOf(ConsentStage.NOT_STARTED,ConsentStage.UPDATING,ConsentStage.FORM_IF_REQUIRED) }
                var officialFormObserved=false
                if(app.privacy.consent.state.value.formOpen) {
                    await { app.privacy.umpFormShowCalls>0 }
                    Thread.sleep(1000);capture("${mode}_official_form")
                    out.put("form_visible_labels",JSONArray(all().filter { it.isVisibleToUser }.mapNotNull {
                        it.text?.toString()?.takeIf { text -> text.isNotBlank() } ?: it.contentDescription?.toString()?.takeIf { text -> text.isNotBlank() }
                    }))
                    officialFormObserved=all().any { it.packageName?.toString()==targetContext.packageName &&
                        (it.className?.toString()?.contains("WebView")==true || it.text?.toString()?.contains("consent",true)==true) }
                    if(mode=="ump") {
                        var dismissed=false
                        repeat(8) {
                            if(!dismissed)dismissed=listOf("Do not consent","I do not consent","Don't consent").any(::click)
                            if(!dismissed)Thread.sleep(500)
                        }
                        out.put("qa_refusal_clicked",dismissed)
                        if(dismissed)await { !app.privacy.consent.state.value.formOpen }
                    }
                }
                if(mode=="ump" && !app.privacy.consent.state.value.formOpen && app.privacy.consent.state.value.privacyRequired) {
                    runOnMainSync { vm.navigate("settings") };Thread.sleep(400)
                    check(scrollClick(targetContext.getString(R.string.privacy_data)))
                    Thread.sleep(300)
                    val previous=app.privacy.umpFormShowCalls
                    check(scrollClick(targetContext.getString(R.string.privacy_manage)))
                    await { app.privacy.umpFormShowCalls>previous && app.privacy.consent.state.value.formOpen }
                    Thread.sleep(1200);capture("ump_privacy_options")
                    out.put("privacy_options_reopened_from_settings",true)
                    // This is only a decision in our testOnly sandbox, not the owner's consent.
                    listOf("Do not consent","I do not consent","Don't consent").any(::click)
                    officialFormObserved=true
                }
                val state=app.privacy.consent.state.value
                out.put("official_form_observed",officialFormObserved).put("form_show_calls",app.privacy.umpFormShowCalls)
                    .put("stage",state.stage.name).put("can_request_ads",state.canRequestAds)
                    .put("privacy_options_required",state.privacyRequired)
                    .put("update_error_code",sdkErrorCode ?: app.privacy.umpUpdateErrorCode ?: JSONObject.NULL)
                    .put("update_error_message",sdkErrorMessage ?: app.privacy.umpUpdateErrorMessage ?: JSONObject.NULL)
                    .put("driver_timeout",app.privacy.umpUpdateTimedOut)
                    .put("ad_requests",app.privacy.ads.requestCount)
                out.put("status",if(mode=="ump" && officialFormObserved)"PASS_OFFICIAL_UMP_FORM" else "OBSERVED_SDK_RESULT")
            }
            out.put("package",targetContext.packageName).put("model",android.os.Build.MODEL).put("api",android.os.Build.VERSION.SDK_INT)
            runOnMainSync { activity.finish() }
        } catch(e: Throwable) { out.put("status","FAIL").put("error",android.util.Log.getStackTraceString(e)) }
        File(targetContext.cacheDir,"repack_r2_$mode.json").writeText(out.toString(2))
        finish(if(out.optString("status")=="FAIL")1 else 0,Bundle().apply { putString("stream",out.toString()) })
    }
}
