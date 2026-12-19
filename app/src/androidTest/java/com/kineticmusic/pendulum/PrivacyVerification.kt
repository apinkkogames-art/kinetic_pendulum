package com.kineticmusic.pendulum

import android.app.Instrumentation
import android.content.Intent
import android.database.sqlite.SQLiteDatabase
import android.os.Bundle
import android.view.accessibility.AccessibilityNodeInfo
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
import java.security.MessageDigest

/** Read-only data inventory, real SDK/manifest and native privacy UI. No owner writes,
 * reset, system-setting changes, forced crash, UMP geography override or telemetry opt-in. */
class PrivacyVerification : Instrumentation() {
    private var mode = "verify"
    override fun onCreate(arguments: Bundle?) { super.onCreate(arguments); mode=arguments?.getString("mode") ?: mode; start() }
    private fun digest(files: List<File>): String {
        val md=MessageDigest.getInstance("SHA-256")
        files.sortedBy { it.relativeTo(targetContext.dataDir).path }.forEach { file ->
            md.update(file.relativeTo(targetContext.dataDir).path.toByteArray()); md.update(file.readBytes())
        }
        return md.digest().joinToString("") { "%02x".format(it) }
    }
    private fun inventory(): JSONObject {
        val root=targetContext.dataDir
        val protected= listOf(File(root,"files"),File(root,"shared_prefs"))
            .flatMap { dir -> if(dir.exists()) dir.walkTopDown().filter { it.isFile }.toList() else emptyList() }
            .filterNot { it.name.startsWith("com.google") || it.name.startsWith("Firebase") || it.name.startsWith("firebase") }
        val db=targetContext.getDatabasePath("creations.db")
        val rowDigest=MessageDigest.getInstance("SHA-256")
        val count=if(db.exists()) SQLiteDatabase.openDatabase(db.path,null,SQLiteDatabase.OPEN_READONLY).use {
            it.rawQuery("SELECT count(*) FROM creations",null).use { c -> c.moveToFirst(); c.getInt(0) }
        } else 0
        if(db.exists()) SQLiteDatabase.openDatabase(db.path,null,SQLiteDatabase.OPEN_READONLY).use { database ->
            database.rawQuery("SELECT * FROM creations ORDER BY id",null).use { cursor ->
                while(cursor.moveToNext()) for(column in 0 until cursor.columnCount) {
                    rowDigest.update((cursor.getString(column) ?: "").toByteArray()); rowDigest.update(0)
                }
            }
        }
        return JSONObject().put("creation_count",count).put("protected_private_files",protected.size)
            .put("creation_rows_sha256",rowDigest.digest().joinToString("") { "%02x".format(it) })
            .put("protected_files_sha256",digest(protected))
            .put("opaque_file_digests",JSONArray().apply { protected.forEach { file ->
                val identity=MessageDigest.getInstance("SHA-256").digest(file.relativeTo(root).path.toByteArray()).joinToString("") { "%02x".format(it) }
                val content=MessageDigest.getInstance("SHA-256").digest(file.readBytes()).joinToString("") { "%02x".format(it) }
                put(JSONObject().put("identity",identity).put("sha256",content))
            } })
    }
    private fun await(label: String, condition: ()->Boolean) {
        val until=System.nanoTime()+20_000_000_000
        while(!condition()) { check(System.nanoTime()<until) { "timeout: $label" }; Thread.sleep(50) }
    }
    private fun nodes(n: AccessibilityNodeInfo): List<AccessibilityNodeInfo> {
        val all=mutableListOf(n); for(i in 0 until n.childCount) n.getChild(i)?.let { all+=nodes(it) }; return all
    }
    private fun root(): AccessibilityNodeInfo? { if(android.os.Build.VERSION.SDK_INT>=33) uiAutomation.clearCache(); return uiAutomation.rootInActiveWindow }
    override fun onStart() {
        val result=Bundle(); val out=JSONObject()
        try {
            out.put("inventory",inventory()).put("mode",mode)
            if(mode!="inventory") {
                val activity=startActivitySync(Intent(targetContext,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) as MainActivity
                val app=activity.application as PendulumApplication
                var vm: PendulumViewModel?=null
                runOnMainSync { vm=ViewModelProvider(activity)[PendulumViewModel::class.java] }
                val model=checkNotNull(vm)
                await("startup") { model.state.value.route!="loading" }
                @Suppress("DEPRECATION")
                val metadata=targetContext.packageManager.getApplicationInfo(targetContext.packageName,android.content.pm.PackageManager.GET_META_DATA).metaData
                check(metadata.getString("com.google.android.gms.ads.APPLICATION_ID")==BuildConfig.ADMOB_APP_ID) { "AdMob manifest alignment" }
                check(metadata.keySet().none { it.startsWith("firebase_") || it.startsWith("google_analytics_") })
                check(!app.privacy.telemetry.configured)
                check(!app.privacy.telemetry.choice.analytics && !app.privacy.telemetry.choice.diagnostics) { "Runtime default denied" }
                val cases=JSONArray()
                for(width in listOf(360,393)) for(scale in listOf(1f,1.3f)) {
                    runOnMainSync {
                        model.navigate("settings")
                        val config=android.content.res.Configuration(activity.resources.configuration).apply { screenWidthDp=width; fontScale=scale }
                        val density=activity.resources.displayMetrics.widthPixels.toFloat()/width
                        activity.setContent {
                            CompositionLocalProvider(LocalConfiguration provides config, LocalDensity provides Density(density,scale)) { PendulumApp(model) {} }
                        }
                    }
                    Thread.sleep(500)
                    // Scroll the actual Settings page until the Privacy & Data row is exposed.
                    var clicked=false
                    repeat(6) {
                        val root=root()
                        val row=root?.let(::nodes)?.firstOrNull { it.text?.toString()==targetContext.getString(R.string.privacy_data) }
                        if(row!=null && !clicked) {
                            var target=row
                            while(target!=null && !target.isClickable) target=target.parent
                            clicked=target?.performAction(AccessibilityNodeInfo.ACTION_CLICK)==true
                        }
                        if(!clicked) root?.let(::nodes)?.firstOrNull { it.isScrollable }?.performAction(AccessibilityNodeInfo.ACTION_SCROLL_FORWARD)
                        Thread.sleep(160)
                    }
                    check(clicked) { "Privacy row unavailable $width/$scale" }
                    Thread.sleep(300)
                    var visible=root()?.let(::nodes) ?: emptyList()
                    repeat(4) {
                        if(visible.none { it.text?.toString()==targetContext.getString(R.string.privacy_google) }) {
                            visible.firstOrNull { it.isScrollable }?.performAction(AccessibilityNodeInfo.ACTION_SCROLL_FORWARD)
                            Thread.sleep(160); visible=root()?.let(::nodes) ?: emptyList()
                        }
                    }
                    val screenshot=uiAutomation.takeScreenshot()
                    File(targetContext.cacheDir,"privacy_${width}_${scale}.png").outputStream().use { screenshot.compress(android.graphics.Bitmap.CompressFormat.PNG,100,it) }; screenshot.recycle()
                    check(visible.any { it.text?.toString()==targetContext.getString(R.string.privacy_google) }) { "Advertising privacy copy $width/$scale" }
                    check(visible.none { it.className?.toString()?.contains("AdView")==true }) { "Ad container present" }
                    cases.put(JSONObject().put("width_dp",width).put("font_scale",scale).put("privacy_row_click",true).put("ad_privacy_copy",true))
                    runOnMainSync { activity.onBackPressedDispatcher.onBackPressed() }
                }
                val before=app.privacy.consent.state.value.updates
                runOnMainSync { app.privacy.consent.start(); app.privacy.consent.start() }
                check(app.privacy.consent.state.value.updates==before)
                out.put("ui_cases",cases).put("reporting_status",app.privacy.status.value)
                    .put("ump_stage",app.privacy.consent.state.value.stage.name)
                    .put("ump_updates",before).put("ump_form_checks",app.privacy.consent.state.value.forms)
                    .put("ump_status_code",app.privacy.umpStatusCode).put("ump_form_show_calls",app.privacy.umpFormShowCalls)
                    .put("can_request_ads",app.privacy.consent.state.value.canRequestAds)
                    .put("ads_state",app.privacy.adsState.name)
                runOnMainSync { model.navigate("home"); activity.finish() }
                out.put("inventory_after",inventory())
            }
            out.put("result","PASS"); result.putString("privacy_result",out.toString()); finish(android.app.Activity.RESULT_OK,result)
        } catch(e: Throwable) {
            out.put("result","FAIL").put("failure_type",e.javaClass.simpleName).put("detail",e.message?.take(200))
            result.putString("privacy_result",out.toString()); finish(android.app.Activity.RESULT_CANCELED,result)
        }
    }
}
