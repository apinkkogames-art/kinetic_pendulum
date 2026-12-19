package com.kineticmusic.pendulum

import android.app.Instrumentation
import android.content.Intent
import android.content.res.Configuration
import android.graphics.Rect
import android.opengl.GLSurfaceView
import android.os.Bundle
import android.view.Choreographer
import android.view.View
import android.view.ViewGroup
import android.view.accessibility.AccessibilityNodeInfo
import androidx.activity.compose.setContent
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.key
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.unit.Density
import androidx.lifecycle.ViewModelProvider
import com.kineticmusic.pendulum.gl.PendulumSurface
import com.kineticmusic.pendulum.music.*
import com.kineticmusic.pendulum.ui.PendulumApp
import com.kineticmusic.pendulum.ui.PendulumViewModel
import com.kineticmusic.pendulum.visual.AnimationFrameRate
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.runBlocking
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.security.MessageDigest
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit
import javax.microedition.khronos.egl.EGLConfig
import javax.microedition.khronos.opengles.GL10
import kotlin.math.ceil

/** Native production view/AudioTrack plus test-only bounded timing and accessibility probes.
 * No owner record writes, global display/power/volume changes, or fake presentation FPS.
 */
class AdaptiveFpsVerification: Instrumentation() {
    private var mode="performance"
    private var seconds=8L
    private var label="post"
    private var layered=false
    private var scoreStress=false
    private var onlyPattern: String?=null
    private var onlySelection: String?=null
    private lateinit var activity: MainActivity
    private lateinit var vm: PendulumViewModel
    private val app get()=targetContext.applicationContext as PendulumApplication
    override fun onCreate(arguments: Bundle?) {
        super.onCreate(arguments)
        mode=arguments?.getString("mode") ?: mode
        seconds=arguments?.getString("seconds")?.toLong() ?: seconds
        label=arguments?.getString("label") ?: label
        layered=arguments?.getString("layered")=="true"
        scoreStress=arguments?.getString("score")=="true"
        onlyPattern=arguments?.getString("pattern")
        onlySelection=arguments?.getString("selection")
        start()
    }
    private fun await(condition: ()->Boolean) {
        val deadline=System.nanoTime()+25_000_000_000
        while(!condition()) { check(System.nanoTime()<deadline) { "Timed out: $mode" };Thread.sleep(20) }
    }
    private fun surface(v: View): PendulumSurface? {
        if(v is PendulumSurface) return v
        if(v is ViewGroup) for(i in 0 until v.childCount) surface(v.getChildAt(i))?.let { return it }
        return null
    }
    private fun view(): PendulumSurface {
        var found: PendulumSurface?=null
        await { runOnMainSync { found=surface(activity.window.decorView) };found!=null }
        return checkNotNull(found)
    }
    private fun setMode(value: AnimationFrameRate) {
        runOnMainSync { vm.animationFrameRate(value) }
        await { vm.animationFrameRate.value==value }
    }
    private fun root(): AccessibilityNodeInfo {
        if(android.os.Build.VERSION.SDK_INT>=33) uiAutomation.clearCache()
        var node: AccessibilityNodeInfo?=null
        await { node=uiAutomation.rootInActiveWindow;node?.refresh()==true }
        return checkNotNull(node)
    }
    private fun nodes(node: AccessibilityNodeInfo): List<AccessibilityNodeInfo> {
        val result=mutableListOf(node)
        for(i in 0 until node.childCount) node.getChild(i)?.let { result+=nodes(it) }
        return result
    }
    private fun find(text: String)=nodes(root()).firstOrNull { it.text?.toString()==text || it.contentDescription?.toString()==text }
    @Suppress("DEPRECATION")
    private fun click(text: String) {
        var clicked=false
        try { await {
            var node=find(text)
            while(node!=null && !node.isClickable && !(node.isCheckable && node.isChecked)) node=node.parent
            clicked=node?.let { (it.isCheckable && it.isChecked) || it.performAction(AccessibilityNodeInfo.ACTION_CLICK) }==true
            clicked
        } } catch(e: Throwable) {
            val dump=nodes(root()).joinToString("\n") { n ->
                val rect=Rect();n.getBoundsInScreen(rect)
                "text=${n.text} desc=${n.contentDescription} clickable=${n.isClickable} checked=${n.isChecked} selected=${n.isSelected} bounds=$rect"
            }
            File(targetContext.filesDir,"03b_r3_qa/click_failure.txt").also { it.parentFile!!.mkdirs();it.writeText("Wanted: $text\n$dump") }
            throw e
        }
        check(clicked)
    }
    private class Frames(private val delegate: GLSurfaceView.Renderer): GLSurfaceView.Renderer {
        val starts=LongArray(8192);val work=LongArray(8192)
        @Volatile var count=0
        @Volatile var enabled=false
        @Volatile var stallMillis=0L
        override fun onSurfaceCreated(gl: GL10?,config: EGLConfig?)=delegate.onSurfaceCreated(gl,config)
        override fun onSurfaceChanged(gl: GL10?,w: Int,h: Int)=delegate.onSurfaceChanged(gl,w,h)
        override fun onDrawFrame(gl: GL10?) {
            val begin=System.nanoTime();delegate.onDrawFrame(gl)
            if(stallMillis>0) Thread.sleep(stallMillis) // Synthetic test pressure only, never product pacing.
            if(enabled && count<starts.size) { val i=count;starts[i]=begin;work[i]=System.nanoTime()-begin;count=i+1 }
        }
    }
    private fun observe(view: PendulumSurface): Frames {
        val latch=CountDownLatch(1);var frames: Frames?=null
        view.queueEvent {
            val field=GLSurfaceView::class.java.getDeclaredField("mRenderer").apply { isAccessible=true }
            frames=Frames(field.get(view) as GLSurfaceView.Renderer);field.set(view,frames);latch.countDown()
        }
        check(latch.await(10,TimeUnit.SECONDS));return checkNotNull(frames)
    }
    private fun stats(values: List<Double>,target: Double): JSONObject {
        val sorted=values.sorted()
        fun p(q: Double)=if(sorted.isEmpty()) JSONObject.NULL else sorted[(ceil(q*sorted.size).toInt()-1).coerceAtLeast(0)]
        return JSONObject().put("n",values.size).put("p50Ms",p(.5)).put("p95Ms",p(.95)).put("p99Ms",p(.99))
            .put("maxMs",sorted.lastOrNull() ?: JSONObject.NULL)
            .put("longGapsOver1_5Periods",values.count { it>1500/target })
            .put("jitterP95AbsMs",values.map { kotlin.math.abs(it-1000/target) }.sorted().let {
                if(it.isEmpty()) JSONObject.NULL else it[(ceil(it.size*.95).toInt()-1).coerceAtLeast(0)] })
    }
    override fun onStart() {
        val result=JSONObject().put("mode",mode).put("label",label)
        var original: AnimationFrameRate?=null
        try {
            if(mode=="pcm") pcm(result)
            else {
                original=runBlocking { app.preferences.animationFrameRate.first() }
                activity=startActivitySync(Intent(targetContext,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) as MainActivity
                runOnMainSync { vm=ViewModelProvider(activity)[PendulumViewModel::class.java] }
                result.put("displayHz",activity.display?.mode?.refreshRate).put("applicationRefreshHz",activity.display?.refreshRate)
                    .put("supportedModes",JSONArray(activity.display?.supportedModes?.map { it.refreshRate } ?: emptyList<Float>()))
                when(mode) {
                    "performance" -> performance(result)
                    "smoke" -> smoke(result)
                    "layout" -> layout(result)
                    "mixer_layout" -> mixerLayout(result)
                    "profile" -> profile(result)
                    "fallback" -> fallback(result)
                    "catalog_live" -> catalogLive(result)
                    "persist_write" -> { setMode(AnimationFrameRate.FPS_30);result.put("selected",vm.animationFrameRate.value.name) }
                    "persist_read" -> {
                        await { vm.animationFrameRate.value==AnimationFrameRate.FPS_30 }
                        check(runBlocking { app.preferences.animationFrameRate.first() }==AnimationFrameRate.FPS_30)
                        result.put("selectedAfterProcessRestart",vm.animationFrameRate.value.name)
                        setMode(AnimationFrameRate.AUTO)
                    }
                    "gl" -> result.put("catalog",GlCatalogCheck.run())
                    else -> error("Unknown verification mode")
                }
            }
            result.put("status","PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING")
        } catch(e: Throwable) { result.put("status","FAIL").put("error",android.util.Log.getStackTraceString(e)) }
        finally {
            if(::vm.isInitialized) { vm.engine.pause();await { !vm.engine.playing } }
            if(mode !in listOf("persist_write","persist_read") && original!=null)
                runBlocking { app.preferences.setAnimationFrameRate(original) }
            File(targetContext.filesDir,"03b_r3_qa/${label}_$mode.json").also { it.parentFile!!.mkdirs();it.writeText(result.toString(2)) }
        }
        finish(if(result.optString("status")=="FAIL") 1 else 0,Bundle().apply { putString("stream",result.toString()) })
    }
    private fun performance(out: JSONObject) {
        val rows=JSONArray();out.put("cases",rows)
        val mixer=if(layered) LayerMixer(MixerMode.LAYERED,InstrumentLayer(Timbre.PIANO),InstrumentLayer(Timbre.FLUTE),InstrumentLayer(Timbre.WARM_GLASS)) else null
        val authored=SongCatalog.entries.first().score
        val dense=if(scoreStress) SongArrangement(authored.songId,1,authored.meter,authored.sourceRoot,authored.sourceScale,
            authored.totalTicks,authored.sections,(0 until authored.totalTicks step 960).flatMap { tick ->
                (0..2).flatMap { layer -> listOf(0,4,7).map { pitch -> SongNote(tick,minOf(1440,authored.totalTicks-tick),48+layer*12+pitch,127,layer) } }
            }) else null
        val patterns=if(layered) listOf("pendulum","wave","lissajous_loom","flower") else listOf("pendulum","wave","lissajous_loom")
        for(pattern in patterns.filter { onlyPattern==null || it==onlyPattern })
            for(selection in AnimationFrameRate.entries.filter { onlySelection==null || it.name==onlySelection }) {
            val c=Composition(balls=12,bpm=180,delta=4,intensity=100,timbre=Timbre.SITAR,masterVolume=100,pattern=pattern,
                mixer=mixer,arrangement=dense)
            runOnMainSync { vm.openNew(c) };setMode(selection)
            val surface=view();val f=observe(surface)
            runOnMainSync { vm.engine.play() };await { vm.engine.playing };Thread.sleep(2200)
            var requestedStart=0L;runOnMainSync { requestedStart=surface.renderRequests }
            val under=vm.engine.status.value.underruns;val begin=System.nanoTime();f.enabled=true
            Thread.sleep(seconds*1000);f.enabled=false
            val elapsed=(System.nanoTime()-begin)/1e9
            var requestCount=0L;runOnMainSync { requestCount=surface.renderRequests-requestedStart }
            val position=vm.engine.positionNanos();val status=vm.visualFrameStatus.value
            val underDelta=vm.engine.status.value.underruns-under
            runOnMainSync { vm.engine.pause() };await { !vm.engine.playing }
            val n=f.count;val fps=if(n>1) (n-1)*1e9/(f.starts[n-1]-f.starts[0]) else 0.0
            val row=JSONObject().put("pattern",pattern).put("selected",selection.name).put("effectiveTarget",status.effectiveFps)
                .put("layered",layered).put("score",scoreStress)
                .put("seconds",elapsed).put("requests",requestCount).put("requestsPerSecond",requestCount/elapsed)
                .put("glCallbacks",n).put("glFps",fps).put("uiMeasuredGlFps",status.measuredGlFps ?: JSONObject.NULL)
                .put("glIntervals",stats((1 until n).map { (f.starts[it]-f.starts[it-1])/1e6 },status.effectiveFps))
                .put("drawWork",stats((0 until n).map { f.work[it]/1e6 },status.effectiveFps))
                .put("clockNanos",position).put("underrunDelta",underDelta).put("audioWorker",JSONObject(vm.engine.diagnosticsJson()))
                .put("presentedFps",JSONObject.NULL).put("presentationNote","GL callback cadence; compositor evidence captured separately")
            rows.put(row)
            File(targetContext.filesDir,"03b_r3_qa/${label}_progress.json").also { it.parentFile!!.mkdirs();it.writeText(out.toString(2)) }
        }
    }
    private fun smoke(out: JSONObject) {
        runOnMainSync { vm.openNew(Composition(balls=12,bpm=180,delta=4,timbre=Timbre.SITAR));vm.tab(2) }
        val s=view();val frames=observe(s)
        Thread.sleep(1000);frames.enabled=true;Thread.sleep(2000);frames.enabled=false
        check(frames.count==0) { "Idle GL callbacks=${frames.count}" }
        val field=PendulumSurface::class.java.getDeclaredField("scheduled").apply { isAccessible=true }
        check(field.get(s)==false);out.put("idleCallbacksIn2s",frames.count).put("idleChoreographerScheduled",false)
        val originalComposition=vm.state.value.composition
        runOnMainSync { vm.engine.play() };await { vm.engine.playing };Thread.sleep(1000)
        val transitions=JSONArray();out.put("liveSwitches",transitions)
        val starts=vm.engine.javaClass.getDeclaredField("trackStarts").apply { isAccessible=true }
        val trackStarts=starts.getInt(vm.engine)
        for(value in listOf(AnimationFrameRate.FPS_30,AnimationFrameRate.FPS_60,AnimationFrameRate.AUTO)) {
            val description=targetContext.getString(when(value) {
                AnimationFrameRate.AUTO -> R.string.animation_fps_auto_description
                AnimationFrameRate.FPS_30 -> R.string.animation_fps_30_description
                AnimationFrameRate.FPS_60 -> R.string.animation_fps_60_description
            })
            val before=vm.engine.positionNanos();val under=vm.engine.status.value.underruns
            click(description);await { vm.animationFrameRate.value==value };Thread.sleep(2300)
            val after=vm.engine.positionNanos();check(after>before);check(vm.engine.playing)
            check(vm.state.value.composition==originalComposition)
            transitions.put(JSONObject().put("selected",value.name).put("clockBefore",before).put("clockAfter",after)
                .put("underrunDelta",vm.engine.status.value.underruns-under))
        }
        check(starts.getInt(vm.engine)==trackStarts)
        out.put("fpsSwitchTrackStartsUnchanged",true)
        click(targetContext.getString(R.string.expand_canvas));Thread.sleep(500)
        check(find(targetContext.getString(R.string.show_controls))!=null);check(vm.engine.playing)
        setMode(AnimationFrameRate.FPS_30);Thread.sleep(600);click(targetContext.getString(R.string.show_controls))
        runOnMainSync { s.onPause() };Thread.sleep(400);val before=frames.count
        frames.enabled=true;Thread.sleep(1000);frames.enabled=false;check(frames.count==before)
        runOnMainSync { s.onResume() };Thread.sleep(500)
        runOnMainSync { vm.engine.pause() };await { !vm.engine.playing }
        out.put("switchWorker",JSONObject(vm.engine.diagnosticsJson()))
        val stress=JSONArray()
        for(balls in listOf(2,8,12)) {
            runOnMainSync { vm.openNew(Composition(balls=balls,bpm=180,delta=4,timbre=Timbre.SITAR));vm.engine.play() }
            await { vm.engine.playing };Thread.sleep(2500)
            setMode(AnimationFrameRate.FPS_60);Thread.sleep(1000);setMode(AnimationFrameRate.FPS_30);Thread.sleep(1000)
            val position=vm.engine.positionNanos();runOnMainSync { vm.engine.pause() };await { !vm.engine.playing }
            stress.put(JSONObject().put("balls",balls).put("clockNanos",position).put("worker",JSONObject(vm.engine.diagnosticsJson())))
        }
        out.put("ballsAudioStress",stress)
        runOnMainSync { vm.navigate("home");vm.songDetail(SongCatalog.entries.first().id);vm.previewSong(SongCatalog.entries.first()) }
        await { vm.engine.playing };val songClock=vm.engine.positionNanos()
        setMode(AnimationFrameRate.FPS_60);Thread.sleep(1500);setMode(AnimationFrameRate.FPS_30)
        check(vm.engine.positionNanos()>songClock);check(vm.engine.playing)
        runOnMainSync { vm.stopSongPreview();vm.useSong(SongCatalog.entries.first(),"Unsaved R3 smoke");vm.engine.play() }
        await { vm.engine.playing };Thread.sleep(500)
        runOnMainSync { check(activity.moveTaskToBack(true)) };await { !vm.engine.playing }
        uiAutomation.executeShellCommand("am start -W -n com.arkhdev.kineticpendulum/com.kineticmusic.pendulum.MainActivity").let {
            android.os.ParcelFileDescriptor.AutoCloseInputStream(it).use { stream -> stream.readBytes() }
        }
        Thread.sleep(600);check(!vm.engine.playing)
        out.put("expandedNormalSurfacePauseResume",true).put("songPreviewSwitchClockContinuous",true).put("backgroundNoAutoResume",true)
        setMode(AnimationFrameRate.FPS_30)
        val monitor=addMonitor(MainActivity::class.java.name,null,false)
        val oldSurface=view()
        runOnMainSync { activity.requestedOrientation=android.content.pm.ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE }
        activity=checkNotNull(waitForMonitorWithTimeout(monitor,15000)) as MainActivity
        runOnMainSync { vm=ViewModelProvider(activity)[PendulumViewModel::class.java] }
        await { vm.animationFrameRate.value==AnimationFrameRate.FPS_30 }
        check(!vm.engine.playing);check(view()!==oldSurface)
        check(runBlocking { app.preferences.animationFrameRate.first() }==AnimationFrameRate.FPS_30)
        removeMonitor(monitor)
        val back=addMonitor(MainActivity::class.java.name,null,false)
        runOnMainSync { activity.requestedOrientation=android.content.pm.ActivityInfo.SCREEN_ORIENTATION_UNSPECIFIED }
        activity=checkNotNull(waitForMonitorWithTimeout(back,15000)) as MainActivity
        runOnMainSync { vm=ViewModelProvider(activity)[PendulumViewModel::class.java] }
        await { vm.animationFrameRate.value==AnimationFrameRate.FPS_30 };check(!vm.engine.playing)
        removeMonitor(back)
        out.put("rotationDataStorePersistedAndNewGlSurface",true).put("savedNoRecords",true)
    }
    @Suppress("DEPRECATION")
    private fun layout(out: JSONObject) {
        val cases=JSONArray();out.put("cases",cases)
        val pixels=activity.resources.displayMetrics.widthPixels
        for(width in listOf(360,393)) for(font in listOf(1f,1.3f)) {
            runOnMainSync {
                vm.openNew();vm.tab(2)
                val config=Configuration(activity.resources.configuration).apply { screenWidthDp=width;fontScale=font }
                activity.setContent {
                    key(width,font) {
                    CompositionLocalProvider(LocalDensity provides Density(pixels.toFloat()/width,font),LocalConfiguration provides config) {
                        PendulumApp(vm) { }
                    }
                    }
                }
            }
            Thread.sleep(1200)
            uiAutomation.takeScreenshot()?.let { bitmap ->
                File(targetContext.filesDir,"03b_r3_qa/fps_${width}_${font}.png").outputStream().use { bitmap.compress(android.graphics.Bitmap.CompressFormat.PNG,100,it) }
                bitmap.recycle()
            }
            val items=JSONArray()
            for((value,res) in listOf(AnimationFrameRate.AUTO to R.string.animation_fps_auto_description,
                AnimationFrameRate.FPS_30 to R.string.animation_fps_30_description,AnimationFrameRate.FPS_60 to R.string.animation_fps_60_description)) {
                val text=targetContext.getString(res);click(text);await { vm.animationFrameRate.value==value };Thread.sleep(150)
                var node=checkNotNull(find(text))
                while(!node.isCheckable && node.parent!=null) node=node.parent
                val bounds=Rect();node.getBoundsInScreen(bounds)
                check(bounds.width()>0 && bounds.left>=0 && bounds.right<=pixels)
                check(node.isSelected || (node.isCheckable && node.isChecked))
                val minHeight=48*pixels.toFloat()/width
                check(bounds.height()>=minHeight-2)
                items.put(JSONObject().put("description",text).put("bounds",bounds.toShortString()).put("selected",true).put("touch48dp",true))
            }
            val all=nodes(root());val scroll=all.firstOrNull { it.isScrollable && it.isVisibleToUser }
            repeat(5) { scroll?.performAction(AccessibilityNodeInfo.ACTION_SCROLL_FORWARD);Thread.sleep(100) }
            check(find(targetContext.getString(R.string.intensity))!=null) { "Glow unreachable" }
            uiAutomation.takeScreenshot()?.let { bitmap ->
                File(targetContext.filesDir,"03b_r3_qa/layout_${width}_${font}.png").outputStream().use { bitmap.compress(android.graphics.Bitmap.CompressFormat.PNG,100,it) }
                bitmap.recycle()
            }
            cases.put(JSONObject().put("widthDp",width).put("fontScale",font).put("options",items).put("glowReachable",true)
                .put("method","Native Compose LocalDensity/LocalConfiguration in test only; no OS wm or settings changes"))
        }
    }
    @Suppress("DEPRECATION")
    private fun mixerLayout(out: JSONObject) {
        val cases=JSONArray();out.put("cases",cases)
        val pixels=activity.resources.displayMetrics.widthPixels
        fun reveal(description: String): AccessibilityNodeInfo {
            repeat(28) { attempt ->
                val match=find(description)
                match?.performAction(AccessibilityNodeInfo.AccessibilityAction.ACTION_SHOW_ON_SCREEN.id)
                Thread.sleep(150)
                val next=find(description)
                if(next!=null && next.isVisibleToUser) {
                    val bounds=Rect();next.getBoundsInScreen(bounds)
                    if(bounds.height()>0 && bounds.width()>0) return next
                }
                nodes(root()).firstOrNull { it.isScrollable && it.isVisibleToUser }
                    ?.performAction(if(attempt<8 || attempt>=22) AccessibilityNodeInfo.ACTION_SCROLL_FORWARD else AccessibilityNodeInfo.ACTION_SCROLL_BACKWARD)
                Thread.sleep(150)
            }
            error("Unreachable mixer control: $description")
        }
        for(width in listOf(360,393)) for(font in listOf(1f,1.3f)) {
            runOnMainSync {
                vm.openNew(Composition(timbre=Timbre.HARP));vm.tab(1)
                val config=Configuration(activity.resources.configuration).apply { screenWidthDp=width;fontScale=font }
                activity.setContent { key(width,font) {
                    CompositionLocalProvider(LocalDensity provides Density(pixels.toFloat()/width,font),LocalConfiguration provides config) {
                        PendulumApp(vm) { }
                    }
                } }
            }
            Thread.sleep(800)
            val layeredText=targetContext.getString(R.string.mixer_layered)
            reveal(layeredText);click(layeredText)
            await { vm.state.value.composition.mixer?.mode==MixerMode.LAYERED }
            check((0..2).all { vm.state.value.composition.mixer!![it].program==Timbre.HARP })
            val actions=JSONArray()
            for(index in 0..2) {
                val role=targetContext.getString(when(index) { 0->R.string.mixer_melody;1->R.string.mixer_harmony;else->R.string.mixer_atmosphere })
                val name=targetContext.getString(R.string.mixer_layer_name,index+1,role)
                val programText=targetContext.getString(R.string.mixer_program_description,name)
                reveal(programText);click(programText)
                val program=when(index) { 0->Timbre.PIANO;1->Timbre.FLUTE;else->Timbre.WARM_GLASS }
                val programName=targetContext.getString(when(index) { 0->R.string.r3r1_program_piano;1->R.string.r3r1_program_flute;else->R.string.r3r1_program_warm_glass })
                reveal(programName);click(programName);await { vm.state.value.composition.mixer!![index].program==program }
                sendKeyDownUpSync(android.view.KeyEvent.KEYCODE_BACK);Thread.sleep(250)
                check(vm.state.value.composition.timbre==Timbre.HARP)
                val volumeText=targetContext.getString(R.string.mixer_volume_description,name)
                val sliderContainer=reveal(volumeText)
                val slider=nodes(sliderContainer).firstOrNull { it.rangeInfo!=null } ?: sliderContainer
                check(slider.performAction(AccessibilityNodeInfo.AccessibilityAction.ACTION_SET_PROGRESS.id,
                    Bundle().apply { putFloat(AccessibilityNodeInfo.ACTION_ARGUMENT_PROGRESS_VALUE,50f) })) {
                    "Slider action unavailable: ${nodes(sliderContainer).map { "${it.className}/${it.contentDescription}/${it.actionList}/${it.rangeInfo}" }}"
                }
                await { vm.state.value.composition.mixer!![index].volume==50 }
                val mute=targetContext.getString(R.string.mixer_mute_description,name)
                val solo=targetContext.getString(R.string.mixer_solo_description,name)
                for((text,isSolo) in listOf(mute to false,solo to true)) {
                    reveal(text);click(text)
                    await { val l=vm.state.value.composition.mixer!![index];if(isSolo) l.solo else l.muted }
                    await {
                        var refreshed=find(text)
                        while(refreshed!=null && !refreshed.isCheckable && refreshed.parent!=null) refreshed=refreshed.parent
                        refreshed?.let { it.isChecked || it.isSelected }==true
                    }
                    var node=checkNotNull(find(text));while(!node.isCheckable && node.parent!=null) node=node.parent
                    val bounds=Rect();node.getBoundsInScreen(bounds)
                    check(node.isChecked || node.isSelected)
                    check(bounds.left>=0 && bounds.right<=pixels && bounds.height()>=48*pixels.toFloat()/width-2)
                    actions.put(JSONObject().put("description",text).put("bounds",bounds.toShortString()).put("checked",true))
                }
            }
            reveal(targetContext.getString(R.string.mixer_silent))
            val master=targetContext.getString(R.string.master_volume);reveal(master)
            val saved=vm.state.value.composition.mixer!!
            val single=targetContext.getString(R.string.mixer_single);reveal(single);click(single)
            await { vm.state.value.composition.mixer?.mode==MixerMode.SINGLE }
            check(vm.state.value.composition.timbre==Timbre.HARP)
            reveal(layeredText);click(layeredText);await { vm.state.value.composition.mixer?.mode==MixerMode.LAYERED }
            check(vm.state.value.composition.mixer==saved)
            Thread.sleep(350) // Wait for Compose to present the restored mode before evidence capture.
            uiAutomation.takeScreenshot()?.let { bitmap ->
                File(targetContext.filesDir,"03b_r3_qa/mixer_${width}_${font}.png").outputStream().use {
                    bitmap.compress(android.graphics.Bitmap.CompressFormat.PNG,100,it)
                };bitmap.recycle()
            }
            cases.put(JSONObject().put("widthDp",width).put("fontScale",font).put("actions",actions)
                .put("masterAndSilentReachable",true).put("modeRestore",true).put("method","Native Compose density/config only; no system settings"))
        }
    }
    private fun pcm(out: JSONObject) {
        val rows=JSONArray();out.put("programs",rows)
        for(program in InstrumentPrograms.entries) {
            val c=Composition(balls=12,bpm=180,delta=4,timbre=program.timbre,masterVolume=100)
            val digest=MessageDigest.getInstance("SHA-256");val synth=PcmSynth(c,48000)
            val samples=FloatArray(512);val bytes=ByteArray(512*4);var frame=0L
            repeat(282) {
                synth.render(frame,samples)
                for(i in samples.indices) {
                    check(samples[i].isFinite());val bits=samples[i].toRawBits()
                    repeat(4) { j -> bytes[i*4+j]=(bits ushr (j*8)).toByte() }
                }
                digest.update(bytes);frame+=samples.size
            }
            rows.put(JSONObject().put("timbre",program.timbre.name).put("frames",frame).put("floatPcmSha256",digest.digest().joinToString("") { "%02x".format(it) }))
        }
    }
    private fun profile(out: JSONObject) {
        val mixer=if(layered) LayerMixer(MixerMode.LAYERED,InstrumentLayer(Timbre.PIANO),InstrumentLayer(Timbre.FLUTE),InstrumentLayer(Timbre.WARM_GLASS)) else null
        out.put("layered",layered)
        runOnMainSync { vm.openNew(Composition(balls=12,bpm=180,delta=4,intensity=100,timbre=Timbre.SITAR,masterVolume=100,mixer=mixer)) }
        view();setMode(AnimationFrameRate.FPS_30)
        runOnMainSync { vm.engine.play() };await { vm.engine.playing }
        val marker=File(targetContext.filesDir,"03b_r3_qa/profile_stage.txt")
        val stages=JSONArray();out.put("measuredStages",stages)
        Thread.sleep(2000);marker.writeText("30");Thread.sleep(11000)
        stages.put(JSONObject().put("selection",vm.animationFrameRate.value.name).put("target",vm.visualFrameStatus.value.effectiveFps)
            .put("glFps",vm.visualFrameStatus.value.measuredGlFps).put("displayModeHz",activity.display?.mode?.refreshRate).put("appRefreshHz",activity.display?.refreshRate))
        setMode(AnimationFrameRate.FPS_60);Thread.sleep(2000);marker.writeText("60");Thread.sleep(11000)
        stages.put(JSONObject().put("selection",vm.animationFrameRate.value.name).put("target",vm.visualFrameStatus.value.effectiveFps)
            .put("glFps",vm.visualFrameStatus.value.measuredGlFps).put("displayModeHz",activity.display?.mode?.refreshRate).put("appRefreshHz",activity.display?.refreshRate))
        runOnMainSync { vm.engine.pause() };await { !vm.engine.playing }
        Thread.sleep(500);marker.writeText("idle");Thread.sleep(6000)
        out.put("stages","30 / 60 / idle; traces are separate perturbed windows").put("audioWorker",JSONObject(vm.engine.diagnosticsJson()))
    }
    private fun fallback(out: JSONObject) {
        runOnMainSync { vm.openNew(Composition(balls=12,bpm=180,delta=4,timbre=Timbre.SITAR));vm.tab(2) }
        setMode(AnimationFrameRate.AUTO)
        val observedSurface=view();val frames=observe(observedSurface);frames.stallMillis=100;frames.enabled=true
        runOnMainSync { vm.engine.play() };await { vm.engine.playing }
        val before=vm.engine.positionNanos()
        val observations=JSONArray();out.put("observations",observations)
        repeat(7) {
            Thread.sleep(2000)
            val status=vm.visualFrameStatus.value
            observations.put(JSONObject().put("effective",status.effectiveFps).put("measured",status.measuredGlFps ?: JSONObject.NULL)
                .put("hz",status.displayHz).put("limited",status.limited).put("p95Ms",status.p95Ms ?: JSONObject.NULL)
                .put("sameSurface",view()===observedSurface).put("wrappedCallbacks",frames.count))
        }
        val low=vm.visualFrameStatus.value
        check(vm.animationFrameRate.value==AnimationFrameRate.AUTO)
        check(low.effectiveFps==30.0 && low.measuredGlFps!=null && low.measuredGlFps!!<15 && low.limited)
        check(vm.engine.positionNanos()>before+10_000_000_000)
        out.put("syntheticGlStallMs",100).put("selectionRetained",vm.animationFrameRate.value.name)
            .put("lowEffective",low.effectiveFps).put("lowMeasuredGlFps",low.measuredGlFps).put("lowP95Ms",low.p95Ms)
        frames.stallMillis=0
        Thread.sleep(37000)
        val recovered=vm.visualFrameStatus.value
        check(recovered.effectiveFps>59 && recovered.measuredGlFps!=null && recovered.measuredGlFps!!>54)
        out.put("recoveredEffective",recovered.effectiveFps).put("recoveredGlFps",recovered.measuredGlFps)
        runOnMainSync { vm.engine.pause() };await { !vm.engine.playing }
        out.put("worker",JSONObject(vm.engine.diagnosticsJson()))
    }
    private fun catalogLive(out: JSONObject) {
        val rows=JSONArray();out.put("programPatternPaletteCases",rows)
        for((i,program) in InstrumentPrograms.entries.withIndex()) {
            val pattern=AnimationPattern.entries[i%AnimationPattern.entries.size]
            val palette=ColorPalette.entries[i%ColorPalette.entries.size]
            runOnMainSync { vm.openNew(Composition(balls=12,bpm=180,delta=4,intensity=100,masterVolume=100,
                timbre=program.timbre,pattern=pattern.id,palette=palette.id));vm.engine.play() }
            await { vm.engine.playing };view();Thread.sleep(1200)
            setMode(if(i%2==0) AnimationFrameRate.FPS_30 else AnimationFrameRate.FPS_60)
            Thread.sleep(1200);check(vm.engine.positionNanos()>1_000_000_000 && !vm.engine.status.value.error)
            runOnMainSync { vm.engine.pause() };await { !vm.engine.playing }
            rows.put(JSONObject().put("timbre",program.timbre.name).put("pattern",pattern.id).put("palette",palette.id)
                .put("worker",JSONObject(vm.engine.diagnosticsJson())))
        }
        val songs=JSONArray();out.put("songs",songs)
        for((i,song) in SongCatalog.entries.withIndex()) {
            runOnMainSync { vm.songDetail(song.id);vm.previewSong(song) }
            await { vm.engine.playing };Thread.sleep(600)
            val start=vm.engine.positionNanos();setMode(AnimationFrameRate.entries[i%3]);Thread.sleep(600)
            check(vm.engine.positionNanos()>start && !vm.engine.status.value.error)
            runOnMainSync { vm.stopSongPreview() };await { !vm.engine.playing }
            songs.put(JSONObject().put("id",song.id).put("clockAdvancedAcrossSwitch",true).put("underruns",vm.engine.status.value.underruns))
        }
        out.put("templates",TemplateCatalog.entries.size)
    }
}
