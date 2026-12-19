package com.kineticmusic.pendulum.face

import android.content.Context
import android.graphics.*
import android.os.*
import android.util.Size
import android.util.Rational
import androidx.camera.core.*
import androidx.camera.lifecycle.ProcessCameraProvider
import androidx.camera.effects.OverlayEffect
import androidx.camera.core.resolutionselector.*
import androidx.core.view.doOnLayout
import androidx.camera.video.*
import androidx.camera.view.PreviewView
import androidx.core.content.ContextCompat
import androidx.lifecycle.LifecycleOwner
import com.google.mediapipe.framework.image.BitmapImageBuilder
import com.google.mediapipe.framework.image.MPImage
import com.google.mediapipe.tasks.core.BaseOptions
import com.google.mediapipe.tasks.core.Delegate
import com.google.mediapipe.tasks.vision.core.RunningMode
import com.google.mediapipe.tasks.vision.facelandmarker.FaceLandmarker
import java.nio.ByteBuffer
import java.util.concurrent.Executors
import java.util.concurrent.atomic.AtomicBoolean
import kotlin.math.ceil

data class FaceCameraSample(val observation: FaceObservation,val width: Int,val height: Int,val inferenceMs: Double,
    val points: List<Pair<Float,Float>> = emptyList(),val cameraTimestampNs: Long=0L,
    val uprightToSensor: Matrix=Matrix(),val frameToResultMs: Double=0.0)
/** One inference in flight, reusable RGBA bitmaps; ImageProxy always closes on the analyzer. */
class FaceCameraSession(private val context: Context,private val owner: LifecycleOwner,private val previewView: PreviewView,
    val token: Long,val originNanos: Long,private val frontRequested: Boolean=true,
    private val onReady: (Boolean,VideoCapture<Recorder>?)->Unit,private val onFrame: (FaceCameraSample)->Unit,
    private val onError: (Boolean)->Unit): AutoCloseable {
    private val executor=Executors.newSingleThreadExecutor()
    private val overlayThread=HandlerThread("FaceCameraOverlay").apply { start() }
    private val overlay=FaceCameraOverlay(context,originNanos)
    private val effect=OverlayEffect(CameraEffect.PREVIEW or CameraEffect.VIDEO_CAPTURE,2,Handler(overlayThread.looper)) { error ->
        android.util.Log.e("FaceMusicCamera","Overlay failed",error)
        main.post { if(!closed) onError(false) }
    }.apply { setOnDrawListener(overlay::draw) }
    private var cameraTimestampNs=0L
    private var captureArrivalNs=0L
    private var uprightToSensor=Matrix()
    fun overlayCommands(events: List<FaceMusicCommand>)=overlay.commands(events)
    fun overlayMix(mix: FaceMix)=overlay.configure(mix)
    fun renderSample(sample: FaceCameraSample) {
        if(closed) return
        overlay.add(sample)
        // The bounded texture queue releases EVERY camera frame in order when full. Calling
        // drawFrameAsync for sparse inference results discards intervening frames and caps video FPS.
        // OnDraw resolves the result against each released frame's original sensor timestamp.
    }
    val renderedFrameUs get()=overlay.lastFrameUs
    private val main=Handler(Looper.getMainLooper())
    @Volatile private var closed=false
    private var provider: ProcessCameraProvider?=null
    private var cameraBound=false;private var ready=false;private var previewReadyMs=0.0
    private fun maybeReady() {
        if(closed || !cameraBound || ready) return
        // Readiness follows this generation's actual effect draw, not merely model input delivery.
        if(results>0 && (!recordingSupported || overlay.completedFrames>0)) {
            ready=true;previewReadyMs=(SystemClock.elapsedRealtimeNanos()-originNanos)/1e6
            onReady(front,capture)
        }
    }
    private var landmarker: FaceLandmarker?=null
    private var preview: Preview?=null;private var analysis: ImageAnalysis?=null;private var capture: VideoCapture<Recorder>?=null
    private val busy=AtomicBoolean(false)
    private var raw: Bitmap?=null;private var upright: Bitmap?=null;private var packed: ByteBuffer?=null
    private var mpInput: MPImage?=null
    private val matrix=Matrix();private var lastTimestamp=-1L;private var submittedAt=0L
    private var crop=RectF()
    
    @Volatile private var firstAnalysisNs=0L
    @Volatile private var lastAnalysisNs=0L
    @Volatile private var firstResultNs=0L
    @Volatile private var lastResultNs=0L
    var frames=0L;private set
    var dropped=0L;private set
    var results=0L;private set
    var front=true;private set
    var recordingSupported=false;private set
    private val latencies=ArrayList<Double>(4096)
    fun diagnostics(): Map<String,Any> {
        val data=synchronized(latencies) { latencies.sorted() }
        fun p(q: Double)=if(data.isEmpty()) 0.0 else data[(ceil(q*data.size).toInt()-1).coerceAtLeast(0)]
        val elapsed=(lastAnalysisNs-firstAnalysisNs)/1e9
        val resultSpan=(lastResultNs-firstResultNs)/1e9
        return mapOf("frames" to frames,"results" to results,"droppedBusy" to dropped,
            "analysisFps" to (if(elapsed>0) (frames-1)/elapsed else 0.0),
            "resultFps" to (if(resultSpan>0) (results-1)/resultSpan else 0.0),"analysisWindowSeconds" to elapsed,
            "inferenceP50Ms" to p(.5),"inferenceP95Ms" to p(.95),"inferenceMaxMs" to p(1.0),"delegate" to "CPU","front" to front,"recordingSupported" to recordingSupported,"effectQueueDepth" to 2,
            "previewReadyMs" to previewReadyMs)+overlay.diagnostics()
    }
    fun start() {
        executor.execute {
            try {
                val options=FaceLandmarker.FaceLandmarkerOptions.builder()
                    .setBaseOptions(BaseOptions.builder().setModelAssetPath("face_landmarker.task").setDelegate(Delegate.CPU).build())
                    .setRunningMode(RunningMode.LIVE_STREAM).setNumFaces(1).setOutputFaceBlendshapes(true).setOutputFacialTransformationMatrixes(true)
                    .setMinFaceDetectionConfidence(.65f).setMinFacePresenceConfidence(.65f).setMinTrackingConfidence(.65f)
                    .setResultListener { result,_ ->
                        try {
                            if(!closed) {
                                val latency=(SystemClock.elapsedRealtimeNanos()-submittedAt)/1e6
                                synchronized(latencies) { if(latencies.size<4096) latencies.add(latency) }
                                results++
                                lastResultNs=SystemClock.elapsedRealtimeNanos()
                                if(firstResultNs==0L) firstResultNs=lastResultNs
                                val stamp=result.timestampMs()*1000
                                val landmarks=result.faceLandmarks().firstOrNull()
                                val scores=result.faceBlendshapes().orElse(emptyList()).firstOrNull()?.associate { it.categoryName() to it.score() } ?: emptyMap()
                                fun score(name: String)=scores[name] ?: 0f
                                val transform=result.facialTransformationMatrixes().orElse(emptyList()).firstOrNull()
                                // Matrix is column-major; subject yaw is independent of front preview mirroring.
                                val yaw=transform?.let { Math.toDegrees(kotlin.math.atan2(it[8].toDouble(),it[10].toDouble())).toFloat() } ?: 0f
                                val observation=FaceObservation(stamp,landmarks!=null,
                                    (score("mouthSmileLeft")+score("mouthSmileRight"))*.5f,score("jawOpen"),
                                    maxOf(score("browInnerUp"),(score("browOuterUpLeft")+score("browOuterUpRight"))*.5f),
                                    score("eyeBlinkLeft"),score("eyeBlinkRight"),yaw)
                                val bitmap=upright
                                val sample=FaceCameraSample(observation,bitmap?.width ?: 1,bitmap?.height ?: 1,latency,
                                    landmarks?.map { it.x() to it.y() } ?: emptyList(),cameraTimestampNs,
                                    Matrix(uprightToSensor),(SystemClock.elapsedRealtimeNanos()-captureArrivalNs)/1e6)
                                main.post { if(!closed) { onFrame(sample);maybeReady() } }
                            }
                        } finally { busy.set(false) }
                    }.setErrorListener { error -> android.util.Log.e("FaceMusicCamera","Inference failed",error);busy.set(false);main.post { if(!closed) onError(true) } }.build()
                landmarker=FaceLandmarker.createFromOptions(context,options)
                main.post { if(!closed) bind() }
            } catch(error: Throwable) { android.util.Log.e("FaceMusicCamera","Model load failed",error);main.post { if(!closed) onError(true) } }
        }
    }
    @Suppress("DEPRECATION")
    private fun bind() {
        if(closed) return
        if(!previewView.isAttachedToWindow) { onError(false);return }
        if(previewView.width==0 || previewView.height==0) { previewView.doOnLayout { if(!closed) bind() };return }
        val future=ProcessCameraProvider.getInstance(context)
        future.addListener({
            if(closed) return@addListener
            try {
                val p=future.get();provider=p
                val preferred=if(frontRequested) CameraSelector.DEFAULT_FRONT_CAMERA else CameraSelector.DEFAULT_BACK_CAMERA
                val fallback=if(frontRequested) CameraSelector.DEFAULT_BACK_CAMERA else CameraSelector.DEFAULT_FRONT_CAMERA
                val selector=if(p.hasCamera(preferred)) preferred else if(p.hasCamera(fallback)) fallback else throw IllegalStateException("No camera")
                front=selector==CameraSelector.DEFAULT_FRONT_CAMERA
                val rotation=previewView.display?.rotation ?: android.view.Surface.ROTATION_0
                // Prefer HD. Stream sharing/vendor constraints can negotiate higher; QA reports actual sizes.
                val pv=Preview.Builder().setResolutionSelector(ResolutionSelector.Builder()
                    .setAspectRatioStrategy(AspectRatioStrategy.RATIO_16_9_FALLBACK_AUTO_STRATEGY)
                    .setResolutionStrategy(ResolutionStrategy(Size(1280,720),ResolutionStrategy.FALLBACK_RULE_CLOSEST_LOWER_THEN_HIGHER)).build())
                    .setTargetRotation(rotation).build().also { preview=it;it.setSurfaceProvider(previewView.surfaceProvider) }
                val a=ImageAnalysis.Builder().setResolutionSelector(ResolutionSelector.Builder()
                    .setAspectRatioStrategy(AspectRatioStrategy.RATIO_4_3_FALLBACK_AUTO_STRATEGY)
                    .setResolutionStrategy(ResolutionStrategy(Size(480,360),ResolutionStrategy.FALLBACK_RULE_CLOSEST_LOWER_THEN_HIGHER)).build()).setTargetRotation(rotation)
                    .setBackpressureStrategy(ImageAnalysis.STRATEGY_KEEP_ONLY_LATEST).setOutputImageFormat(ImageAnalysis.OUTPUT_IMAGE_FORMAT_RGBA_8888)
                    .build().also { analysis=it;it.setAnalyzer(executor,::analyze) }
                var bound=false
                for(quality in listOf(Quality.HD,Quality.SD)) {
                    try {
                        val recorder=Recorder.Builder().setQualitySelector(QualitySelector.from(quality,FallbackStrategy.lowerQualityOrHigherThan(quality))).build()
                        val vc=VideoCapture.Builder(recorder).setTargetRotation(rotation)
                            .setMirrorMode(MirrorMode.MIRROR_MODE_ON_FRONT_ONLY).build()
                        // Same viewport crops Preview / Analysis / Video consistently for the overlay.
                        val builder=UseCaseGroup.Builder().addUseCase(pv).addUseCase(a).addUseCase(vc).addEffect(effect)
                        builder.setViewPort(ViewPort.Builder(Rational(previewView.width,previewView.height),rotation).setScaleType(ViewPort.FILL_CENTER).build())
                        p.bindToLifecycle(owner,selector,builder.build())
                        capture=vc;recordingSupported=true;bound=true;break
                    } catch(_: Exception) { p.unbind(pv,a);capture?.let { p.unbind(it) };capture=null }
                }
                if(!bound) {
                    val group=UseCaseGroup.Builder().addUseCase(pv).addUseCase(a)
                        .setViewPort(ViewPort.Builder(Rational(previewView.width,previewView.height),rotation).setScaleType(ViewPort.FILL_CENTER).build()).build()
                    p.bindToLifecycle(owner,selector,group);recordingSupported=false
                }
                cameraBound=true;maybeReady()
            } catch(error: Exception) { android.util.Log.e("FaceMusicCamera","Camera bind failed",error);onError(false) }
        },ContextCompat.getMainExecutor(context))
    }
    private fun analyze(image: ImageProxy) {
        try {
            if(closed) return
            frames++
            val arrived=SystemClock.elapsedRealtimeNanos()
            lastAnalysisNs=arrived;if(firstAnalysisNs==0L) firstAnalysisNs=arrived
            if(!busy.compareAndSet(false,true)) { dropped++;return }
            try {
                val w=image.width;val h=image.height;val plane=image.planes[0]
                if(raw?.width!=w || raw?.height!=h) {
                    raw?.recycle();raw=Bitmap.createBitmap(w,h,Bitmap.Config.ARGB_8888)
                    packed=ByteBuffer.allocateDirect(w*h*4)
                }
                val buffer=checkNotNull(packed);buffer.clear()
                val source=plane.buffer.duplicate()
                for(row in 0 until h) { source.limit(source.capacity());source.position(row*plane.rowStride);source.limit(source.position()+w*4);buffer.put(source) }
                buffer.flip();raw!!.copyPixelsFromBuffer(buffer)
                val rotation=image.imageInfo.rotationDegrees
                val uw=if(rotation%180==0) w else h;val uh=if(rotation%180==0) h else w
                if(upright?.width!=uw || upright?.height!=uh) {
                    mpInput?.close();upright=Bitmap.createBitmap(uw,uh,Bitmap.Config.ARGB_8888)
                    mpInput=BitmapImageBuilder(upright!!).build()
                }
                matrix.reset();matrix.postTranslate(-w/2f,-h/2f);matrix.postRotate(rotation.toFloat());matrix.postTranslate(uw/2f,uh/2f)
                crop=RectF(image.cropRect);matrix.mapRect(crop)
                val bufferToSensor=Matrix()
                check(image.imageInfo.sensorToBufferTransformMatrix.invert(bufferToSensor)) { "Noninvertible sensor transform" }
                val uprightToRaw=Matrix();check(matrix.invert(uprightToRaw))
                uprightToSensor=Matrix().apply { setConcat(bufferToSensor,uprightToRaw) }
                cameraTimestampNs=image.imageInfo.timestamp;captureArrivalNs=arrived
                Canvas(upright!!).drawBitmap(raw!!,matrix,null)
                // Include packing/rotation in result age, rather than pretending inference input is newer.
                val timestamp=maxOf(lastTimestamp+1,(arrived-originNanos)/1_000_000)
                lastTimestamp=timestamp;submittedAt=SystemClock.elapsedRealtimeNanos()
                landmarker!!.detectAsync(checkNotNull(mpInput),timestamp)
            } catch(error: Exception) { android.util.Log.e("FaceMusicCamera","Frame failed",error);busy.set(false);main.post { if(!closed) onError(true) } }
        } finally { image.close() }
    }
    override fun close()=closeAfter { }
    fun closeAfter(done: ()->Unit) {
        if(closed) { main.post(done);return };closed=true
        analysis?.clearAnalyzer()
        val cases=listOfNotNull(preview,analysis,capture).toTypedArray()
        provider?.unbind(*cases)
        executor.execute {
            runCatching { landmarker?.close() };landmarker=null
            raw?.recycle();mpInput?.close();mpInput=null;raw=null;upright=null;packed=null
            effect.close();overlay.clear();overlayThread.quitSafely()
            main.post(done)
        }
        executor.shutdown()
    }
}
