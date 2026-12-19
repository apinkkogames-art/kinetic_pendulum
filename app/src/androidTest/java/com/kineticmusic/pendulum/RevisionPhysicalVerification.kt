package com.kineticmusic.pendulum

import android.app.Activity
import android.app.Application
import android.app.Instrumentation
import android.app.LocaleManager
import android.content.Intent
import android.content.res.Configuration
import android.os.*
import android.view.KeyEvent
import android.view.accessibility.AccessibilityNodeInfo
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModelProvider
import com.kineticmusic.pendulum.ui.*
import org.json.JSONArray
import org.json.JSONObject
import java.io.File

/** Real app/SDK/camera paths. No fabricated callbacks, work, consent, ad cache or time. */
class RevisionPhysicalVerification: Instrumentation() {
    private var mode="browse"
    @Volatile private var current: MainActivity?=null
    private lateinit var app: PendulumApplication
    private val output by lazy { File(targetContext.getExternalFilesDir(null),"phase08br1").apply { mkdirs() } }
    override fun onCreate(arguments: Bundle?) { super.onCreate(arguments);mode=arguments?.getString("mode") ?: mode;start() }
    private fun await(seconds: Int=40, test: ()->Boolean) {
        val end=SystemClock.elapsedRealtime()+seconds*1000L
        while(!test()) { check(SystemClock.elapsedRealtime()<end) { "Timeout $mode" };Thread.sleep(100) }
    }
    private fun nodes(n: AccessibilityNodeInfo): List<AccessibilityNodeInfo> = buildList { add(n);repeat(n.childCount) { n.getChild(it)?.let { c->addAll(nodes(c)) } } }
    private fun root(): AccessibilityNodeInfo? { uiAutomation.clearCache();return uiAutomation.rootInActiveWindow }
    private fun click(text: String): Boolean {
        var n=root()?.let(::nodes)?.firstOrNull { it.isVisibleToUser && it.isEnabled && (it.text?.toString()==text || it.contentDescription?.toString()==text) }
        repeat(7) { if(n?.isClickable==true) return n!!.performAction(AccessibilityNodeInfo.ACTION_CLICK);n=n?.parent };return false
    }
    private fun scroll(forward: Boolean=true): Boolean = root()?.let(::nodes)?.firstOrNull { it.isScrollable && it.isVisibleToUser }
        ?.performAction(if(forward) AccessibilityNodeInfo.ACTION_SCROLL_FORWARD else AccessibilityNodeInfo.ACTION_SCROLL_BACKWARD) == true
    private fun scrollClick(text: String): Boolean { repeat(18) { if(click(text)) return true;scroll();Thread.sleep(150) };return false }
    private fun capture(name: String) {
        val bitmap=uiAutomation.takeScreenshot() ?: return
        File(output,"$name.png").outputStream().use { bitmap.compress(android.graphics.Bitmap.CompressFormat.PNG,100,it) };bitmap.recycle()
    }
    private fun vm(): PendulumViewModel { var m: PendulumViewModel?=null;runOnMainSync { m=ViewModelProvider(checkNotNull(current))[PendulumViewModel::class.java] };return checkNotNull(m) }
    private fun route(name: String) { val m=vm();runOnMainSync { m.navigate(name) };await { m.state.value.route==name };Thread.sleep(650) }
    private fun back() { uiAutomation.injectInputEvent(KeyEvent(KeyEvent.ACTION_DOWN,KeyEvent.KEYCODE_BACK),true);uiAutomation.injectInputEvent(KeyEvent(KeyEvent.ACTION_UP,KeyEvent.KEYCODE_BACK),true) }
    private fun browse(out: JSONObject) {
        val screens=JSONArray()
        for(name in listOf("home","songs","templates","creations","face","hand")) {
            route(name)
            val first=app.privacy.ads.requestCount
            if(name=="hand") check(scrollClick(current!!.getString(R.string.hand_gallery_open)))
            var attribution=false
            repeat(8) { scroll();Thread.sleep(1200)
                if(root()?.let(::nodes)?.any { it.isVisibleToUser && it.text?.toString()==current!!.getString(R.string.ad_attribution) }==true) {
                    attribution=true;capture("browse_${name}_ad");return@repeat
                }
            }
            if(!attribution) capture("browse_${name}_no_attribution")
            screens.put(JSONObject().put("route",name).put("ad_label_visible",attribution).put("requests_after_scroll",app.privacy.ads.requestCount-first))
            if(name=="hand") back()
        }
        route("home");out.put("screens",screens)
    }
    private fun performance(out: JSONObject) {
        val name=mode.substringAfter("performance_")
        Thread.sleep(4000) // QA waits on the actual Home, not a product loading delay.
        route(name)
        check(scrollClick(current!!.getString(R.string.hand_start_camera)))
        Thread.sleep(5000)
        File(output,"operator_ready_$name.json").writeText(JSONObject().put("route",name).put("ready",true).toString())
        // Operator supplies actual optical input. No camera screenshots are taken.
        Thread.sleep(35_000)
        val before=app.privacy.ads.requestCount
        check(!app.privacy.ads.embeddedAllowed)
        if(!click(current!!.getString(R.string.back))) {
            check(click(current!!.getString(R.string.hand_show_controls)))
            check(click(current!!.getString(R.string.back)))
        }
        Thread.sleep(1500);check(click(current!!.getString(R.string.back)))
        var shown=false
        val end=SystemClock.elapsedRealtime()+70_000
        while(SystemClock.elapsedRealtime()<end && vm().state.value.route!="home") {
            if(app.privacy.ads.fullscreen) { if(!shown) { shown=true;capture("${name}_normal_interstitial") };Thread.sleep(6500);back() }
            Thread.sleep(200)
        }
        out.put("fullscreen_observed",shown).put("final_route",vm().state.value.route).put("camera_request_snapshot",before)
        check(vm().state.value.route=="home")
    }
    private fun recording(out: JSONObject) {
        val name=mode.substringAfterLast('_')
        val share=mode.startsWith("record_share_")
        fun media(): Set<Long> {
            val ids=mutableSetOf<Long>()
            targetContext.contentResolver.query(android.provider.MediaStore.Video.Media.EXTERNAL_CONTENT_URI,
                arrayOf("_id"),"owner_package_name=?",arrayOf(targetContext.packageName),null)?.use { c->while(c.moveToNext()) ids.add(c.getLong(0)) }
            return ids
        }
        val before=media();val created=mutableSetOf<Long>()
        try {
            Thread.sleep(4000);route(name)
            check(scrollClick(current!!.getString(R.string.hand_start_camera)))
            await(30) { click(current!!.getString(R.string.hand_record)) }
            await(30) { root()?.let(::nodes)?.any { it.text?.toString()?.startsWith(current!!.getString(R.string.hand_stop_record))==true }==true }
            File(output,"operator_recording_$name.json").writeText("{\"recording\":true,\"optical_input_required\":true}")
            Thread.sleep(30_000)
            val stop=root()?.let(::nodes)?.firstOrNull { it.text?.toString()?.startsWith(current!!.getString(R.string.hand_stop_record))==true }?.text?.toString()
            check(stop!=null && click(stop));check(!app.privacy.ads.embeddedAllowed)
            var shown=false
            await(150) {
                if(app.privacy.ads.fullscreen && !shown) {
                    shown=true;capture("${name}_verified_before_destination_interstitial")
                    check(media()==before) { "Recording was published before destination choice" }
                }
                !app.privacy.ads.fullscreen && root()?.let(::nodes)?.any {
                    it.isVisibleToUser && it.text?.toString()==current!!.getString(R.string.hand_save_gallery)
                }==true
            }
            val atDestination=app.privacy.ads.impressionCount
            out.put("fullscreen_before_destination",shown).put("destination_impressions",atDestination)
            capture("${name}_save_or_share_destination")
            if(share) {
                val directory=File(targetContext.cacheDir,"recording_share")
                val old=directory.listFiles()?.toSet() ?: emptySet()
                check(click(current!!.getString(R.string.hand_share)))
                await { directory.listFiles()?.any { it !in old && it.extension=="mp4" }==true }
                val fresh=directory.listFiles()!!.filter { it !in old && it.extension=="mp4" }
                check(fresh.size==1)
                val extractor=android.media.MediaExtractor();extractor.setDataSource(fresh.single().absolutePath)
                val tracks=(0 until extractor.trackCount).map { extractor.getTrackFormat(it).getString(android.media.MediaFormat.KEY_MIME) ?: "" };extractor.release()
                check(tracks.any { it.startsWith("video/") } && tracks.any { it.startsWith("audio/") })
                var outsideRejected=false
                try { androidx.core.content.FileProvider.getUriForFile(targetContext,targetContext.packageName+".recordings",File(targetContext.cacheDir,"outside_recording_share.mp4")) }
                catch(_: IllegalArgumentException) { outsideRejected=true }
                check(outsideRejected)
                await { root()?.packageName?.toString() in listOf("android","com.android.intentresolver","com.android.systemui") }
                out.put("system_share_chooser_observed",true).put("share_tracks",JSONArray(tracks)).put("provider_outside_path_rejected",true)
                Thread.sleep(2000)
                val command=uiAutomation.executeShellCommand("input keyevent 4")
                android.os.ParcelFileDescriptor.AutoCloseInputStream(command).use { it.readBytes() }
                await { root()?.packageName?.toString()==targetContext.packageName }
                check(media()==before) { "Share unexpectedly saved to Gallery" }
                check(app.privacy.ads.impressionCount==atDestination)
                check(click(current!!.getString(R.string.back)));Thread.sleep(900)
                check(click(current!!.getString(R.string.back)));Thread.sleep(900)
                fresh.forEach { it.delete() }
                out.put("share_without_gallery",true).put("no_repeat_ad_after_share",true).put("qa_share_cache_removed",true)
                return
            }
            check(click(current!!.getString(R.string.hand_save_gallery)))
            await(120) {
                check(!app.privacy.ads.fullscreen && app.privacy.ads.impressionCount==atDestination) { "Second ad after Save choice" }
                created.addAll(media()-before)
                created.isNotEmpty() && !app.privacy.ads.fullscreen
            }
            check(created.size==1)
            val uri=android.content.ContentUris.withAppendedId(android.provider.MediaStore.Video.Media.EXTERNAL_CONTENT_URI,created.single())
            val extractor=android.media.MediaExtractor();extractor.setDataSource(targetContext,uri,null)
            val formats=(0 until extractor.trackCount).map { extractor.getTrackFormat(it).getString(android.media.MediaFormat.KEY_MIME) ?: "" }
            extractor.release();check(formats.any { it.startsWith("video/") } && formats.any { it.startsWith("audio/") })
            out.put("verified_tracks",JSONArray(formats)).put("published_outputs",created.size).put("fullscreen_observed",shown)
            val impressions=app.privacy.ads.impressionCount
            check(click(current!!.getString(R.string.back)));Thread.sleep(1000)
            check(click(current!!.getString(R.string.back)));Thread.sleep(1000)
            check(app.privacy.ads.impressionCount==impressions && !app.privacy.ads.fullscreen)
            out.put("subsequent_back_no_duplicate",true)
        } finally {
            // Only exact newly created IDs from this bounded action, never arbitrary owner entries.
            if(created.size==1) targetContext.contentResolver.delete(android.content.ContentUris.withAppendedId(
                android.provider.MediaStore.Video.Media.EXTERNAL_CONTENT_URI,created.single()),null,null)
            out.put("known_qa_outputs_removed",created.size==1)
        }
    }
    private fun locales(out: JSONObject) {
        val localeManager=targetContext.getSystemService(LocaleManager::class.java)
        val original=localeManager.applicationLocales
        val rows=JSONArray()
        try {
            for(tag in listOf("en","de-DE","fr-FR","es-ES","pt-BR","ja-JP","ko-KR","zh-Hant")) {
                val old=current
                runOnMainSync { localeManager.applicationLocales=LocaleList.forLanguageTags(tag) }
                await(30) { current!=null && current!==old && !current!!.isDestroyed || current?.resources?.configuration?.locales?.get(0)?.toLanguageTag()==tag }
                Thread.sleep(1000)
                for(name in listOf("home","songs","hand","face","settings","composer")) {
                    val m=vm()
                    if(name=="composer") { runOnMainSync { m.openNew() };Thread.sleep(700) } else route(name)
                    capture("locale_${tag}_$name")
                    if(name=="settings") {
                        check(scrollClick(current!!.getString(R.string.privacy_data)))
                        capture("locale_${tag}_privacy");repeat(3) { scroll();Thread.sleep(120) };capture("locale_${tag}_privacy_bottom")
                    }
                    rows.put(JSONObject().put("locale",tag).put("route",name).put("resource_locale",current!!.resources.configuration.locales[0].toLanguageTag()))
                }
                val m=vm();runOnMainSync { m.exports.open("08BR1_Locale_QA",m.state.value.composition) };Thread.sleep(600)
                capture("locale_${tag}_export_options");runOnMainSync { m.exports.dismiss() }
            }
        } finally { runOnMainSync { localeManager.applicationLocales=original };Thread.sleep(1200) }
        out.put("screens",rows).put("original_app_locale_restored",true)
    }
    private fun layouts(out: JSONObject) {
        val cases=JSONArray()
        for(width in listOf(360,393)) for(font in listOf(1f,1.3f)) {
            val activity=checkNotNull(current);val m=vm()
            val configuration=Configuration(activity.resources.configuration).apply { screenWidthDp=width;fontScale=font }
            val density=activity.resources.displayMetrics.density
            runOnMainSync { activity.setContent {
                CompositionLocalProvider(LocalConfiguration provides configuration, LocalDensity provides Density(density,font)) {
                    Box(Modifier.width(width.dp).fillMaxHeight()) { PendulumApp(m) {} }
                }
            } }
            for(name in listOf("home","settings","songs","hand","face","composer")) {
                if(name=="composer") { runOnMainSync { m.openNew() };Thread.sleep(700) } else route(name)
                capture("layout_${width}_${font}_$name")
                if(name=="home") { repeat(6) { scroll();Thread.sleep(200) };Thread.sleep(2500);capture("layout_${width}_${font}_home_footer") }
                if(name=="settings") { check(scrollClick(activity.getString(R.string.privacy_data)));capture("layout_${width}_${font}_privacy") }
            }
            cases.put(JSONObject().put("width_dp",width).put("font_scale",font).put("method","test-only Compose constraints on physical device; no global device setting changes"))
        }
        out.put("layouts",cases)
    }
    private fun navigation(out: JSONObject) {
        fun gfx(command: String, file: String) {
            val descriptor=uiAutomation.executeShellCommand("dumpsys gfxinfo ${targetContext.packageName} $command")
            File(output,file).writeBytes(android.os.ParcelFileDescriptor.AutoCloseInputStream(descriptor).use { it.readBytes() })
        }
        gfx("reset","gfx_reset.txt")
        val rows=JSONArray()
        for(name in listOf("songs","settings","hand","face","templates","creations")) {
            route("home");route(name);capture("nav_$name");route("home")
            check(!vm().engine.playing)
            rows.put(JSONObject().put("route",name).put("home_return",true))
        }
        val m=vm();runOnMainSync { m.openNew() };Thread.sleep(700);runOnMainSync { m.leaveEditor() };Thread.sleep(700)
        out.put("navigation",rows)
        gfx("framestats","gfx_navigation.txt")
    }
    private fun appOpen(out: JSONObject) {
        fun cache()=app.privacy.ads.javaClass.getDeclaredField("openAd").apply { isAccessible=true }.get(app.privacy.ads)!=null
        await(35) { cache() }
        val original=checkNotNull(current)
        val before=app.privacy.ads.impressionCount
        out.put("real_sdk_cache_ready",true)
        runOnMainSync { original.finish() }
        await { original.isDestroyed }
        startActivitySync(Intent(targetContext,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
        var observed=false
        await(120) {
            if(app.privacy.ads.fullscreen && !observed) { observed=true;capture("app_open_real_startup") }
            observed && !app.privacy.ads.fullscreen && vm().state.value.route=="home"
        }
        check(app.privacy.ads.impressionCount>before)
        out.put("genuine_new_activity_startup",true).put("app_open_observed",observed)
            .put("sdk_impressions",app.privacy.ads.impressionCount-before).put("destination","home")
            .put("method","real retained-process task relaunch; no synthetic cache, clock, eligibility or loading state")
        capture("home_without_banner_after_app_open")
    }
    private fun catalogBoundaries(out: JSONObject) {
        route("face")
        check(scrollClick(current!!.getString(R.string.face_my_recordings)))
        Thread.sleep(1000)
        val empty=root()?.let(::nodes)?.any { it.text?.toString()==current!!.getString(R.string.hand_gallery_empty) }==true
        capture("face_recordings_actual_library")
        out.put("face_library_empty",empty).put("face_library_fullscreen",app.privacy.ads.fullscreen)
        check(!app.privacy.ads.fullscreen)
        route("songs");val m=vm();val song=com.kineticmusic.pendulum.music.SongCatalog.entries.first()
        runOnMainSync { m.previewSong(song) };await { m.engine.playing };Thread.sleep(6500)
        runOnMainSync { m.previewSong(song) };await { !m.engine.playing };Thread.sleep(500)
        val before=app.privacy.ads.impressionCount
        runOnMainSync { m.navigate("home") }
        await(120) { m.state.value.route=="home" && !app.privacy.ads.fullscreen }
        out.put("real_song_preview_seconds",6.5).put("natural_home_boundary",true)
            .put("song_boundary_sdk_impressions",app.privacy.ads.impressionCount-before)
    }
    override fun onStart() {
        val result=JSONObject().put("mode",mode);val bundle=Bundle()
        val callbacks=object: Application.ActivityLifecycleCallbacks {
            override fun onActivityResumed(activity: Activity) { if(activity is MainActivity) current=activity }
            override fun onActivityCreated(a: Activity,b: Bundle?) {}
            override fun onActivityStarted(a: Activity) {}
            override fun onActivityPaused(a: Activity) {}
            override fun onActivityStopped(a: Activity) {}
            override fun onActivitySaveInstanceState(a: Activity,b: Bundle) {}
            override fun onActivityDestroyed(a: Activity) {}
        }
        try {
            check(BuildConfig.DEBUG && BuildConfig.ADS_TEST_ENABLED && targetContext.packageName=="com.arkhdev.kineticpendulum")
            app=targetContext.applicationContext as PendulumApplication
            app.registerActivityLifecycleCallbacks(callbacks)
            startActivitySync(Intent(targetContext,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            await { current!=null };await { vm().state.value.route!="loading" }
            val initialModel=vm();if(initialModel.state.value.route=="onboarding") runOnMainSync { initialModel.completeOnboarding() }
            route("home")
            await { app.privacy.consent.state.value.updates>0 && !app.privacy.consent.state.value.formOpen }
            when { mode=="catalog" -> catalogBoundaries(result);mode=="appopen" -> appOpen(result);mode=="browse" -> browse(result);mode=="locales" -> locales(result);mode=="layouts" -> layouts(result)
                mode.startsWith("performance_") -> performance(result);mode.startsWith("record_") -> recording(result);else -> navigation(result) }
            result.put("result","PASS_EXECUTED_ASSERTIONS_OWNER_PENDING")
        } catch(e: Throwable) { result.put("result","FAIL").put("error",e.javaClass.simpleName).put("detail",e.message?.take(180)) }
        finally { if(::app.isInitialized) app.unregisterActivityLifecycleCallbacks(callbacks) }
        File(output,"${mode}_result.json").writeText(result.toString(2));bundle.putString("08br1",result.toString())
        finish(if(result.optString("result").startsWith("PASS")) Activity.RESULT_OK else Activity.RESULT_CANCELED,bundle)
    }
}
