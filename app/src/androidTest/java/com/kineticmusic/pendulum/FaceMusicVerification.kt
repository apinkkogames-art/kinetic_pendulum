package com.kineticmusic.pendulum

import android.app.Instrumentation
import android.content.Intent
import android.graphics.Bitmap
import android.media.*
import android.net.Uri
import android.os.*
import android.view.accessibility.AccessibilityNodeInfo
import android.widget.FrameLayout
import androidx.activity.compose.setContent
import androidx.camera.view.PreviewView
import androidx.compose.foundation.layout.*
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.key
import androidx.compose.material3.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.unit.Density
import androidx.lifecycle.ViewModelProvider
import com.kineticmusic.pendulum.face.*
import com.kineticmusic.pendulum.hand.HandRecordingStore
import com.kineticmusic.pendulum.ui.*
import com.kineticmusic.pendulum.music.*
import com.google.mediapipe.tasks.core.BaseOptions
import com.google.mediapipe.tasks.vision.facelandmarker.FaceLandmarker
import com.google.mediapipe.tasks.vision.core.RunningMode
import com.google.mediapipe.framework.image.BitmapImageBuilder
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.runBlocking
import org.json.*
import java.io.File
import java.security.MessageDigest
import kotlin.math.abs

/** Real physical-device pipeline, explicitly synthetic musical measurements unless owner mode.
 * Private QA files remain outside DELTA. No owner creations or old recordings are modified. */
class FaceMusicVerification: Instrumentation() {
    private val app get()=targetContext.applicationContext as PendulumApplication
    private val out get()=File(app.filesDir,"07_qa").apply { mkdirs() }
    private lateinit var activity: MainActivity
    private lateinit var vm: PendulumViewModel
    private var studio: FaceStudioController?=null
    private var mode="pipeline30"
    override fun onCreate(arguments: Bundle?) { super.onCreate(arguments);mode=arguments?.getString("mode") ?: mode;start() }
    private fun await(seconds: Int=60,p: ()->Boolean) { val end=System.nanoTime()+seconds*1_000_000_000L;while(!p()) { check(System.nanoTime()<end) { "Timeout $mode, stage=${studio?.state?.value?.stage}" };Thread.sleep(25) } }
    private fun digest(bytes: ByteArray)=MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }
    override fun onStart() {
        val report=JSONObject().put("mode",mode).put("device",Build.MODEL).put("api",Build.VERSION.SDK_INT)
            .put("opticalFaceUat","PENDING_OWNER_REAL_FACE").put("acousticUat","PENDING_OWNER_LISTENING")
        val before=runBlocking { app.repository.creations.first() }.sortedBy { it.id }
        val recordings=HandRecordingStore(app).list().map { it.uri.toString() }.sorted()
        try {
            activity=startActivitySync(Intent(targetContext,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) as MainActivity
            runOnMainSync { vm=ViewModelProvider(activity)[PendulumViewModel::class.java];vm.engine.pause() }
            if(mode=="ui") ui(report) else if(mode=="core") core(report) else if(mode=="cycles") cycles(report) else if(mode=="owner") owner(report)
            else pipeline(mode.removePrefix("pipeline").toInt(),report)
            report.put("status","PASS_EXECUTED_ASSERTIONS_OWNER_PENDING")
        } catch(e: Throwable) { report.put("status","FAIL").put("error",android.util.Log.getStackTraceString(e)) }
        finally {
            runOnMainSync { studio?.close();if(::vm.isInitialized) vm.engine.pause() }
            if(::vm.isInitialized) await(10) { !vm.engine.playing }
            if(::activity.isInitialized) runOnMainSync { activity.finish() }
            val after=runBlocking { app.repository.creations.first() }.sortedBy { it.id }
            val afterRecordings=HandRecordingStore(app).list().map { it.uri.toString() }.sorted()
            report.put("ownerRowsExact",before==after).put("ownerRowCount",before.size).put("handRecordingUrisExact",recordings==afterRecordings).put("handRecordingCount",recordings.size)
            if(before!=after || recordings!=afterRecordings) report.put("status","FAIL")
            File(out,"$mode.json").writeText(report.toString(2))
        }
        finish(if(report.optString("status").startsWith("PASS")) 0 else 1,Bundle().apply { putString("stream",report.toString()) })
    }
    private fun core(report: JSONObject) {
        val options=FaceLandmarker.FaceLandmarkerOptions.builder().setBaseOptions(BaseOptions.builder().setModelAssetPath("face_landmarker.task").build())
            .setRunningMode(RunningMode.IMAGE).setNumFaces(1).setOutputFaceBlendshapes(true).setOutputFacialTransformationMatrixes(true).build()
        val bitmap=Bitmap.createBitmap(256,256,Bitmap.Config.ARGB_8888)
        FaceLandmarker.createFromOptions(app,options).use { model->BitmapImageBuilder(bitmap).build().use { input->check(model.detect(input).faceLandmarks().isEmpty()) } }
        bitmap.recycle();report.put("realBundledModelLoaded",true).put("blankFixtureNoFace",true)
        val store=FacePresetStore(app);val initial=runBlocking { store.list() };var id: String?=null
        try {
            val mix=FaceMix(factoryId="velvet_heart",name="PHASE07_QA_${System.nanoTime()}",bpm=80,transpose=2,register=12,gains=listOf(20,70,90),muted=listOf(false,true,false))
            val saved=runBlocking { store.save(mix) };id=saved.id
            val fresh=FacePresetStore(app);check(runBlocking { fresh.list() }.single { it.id==saved.id }.mix==mix)
            check(FaceMixCodec.decode(FaceMixCodec.encode(mix))==mix)
            runBlocking { fresh.delete(saved.id) };id=null
            check(runBlocking { store.list() }==initial);report.put("customSaveReopenDeleteExact",true)
        } finally { id?.let { runBlocking { store.delete(it) } } }
        val original=FacePresetScoreCatalog.entries.first().fingerprint();check(original==FacePresetScoreCatalog.entries.first().fingerprint())
        report.put("factoryCount",FacePresetScoreCatalog.entries.size).put("roomSchema",1)
    }
    private fun attach(synthetic: Boolean=true): Pair<FaceStudioController,PreviewView> {
        lateinit var c: FaceStudioController;lateinit var preview: PreviewView
        runOnMainSync {
            c=FaceStudioController(app,vm.engine);studio=c;c.syntheticInput=synthetic
            preview=PreviewView(activity).apply { implementationMode=PreviewView.ImplementationMode.COMPATIBLE;scaleType=PreviewView.ScaleType.FILL_CENTER }
            activity.setContentView(FrameLayout(activity).apply { addView(preview,FrameLayout.LayoutParams(-1,-1)) })
        }
        await(10) { preview.isAttachedToWindow && preview.width>0 }
        runOnMainSync { c.start(activity,preview) }
        await(60) { c.state.value.stage in listOf(FaceStage.LIVE,FaceStage.ERROR) };check(c.state.value.stage==FaceStage.LIVE)
        check(c.state.value.cameraReady)
        return c to preview
    }
    private fun pipeline(seconds: Int,report: JSONObject) {
        require(seconds in listOf(15,30,60,120))
        val (c,_)=attach()
        // Calibration and neutral fixture only after this generation's real AudioTrack is ready.
        val until=System.nanoTime()+1_600_000_000L
        while(System.nanoTime()<until) { runOnMainSync { c.fixture(FaceObservation(c.elapsedUs)) };Thread.sleep(67) }
        runOnMainSync { c.startRecording() };await(30) { c.state.value.stage==FaceStage.RECORDING }
        val start=SystemClock.elapsedRealtimeNanos()
        while((SystemClock.elapsedRealtimeNanos()-start)/1e9<seconds) {
            val t=(SystemClock.elapsedRealtimeNanos()-start)/1e9
            val phase=t%(seconds/2.0)
            val smile=if(phase>=2 && phase<seconds/2.0-1.5) .95f else 0f
            val expressive=smile>0 && phase>3.5
            runOnMainSync { c.fixture(FaceObservation(c.elapsedUs,smile=smile,jaw=if(expressive) .8f else 0f,brow=if(expressive) .7f else 0f,
                yaw=if(smile==0f) 0f else when { phase>7->-25f;phase>5->0f;phase>3->25f;else->0f },
                eyeLeft=if(phase in 4.0..4.9) .95f else 0f,eyeRight=if(phase in 4.0..4.9) .95f else 0f)) }
            Thread.sleep(67)
        }
        runOnMainSync { c.stopRecording() }
        await(120) { c.state.value.stage in listOf(FaceStage.DESTINATION,FaceStage.ERROR) }
        check(c.state.value.stage==FaceStage.DESTINATION) { "Finalize status=${c.state.value.status}" }
        await(10) { !vm.engine.playing };report.put("audio",JSONObject(vm.engine.diagnosticsJson()))
        val proof=checkNotNull(c.lastProof);report.put("media",JSONObject().put("durationUs",proof.durationUs).put("videoSamples",proof.videoSamples).put("audioSamples",proof.audioSamples)
            .put("width",proof.width).put("height",proof.height).put("pcmPeak",proof.pcmPeak).put("pcmSha256",proof.pcmSha256).put("audioVideoEndpointGapUs",abs(proof.lastAudioUs-proof.lastVideoUs)))
        report.put("camera",JSONObject(c.lastCameraDiagnostics)).put("recordOriginSpreadUs",c.clockSpreadUs).put("recordOriginAbsoluteUncertainty","NOT_OPTICALLY_VALIDATED")
        val commands=c.ledgerForTest();report.put("startCommands",commands.count { it.kind==FaceCommandKind.MUSIC_START }).put("stopCommands",commands.count { it.kind==FaceCommandKind.MUSIC_STOP })
        check(commands.count { it.kind==FaceCommandKind.MUSIC_START }>=2)
        runOnMainSync { c.saveRecording() };await(60) { c.state.value.stage in listOf(FaceStage.RESULT,FaceStage.DESTINATION) }
        check(c.state.value.stage==FaceStage.RESULT)
        val row=checkNotNull(c.state.value.result);report.put("qaUri",row.uri.toString())
        val file=File(out,"$mode.mp4");app.contentResolver.openInputStream(row.uri)!!.use { input->file.outputStream().use { input.copyTo(it) } }
        FaceRecordingMux().verify(file);videoTiming(file,report)
        val wav=File(out,"$mode.wav");runOnMainSync { c.exportWav(Uri.fromFile(wav)) }
        await(90) { c.state.value.stage!=FaceStage.SAVING };check(wav.length()>44)
        val data=wav.readBytes();check(data.copyOfRange(0,4).decodeToString()=="RIFF");check(data.copyOfRange(44,44+48000).all { it==0.toByte() })
        check((44 until data.size).any { data[it]!=0.toByte() });report.put("wavBytes",wav.length()).put("wavSha256",digest(data)).put("wavFirst250msExactSilence",true)
        val qa=FaceRecordingStore(app);check(qa.list().any { it.uri==row.uri })
        // Only this uniquely created QA URI is deleted, after saving optional technical evidence.
        check(qa.deleteSaved(row.uri));check(qa.list().none { it.uri==row.uri });report.put("ownQaGallerySaveListDelete",true)
        report.put("audioSource","SYNTHETIC_FACE_MEASUREMENTS_REAL_SCORE_RENDERER_REAL_CAMERAX_NO_MIC")
    }
    private fun videoTiming(file: File,report: JSONObject) {
        val x=MediaExtractor();x.setDataSource(file.path)
        try {
            val video=(0 until x.trackCount).single { x.getTrackFormat(it).getString(MediaFormat.KEY_MIME)=="video/avc" }
            x.selectTrack(video);val gaps=ArrayList<Long>();var previous=-1L;var count=0
            while(x.sampleTime>=0) { val t=x.sampleTime;if(previous>=0) { check(t>previous);gaps+=t-previous };previous=t;count++;x.advance() }
            gaps.sort();check(gaps.isNotEmpty())
            report.put("videoPts",JSONObject().put("frames",count).put("p50GapMs",gaps[gaps.size/2]/1000.0)
                .put("p95GapMs",gaps[((gaps.size-1)*.95).toInt()]/1000.0).put("maxGapMs",gaps.last()/1000.0).put("actualFps",(count-1)*1e6/previous))
        } finally { x.release() }
    }
    private fun all(n: AccessibilityNodeInfo): List<AccessibilityNodeInfo> = listOf(n)+(0 until n.childCount).flatMap { n.getChild(it)?.let(::all) ?: emptyList() }
    private fun nodes(): List<AccessibilityNodeInfo> { uiAutomation.clearCache();return uiAutomation.rootInActiveWindow?.let(::all) ?: emptyList() }
    private fun tap(text: String) {
        var found: AccessibilityNodeInfo?=null
        await(15) {
            val all=nodes();found=all.firstOrNull { it.text?.toString()==text && it.isVisibleToUser }
            if(found==null) all.firstOrNull { it.isScrollable && it.isVisibleToUser }?.performAction(AccessibilityNodeInfo.ACTION_SCROLL_FORWARD)
            found!=null
        }
        var node=checkNotNull(found)
        while(!node.isClickable && node.parent!=null) node=node.parent
        check(node.performAction(AccessibilityNodeInfo.ACTION_CLICK))
    }
    private fun ui(report: JSONObject) {
        val cases=JSONArray()
        for(width in listOf(360,393)) for(font in listOf(1f,1.3f)) {
            runOnMainSync { studio?.close();studio=FaceStudioController(app,vm.engine)
                val density=activity.resources.displayMetrics.widthPixels.toFloat()/width
                activity.setContent { MaterialTheme(colorScheme=darkColorScheme(),typography=StudioTypography) {
                    CompositionLocalProvider(LocalDensity provides Density(density,font),LocalContentColor provides White) {
                        key(width,font) { Box(Modifier.fillMaxSize().systemBarsPadding()) { FaceMusicScreen(vm,studio) { } } }
                    }
                } }
            }
            await(15) { nodes().any { it.text?.toString()==app.getString(R.string.face_tagline) } }
            check(nodes().any { it.text?.toString()==app.getString(R.string.hand_start_camera) })
            tap(app.getString(R.string.hand_help));await(10) { nodes().any { it.contentDescription?.toString()==app.getString(R.string.face_guide_title_1) } }
            Thread.sleep(700) // Inspect the expanded sheet, not its first animation frame.
            File(out,"guide_${width}_${font}.png").outputStream().use { stream->uiAutomation.takeScreenshot().apply { compress(Bitmap.CompressFormat.PNG,100,stream);recycle() } }
            tap(app.getString(R.string.face_detailed_guide));await(10) {
                val all=nodes();val visible=all.any { it.text?.toString()==app.getString(R.string.face_howto) }
                if(!visible) all.firstOrNull { it.isScrollable && it.isVisibleToUser }?.performAction(AccessibilityNodeInfo.ACTION_SCROLL_FORWARD)
                visible
            }
            tap(app.getString(R.string.dismiss));tap(app.getString(R.string.face_customize))
            await(10) { nodes().any { it.text?.toString()==app.getString(R.string.face_name) } }
            File(out,"ui_${width}_${font}.png").outputStream().use { stream->uiAutomation.takeScreenshot().apply { compress(Bitmap.CompressFormat.PNG,100,stream);recycle() } }
            cases.put(JSONObject().put("widthDp",width).put("fontScale",font).put("hubHelpCustomize",true).put("originalIllustratedGuide",true))
        }
        report.put("cases",cases).put("systemDisplayOrFontSettingsChanged",false)
    }
    private fun cycles(report: JSONObject) {
        repeat(20) { i->val (c,preview)=attach()
            check(c.state.value.recordingAvailable)
            if(i%5==0) { runOnMainSync { c.switchCamera(activity,preview) };await(60) { c.state.value.stage in listOf(FaceStage.LIVE,FaceStage.ERROR) };check(c.state.value.stage==FaceStage.LIVE) }
            runOnMainSync { c.close() };check(!c.state.value.cameraReady);await(15) { !vm.engine.playing };Thread.sleep(300)
        }
        report.put("realCameraOpenCloseCycles",20).put("cameraFlips",4)
    }
    private fun owner(report: JSONObject) {
        lateinit var c: FaceStudioController
        runOnMainSync {
            c=FaceStudioController(app,vm.engine);studio=c
            activity.setContent { MaterialTheme(colorScheme=darkColorScheme(),typography=StudioTypography) {
                CompositionLocalProvider(LocalContentColor provides White) {
                    Box(Modifier.fillMaxSize().systemBarsPadding()) { FaceMusicScreen(vm,c) { } }
                }
            } }
        }
        await(20) { nodes().any { it.text?.toString()==app.getString(R.string.hand_start_camera) } }
        tap(app.getString(R.string.hand_start_camera))
        await(60) { c.state.value.stage in listOf(FaceStage.LIVE,FaceStage.ERROR) };check(c.state.value.stage==FaceStage.LIVE)
        val stop=File(out,"owner_stop");if(stop.exists()) stop.delete()
        File(out,"owner_ready.json").writeText("{\"ready\":true,\"optical\":true}")
        val end=System.nanoTime()+180_000_000_000L
        while(!stop.exists() && System.nanoTime()<end) {
            val live=c.state.value
            File(out,"owner_live.json").writeText(JSONObject().put("stage",live.stage.name).put("cameraConnected",live.cameraReady)
                .put("readyToSmile",live.performanceReady).put("controlStatus",app.getString(live.status))
                .put("gates",JSONObject(c.gestureDiagnosticsForTest())).toString())
            Thread.sleep(500)
        }
        val commands=c.ledgerForTest()
        runOnMainSync { c.interrupt() };await(10) { !vm.engine.playing }
        report.put("commands",JSONArray(commands.map { JSONObject().put("timeUs",it.timeUs).put("kind",it.kind.name).put("value",it.value) }))
            .put("audio",JSONObject(vm.engine.diagnosticsJson())).put("camera",JSONObject(c.lastCameraDiagnostics))
            .put("gestureGates",JSONObject(c.gestureDiagnosticsForTest())).put("ownerReportRequired",true)
    }
}
