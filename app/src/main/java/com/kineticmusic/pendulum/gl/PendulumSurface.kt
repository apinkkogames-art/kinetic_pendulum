package com.kineticmusic.pendulum.gl

import android.content.Context
import android.opengl.GLSurfaceView
import android.hardware.display.DisplayManager
import android.os.Build
import android.os.Handler
import android.os.Looper
import android.view.Choreographer
import android.view.Surface
import android.view.SurfaceHolder
import com.kineticmusic.pendulum.audio.AudioEngine
import com.kineticmusic.pendulum.music.*
import com.kineticmusic.pendulum.visual.*
import kotlinx.coroutines.*
import javax.microedition.khronos.egl.EGLConfig
import javax.microedition.khronos.opengles.GL10

class PendulumSurface(context: Context,engine: AudioEngine,
    private val onMetrics: (VisualFrameStatus)->Unit = {},onFailure: () -> Unit) : GLSurfaceView(context) {
    private val meter=FrameDeliveryMeter()
    private val scene=PendulumRenderer(engine,meter) { post(onFailure) }
    private val transport=engine
    private val choreographer=Choreographer.getInstance()
    private val displays=context.getSystemService(DisplayManager::class.java)
    private val pacing=VisualFramePacing()
    private var supportedHz=emptyList<Double>()
    private var scope: CoroutineScope?=null
    private var measurement: Job?=null
    private var epoch=0
    private var active=false
    private var visible=true
    private var resumed=true
    private var released=false
    private var initialized=false
    private var scheduled=false
    internal var renderRequests=0L; private set
    private var requestedComposition: Composition?=null
    private var dirty=true
    private var settleUntil=0L
    private var hinted=Float.NaN
    private var lastStatus=VisualFrameStatus()
    private val displayListener=object: DisplayManager.DisplayListener {
        override fun onDisplayAdded(id: Int) { readDisplay() }
        override fun onDisplayRemoved(id: Int) { readDisplay() }
        override fun onDisplayChanged(id: Int) { readDisplay() }
    }
    private fun canDraw()=resumed && !released && visible && isAttachedToWindow
    private val frame=object: Choreographer.FrameCallback {
        override fun doFrame(frameTimeNanos: Long) {
            scheduled=false
            if(!canDraw()) return
            if(active && transport.playing) {
                if(pacing.shouldRequest(frameTimeNanos)) { renderRequests++;requestRender() }
                dirty=false
                schedule()
            } else if(dirty) {
                // A document load goes through the audio mailbox. Wait a bounded number
                // of vsyncs for it; do not perpetually poll a paused transport.
                if(transport.composition!=requestedComposition && frameTimeNanos<settleUntil) schedule()
                else { dirty=false;renderRequests++;requestRender() }
            }
        }
    }
    init {
        setEGLContextClientVersion(2)
        preserveEGLContextOnPause=true
        setRenderer(scene)
        renderMode=RENDERMODE_WHEN_DIRTY
        initialized=true
    }
    private fun schedule() {
        if(canDraw() && !scheduled) { scheduled=true;choreographer.postFrameCallback(frame) }
    }
    private fun unschedule() { choreographer.removeFrameCallback(frame);scheduled=false }
    /** UI/main-thread only; preference changes do not configure/reset/play the engine. */
    fun updateState(playing: Boolean,composition: Composition,selection: AnimationFrameRate) {
        if(released) return
        val changedMode=pacing.selection!=selection
        pacing.select(selection,System.nanoTime())
        val changedActive=active!=playing
        active=playing
        if(requestedComposition!==composition) {
            requestedComposition=composition;dirty=true;settleUntil=System.nanoTime()+500_000_000
        }
        if(changedMode || changedActive) {
            if(changedActive) dirty=true
            if(changedActive) pacing.restart(System.nanoTime())
            restartMeasurement();publish();hint()
        }
        if(active || dirty) schedule()
    }
    private fun readDisplay() {
        val current=display
        // getRefreshRate() can report an app-specific frame-rate override after our
        // own 30-FPS hint. Feeding it back would trap 60/probes at30 indefinitely.
        // Current mode is the physical display capability; Choreographer and measured
        // delivery still decide actual app opportunities. Listen for mode changes.
        val hz=current?.mode?.refreshRate?.toDouble()
        supportedHz=current?.supportedModes?.map { it.refreshRate.toDouble() }?.distinct()?.sorted() ?: emptyList()
        val old=pacing.displayHz
        pacing.display(hz,System.nanoTime())
        if(old!=pacing.displayHz) { restartMeasurement();hint();publish() }
    }
    private fun publish(sample: FrameDelivery?=null) {
        lastStatus=VisualFrameStatus(pacing.displayHz,supportedHz,pacing.effectiveFps,
            sample?.takeIf { it.callbacks>=2 }?.fps,sample?.takeIf { it.callbacks>=2 }?.p50Ms,
            sample?.takeIf { it.callbacks>=2 }?.p95Ms,pacing.limited,pacing.probing)
        onMetrics(lastStatus)
    }
    private fun restartMeasurement() {
        epoch++;measurement?.cancel();measurement=null
        val enabled=canDraw() && active
        meter.reset(System.nanoTime(),enabled)
        if(!enabled) return
        val generation=epoch
        measurement=scope?.launch {
            while(isActive) {
                delay(2000)
                val target=pacing.effectiveFps
                val sample=withContext(Dispatchers.Default) { meter.sample(System.nanoTime(),target) }
                if(generation!=epoch || !canDraw() || !active) return@launch
                val before=pacing.effectiveFps
                pacing.observe(sample,System.nanoTime());publish(sample)
                if(before!=pacing.effectiveFps) { meter.reset(System.nanoTime(),true);hint() }
            }
        }
    }
    /** Advisory only, API29 works without hints. Never sets a display mode or OS setting. */
    private fun hint(clear: Boolean=false) {
        if(Build.VERSION.SDK_INT<30) return
        val value=if(!clear && canDraw() && active) pacing.effectiveFps.toFloat() else 0f
        val target=holder.surface
        if(!target.isValid || value==hinted) return
        try { target.setFrameRate(value,Surface.FRAME_RATE_COMPATIBILITY_DEFAULT);hinted=value }
        catch (_: IllegalArgumentException) { hinted=Float.NaN }
        catch (_: IllegalStateException) { hinted=Float.NaN }
    }
    override fun surfaceCreated(holder: SurfaceHolder) { super.surfaceCreated(holder);hinted=Float.NaN;hint() }
    override fun surfaceDestroyed(holder: SurfaceHolder) { hint(clear=true);hinted=Float.NaN;super.surfaceDestroyed(holder) }
    override fun onAttachedToWindow() {
        super.onAttachedToWindow()
        scope=CoroutineScope(SupervisorJob()+Dispatchers.Main.immediate)
        displays.registerDisplayListener(displayListener,Handler(Looper.getMainLooper()))
        readDisplay();dirty=true;restartMeasurement();schedule()
    }
    override fun onDetachedFromWindow() {
        unschedule();hint(clear=true);epoch++;meter.reset(System.nanoTime(),false)
        measurement?.cancel();scope?.cancel();scope=null
        displays.unregisterDisplayListener(displayListener)
        super.onDetachedFromWindow()
    }
    override fun onVisibilityAggregated(isVisible: Boolean) {
        super.onVisibilityAggregated(isVisible)
        val changed=visible!=isVisible
        visible=isVisible
        if(!initialized || !changed) return
        if(!isVisible) unschedule() else { dirty=true;pacing.resetCadence();schedule() }
        restartMeasurement();publish();hint()
    }
    override fun onPause() {
        if(!resumed) return
        resumed=false;unschedule();restartMeasurement();publish();hint(clear=true);super.onPause()
    }
    override fun onResume() {
        if(released) return
        if(resumed) return
        super.onResume();resumed=true;pacing.restart(System.nanoTime());dirty=true
        readDisplay();restartMeasurement();schedule();hint()
    }
    fun releaseScene() {
        if(released) return
        queueEvent { scene.release() }
        onPause();released=true
    }
}

private class PendulumRenderer(private val engine: AudioEngine, private val meter: FrameDeliveryMeter,
    private val failure: () -> Unit): GLSurfaceView.Renderer {
    private val scene=KineticGlScene()
    private var ready=false
    override fun onSurfaceCreated(gl: GL10?,config: EGLConfig?) {
        try { scene.create(); ready=true } catch (_: Exception) { ready=false; scene.release(); failure() }
    }
    override fun onSurfaceChanged(gl: GL10?,width: Int,height: Int) { scene.resize(width,height) }
    override fun onDrawFrame(gl: GL10?) {
        meter.record(System.nanoTime())
        if(ready) try {
            scene.render(engine.composition,engine.positionNanos(),engine::phase,engine::angle,engine::noteEvents)
        } catch (_: Exception) { ready=false;scene.release();failure() }
    }
    fun release() { scene.release(); ready=false }
}
