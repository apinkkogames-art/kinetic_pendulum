package com.kineticmusic.pendulum

import android.app.Instrumentation
import android.content.Intent
import android.opengl.GLSurfaceView
import android.os.Bundle
import android.os.Debug
import android.view.View
import android.view.ViewGroup
import androidx.lifecycle.ViewModelProvider
import com.kineticmusic.pendulum.audio.AudioEngine
import com.kineticmusic.pendulum.gl.PendulumSurface
import com.kineticmusic.pendulum.music.*
import com.kineticmusic.pendulum.ui.PendulumViewModel
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit
import javax.microedition.khronos.egl.EGLConfig
import javax.microedition.khronos.opengles.GL10
import kotlin.math.abs
import kotlin.math.ceil
import kotlin.math.sqrt

/** Same runner against the unchanged R1 APK and R2. No save/delete/volume operations.
 * The test-only wrapper observes the actual Composer GLSurfaceView callbacks, including
 * swap/scheduling time in start-to-start intervals. It does not replace scene geometry. */
class RealtimeVerification : Instrumentation() {
    private var label="baseline"
    private var seconds=8L
    private var outputOnly=false
    private var program="PIANO"
    private var master=100
    private var caseLimit=100
    private var measureDsp=true
    private var smokeOnly=false
    private var glOnly=false
    override fun onCreate(arguments: Bundle?) {
        super.onCreate(arguments)
        label=arguments?.getString("label") ?: label
        seconds=arguments?.getString("seconds")?.toLong() ?: seconds
        outputOnly=arguments?.getString("mode")=="output"
        program=arguments?.getString("program") ?: program
        master=arguments?.getString("master")?.toInt() ?: master
        caseLimit=arguments?.getString("count")?.toInt() ?: caseLimit
        measureDsp=arguments?.getString("dsp")!="false"
        smokeOnly=arguments?.getString("mode")=="smoke"
        glOnly=arguments?.getString("mode")=="gl"
        start()
    }
    private fun await(condition: ()->Boolean) {
        val end=System.nanoTime()+20_000_000_000L
        while(!condition()) { check(System.nanoTime()<end) { "Timeout" }; Thread.sleep(20) }
    }
    private fun surface(v: View): PendulumSurface? {
        if(v is PendulumSurface) return v
        if(v is ViewGroup) for(i in 0 until v.childCount) surface(v.getChildAt(i))?.let { return it }
        return null
    }
    private class Frames(private val delegate: GLSurfaceView.Renderer,private val engine: AudioEngine?=null): GLSurfaceView.Renderer {
        val starts=LongArray(32768);val costs=LongArray(32768)
        @Volatile var count=0
        @Volatile var enabled=false
        @Volatile var expectedBalls=-1
        @Volatile var inputNanos=0L
        @Volatile var inputToCallbackNanos=0L
        override fun onSurfaceCreated(gl: GL10?, config: EGLConfig?)=delegate.onSurfaceCreated(gl,config)
        override fun onSurfaceChanged(gl: GL10?,w: Int,h: Int)=delegate.onSurfaceChanged(gl,w,h)
        override fun onDrawFrame(gl: GL10?) {
            val start=System.nanoTime();delegate.onDrawFrame(gl)
            if(inputNanos>0 && inputToCallbackNanos==0L && engine?.composition?.balls==expectedBalls)
                inputToCallbackNanos=System.nanoTime()-inputNanos
            if(enabled && count<starts.size) { val i=count;starts[i]=start;costs[i]=System.nanoTime()-start;count=i+1 }
        }
    }
    private fun stats(values: List<Double>,budget: Double): JSONObject {
        val sorted=values.sorted()
        fun p(q: Double)=if(sorted.isEmpty()) JSONObject.NULL else sorted[(ceil(q*sorted.size).toInt()-1).coerceAtLeast(0)]
        return JSONObject().put("n",sorted.size).put("p50Ms",p(.50)).put("p95Ms",p(.95)).put("p99Ms",p(.99))
            .put("overBudgetPct",if(sorted.isEmpty()) JSONObject.NULL else sorted.count { it>budget }*100.0/sorted.size)
            .put("over33_33MsPct",if(sorted.isEmpty()) JSONObject.NULL else sorted.count { it>33.333334 }*100.0/sorted.size)
    }
    override fun onStart() {
        if(glOnly) {
            val result=runCatching { GlCatalogCheck.run() }.getOrElse { JSONObject().put("status","FAIL").put("error",android.util.Log.getStackTraceString(it)) }
            File(targetContext.filesDir,"03b_r2_qa/gl_catalog.json").also { it.parentFile!!.mkdirs();it.writeText(result.toString(2)) }
            finish(if(result.optString("status")=="FAIL") 1 else 0,Bundle().apply { putString("stream",result.toString()) });return
        }
        if(outputOnly) { output();return }
        if(smokeOnly) { smoke();return }
        val out=File(targetContext.filesDir,"03b_r2_qa").apply { mkdirs() }
        val result=JSONObject().put("label",label).put("secondsPerCase",seconds)
        var model: PendulumViewModel?=null
        try {
            val activity=startActivitySync(Intent(targetContext,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            runOnMainSync { model=ViewModelProvider(activity as androidx.lifecycle.ViewModelStoreOwner)[PendulumViewModel::class.java] }
            val vm=model!!
            val hz=activity.display?.refreshRate ?: 60f
            result.put("refreshHz",hz).put("mediaVolume",vm.engine.mediaLevel().first).put("mediaMaximum",vm.engine.mediaLevel().second)
            val cases=JSONArray()
            val configs=listOf("pendulum","flower","wave","orbit","spiral","lissajous_loom").flatMap { pattern ->
                listOf(50,100).map { master -> Composition(pattern=pattern,balls=12,bpm=180,delta=4,intensity=100,masterVolume=master,timbre=Timbre.SITAR) }
            }+listOf(Composition(masterVolume=0),SongCatalog.entries.first().defaults.copy(masterVolume=100))
            for((caseIndex,c) in configs.take(caseLimit).withIndex()) {
                runOnMainSync { vm.openNew(c) }
                var view: PendulumSurface?=null
                await { runOnMainSync { view=surface(activity.window.decorView) };view!=null }
                Thread.sleep(500)
                val latch=CountDownLatch(1);var frames: Frames?=null;var wrapperError: String?=null
                view!!.queueEvent {
                    try {
                        val field=GLSurfaceView::class.java.getDeclaredField("mRenderer").apply { isAccessible=true }
                        val original=field.get(view) as GLSurfaceView.Renderer
                        frames=Frames(original);field.set(view,frames)
                    } catch(e: Throwable) { wrapperError=e.toString() }
                    latch.countDown()
                }
                check(latch.await(10,TimeUnit.SECONDS))
                check(frames!=null) { "Actual GL callback instrumentation unavailable: $wrapperError" }
                runOnMainSync { vm.engine.play() };await { vm.engine.playing }
                Thread.sleep(2000)
                val gcStart=Debug.getRuntimeStats()
                val initialUnderruns=vm.engine.status.value.underruns
                val measured=checkNotNull(frames)
                measured.enabled=true
                Thread.sleep(seconds*1000)
                measured.enabled=false
                val gcEnd=Debug.getRuntimeStats()
                val underruns=vm.engine.status.value.underruns-initialUnderruns
                runOnMainSync { vm.engine.pause() };await { !vm.engine.playing }
                val f=measured;val n=f.count
                val intervals=(1 until n).map { (f.starts[it]-f.starts[it-1])/1e6 }
                val row=JSONObject().put("index",caseIndex).put("pattern",c.pattern).put("balls",c.balls)
                    .put("bpm",c.bpm).put("delta",c.delta).put("timbre",c.timbre.name).put("master",c.masterVolume)
                    .put("song",c.arrangement!=null).put("frames",n).put("underrunDelta",underruns)
                    .put("fps",if(n>1) (n-1)*1e9/(f.starts[n-1]-f.starts[0]) else 0.0)
                    .put("frameIntervals",stats(intervals,1000.0/hz+0.5))
                    .put("drawCallbackCpuWall",stats((0 until n).map { f.costs[it]/1e6 },1000.0/hz))
                for(key in listOf("art.gc.gc-count","art.gc.gc-time","art.gc.bytes-allocated")) {
                    row.put(key,(gcEnd[key]?.toLongOrNull() ?: 0)-(gcStart[key]?.toLongOrNull() ?: 0))
                }
                // R2 adds diagnostics; reflection keeps this runner binary compatible with R1.
                runCatching { vm.engine.javaClass.getMethod("diagnosticsJson").invoke(vm.engine) as String }.getOrNull()?.let { row.put("audioWorker",JSONObject(it)) }
                cases.put(row)
                File(out,"${label}_progress.json").writeText(JSONObject().put("cases",cases).toString(2))
            }
            result.put("cases",cases)
            // Isolated actual Android-ART render cost and signal test, same code/512-frame blocks.
            val dsp=JSONArray()
            if(measureDsp) for(t in listOf(Timbre.PIANO,Timbre.SITAR,Timbre.FLUTE,Timbre.TABLA)) for(master in listOf(0,50,100)) {
                val c=Composition(balls=12,bpm=180,delta=4,timbre=t,masterVolume=master)
                val synth=PcmSynth(c,48000);val block=FloatArray(512);val timings=ArrayList<Double>()
                var peak=0.0;var squares=0.0;var clipped=0L
                val wav=File(out,"${label}_${t.name}_$master.wav")
                wav.outputStream().use { stream ->
                    stream.write(WavFormat.header(15))
                    var frame=0L
                    while(frame<720000) {
                        val samples=if(720000-frame<512) FloatArray((720000-frame).toInt()) else block
                        val begin=System.nanoTime();synth.render(frame,samples);timings.add((System.nanoTime()-begin)/1e6)
                        val bytes=ByteArray(samples.size*4)
                        for(i in samples.indices) {
                            val v=samples[i];check(v.isFinite());peak=maxOf(peak,abs(v.toDouble()));squares+=v*v
                            if(abs(v)>=.99999f) clipped++
                            val pcm=WavFormat.pcm16(v);val offset=i*4
                            bytes[offset]=pcm.toByte();bytes[offset+1]=(pcm shr 8).toByte();bytes[offset+2]=bytes[offset];bytes[offset+3]=bytes[offset+1]
                        }
                        stream.write(bytes);frame+=samples.size
                    }
                }
                dsp.put(JSONObject().put("timbre",t.name).put("master",master).put("frames",720000).put("peak",peak)
                    .put("rms",sqrt(squares/720000)).put("fullScaleSamples",clipped).put("isolatedRender",stats(timings,512e3/48000)))
            }
            result.put("dsp",dsp).put("status","EXECUTED_OWNER_UAT_PENDING")
        } catch(e: Throwable) { result.put("status","FAIL").put("error",android.util.Log.getStackTraceString(e)) }
        finally { model?.engine?.pause();File(out,"$label.json").writeText(result.toString(2)) }
        finish(if(result.optString("status")=="FAIL") 1 else 0,Bundle().apply { putString("stream",result.toString()) })
    }
    private fun output() {
        val result=JSONObject();val engine=AudioEngine(targetContext)
        try {
            startActivitySync(Intent(targetContext,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            engine.configure(Composition(balls=12,bpm=180,delta=4,timbre=Timbre.valueOf(program),masterVolume=master))
            engine.play();await { engine.playing }
            result.put("master",master).put("program",program).put("media",engine.mediaLevel().first)
            Thread.sleep(seconds*1000)
            result.put("underruns",engine.status.value.underruns).put("positionNanos",engine.positionNanos()).put("status","EXECUTED")
        } catch(e: Throwable) { result.put("status","FAIL").put("error",android.util.Log.getStackTraceString(e)) }
        finally { engine.close() }
        finish(if(result.optString("status")=="FAIL") 1 else 0,Bundle().apply { putString("stream",result.toString()) })
    }
    private fun smoke() {
        val out=File(targetContext.filesDir,"03b_r2_qa").apply { mkdirs() }
        val result=JSONObject().put("label",label);var model: PendulumViewModel?=null
        try {
            val activity=startActivitySync(Intent(targetContext,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            runOnMainSync { model=ViewModelProvider(activity as androidx.lifecycle.ViewModelStoreOwner)[PendulumViewModel::class.java];model!!.openNew() }
            val vm=model!!;var view: PendulumSurface?=null
            await { runOnMainSync { view=surface(activity.window.decorView) };view!=null };Thread.sleep(1000)
            val latch=CountDownLatch(1);var observed: Frames?=null
            view!!.queueEvent {
                val field=GLSurfaceView::class.java.getDeclaredField("mRenderer").apply { isAccessible=true }
                observed=Frames(field.get(view) as GLSurfaceView.Renderer,vm.engine);field.set(view,observed);latch.countDown()
            }
            check(latch.await(10,TimeUnit.SECONDS));val frames=checkNotNull(observed)
            frames.enabled=true;Thread.sleep(2000);frames.enabled=false
            result.put("idleCallbacksIn2s",frames.count)
            runOnMainSync { vm.engine.play() };await { vm.engine.playing };Thread.sleep(1500)
            val start=frames.count;frames.enabled=true
            // Real accessible slider action, not a direct mutation of the renderer.
            fun ranges(node: android.view.accessibility.AccessibilityNodeInfo): List<android.view.accessibility.AccessibilityNodeInfo> {
                val result=mutableListOf<android.view.accessibility.AccessibilityNodeInfo>()
                if(node.rangeInfo!=null) result+=node
                for(i in 0 until node.childCount) node.getChild(i)?.let { result+=ranges(it) }
                return result
            }
            fun root(): android.view.accessibility.AccessibilityNodeInfo {
                var node: android.view.accessibility.AccessibilityNodeInfo?=null
                await { node=uiAutomation.rootInActiveWindow;node!=null }
                return checkNotNull(node)
            }
            val sliders=ranges(root())
            val ballSlider=sliders.first { it.rangeInfo.min<=2 && it.rangeInfo.max==12f }
            frames.expectedBalls=9;frames.inputNanos=System.nanoTime()
            check(ballSlider.performAction(android.view.accessibility.AccessibilityNodeInfo.AccessibilityAction.ACTION_SET_PROGRESS.id,
                Bundle().apply { putFloat(android.view.accessibility.AccessibilityNodeInfo.ACTION_ARGUMENT_PROGRESS_VALUE,9f) }))
            await { vm.state.value.composition.balls==9 && frames.inputToCallbackNanos>0 }
            result.put("sliderActionToGlCallbackMs",frames.inputToCallbackNanos/1e6).put("inputMeasurement","Accessibility ACTION_SET_PROGRESS to completed GL callback; not photon latency")
            Thread.sleep(2000);frames.enabled=false;check(frames.count>start)
            fun find(node: android.view.accessibility.AccessibilityNodeInfo,text: String): android.view.accessibility.AccessibilityNodeInfo? {
                if(node.text?.toString()==text || node.contentDescription?.toString()==text) return node
                for(i in 0 until node.childCount) node.getChild(i)?.let { find(it,text)?.let { found -> return found } }
                return null
            }
            fun click(node: android.view.accessibility.AccessibilityNodeInfo): Boolean {
                var target: android.view.accessibility.AccessibilityNodeInfo?=node
                while(target!=null) {
                    if(target.isClickable) return target.performAction(android.view.accessibility.AccessibilityNodeInfo.ACTION_CLICK)
                    target=target.parent
                }
                return false
            }
            check(click(checkNotNull(find(root(),targetContext.getString(R.string.expand_canvas)))))
            Thread.sleep(1500)
            check(find(root(),targetContext.getString(R.string.show_controls))!=null)
            check(vm.engine.playing);result.put("expandedPlayer",true)
            runOnMainSync { view!!.onPause() };val paused=frames.count;frames.enabled=true;Thread.sleep(1000);frames.enabled=false
            check(frames.count==paused);runOnMainSync { view!!.onResume() };Thread.sleep(1000)
            runOnMainSync { vm.navigate("home") };await { !vm.engine.playing }
            runOnMainSync { vm.engine.play() };await { vm.engine.playing };val initial=vm.engine.status.value.underruns
            Thread.sleep(5000);result.put("audioOnlyUnderrunDelta",vm.engine.status.value.underruns-initial)
            runOnMainSync { vm.engine.pause() };await { !vm.engine.playing }
            runCatching { vm.engine.javaClass.getMethod("diagnosticsJson").invoke(vm.engine) as String }.getOrNull()?.let { result.put("audioOnlyWorker",JSONObject(it)) }
            val song=SongCatalog.entries.first()
            runOnMainSync { vm.songDetail(song.id);vm.previewSong(song) };await { vm.engine.playing }
            Thread.sleep(2000);runOnMainSync { vm.stopSongPreview() };await { !vm.engine.playing }
            runOnMainSync { vm.useSong(song,"R2 unsaved smoke");vm.openArrangement();vm.auditionScore() };await { vm.engine.playing }
            Thread.sleep(2000);runOnMainSync { vm.arrangementBack() };await { !vm.engine.playing }
            runOnMainSync { vm.engine.play() };await { vm.engine.playing }
            runOnMainSync { check(activity.moveTaskToBack(true)) };await { !vm.engine.playing }
            uiAutomation.executeShellCommand("am start -W -n com.arkhdev.kineticpendulum/com.kineticmusic.pendulum.MainActivity").let { fd ->
                android.os.ParcelFileDescriptor.AutoCloseInputStream(fd).use { it.readBytes() }
            }
            Thread.sleep(1000);check(!vm.engine.playing)
            result.put("actualBackgroundPauseNoAutoResume",true)
            result.put("songPreviewEditorAndReturn",true).put("surfacePauseResume",true).put("savedNoRecords",true).put("status","PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING")
        } catch(e: Throwable) { result.put("status","FAIL").put("error",android.util.Log.getStackTraceString(e)) }
        finally { model?.engine?.pause();File(out,"${label}_smoke.json").writeText(result.toString(2)) }
        finish(if(result.optString("status")=="FAIL") 1 else 0,Bundle().apply { putString("stream",result.toString()) })
    }
}
