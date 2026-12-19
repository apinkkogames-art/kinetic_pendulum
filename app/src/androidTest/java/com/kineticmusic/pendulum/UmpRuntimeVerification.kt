package com.kineticmusic.pendulum

import android.app.Instrumentation
import android.content.Intent
import android.content.pm.ApplicationInfo
import android.os.Bundle
import android.view.accessibility.AccessibilityNodeInfo
import androidx.lifecycle.ViewModelProvider
import com.kineticmusic.pendulum.ui.PendulumViewModel
import com.kineticmusic.pendulum.privacy.ConsentStage
import org.json.JSONObject
import java.io.File

/** Explicit real-UMP QA in a verified testOnly install. Interacts only with official UI. */
class UmpRuntimeVerification: Instrumentation() {
    private var resetTestConsent=false
    private var scenario = "inspect"
    private var geography = "NONE"
    private var testHash = ""
    override fun onCreate(arguments: Bundle?) {
        super.onCreate(arguments)
        scenario = arguments?.getString("scenario") ?: scenario
        geography = arguments?.getString("geography") ?: geography
        testHash = arguments?.getString("testDeviceHash") ?: testHash
        resetTestConsent=arguments?.getString("resetTestConsent")=="true"
        start()
    }
    private fun await(seconds: Int = 40, condition: ()->Boolean) {
        val deadline = System.nanoTime() + seconds * 1_000_000_000L
        while (!condition()) { check(System.nanoTime() < deadline) { "Timeout: $scenario" }; Thread.sleep(100) }
    }
    private fun nodes(node: AccessibilityNodeInfo): List<AccessibilityNodeInfo> = buildList {
        add(node); repeat(node.childCount) { node.getChild(it)?.let { child -> addAll(nodes(child)) } }
    }
    private fun root(): AccessibilityNodeInfo? { uiAutomation.clearCache(); return uiAutomation.rootInActiveWindow }
    private fun click(vararg labels: String): Boolean {
        val labelsSet = labels.map { it.lowercase() }.toSet()
        val item = root()?.let(::nodes)?.firstOrNull { (it.text?.toString()?.trim()?.lowercase() in labelsSet || it.contentDescription?.toString()?.trim()?.lowercase() in labelsSet) && it.isVisibleToUser } ?: return false
        var node: AccessibilityNodeInfo? = item
        repeat(6) {
            if (node?.isClickable == true) return node!!.performAction(AccessibilityNodeInfo.ACTION_CLICK)
            node = node?.parent
        }
        return false
    }
    private fun capture(name: String) {
        val bitmap = uiAutomation.takeScreenshot() ?: return
        val file = File(targetContext.getExternalFilesDir(null), "phase08b_ump/$name.png").apply { parentFile!!.mkdirs() }
        file.outputStream().use { bitmap.compress(android.graphics.Bitmap.CompressFormat.PNG, 100, it) }; bitmap.recycle()
    }
    override fun onStart() {
        val out = JSONObject().put("scenario", scenario).put("geography", BuildConfig.UMP_DEBUG_GEOGRAPHY)
        val bundle = Bundle()
        try {
            check(BuildConfig.DEBUG && BuildConfig.ADS_TEST_ENABLED)
            check(targetContext.applicationInfo.flags and ApplicationInfo.FLAG_TEST_ONLY != 0)
            val app = targetContext.applicationContext as PendulumApplication
            // Test APK only: change the official update parameters, never SDK results.
            // Hold the app's first refresh until the real debug-geography driver is installed.
            runOnMainSync { app.privacy.settingsSafe(false) }
            if(resetTestConsent) {
                check(geography in listOf("EEA","US","OTHER") && testHash.matches(Regex("[A-Fa-f0-9]{32}")))
                runOnMainSync { com.google.android.ump.UserMessagingPlatform.getConsentInformation(targetContext).reset() }
                out.put("official_qa_consent_reset",true)
            }
            val activity = startActivitySync(Intent(targetContext, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) as MainActivity
            if (geography != "NONE") {
                check(geography in listOf("EEA", "US", "OTHER") && testHash.matches(Regex("[A-Fa-f0-9]{32}")))
                val coordinator = app.privacy.consent
                val field = coordinator.javaClass.getDeclaredField("driver").apply { isAccessible = true }
                val original = field.get(coordinator) as com.kineticmusic.pendulum.privacy.ConsentDriver
                val info = com.google.android.ump.UserMessagingPlatform.getConsentInformation(targetContext)
                val debug = com.google.android.ump.ConsentDebugSettings.Builder(activity)
                    .addTestDeviceHashedId(testHash).setDebugGeography(when(geography) {
                        "EEA" -> com.google.android.ump.ConsentDebugSettings.DebugGeography.DEBUG_GEOGRAPHY_EEA
                        "US" -> com.google.android.ump.ConsentDebugSettings.DebugGeography.DEBUG_GEOGRAPHY_REGULATED_US_STATE
                        else -> com.google.android.ump.ConsentDebugSettings.DebugGeography.DEBUG_GEOGRAPHY_OTHER
                    }).build()
                val params = com.google.android.ump.ConsentRequestParameters.Builder().setConsentDebugSettings(debug).build()
                val driver = object: com.kineticmusic.pendulum.privacy.ConsentDriver {
                    override fun eligible() = original.eligible()
                    override fun privacyRequired() = original.privacyRequired()
                    override fun requiresForm() = original.requiresForm()
                    override fun form(options: Boolean, done: (Boolean)->Unit) = original.form(options, done)
                    override fun update(done: (Boolean)->Unit) = info.requestConsentInfoUpdate(activity, params, { done(true) }, { done(false) })
                }
                runOnMainSync { field.set(coordinator, driver) }
                out.put("geography", geography).put("official_test_device_registered", true)
            }
            var vm: PendulumViewModel? = null
            runOnMainSync { vm = ViewModelProvider(activity)[PendulumViewModel::class.java] }
            val model = checkNotNull(vm)
            await { model.state.value.route != "loading" }
            runOnMainSync { if(model.state.value.route == "onboarding") model.completeOnboarding(); model.navigate("home"); app.privacy.settingsSafe(true) }
            await { app.privacy.consent.state.value.updates > 0 }
            await { app.privacy.umpFormShowCalls > 0 || app.privacy.consent.state.value.stage in listOf(ConsentStage.RECOVERABLE_ERROR, ConsentStage.RESOLVED_CAN_REQUEST_ADS, ConsentStage.RESOLVED_NO_ADS) }
            out.put("initial_stage", app.privacy.consent.state.value.stage.name)
                .put("initial_can_request_ads", app.privacy.consent.state.value.canRequestAds)
                .put("initial_form_calls", app.privacy.umpFormShowCalls)
            if (scenario.startsWith("options") || scenario.startsWith("us")) {
                check(!app.privacy.consent.state.value.formOpen) { "Initial form requires a choice first" }
                if(!scenario.contains("policy")) check(app.privacy.consent.state.value.privacyRequired) { "SDK privacy options not REQUIRED" }
                Thread.sleep(5000) // QA observation on real Home; no product loading delay.
                fun cached(name: String)=app.privacy.ads.javaClass.getDeclaredField(name).apply { isAccessible=true }.get(app.privacy.ads)!=null
                out.put("cached_app_open_before_options",cached("openAd"))
                    .put("cached_interstitial_before_options",cached("interstitial"))
                runOnMainSync { model.navigate("settings") }; Thread.sleep(600)
                var opened = false
                repeat(8) {
                    if (!opened) opened = click(targetContext.getString(R.string.privacy_data))
                    if (!opened) root()?.let(::nodes)?.firstOrNull { it.isScrollable }?.performAction(AccessibilityNodeInfo.ACTION_SCROLL_FORWARD)
                    if (!opened) Thread.sleep(300)
                }
                check(opened) { "Privacy & Data row unavailable" }
                Thread.sleep(500)
                if(scenario.contains("policy")) {
                    var linked = false
                    repeat(8) {
                        if(!linked) linked = click(targetContext.getString(R.string.privacy_policy_pending))
                        if(!linked) root()?.let(::nodes)?.firstOrNull { it.isScrollable }?.performAction(AccessibilityNodeInfo.ACTION_SCROLL_FORWARD)
                        if(!linked) Thread.sleep(300)
                    }
                    check(linked) { "Privacy Policy link unavailable" }
                    await(40) {
                        root()?.let(::nodes)?.any { node ->
                            val text = (node.text?.toString() ?: "") + " " + (node.contentDescription?.toString() ?: "")
                            text.contains("kantinpalapaofficial.blogspot.com", true) || text.contains("Privacy Policy - Pendulum Music", true)
                        } == true
                    }
                    out.put("in_app_policy_link_clicked", true).put("external_policy_browser_observed", true)
                    out.put("result", "PASS_EXECUTED_ASSERTIONS")
                    bundle.putString("ump08b", out.toString())
                    finish(android.app.Activity.RESULT_OK, bundle)
                    return
                }
                var managed = false
                repeat(8) {
                    if (!managed) managed = click(targetContext.getString(R.string.privacy_manage))
                    if (!managed) root()?.let(::nodes)?.firstOrNull { it.isScrollable }?.performAction(AccessibilityNodeInfo.ACTION_SCROLL_FORWARD)
                    if (!managed) Thread.sleep(300)
                }
                check(managed) { "Official privacy entry unavailable" }
                await { app.privacy.consent.state.value.formOpen }
                var cachesCleared=false
                runOnMainSync { cachesCleared=!cached("openAd") && !cached("interstitial") }
                check(cachesCleared) { "Pre-change fullscreen cache survived privacy form" }
                out.put("fullscreen_privacy_cache_cleared",true)
                out.put("settings_privacy_options_opened", true)
            }
            capture("${scenario}_before")
            Thread.sleep(2000) // Observe the fully drawn official WebView; no product delay.
            capture("${scenario}_rendered")
            val requestsBeforeChoice = app.privacy.ads.requestCount
            if (scenario.contains("manage") || scenario.contains("reopen")) {
                // The physical operator observes the real WebView detail screen.
                // Some OEMs do not expose its virtual controls to accessibility.
                await(180) { !app.privacy.consent.state.value.formOpen }
                out.put("manual_options_form_closed", true)
            }
            if (scenario.startsWith("us_optout")) {
                await(180) { !app.privacy.consent.state.value.formOpen }
                val prefs = targetContext.getSharedPreferences("${targetContext.packageName}_preferences", 0)
                val fields = prefs.all.filterKeys { it.startsWith("IABGPP_") && (it.endsWith("_SaleOptOut") || it.endsWith("_SharingOptOut") || it.endsWith("_TargetedAdvertisingOptOut")) }
                out.put("sdk_numeric_optout_fields", JSONObject(fields.mapValues { it.value.toString() }))
                out.put("sdk_optout_signal_observed", fields.values.any { it.toString() == "1" })
            }
            if(scenario.endsWith("_repeat") || scenario.endsWith("_analytics")) {
                val previous=app.privacy.choice.value
                try {
                    if(scenario.endsWith("_analytics")) {
                        runOnMainSync { app.privacy.collection(analytics=true,diagnostics=true) }
                        check(!app.privacy.choice.value.analytics && !app.privacy.choice.value.diagnostics)
                        check(!app.privacy.telemetry.configured)
                        out.put("remote_reporting_removed",true)
                    }
                    check(click(targetContext.getString(R.string.privacy_manage)))
                    await { app.privacy.consent.state.value.formOpen }
                    Thread.sleep(2500);capture("${scenario}_same_process_reopened_rendered")
                    await(180) { !app.privacy.consent.state.value.formOpen }
                    out.put("same_process_official_options_reopened",true)
                } finally {
                    runOnMainSync { app.privacy.collection(analytics=previous.analytics,diagnostics=previous.diagnostics) }
                }
            }
            if (scenario.contains("accept") || scenario.contains("refuse")) {
                check(app.privacy.consent.state.value.formOpen) { "No official form to choose" }
                if (scenario.startsWith("initial")) check(app.privacy.ads.initializeCount == 0 && app.privacy.ads.requestCount == 0) { "Ads before required form choice" }
                val labels = if (scenario.contains("refuse")) arrayOf("Do not consent", "I do not consent", "Don't consent") else arrayOf("Consent", "Accept all", "Accept")
                var selected = false
                repeat(30) { if(!selected) { selected = click(*labels); if(!selected) Thread.sleep(200) } }
                if(!selected) {
                    out.put("choice_accessibility_unavailable",true)
                    await(150) { !app.privacy.consent.state.value.formOpen }
                    out.put("operator_closed_official_form",true)
                }
                await { !app.privacy.consent.state.value.formOpen }
                out.put("official_choice_clicked", if(selected) { if(scenario.contains("refuse")) "REFUSE" else "ACCEPT" } else "OPERATOR_CHOICE_REQUIRES_OBSERVED_EVIDENCE")
                Thread.sleep(3000)
            }
            capture("${scenario}_after")
            val state = app.privacy.consent.state.value
            out.put("stage", state.stage.name).put("can_request_ads", state.canRequestAds)
                .put("privacy_required", state.privacyRequired).put("official_form_show_calls", app.privacy.umpFormShowCalls)
                .put("gma_initializations", app.privacy.ads.initializeCount).put("requests", app.privacy.ads.requestCount)
                .put("serving_mode", app.privacy.ads.servingMode).put("result", "PASS_EXECUTED_ASSERTIONS")
            if (!state.canRequestAds) check(app.privacy.ads.requestCount == requestsBeforeChoice) { "New requests despite ineligible UMP state" }
        } catch(e: Throwable) { out.put("result", "BLOCKED_OR_FAIL").put("error", e.javaClass.simpleName).put("detail", e.message?.take(160)) }
        bundle.putString("ump08b", out.toString())
        finish(if(out.optString("result") == "PASS_EXECUTED_ASSERTIONS") android.app.Activity.RESULT_OK else android.app.Activity.RESULT_CANCELED, bundle)
    }
}
