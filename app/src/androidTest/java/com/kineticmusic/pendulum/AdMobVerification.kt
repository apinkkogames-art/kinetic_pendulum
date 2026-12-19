package com.kineticmusic.pendulum

import android.app.Instrumentation
import android.content.Intent
import android.content.pm.ApplicationInfo
import android.os.Bundle
import androidx.activity.compose.setContent
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.unit.Density
import androidx.lifecycle.ViewModelProvider
import com.kineticmusic.pendulum.ui.PendulumApp
import com.kineticmusic.pendulum.ui.PendulumViewModel
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.FileOutputStream

/** Real UMP/SDK and real UI only. No fake consent, creative, impressions or resets. */
class AdMobVerification: Instrumentation() {
    private var mode = "all"
    override fun onCreate(arguments: Bundle?) { super.onCreate(arguments); mode = arguments?.getString("mode") ?: mode; start() }
    private fun await(seconds: Int = 25, condition: ()->Boolean) {
        val until = System.nanoTime() + seconds * 1_000_000_000L
        while (!condition()) { check(System.nanoTime() < until) { "Timed out" }; Thread.sleep(100) }
    }
    override fun onStart() {
        val out = JSONObject(); val result = Bundle()
        try {
            check(BuildConfig.DEBUG && BuildConfig.ADS_TEST_ENABLED && BuildConfig.BUILD_TYPE in listOf("debug", "firebaseQa"))
            check(targetContext.packageName == "com.arkhdev.kineticpendulum")
            check(targetContext.applicationInfo.flags and ApplicationInfo.FLAG_TEST_ONLY != 0)
            val activity = startActivitySync(Intent(targetContext, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) as MainActivity
            val app = activity.application as PendulumApplication
            var model: PendulumViewModel? = null
            runOnMainSync { model = ViewModelProvider(activity)[PendulumViewModel::class.java] }
            val vm = checkNotNull(model)
            await { vm.state.value.route != "loading" }
            runOnMainSync { if (vm.state.value.route == "onboarding") vm.completeOnboarding(); vm.navigate("home") }
            @Suppress("DEPRECATION") val metadata = targetContext.packageManager.getApplicationInfo(targetContext.packageName, android.content.pm.PackageManager.GET_META_DATA).metaData
            check(metadata.getString("com.google.android.gms.ads.APPLICATION_ID") == BuildConfig.ADMOB_APP_ID)
            out.put("app_id_manifest_initialization_match", true).put("demo_app_id", BuildConfig.ADMOB_DEMO_ONLY)
            await { app.privacy.consent.state.value.updates > 0 }
            Thread.sleep(17_000) // Bound real UMP network/update timeout; never an app UI delay.
            val consent = app.privacy.consent.state.value
            out.put("consent_stage", consent.stage.name).put("sdk_can_request_ads", consent.canRequestAds)
                .put("actual_ump_form_show_calls", app.privacy.umpFormShowCalls).put("privacy_required", consent.privacyRequired)
                .put("gma_initialize_count", app.privacy.ads.initializeCount).put("explicit_requests", app.privacy.ads.requestCount)
                .put("serving_mode", app.privacy.ads.servingMode).put("audience_configuration", BuildConfig.ADS_AUDIENCE)
            if (!consent.canRequestAds || !app.privacy.ads.configured) {
                check(app.privacy.ads.initializeCount == 0 && app.privacy.ads.requestCount == 0)
                out.put("ineligible_or_unconfigured_zero_requests", "PASS")
            }
            out.put("real_owner_message", if(app.privacy.umpFormShowCalls > 0) "OBSERVED_OWNER_CHOICE_PENDING" else "BLOCKED_NOT_DEMONSTRATED")
            val cases = JSONArray()
            val dir = File(targetContext.getExternalFilesDir(null), "phase08b_ui").apply { mkdirs() }
            for (route in if(mode == "audio") emptyList() else listOf("home", "songs", "face", "hand")) for (width in listOf(360, 393)) for (scale in listOf(1f, 1.3f)) {
                runOnMainSync {
                    vm.navigate(route)
                    val config = android.content.res.Configuration(activity.resources.configuration).apply { screenWidthDp = width; fontScale = scale }
                    val density = activity.resources.displayMetrics.widthPixels.toFloat() / width
                    activity.setContent {
                        CompositionLocalProvider(LocalConfiguration provides config, LocalDensity provides Density(density, scale)) { PendulumApp(vm) {} }
                    }
                }
                Thread.sleep(700)
                check(vm.state.value.route == route)
                val bitmap = checkNotNull(uiAutomation.takeScreenshot())
                val name = "${route}_${width}_${(scale * 10).toInt()}.png"
                FileOutputStream(File(dir, name)).use { bitmap.compress(android.graphics.Bitmap.CompressFormat.PNG, 100, it) }
                bitmap.recycle()
                cases.put(JSONObject().put("route", route).put("width_dp", width).put("font_scale", scale).put("capture", name))
            }
            runOnMainSync { vm.openNew() }; Thread.sleep(800)
            check(!app.privacy.ads.embeddedAllowed)
            runOnMainSync { vm.engine.play() }
            await { vm.engine.playing }
            Thread.sleep(2000)
            out.put("composer_ad_suppression", !app.privacy.ads.embeddedAllowed)
            runOnMainSync { vm.engine.pause() }
            await { !vm.engine.playing }
            check(JSONObject(vm.engine.diagnosticsJson()).optLong("blocks") > 0) { "No real audio blocks" }
            out.put("audio", JSONObject(vm.engine.diagnosticsJson()))
            runOnMainSync { vm.engine.pause(); vm.navigate("home") }
            out.put("layout_cases_executed", cases).put("native_creative_rendered", "NOT_PROVEN")
                .put("banner_creative_rendered", "NOT_PROVEN").put("owner_uat", "PENDING").put("result", "PASS")
            runOnMainSync { activity.finish() }
        } catch (e: Throwable) { out.put("result", "FAIL").put("error", e.javaClass.simpleName).put("detail", e.message?.take(180)) }
        result.putString("ads08b", out.toString())
        finish(if (out.optString("result") == "PASS") android.app.Activity.RESULT_OK else android.app.Activity.RESULT_CANCELED, result)
    }
}
