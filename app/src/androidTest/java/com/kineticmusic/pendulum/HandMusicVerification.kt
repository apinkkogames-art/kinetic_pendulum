package com.kineticmusic.pendulum

import android.Manifest
import android.app.Instrumentation
import android.content.Intent
import android.content.pm.PackageManager
import android.content.res.Configuration
import android.os.Bundle
import android.view.ViewGroup
import android.widget.FrameLayout
import androidx.activity.compose.setContent
import androidx.camera.view.PreviewView
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.unit.Density
import androidx.lifecycle.ViewModelProvider
import com.kineticmusic.pendulum.hand.*
import com.kineticmusic.pendulum.music.*
import com.kineticmusic.pendulum.ui.*
import com.kineticmusic.pendulum.data.preferences
import androidx.datastore.preferences.core.*
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.runBlocking
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.security.MessageDigest

/** Separate test APK. Camera imagery/inference are real; musical test injections explicitly synthetic. */
class HandMusicVerification: Instrumentation() {
    private val app get()=targetContext.applicationContext as PendulumApplication
    private val out get()=File(app.filesDir,"06r2_qa").apply { mkdirs() }
    private var mode="camera";private lateinit var activity: MainActivity;private lateinit var vm: PendulumViewModel
    private var studio: HandStudioController?=null
    private val qaPublishedUris=ArrayList<android.net.Uri>()
    override fun onCreate(arguments: Bundle?) { super.onCreate(arguments);mode=arguments?.getString("mode") ?: mode;start() }
    private fun await(seconds: Int=45,test: ()->Boolean) {
        val end=System.nanoTime()+seconds*1_000_000_000L
        while(!test()) { check(System.nanoTime()<end) { "Timeout $mode stage=${studio?.state?.value?.stage} status=${studio?.state?.value?.status}" };Thread.sleep(30) }
    }
    private fun rowHash(): Pair<Int,String> {
        val rows=runBlocking { app.repository.creations.first() }.sortedBy { it.id }
        val raw=rows.joinToString("\n") { listOf(it.id,it.title,it.schemaVersion,it.createdAt,it.updatedAt,it.compositionJson).joinToString("\u0000") }
        return rows.size to MessageDigest.getInstance("SHA-256").digest(raw.toByteArray()).joinToString("") { "%02x".format(it) }
    }
    override fun onStart() {
        val report=JSONObject().put("mode",mode);val before=rowHash()
        val key=stringPreferencesKey("hand_studio_v1")
        val originalPreference=runBlocking { targetContext.preferences.data.first()[key] }
        try {
            activity=startActivitySync(Intent(targetContext,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) as MainActivity
            runOnMainSync { vm=ViewModelProvider(activity)[PendulumViewModel::class.java];vm.engine.pause() }
            if(mode=="camera") camera(report) else if(mode=="ui" || mode=="storage" || mode=="continuous-ui") ui(report) else if(mode=="pcm") pcm(report) else if(mode.startsWith("overlay")) overlay(report) else error("mode")
            val media=report.optJSONObject("media")
            val frames=media?.optInt("videoSamples",0) ?: report.optInt("videoSamples",0)
            val duration=media?.optLong("durationUs",0) ?: report.optLong("durationUs",0)
            val fps=if(duration>0) frames*1_000_000.0/duration else null
            if(fps!=null) report.put("encodedFpsEstimate",fps).put("visual15fpsBenchmarkMet",fps>=15)
            report.put("status",if(fps!=null && fps<15) "PARTIAL_FUNCTIONAL_ASSERTIONS_PASS_LOW_CAMERA_FPS_OWNER_PENDING"
                else "PASS_EXECUTED_ASSERTIONS_OWNER_PENDING")
        } catch(e: Throwable) { report.put("status","FAIL").put("error",android.util.Log.getStackTraceString(e)) }
        finally {
            runOnMainSync { studio?.close();if(::vm.isInitialized) vm.engine.pause();if(::activity.isInitialized) activity.finish() }
            qaPublishedUris.forEach { uri -> runCatching { HandRecordingStore(app).deleteCreatedUri(uri) } }
            runBlocking { targetContext.preferences.edit { if(originalPreference==null) it.remove(key) else it[key]=originalPreference } }
            val after=rowHash();report.put("ownerRowsExact",before==after).put("rowCount",before.first).put("rowSha256",before.second)
            if(before!=after) report.put("status","FAIL")
            File(out,"$mode.json").writeText(report.toString(2))
        }
        finish(if(report.getString("status").startsWith("PASS")) 0 else 1,Bundle().apply { putString("stream",report.toString()) })
    }
    private fun camera(report: JSONObject) {
        check(targetContext.checkSelfPermission(Manifest.permission.RECORD_AUDIO)!=PackageManager.PERMISSION_GRANTED)
        check(targetContext.checkSelfPermission(Manifest.permission.CAMERA)==PackageManager.PERMISSION_GRANTED) { "Owner camera permission required in app" }
        lateinit var preview: PreviewView
        runOnMainSync {
            vm.navigate("home")
            val host=FrameLayout(activity);preview=PreviewView(activity).apply { implementationMode=PreviewView.ImplementationMode.COMPATIBLE }
            host.addView(preview,FrameLayout.LayoutParams(-1,-1));activity.addContentView(host,ViewGroup.LayoutParams(-1,-1))
            studio=HandStudioController(app,vm.engine)
        }
        Thread.sleep(500)
        val c=studio!!
        runOnMainSync { c.start(activity,preview) }
        await { c.state.value.stage==HandStage.LIVE && c.state.value.sample!=null }
        check(c.state.value.recordingAvailable) { "Camera combination cannot record" }
        val initial=c.state.value.sample!!
        report.put("realInference",JSONObject().put("landmarksDetected",initial.frame.hands.size).put("width",initial.width).put("height",initial.height))
        report.put("opticalGestureUat","NOT_RUN_NO_PHYSICAL_HAND_SOURCE")
        report.put("recordingMusicSource","EXPLICIT_SYNTHETIC_MUSIC_COMMANDS_NOT_OPTICAL_GESTURES")
        // Dispatch through the controller's production ledger/AudioEngine boundary, test only.
        val submit=c.javaClass.getDeclaredMethod("submit",List::class.java).apply { isAccessible=true }
        fun chord(count: Int) { runOnMainSync {
            val s=c.state.value.settings
            submit.invoke(c,listOf(MusicCommand(c.elapsedUs,CommandKind.CHORD,count,Chords.triad(count,s),s,Expression(brightness=s.brightness))))
        } }
        runOnMainSync { c.startRecording() }
        await { c.state.value.stage==HandStage.RECORDING }
        Thread.sleep(400);chord(1);Thread.sleep(10_000);chord(2);Thread.sleep(10_000);chord(5);Thread.sleep(10_000)
        val musicLedger=(c.javaClass.getDeclaredField("ledger").apply { isAccessible=true }.get(c) as MusicLedger)
        val recordedEvents=musicLedger.snapshot()
        val recordStart=c.javaClass.getDeclaredField("recordStart").apply { isAccessible=true }.getLong(c)
        File(out,"recording_ledger.music").writeText(musicLedger.encode())
        runOnMainSync { c.stopRecording() }
        await(120) { c.state.value.stage==HandStage.DESTINATION || c.state.value.stage==HandStage.ERROR }
        check(c.state.value.stage==HandStage.DESTINATION)
        report.put("destinationBeforePublication",true)
        runOnMainSync { c.saveRecording() }
        await(120) { c.state.value.stage==HandStage.RESULT || c.state.value.stage==HandStage.ERROR }
        check(c.state.value.stage==HandStage.RESULT) { "Mux/finalization failed" }
        val entry=checkNotNull(c.state.value.result);val proof=checkNotNull(c.lastProof)
        qaPublishedUris+=entry.uri
        report.put("qaPublishedUri",entry.uri.toString()).put("qaPublishedName",entry.name)
        report.put("preAssertionMedia",JSONObject().put("durationUs",proof.durationUs).put("videoSamples",proof.videoSamples)
            .put("audioPackets",proof.audioSamples).put("pcmPeak",proof.pcmPeak))
        // Valid media/cleanup assertions continue even if pacing fails; the separate FPS
        // benchmark above makes the runner PARTIAL, never PASS at a low actual frame rate.
        check(proof.durationUs>=10_000_000 && proof.pcmPeak>.01f && proof.videoSamples>1 && proof.audioSamples>100) {
            "Media assertions: duration=${proof.durationUs} video=${proof.videoSamples} audio=${proof.audioSamples} peak=${proof.pcmPeak}"
        }
        val renderer=HandPcmRenderer(HandTimebase.recording(recordedEvents,recordStart,proof.durationUs))
        val expected=File(out,"recording_expected_s16le.pcm");val digest=MessageDigest.getInstance("SHA-256")
        expected.outputStream().use { sink ->
            var cursor=0L;val total=HandTimebase.frame(proof.durationUs)
            while(cursor<total) {
                val samples=FloatArray(minOf(137L,total-cursor).toInt());renderer.render(samples)
                val bytes=java.nio.ByteBuffer.allocate(samples.size*2).order(java.nio.ByteOrder.LITTLE_ENDIAN)
                for(sample in samples) bytes.putShort((sample.coerceIn(-1f,1f)*32767).toInt().toShort())
                digest.update(bytes.array());sink.write(bytes.array());cursor+=samples.size
            }
        }
        val secondSha=digest.digest().joinToString("") { "%02x".format(it) };check(secondSha==proof.pcmSha256)
        report.put("media",JSONObject().put("uri",entry.uri.toString()).put("durationUs",proof.durationUs).put("videoSamples",proof.videoSamples)
            .put("aacPackets",proof.audioSamples).put("width",proof.width).put("height",proof.height).put("firstVideoUs",proof.firstVideoUs)
            .put("firstAudioUs",proof.firstAudioUs).put("lastVideoUs",proof.lastVideoUs).put("lastAudioUs",proof.lastAudioUs)
            .put("pcmSha256",proof.pcmSha256).put("secondRenderExact",true).put("recordStartUs",recordStart)
            .put("pcmPeak",proof.pcmPeak).put("opticalSync","UNVERIFIED_EFFECT_FRAME_AND_RECORDING_STATS_ESTIMATE"))
        targetContext.contentResolver.openInputStream(entry.uri)!!.use { input -> File(out,"camera_generated_synth.mp4").outputStream().use { input.copyTo(it) } }
        report.put("camera",JSONObject(c.lastCameraDiagnostics)).put("latency",JSONObject(c.latencyDiagnostics))
        report.put("liveSynthAudio",JSONObject(vm.engine.diagnosticsJson())).put("schedulingLookaheadUs",vm.engine.handLookaheadUs)
        // Delete only this exact QA-published URI, after keeping separate optional evidence.
        check(targetContext.contentResolver.delete(entry.uri,null,null)==1)
        runOnMainSync { c.hub() }
        val cycles=JSONArray()
        repeat(20) { n ->
            runOnMainSync { c.start(activity,preview,front=n%2==0) }
            await { c.state.value.stage==HandStage.LIVE && c.state.value.sample!=null }
            Thread.sleep(250)
            runOnMainSync { c.hub() }
            await { !vm.engine.playing }
            cycles.put(JSONObject(c.lastCameraDiagnostics))
        }
        report.put("lifecycleCycles",cycles)
        fun currentInput(): File = c.javaClass.getDeclaredField("temp").apply { isAccessible=true }.get(c) as File
        fun ownedFilesGone(input: File)=!input.exists() && !File(input.parentFile,"final_${input.name}").exists()
        runOnMainSync { c.start(activity,preview) };await { c.state.value.stage==HandStage.LIVE && c.state.value.sample!=null }
        runOnMainSync { c.startRecording() };await { c.state.value.stage==HandStage.RECORDING };Thread.sleep(1100)
        val cancelledInput=currentInput()
        runOnMainSync { c.hub() }
        await(30) { ownedFilesGone(cancelledInput) && c.state.value.stage==HandStage.HUB }
        report.put("cancelTempCleanup",true)
        await { !vm.engine.playing }
        report.put("audio",JSONObject(vm.engine.diagnosticsJson()))
        // Cancel finalization, immediately request a new camera session, then await owned cleanup.
        runOnMainSync { c.start(activity,preview) };await { c.state.value.stage==HandStage.LIVE && c.state.value.sample!=null }
        runOnMainSync { c.startRecording() };await { c.state.value.stage==HandStage.RECORDING }
        val finalizingInput=currentInput()
        runOnMainSync { c.audition(1) };Thread.sleep(2500)
        runOnMainSync { c.audition(2) };Thread.sleep(3500)
        runOnMainSync { c.stopRecording() }
        await { c.state.value.stage==HandStage.FINALIZING || c.state.value.stage==HandStage.DESTINATION }
        var guarded=false
        runOnMainSync {
            val worker=c.javaClass.getDeclaredField("finalizing").apply { isAccessible=true }.get(c) as? kotlinx.coroutines.Job
            guarded=worker?.isActive==true
            c.hub()
            if(guarded) {
                c.start(activity,preview)
                check(c.state.value.stage !in listOf(HandStage.LIVE,HandStage.LOADING)) { "A new session started before cleanup" }
            }
        }
        await(45) { c.state.value.stage==HandStage.HUB }
        check(ownedFilesGone(finalizingInput))
        report.put("cancelFinalizationImmediateRestartGuardExercised",guarded).put("cancelFinalizationCleanup",true)
        val galleryBeforeEmpty=HandRecordingStore(app).list().map { it.uri }.toSet()
        runOnMainSync { c.start(activity,preview) };await { c.state.value.stage==HandStage.LIVE && c.state.value.sample!=null }
        runOnMainSync { c.startRecording() };await { c.state.value.stage==HandStage.RECORDING };Thread.sleep(6000)
        val emptyInput=currentInput()
        runOnMainSync { c.stopRecording() };await(45) { c.state.value.stage==HandStage.ERROR }
        check(c.state.value.status==R.string.hand_no_music)
        check(ownedFilesGone(emptyInput))
        check(HandRecordingStore(app).list().map { it.uri }.toSet()==galleryBeforeEmpty)
        report.put("emptyMusicRejectedWithoutPublication",true)
    }
    /** Secondary fixture: genuine camera/effect/encoder, synthetic moving landmarks ONLY in test APK. */
    private fun overlay(report: JSONObject) {
        val seconds=mode.removePrefix("overlay").toInt().coerceIn(15,60)
        check(targetContext.checkSelfPermission(Manifest.permission.CAMERA)==PackageManager.PERMISSION_GRANTED) { "Owner camera permission required in app" }
        lateinit var preview: PreviewView
        runOnMainSync {
            vm.navigate("home")
            val host=FrameLayout(activity)
            preview=PreviewView(activity).apply {
                implementationMode=PreviewView.ImplementationMode.COMPATIBLE;scaleType=PreviewView.ScaleType.FILL_CENTER
            }
            host.addView(preview,FrameLayout.LayoutParams(-1,-1));activity.addContentView(host,ViewGroup.LayoutParams(-1,-1))
        }
        Thread.sleep(500)
        val origin=android.os.SystemClock.elapsedRealtimeNanos()
        var capture: androidx.camera.video.VideoCapture<androidx.camera.video.Recorder>?=null
        var session: HandCameraSession?=null
        var failed=false;var latest: CameraSample?=null
        var received=0L
        val settings=HandSettings(program=Timbre.SYNTH)
        val events=ArrayList<MusicCommand>()
        runOnMainSync {
            session=HandCameraSession(app,activity,preview,8855,origin,true,
                onReady={ _,vc -> capture=vc },onFrame={ raw ->
                    received++
                    val t=raw.frame.timeUs/1e6
                    val shift=(kotlin.math.sin(t*.7)*.10).toFloat()
                    val points=MutableList(21) { Vec3(.5f+shift,.8f) }
                    points[0]=Vec3(.5f+shift,.8f)
                    for(finger in 0..4) for(joint in 1..4) {
                        points[1+finger*4+joint-1]=Vec3(.32f+finger*.08f+shift,.72f-joint*(.065f+(finger%2)*.01f))
                    }
                    val hand=HandObservation(raw.frame.timeUs,8855,PhysicalHand.LEFT,.99f,points,imageAspectRatio=raw.width.toFloat()/raw.height)
                    val sample=raw.copy(frame=HandFrame(raw.frame.timeUs,8855,listOf(hand)))
                    latest=sample;session?.renderSample(sample)
                },onError={ failed=true }).also { it.start() }
        }
        val input=File(out,"overlay_${seconds}_camera.mp4")
        val output=File(out,"overlay_${seconds}_synth.mp4")
        var finalized=false;var recording: androidx.camera.video.Recording?=null
        var recordStart=0L;var error=0
        try {
            await { capture!=null && latest!=null || failed };check(!failed)
            runOnMainSync {
                recordStart=(android.os.SystemClock.elapsedRealtimeNanos()-origin)/1000
                recording=capture!!.output.prepareRecording(app,androidx.camera.video.FileOutputOptions.Builder(input).build())
                    .start(androidx.core.content.ContextCompat.getMainExecutor(app)) { event ->
                        if(event is androidx.camera.video.VideoRecordEvent.Status && event.recordingStats.recordedDurationNanos>0) {
                            recordStart=session!!.renderedFrameUs-event.recordingStats.recordedDurationNanos/1000
                        }
                        if(event is androidx.camera.video.VideoRecordEvent.Finalize) { error=event.error;finalized=true }
                    }
            }
            repeat(seconds) { n ->
                if(n%4==0) runOnMainSync {
                    val now=(android.os.SystemClock.elapsedRealtimeNanos()-origin)/1000
                    val s=settings.copy(root=if(n>=8) 9 else 0,program=if(n>=8) Timbre.WARM_GLASS else Timbre.SYNTH)
                    val event=MusicCommand(now,CommandKind.CHORD,n%5+1,Chords.triad(n%5+1,s),s,Expression(.7f,.4f+n%3*.2f))
                    events+=event;session!!.overlayCommands(listOf(event))
                }
                Thread.sleep(1000)
            }
            runOnMainSync { recording!!.stop() };await(45) { finalized };check(error==0)
            runOnMainSync { session!!.close() }
            val proof=HandRecordingMux().render(input,output,events,recordStart.coerceAtLeast(0))
            check(proof.pcmPeak>.01f)
            report.put("camera",JSONObject(session!!.diagnostics())).put("receivedResults",received)
                .put("videoSamples",proof.videoSamples).put("audioPackets",proof.audioSamples).put("durationUs",proof.durationUs)
            val r=android.media.MediaMetadataRetriever()
            val images=JSONArray();val centroids=ArrayList<Pair<Double,Double>>()
            try {
                r.setDataSource(output.path)
                for((i,time) in listOf(1_000_000L,proof.durationUs/2,proof.durationUs-1_000_000).withIndex()) {
                    val b=checkNotNull(r.getFrameAtTime(time,android.media.MediaMetadataRetriever.OPTION_CLOSEST))
                    var count=0;var sx=0L;var sy=0L
                    // Exclude HUD and retain real skeletal segments/markers in the lower camera region.
                    for(y in b.height/4 until b.height*9/10) for(x in b.width/6 until b.width*5/6) {
                        val pixel=b.getPixel(x,y)
                        val red=android.graphics.Color.red(pixel);val green=android.graphics.Color.green(pixel);val blue=android.graphics.Color.blue(pixel)
                        if(red>180 && blue>110 && green<100 && red-green>100) { count++;sx+=x;sy+=y }
                    }
                    check(count>100) { "Skeleton absent in encoded frame $i: $count" }
                    centroids+=sx.toDouble()/count to sy.toDouble()/count
                    File(out,"overlay_${seconds}_$i.png").outputStream().use { b.compress(android.graphics.Bitmap.CompressFormat.PNG,100,it) }
                    images.put(JSONObject().put("timeUs",time).put("skeletalPixels",count).put("cx",centroids.last().first).put("cy",centroids.last().second))
                    b.recycle()
                }
            } finally { r.release() }
            check(centroids.maxOf { it.first }-centroids.minOf { it.first }>10) { "Encoded skeleton is invariant" }
            report.put("fixture","REAL_CAMERA_AND_ENCODER_SYNTHETIC_MOVING_LANDMARKS_NOT_PHYSICAL_UAT")
                .put("frames",images).put("seconds",seconds).put("camera",JSONObject(session!!.diagnostics()))
                .put("receivedResults",received).put("videoSamples",proof.videoSamples).put("audioPackets",proof.audioSamples)
                .put("pcmPeak",proof.pcmPeak).put("durationUs",proof.durationUs)
        } finally {
            runOnMainSync { recording?.close();session?.close() }
            input.delete()
        }
    }
    private fun pcm(report: JSONObject) {
        val values=JSONArray()
        for(t in Timbre.programs) {
            val synth=PcmSynth(Composition(balls=12,bpm=180,delta=4,timbre=t,masterVolume=100),48000);val digest=MessageDigest.getInstance("SHA-256")
            var frame=0L;repeat(282) {
                val block=FloatArray(512);synth.render(frame,block);frame+=512
                val bytes=java.nio.ByteBuffer.allocate(2048).order(java.nio.ByteOrder.LITTLE_ENDIAN)
                for(value in block) bytes.putFloat(value)
                digest.update(bytes.array())
            }
            values.put(JSONObject().put("program",t.name).put("frames",frame).put("sha256",digest.digest().joinToString("") { "%02x".format(it) }))
        }
        report.put("legacy20",values)
        val token=99999L;vm.engine.startHand(token);await { vm.engine.playing }
        val s=HandSettings(volume=100)
        repeat(40) { n ->
            val now=vm.engine.positionNanos()/1000+100_000
            check(vm.engine.handCommand(token,MusicCommand(now,CommandKind.CHORD,n%5+1,Chords.triad(n%5+1,s),s,Expression(brightness=if(n%2==0) .1f else 1f))))
            Thread.sleep(60)
        }
        vm.engine.endHand(token);await { !vm.engine.playing };Thread.sleep(100)
        report.put("handAudio",JSONObject(vm.engine.diagnosticsJson()))
    }
    private fun ui(report: JSONObject) {
        check(targetContext.checkSelfPermission(Manifest.permission.CAMERA)==PackageManager.PERMISSION_GRANTED) { "Owner camera permission required in app" }
        val matrix=JSONArray()
        fun root(): android.view.accessibility.AccessibilityNodeInfo {
            uiAutomation.clearCache()
            var node: android.view.accessibility.AccessibilityNodeInfo?=null
            await(15) { node=uiAutomation.rootInActiveWindow;node?.refresh()==true }
            return checkNotNull(node)
        }
        fun all(node: android.view.accessibility.AccessibilityNodeInfo): List<android.view.accessibility.AccessibilityNodeInfo> =
            listOf(node)+(0 until node.childCount).flatMap { node.getChild(it)?.let(::all) ?: emptyList() }
        for(width in if(mode=="storage") listOf(393) else listOf(360,393)) for(font in if(mode=="storage") listOf(1.3f) else listOf(1f,1.3f)) {
            runOnMainSync {
                vm.navigate("hand")
                activity.setContent {
                    val old=LocalDensity.current;val config=Configuration(LocalConfiguration.current).apply { screenWidthDp=width;fontScale=font }
                    CompositionLocalProvider(LocalDensity provides Density(activity.resources.displayMetrics.widthPixels.toFloat()/width,font),LocalConfiguration provides config) {
                        androidx.compose.runtime.key(width,font) { PendulumApp(vm) {} }
                    }
                }
            }
            Thread.sleep(1000)
            await(15) { all(root()).any { it.text?.toString()==targetContext.getString(R.string.hand_title) } }
            val bitmap=uiAutomation.takeScreenshot();checkNotNull(bitmap)
            File(out,"hub_${width}_${font}.png").outputStream().use { bitmap.compress(android.graphics.Bitmap.CompressFormat.PNG,100,it) };bitmap.recycle()
            fun reveal(text: String): android.view.accessibility.AccessibilityNodeInfo {
                repeat(18) {
                    val current=root()
                    val match=all(current).firstOrNull { n -> n.isVisibleToUser && (n.text?.toString()==text || n.contentDescription?.toString()==text) }
                    if(match!=null) return match
                    all(current).firstOrNull { n -> n.isScrollable && n.actionList.any { a -> a.id==android.view.accessibility.AccessibilityNodeInfo.ACTION_SCROLL_FORWARD } }
                        ?.performAction(android.view.accessibility.AccessibilityNodeInfo.ACTION_SCROLL_FORWARD)
                    Thread.sleep(100)
                }
                error("Unreachable $text $width/$font")
            }
            var bank=reveal(targetContext.getString(R.string.hand_bank_b))
            while(!bank.isCheckable && bank.parent!=null) bank=bank.parent
            check(bank.isCheckable && bank.performAction(android.view.accessibility.AccessibilityNodeInfo.ACTION_CLICK))
            Thread.sleep(150)
            var selected=reveal(targetContext.getString(R.string.hand_bank_b))
            while(!selected.isCheckable && selected.parent!=null) selected=selected.parent
            check(selected.isChecked || selected.isSelected)
            reveal(targetContext.getString(R.string.hand_start_camera))
            uiAutomation.takeScreenshot()?.let { b -> File(out,"controls_${width}_${font}.png").outputStream().use { b.compress(android.graphics.Bitmap.CompressFormat.PNG,100,it) };b.recycle() }
            fun tap(text: String) {
                var node=reveal(text)
                while(!node.isClickable && node.parent!=null) node=node.parent
                check(node.isEnabled && node.performAction(android.view.accessibility.AccessibilityNodeInfo.ACTION_CLICK)) { "Cannot click $text" }
                Thread.sleep(200)
            }
            fun cameraReady(): Boolean {
                var node=all(root()).firstOrNull { it.text?.toString()==targetContext.getString(R.string.hand_flip) } ?: return false
                while(!node.isClickable && node.parent!=null) node=node.parent
                return node.isClickable && node.isEnabled
            }
            tap(targetContext.getString(R.string.hand_start_camera))
            await(45) { cameraReady() }
            fun previewBounds(): String {
                var value=""
                fun find(v: android.view.View): PreviewView? {
                    if(v is PreviewView) return v
                    if(v is android.view.ViewGroup) for(i in 0 until v.childCount) find(v.getChildAt(i))?.let { return it }
                    return null
                }
                runOnMainSync { val v=checkNotNull(find(activity.window.decorView));val xy=IntArray(2);v.getLocationOnScreen(xy);value="${xy[0]},${xy[1]},${v.width},${v.height}" }
                return value
            }
            val viewportBefore=previewBounds()
            await(15) { vm.engine.playing }
            val tracks=vm.engine.javaClass.getDeclaredField("trackStarts").apply { isAccessible=true }
            val tracksBefore=tracks.getInt(vm.engine)
            tap(targetContext.getString(R.string.hand_full_stage))
            var restore=reveal(targetContext.getString(R.string.hand_show_controls))
            while(!restore.isClickable && restore.parent!=null) restore=restore.parent
            val restoreBounds=android.graphics.Rect();restore.getBoundsInScreen(restoreBounds)
            check(restoreBounds.right<activity.resources.displayMetrics.widthPixels*.605f) { "Restore control overlaps the lower-right signature" }
            check(all(root()).none { it.isVisibleToUser && it.text?.toString()==targetContext.getString(R.string.hand_controls) })
            check(previewBounds()==viewportBefore) { "Fullscreen must not resize/rebind the camera viewport" }
            uiAutomation.takeScreenshot()?.let { b -> File(out,"fullscreen_${width}_${font}.png").outputStream().use { b.compress(android.graphics.Bitmap.CompressFormat.PNG,100,it) };b.recycle() }
            tap(targetContext.getString(R.string.hand_show_controls))
            await(15) { cameraReady() }
            check(tracks.getInt(vm.engine)==tracksBefore) { "Fullscreen restarted audio" }
            if(mode!="continuous-ui") {
            tap(targetContext.getString(R.string.hand_controls))
            reveal(targetContext.getString(R.string.hand_backing_title))
            var backingSwitch=all(root()).first { it.contentDescription?.toString()==targetContext.getString(R.string.hand_backing_title) && it.isCheckable }
            while(!backingSwitch.isClickable && backingSwitch.parent!=null) backingSwitch=backingSwitch.parent
            check(backingSwitch.performAction(android.view.accessibility.AccessibilityNodeInfo.ACTION_CLICK))
            tap(targetContext.getString(R.string.hand_backing_arp))
            tap(targetContext.getString(R.string.hand_backing_instrument))
            tap(targetContext.getString(programName(Timbre.HARP)))
            tap(targetContext.getString(R.string.r3r1_done))
            fun setRange(label: Int,value: Float) {
                val n=reveal(targetContext.getString(label))
                check(n.performAction(android.view.accessibility.AccessibilityNodeInfo.AccessibilityAction.ACTION_SET_PROGRESS.id,
                    Bundle().apply { putFloat(android.view.accessibility.AccessibilityNodeInfo.ACTION_ARGUMENT_PROGRESS_VALUE,value) }))
            }
            setRange(R.string.hand_backing_volume,37f);setRange(R.string.hand_backing_tempo,112f);setRange(R.string.hand_backing_brightness,.4f)
            Thread.sleep(200)
            val saved=runBlocking { targetContext.preferences.data.first()[stringPreferencesKey("hand_studio_v1")] }
            val backing=HandSettingsCodec.decode(checkNotNull(saved)).accompaniment
            check(backing.enabled && backing.style==AccompanimentStyle.ARPEGGIO && backing.program==Timbre.HARP && backing.volume==37 && backing.bpm==112)
            tap(targetContext.getString(R.string.dismiss))
            }
            // Inference can arrive before the first buffered preview frame. Verify the actual image.
            Thread.sleep(1000)
            uiAutomation.takeScreenshot()?.let { b ->
                File(out,"live_${width}_${font}.png").outputStream().use { b.compress(android.graphics.Bitmap.CompressFormat.PNG,100,it) }
                var visiblePixels=0
                for(y in b.height/3 until b.height/2 step 8) for(x in b.width/8 until b.width*7/8 step 8) {
                    val c=b.getPixel(x,y)
                    if(android.graphics.Color.red(c)+android.graphics.Color.green(c)+android.graphics.Color.blue(c)>60) visiblePixels++
                }
                b.recycle();check(visiblePixels>50) { "Camera preview is blank at $width/$font" }
            }
            repeat(if(mode=="storage") 0 else if(mode=="continuous-ui") 1 else 5) {
                tap(targetContext.getString(R.string.hand_help))
                reveal(targetContext.getString(R.string.hand_guide_r3))
                tap(targetContext.getString(R.string.dismiss))
                tap(targetContext.getString(R.string.hand_controls))
                tap(targetContext.getString(R.string.hand_two))
                tap(targetContext.getString(R.string.hand_bank_b))
                tap(targetContext.getString(R.string.dismiss))
                tap(targetContext.getString(R.string.hand_flip))
                await(45) { cameraReady() }
            }
            if(mode=="storage") {
                val galleryBefore=HandRecordingStore(app).list().map { it.uri }.toSet()
                tap(targetContext.getString(R.string.hand_record))
                await { all(root()).any { it.text?.toString()==targetContext.getString(R.string.hand_stop_record) } }
                Thread.sleep(3500)
                val flip=all(root()).first { it.text?.toString()==targetContext.getString(R.string.hand_flip) }
                check(!flip.isEnabled || flip.parent?.isEnabled==false) { "Flip must be disabled while recording" }
                tap(targetContext.getString(R.string.hand_controls))
                tap(targetContext.getString(R.string.r3r1_instrument))
                tap(targetContext.getString(R.string.r3r1_audition))
                Thread.sleep(1400)
                tap(targetContext.getString(R.string.r3r1_done))
                tap(targetContext.getString(R.string.dismiss))
                report.put("storageAudioSource","REAL_UI_MANUAL_AUDITION_NOT_OPTICAL_GESTURES")
                tap(targetContext.getString(R.string.hand_stop_record))
                await(120) { all(root()).any { it.text?.toString()==targetContext.getString(R.string.hand_choose_destination) } }
                check(HandRecordingStore(app).list().map { it.uri }.toSet()==galleryBefore)
                tap(targetContext.getString(R.string.hand_choose_location))
                await { all(root()).any { it.className?.toString()=="android.widget.EditText" } }
                for(attempt in 0..2) {
                    if(all(root()).any { it.text?.toString()==targetContext.getString(R.string.hand_choose_destination) }) break
                    android.os.ParcelFileDescriptor.AutoCloseInputStream(uiAutomation.executeShellCommand("input keyevent 4")).use { it.readBytes() }
                    Thread.sleep(400)
                }
                await { all(root()).any { it.text?.toString()==targetContext.getString(R.string.hand_choose_destination) } }
                check(HandRecordingStore(app).list().map { it.uri }.toSet()==galleryBefore)
                report.put("safPickerCancelPreservesVerifiedResult",true).put("noPublicationBeforeDestination",true)
                tap(targetContext.getString(R.string.hand_choose_location))
                var filename: android.view.accessibility.AccessibilityNodeInfo?=null
                await { filename=all(root()).firstOrNull { it.className?.toString()=="android.widget.EditText" };filename!=null }
                val qaName="06R2_QA_SAF_${System.currentTimeMillis()}.mp4"
                check(filename!!.performAction(android.view.accessibility.AccessibilityNodeInfo.ACTION_SET_TEXT,Bundle().apply {
                    putCharSequence(android.view.accessibility.AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE,qaName)
                }))
                val save=all(root()).firstOrNull { it.isEnabled && it.text?.toString()?.equals("Save",true)==true }
                    ?: error("SAF Save button unavailable; provider selection needs manual testing")
                check(save.performAction(android.view.accessibility.AccessibilityNodeInfo.ACTION_CLICK))
                await(120) { all(root()).any { it.text?.toString()==targetContext.getString(R.string.hand_saved) } }
                val saved=HandRecordingStore(app).list().single { it.name==qaName }
                qaPublishedUris+=saved.uri
                report.put("safResultUri",saved.uri.toString()).put("safResultName",saved.name)
                app.contentResolver.openInputStream(saved.uri)!!.use { input ->
                    File(out,"ui_saf_result.mp4").outputStream().use { input.copyTo(it) }
                }
                HandRecordingMux().verify(File(out,"ui_saf_result.mp4"))
                check(HandRecordingStore(app).list().filter { it.uri !in galleryBefore }.map { it.uri }==listOf(saved.uri))
                uiAutomation.takeScreenshot()?.let { b -> File(out,"saf_success.png").outputStream().use { b.compress(android.graphics.Bitmap.CompressFormat.PNG,100,it) };b.recycle() }
                // Delete only this uniquely named QA document, retaining all prior rows/media.
                check(HandRecordingStore(app).deleteCreatedUri(saved.uri))
                report.put("safChosenDestinationSavedAndDecoded",true).put("noDuplicateGalleryPublication",true)
            }
            tap(targetContext.getString(R.string.back))
            reveal(targetContext.getString(R.string.hand_start_camera))
            matrix.put(JSONObject().put("widthDp",width).put("font",font).put("hubRendered",true).put("bankBAccessibleSelected",true)
                .put("startCameraReachable",true).put("fullscreenHidesControlsAndPreservesViewport",true)
                .put("accompanimentControlsConfigured",mode!="continuous-ui")
                .put("helpControlsSwitchCycles",if(mode=="storage") 0 else if(mode=="continuous-ui") 1 else 5).put("liveTrackingAfterSwitch",true))
        }
        report.put("matrix",matrix)
    }
}
