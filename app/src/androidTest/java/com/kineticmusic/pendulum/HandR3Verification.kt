package com.kineticmusic.pendulum

import android.app.Instrumentation
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.Color
import android.media.MediaMetadataRetriever
import android.os.Bundle
import android.os.SystemClock
import android.view.ViewGroup
import android.widget.FrameLayout
import androidx.camera.video.*
import androidx.camera.view.PreviewView
import androidx.core.content.ContextCompat
import androidx.lifecycle.ViewModelProvider
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.unit.Density
import android.view.accessibility.AccessibilityNodeInfo
import com.kineticmusic.pendulum.data.preferences
import androidx.datastore.preferences.core.*
import com.kineticmusic.pendulum.hand.*
import com.kineticmusic.pendulum.music.*
import com.kineticmusic.pendulum.ui.*
import com.kineticmusic.pendulum.video.*
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.runBlocking
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.FileOutputStream

/** Physical pipeline automation. All injected trajectories are explicitly synthetic, never optical UAT. */
class HandR3Verification: Instrumentation() {
    private val app get()=targetContext.applicationContext as PendulumApplication
    private val out get()=File(app.filesDir,"06r3_qa").apply { mkdirs() }
    private var mode="exports"
    private lateinit var activity: MainActivity
    private lateinit var vm: PendulumViewModel
    override fun onCreate(arguments: Bundle?) { super.onCreate(arguments);mode=arguments?.getString("mode") ?: mode;start() }
    private fun await(seconds: Int=60,test: ()->Boolean) {
        val end=System.nanoTime()+seconds*1_000_000_000L
        while(!test()) { check(System.nanoTime()<end) { "Timeout: $mode" };Thread.sleep(25) }
    }
    override fun onStart() {
        val report=JSONObject().put("mode",mode).put("opticalGestureUat","NOT_RUN_SYNTHETIC_TRAJECTORIES_ONLY")
            .put("acousticUat","NOT_RUN_OWNER_LISTENING_REQUIRED")
        val before=runBlocking { app.repository.creations.first() }.sortedBy { it.id }
        val preferenceKey=stringPreferencesKey("hand_studio_v1")
        val beforePreference=runBlocking { targetContext.preferences.data.first()[preferenceKey] }
        try {
            activity=startActivitySync(Intent(targetContext,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) as MainActivity
            runOnMainSync { vm=ViewModelProvider(activity)[PendulumViewModel::class.java];vm.engine.pause() }
            if(mode=="fullscreen-save") fullscreenSave(report) else if(mode=="automatic") automatic(report) else if(mode=="audio") audio(report) else if(mode=="backing") backing(report) else if(mode=="exports") exports(report) else if(mode=="touch") touch(report) else if(mode=="owner") owner(report) else if(mode=="storage") storage(report) else error("mode")
            report.put("status","PASS_EXECUTED_ASSERTIONS_OWNER_PENDING")
        } catch(e: Throwable) { report.put("status","FAIL").put("error",android.util.Log.getStackTraceString(e)) }
        finally {
            if(::vm.isInitialized) { vm.engine.pause();await(10) { !vm.engine.playing } }
            if(::activity.isInitialized) runOnMainSync { activity.finish() }
            runBlocking { targetContext.preferences.edit { if(beforePreference==null) it.remove(preferenceKey) else it[preferenceKey]=beforePreference } }
            val after=runBlocking { app.repository.creations.first() }.sortedBy { it.id }
            report.put("ownerRowsExact",before==after).put("ownerRowCount",before.size)
            if(before!=after) report.put("status","FAIL")
            File(out,"$mode.json").writeText(report.toString(2))
        }
        finish(if(report.optString("status").startsWith("PASS")) 0 else 1,Bundle().apply { putString("stream",report.toString()) })
    }
    private fun owner(report: JSONObject) {
        val stop=File(out,"owner_stop");stop.delete()
        runBlocking { targetContext.preferences.edit { it[stringPreferencesKey("hand_studio_v1")]="0|MAJOR|A|ONE|PIANO|70|0.65" } }
        runOnMainSync { vm.navigate("hand") }
        fun all(node: AccessibilityNodeInfo): List<AccessibilityNodeInfo> = listOf(node)+(0 until node.childCount).flatMap { node.getChild(it)?.let(::all) ?: emptyList() }
        fun nodes(): List<AccessibilityNodeInfo> { uiAutomation.clearCache();return uiAutomation.rootInActiveWindow?.let(::all) ?: emptyList() }
        var start: AccessibilityNodeInfo?=null
        await(30) {
            start=nodes().firstOrNull { it.text?.toString()==targetContext.getString(R.string.hand_start_camera) && it.isVisibleToUser }
            if(start==null) nodes().firstOrNull { it.isScrollable }?.performAction(AccessibilityNodeInfo.ACTION_SCROLL_FORWARD)
            start!=null
        }
        var button=start!!;while(!button.isClickable && button.parent!=null) button=button.parent
        check(button.performAction(AccessibilityNodeInfo.ACTION_CLICK))
        await { nodes().any { it.text?.toString()==targetContext.getString(R.string.hand_flip) && (it.isEnabled && (it.parent?.isEnabled ?: true)) } }
        File(out,"owner_ready.json").writeText(JSONObject().put("ready",true).put("startedElapsedNs",SystemClock.elapsedRealtimeNanos()).toString())
        val end=System.nanoTime()+240_000_000_000L
        while(!stop.exists() && System.nanoTime()<end) Thread.sleep(100)
        report.put("completionSignalReceived",stop.exists()).put("fixture","NONE_REAL_CAMERA_AND_REAL_HANDS_ONLY")
            .put("opticalGestureUat","OWNER_PHYSICAL_INTERACTION_RESULTS_REQUIRE_OWNER_REPORT")
        runOnMainSync { vm.navigate("home") };await { !vm.engine.playing };Thread.sleep(300)
        report.put("audio",JSONObject(vm.engine.diagnosticsJson()))
        stop.delete()
    }
    private fun audio(report: JSONObject) {
        val e=vm.engine;val token=63999L;val origin=SystemClock.elapsedRealtimeNanos()
        e.startHand(token,origin);await { e.playing }
        val cases=JSONArray();report.put("cases",cases)
        try {
            for(program in Timbre.programs) for(volume in listOf(60,70,100)) {
                val settings=HandSettings(program=program,volume=volume)
                repeat(3) { n ->
                    val t=(SystemClock.elapsedRealtimeNanos()-origin)/1000+e.handLookaheadUs
                    check(e.handCommand(token,MusicCommand(t,CommandKind.CHORD,n+1,Chords.triad(n+1,settings),settings)))
                    Thread.sleep(220)
                }
                cases.put(JSONObject().put("program",program.name).put("musicVolume",volume).put("strikes",3))
            }
            val t=(SystemClock.elapsedRealtimeNanos()-origin)/1000+e.handLookaheadUs
            check(e.handCommand(token,MusicCommand(t,CommandKind.RELEASE)))
            Thread.sleep(300)
        } finally { e.endHand(token);await { !e.playing };Thread.sleep(100) }
        val d=JSONObject(e.diagnosticsJson());report.put("audio",d).put("durationSeconds",(SystemClock.elapsedRealtimeNanos()-origin)/1e9)
        check(d.getLong("writeErrors")==0L && d.getInt("handRejected")==0 && d.getInt("handVoicePeak")<=12)
        check(d.getDouble("peak")>.01 && d.getDouble("peak")<=.92)
        report.put("zeroUnderrunGate",d.getInt("underruns")==0)
    }
    private fun backing(report: JSONObject) {
        val e=vm.engine;val token=63998L;val origin=SystemClock.elapsedRealtimeNanos()
        e.startHand(token,origin);await { e.isHandPlaying(token) }
        val cases=JSONArray();report.put("cases",cases)
        try {
            var index=0
            for(style in AccompanimentStyle.entries) for(program in Timbre.programs) {
                val s=HandSettings(program=listOf(Timbre.PIANO,Timbre.ELECTRIC_PIANO,Timbre.FLUTE,Timbre.WARM_GLASS)[index++%4],volume=100,
                    accompaniment=AccompanimentSettings(true,style,program,volume=if(index%2==0) 30 else 100,bpm=160))
                val now=(SystemClock.elapsedRealtimeNanos()-origin)/1000+e.handLookaheadUs
                check(e.handCommand(token,MusicCommand(now,CommandKind.CHORD,index%5+1,Chords.triad(index%5+1,s),s)))
                Thread.sleep(800)
                cases.put(JSONObject().put("style",style.name).put("backingProgram",program.name).put("mainProgram",s.program.name).put("backingVolume",s.accompaniment.volume))
            }
            val now=(SystemClock.elapsedRealtimeNanos()-origin)/1000+e.handLookaheadUs
            check(e.handCommand(token,MusicCommand(now,CommandKind.RELEASE)));Thread.sleep(300)
        } finally { e.endHand(token);await { !e.playing };Thread.sleep(100) }
        val d=JSONObject(e.diagnosticsJson());report.put("audio",d)
        check(d.getLong("writeErrors")==0L && d.getLong("handRejected")==0L && d.getLong("underruns")==0L)
        check(d.getInt("handAccompanimentAttacks")>60 && d.getInt("handAccompanimentVoicePeak")>0 && d.getInt("handVoicePeak")<=24)
        check(d.getDouble("peak")>.01 && d.getDouble("peak")<=.92)
        check(d.getJSONObject("handEnqueueToPcmRender").getDouble("p95Ms")<100)
    }
    private fun touch(report: JSONObject) {
        lateinit var preview: PreviewView;var c: HandStudioController?=null
        runOnMainSync {
            val host=FrameLayout(activity);preview=PreviewView(activity)
            host.addView(preview,FrameLayout.LayoutParams(-1,-1));activity.addContentView(host,ViewGroup.LayoutParams(-1,-1))
            c=HandStudioController(app,vm.engine)
        }
        Thread.sleep(300)
        val controller=c!!
        try {
            runOnMainSync { controller.start(activity,preview) };await { controller.state.value.stage==HandStage.LIVE }
            val token=controller.javaClass.getDeclaredField("token").apply { isAccessible=true }.getLong(controller)
            val process=controller.javaClass.getDeclaredMethod("process",CameraSample::class.java).apply { isAccessible=true }
            val checks=JSONArray()
            for(side in listOf(PhysicalHand.LEFT,PhysicalHand.RIGHT)) {
                runOnMainSync {
                    val m=StableGestureStateMachine(token,HandSettings())
                    controller.javaClass.getDeclaredField("machine").apply { isAccessible=true }.set(controller,m)
                    val now=controller.elapsedUs
                    for(n in 0..5) {
                        val t=now-150_000+n*30_000
                        val h=fixture(t,token,side,0f)
                        process.invoke(controller,CameraSample(HandFrame(t,token,listOf(h)),640,640,0.0))
                    }
                    check(controller.state.value.readyChord!=null && controller.state.value.chord!=null)
                    controller.playReadyChord();check(controller.state.value.chord!=null)
                    controller.releaseChord();check(controller.state.value.chord==null)
                    checks.put(JSONObject().put("side",side.name).put("automaticPosePlayed",true).put("touchPlayedReleased",true))
                }
            }
            report.put("syntheticReadyControllerChecks",checks)
            runOnMainSync { controller.interrupt() };await { !vm.engine.playing }
            report.put("camera",JSONObject(controller.lastCameraDiagnostics)).put("latency",JSONObject(controller.latencyDiagnostics))
        } finally { runOnMainSync { controller.close() } }
    }
    private fun automatic(report: JSONObject) {
        lateinit var preview: PreviewView
        lateinit var controller: HandStudioController
        runOnMainSync {
            vm.navigate("hand")
            val host=FrameLayout(activity);preview=PreviewView(activity)
            host.addView(preview,FrameLayout.LayoutParams(-1,-1));activity.addContentView(host,ViewGroup.LayoutParams(-1,-1))
            controller=HandStudioController(app,vm.engine)
        }
        Thread.sleep(300)
        try {
            runOnMainSync { controller.start(activity,preview) }
            await { controller.state.value.stage==HandStage.LIVE }
            report.put("realCameraInitialized",true)
            runOnMainSync {
                val field=controller.javaClass.getDeclaredField("camera").apply { isAccessible=true }
                (field.get(controller) as HandCameraSession).close();field.set(controller,null)
                controller.releaseChord()
            }
            val token=controller.javaClass.getDeclaredField("token").apply { isAccessible=true }.getLong(controller)
            val process=controller.javaClass.getDeclaredMethod("process",CameraSample::class.java).apply { isAccessible=true }
            val ledger=controller.javaClass.getDeclaredField("ledger").apply { isAccessible=true }.get(controller) as MusicLedger
            fun sample(side: PhysicalHand,count: Int,y: Float=0f) {
                runOnMainSync {
                    val t=controller.elapsedUs;val h=fixture(t,token,side,y,count)
                    process.invoke(controller,CameraSample(HandFrame(t,token,listOf(h)),640,640,0.0))
                }
                Thread.sleep(50)
            }
            val checks=JSONArray()
            for(mode in HandMode.entries) for(side in listOf(PhysicalHand.LEFT,PhysicalHand.RIGHT)) {
                val settings=HandSettings(mode=mode)
                runOnMainSync {
                    controller.configure(settings)
                    controller.javaClass.getDeclaredField("machine").apply { isAccessible=true }
                        .set(controller,StableGestureStateMachine(token,settings))
                }
                val expected=mode==HandMode.ONE || side==PhysicalHand.LEFT
                for(count in 1..4) {
                    var start=0
                    runOnMainSync { start=ledger.snapshot().size }
                    sample(side,count)
                    if(count>1 && expected) check(controller.state.value.chord==Chords.triad(count-1,settings)) { "Premature voice interruption" }
                    repeat(7) { sample(side,count) }
                    check(controller.state.value.chord==(if(expected) Chords.triad(count,settings) else null)) { "Automatic pose: $mode $side $count" }
                    // Holding and moving the same finger pose must not repeatedly attack.
                    for(y in listOf(.015f,.045f,.09f,0f)) sample(side,count,y)
                    if(count==2) { Thread.sleep(150);repeat(5) { sample(side,count) } }
                    runOnMainSync {
                        val events=ledger.snapshot().drop(start)
                        check(events.count { it.kind==CommandKind.CHORD }==(if(expected) 1 else 0))
                        check(events.none { it.kind==CommandKind.RELEASE })
                    }
                    checks.put(JSONObject().put("mode",mode.name).put("side",side.name).put("count",count)
                        .put("expectedAudible",expected).put("automaticWithoutTouchOrDownstroke",true).put("continuousChangeNoRelease",true))
                }
                sample(side,5);check(controller.state.value.chord==null)
                repeat(5) { sample(side,5) }
                repeat(4) { sample(side,0) }
                check(controller.state.value.chord==(if(expected) Chords.triad(5,settings) else null))
                checks.put(JSONObject().put("mode",mode.name).put("side",side.name).put("count",5).put("openStopThenFist",true))
                sample(side,5);check(controller.state.value.chord==null)
            }
            Thread.sleep(250)
            report.put("syntheticAutomaticChecks",checks).put("playChordInvocations",0).put("activation","STABLE_FINGER_POSE_OWNER_OVERRIDE")
            runOnMainSync { controller.interrupt() };await { !vm.engine.playing }
            val audio=JSONObject(vm.engine.diagnosticsJson());report.put("audio",audio)
            check(audio.getDouble("peak")>.01 && audio.getLong("writeErrors")==0L && audio.getLong("handRejected")==0L)
            check(audio.getLong("handAccompanimentAttacks")==0L)
        } finally { runOnMainSync { controller.close() } }
    }
    private fun fullscreenSave(report: JSONObject) {
        val store=HandRecordingStore(app);val before=store.list().map { it.uri }.toSet()
        lateinit var controller: HandStudioController
        fun all(n: AccessibilityNodeInfo): List<AccessibilityNodeInfo> = listOf(n)+(0 until n.childCount).flatMap { n.getChild(it)?.let(::all) ?: emptyList() }
        fun nodes(): List<AccessibilityNodeInfo> { uiAutomation.clearCache();return uiAutomation.rootInActiveWindow?.let(::all) ?: emptyList() }
        fun reveal(text: String): AccessibilityNodeInfo {
            repeat(25) {
                nodes().firstOrNull { it.isVisibleToUser && (it.text?.toString()==text || it.contentDescription?.toString()==text) }?.let { return it }
                nodes().firstOrNull { it.isScrollable }?.performAction(AccessibilityNodeInfo.ACTION_SCROLL_FORWARD);Thread.sleep(100)
            };error("Unreachable fullscreen-save: $text")
        }
        fun click(node: AccessibilityNodeInfo) {
            var button=node;while(!button.isClickable && button.parent!=null) button=button.parent
            check(button.isEnabled && button.performAction(AccessibilityNodeInfo.ACTION_CLICK));Thread.sleep(200)
        }
        fun tap(id: Int)=click(reveal(targetContext.getString(id)))
        var qa: HandRecording?=null
        try {
            runOnMainSync {
                controller=HandStudioController(app,vm.engine)
                activity.setContent {
                    androidx.compose.material3.MaterialTheme(colorScheme=androidx.compose.material3.darkColorScheme(primary=Accent,onSurface=White),typography=StudioTypography) {
                        CompositionLocalProvider(LocalDensity provides Density(activity.resources.displayMetrics.widthPixels/393f,1.3f),
                            androidx.compose.material3.LocalContentColor provides White) {
                            Box(Modifier.fillMaxSize().systemBarsPadding()) { HandMusicScreen(vm,controllerOverride=controller) {} }
                        }
                    }
                }
            }
            Thread.sleep(400);tap(R.string.hand_start_camera)
            await { controller.state.value.stage==HandStage.LIVE }
            tap(R.string.hand_full_stage)
            val start=reveal(targetContext.getString(R.string.hand_record));val bounds=android.graphics.Rect();start.getBoundsInScreen(bounds)
            check(bounds.right<activity.resources.displayMetrics.widthPixels*.605f)
            check(nodes().none { it.isVisibleToUser && it.text?.toString()==targetContext.getString(R.string.hand_controls) })
            tap(R.string.hand_record);await { controller.state.value.stage==HandStage.RECORDING }
            reveal(targetContext.getString(R.string.hand_stop_record))
            // Genuine camera video and UI controls; explicitly synthetic synth commands, not optical UAT.
            val submit=controller.javaClass.getDeclaredMethod("submit",List::class.java).apply { isAccessible=true }
            repeat(3) { n ->
                runOnMainSync {
                    val s=controller.state.value.settings
                    submit.invoke(controller,listOf(MusicCommand(controller.elapsedUs,CommandKind.CHORD,n+1,Chords.triad(n+1,s),s)))
                };Thread.sleep(900)
            }
            tap(R.string.hand_stop_record)
            await(90) { controller.state.value.stage in listOf(HandStage.DESTINATION,HandStage.ERROR) }
            check(controller.state.value.stage==HandStage.DESTINATION) { "Record finalization: ${controller.state.value.status}" }
            tap(R.string.hand_save_gallery);await(45) { controller.state.value.stage in listOf(HandStage.RESULT,HandStage.ERROR) }
            check(controller.state.value.stage==HandStage.RESULT)
            qa=checkNotNull(controller.state.value.result);check(qa!!.uri !in before)
            val saved=File(out,"fullscreen_saved.mp4")
            app.contentResolver.openInputStream(qa!!.uri)!!.use { input -> saved.outputStream().use { input.copyTo(it) } }
            HandRecordingMux().verify(saved)
            val proof=checkNotNull(controller.lastProof)
            check(proof.pcmPeak>.01 && proof.videoSamples>1 && proof.audioSamples>1 && saved.length()>0)
            report.put("fullscreenStartStopSave",true).put("widthDp",393).put("fontScale",1.3)
                .put("savedBytes",saved.length()).put("savedDurationUs",proof.durationUs).put("videoFrames",proof.videoSamples)
                .put("audioPackets",proof.audioSamples).put("pcmPeak",proof.pcmPeak).put("savedMediaDecoded",true)
                .put("audioSource","SYNTHETIC_MUSIC_COMMANDS_REAL_CONTROLLER_LEDGER_NOT_OPTICAL")
            tap(R.string.hand_gallery_open);await { nodes().any { it.text?.toString()==qa!!.name && it.isVisibleToUser } }
            uiAutomation.takeScreenshot()?.let { b -> File(out,"fullscreen_saved_gallery.png").outputStream().use { b.compress(Bitmap.CompressFormat.PNG,100,it) };b.recycle() }
            fun qaMenu() {
                var row=reveal(qa!!.name)
                while(all(row).none { it.contentDescription?.toString()==targetContext.getString(R.string.hand_gallery_actions) } && row.parent!=null) row=row.parent
                click(all(row).first { it.contentDescription?.toString()==targetContext.getString(R.string.hand_gallery_actions) })
            }
            qaMenu();tap(R.string.delete_action);reveal(targetContext.getString(R.string.hand_delete_title));tap(R.string.cancel)
            check(store.list().any { it.uri==qa!!.uri })
            qaMenu();tap(R.string.delete_action);reveal(targetContext.getString(R.string.hand_delete_title));tap(R.string.delete_action)
            await { store.list().none { it.uri==qa!!.uri } }
            check(store.list().map { it.uri }.toSet()==before)
            report.put("dedicatedGalleryAccessible",true).put("deleteCancelPreservesRecording",true)
                .put("confirmedDeleteRemovedOnlyQaRecording",true).put("preexistingRecordingsExact",true)
        } finally {
            qa?.let { if(it.uri !in before && store.list().any { entry -> entry.uri==it.uri }) store.deleteCreatedUri(it.uri) }
            runOnMainSync { runCatching { controller.close() } }
        }
    }
    private fun fixture(t: Long,token: Long,side: PhysicalHand,y: Float,count: Int=4): HandObservation {
        val p=MutableList(21) { Vec3(.5f,.85f+y) }
        p[0]=Vec3(.5f,.85f+y);p[1]=Vec3(.32f,.77f+y);p[2]=Vec3(.25f,.70f+y)
        // Four extended fingers; the owner override reserves an open five-finger palm for STOP.
        p[3]=Vec3(.30f,.66f+y);p[4]=Vec3(.37f,.69f+y)
        listOf(5,9,13,17).forEachIndexed { n,i -> val x=.35f+n*.10f
            p[i]=Vec3(x,.60f+y);p[i+1]=Vec3(x,.48f+y);p[i+2]=Vec3(x,.36f+y);p[i+3]=Vec3(x,.24f+y) }
        if(count<4) listOf(5,9,13,17).drop(count).forEach { i ->
            val base=p[i]
            p[i+2]=Vec3(base.x+.04f,base.y-.02f);p[i+3]=Vec3(base.x+.015f,base.y+.07f)
        }
        if(count==5) { p[3]=Vec3(.18f,.63f+y);p[4]=Vec3(.11f,.56f+y) }
        return HandObservation(t,token,side,.99f,p)
    }
    private fun exports(report: JSONObject) {
        val capabilities=NativeMp4Renderer.capabilities()
        report.put("encoders",JSONObject().put("video",capabilities.video).put("audio",capabilities.audio))
        val composer=File(out,"composer_signature.mp4")
        FileOutputStream(composer).use { NativeMp4Renderer().render(it.fd,Composition(),3,RenderCancellation()) }
        report.put("composer",signature(composer))
        val lenses=JSONArray();report.put("hand",lenses)
        for(front in listOf(true,false)) lenses.put(record(front))
    }
    private fun storage(report: JSONObject) {
        lateinit var preview: PreviewView
        var controller: HandStudioController?=null
        val created=ArrayList<android.net.Uri>()
        var launcher: androidx.activity.result.ActivityResultLauncher<Intent>?=null
        var returned=false;var destination: android.net.Uri?=null
        val copy=File(out,"storage_verified.mp4")
        val galleryBefore=HandRecordingStore(app).list().map { it.uri }.toSet()
        try {
            runOnMainSync {
                val host=FrameLayout(activity);preview=PreviewView(activity).apply { implementationMode=PreviewView.ImplementationMode.COMPATIBLE }
                host.addView(preview,FrameLayout.LayoutParams(-1,-1));activity.addContentView(host,ViewGroup.LayoutParams(-1,-1))
                controller=HandStudioController(app,vm.engine)
                launcher=activity.activityResultRegistry.register("06r3_qa_document",androidx.activity.result.contract.ActivityResultContracts.StartActivityForResult()) {
                    destination=it.data?.data;returned=true
                }
            }
            Thread.sleep(300);val c=controller!!
            runOnMainSync { c.start(activity,preview) };await { c.state.value.stage==HandStage.LIVE }
            runOnMainSync { c.startRecording() };await { c.state.value.stage==HandStage.RECORDING }
            Thread.sleep(1500)
            val token=c.javaClass.getDeclaredField("token").apply { isAccessible=true }.getLong(c)
            val process=c.javaClass.getDeclaredMethod("process",CameraSample::class.java).apply { isAccessible=true }
            runOnMainSync {
                val m=StableGestureStateMachine(token,HandSettings())
                c.javaClass.getDeclaredField("machine").apply { isAccessible=true }.set(c,m)
                val now=c.elapsedUs
                for(n in 0..5) { val t=now-150_000+n*30_000
                    process.invoke(c,CameraSample(HandFrame(t,token,listOf(fixture(t,token,PhysicalHand.LEFT,0f))),640,640,0.0)) }
                c.playReadyChord();check(c.state.value.chord!=null)
            }
            Thread.sleep(4000);runOnMainSync { c.releaseChord();c.stopRecording() }
            await(120) { c.state.value.stage in listOf(HandStage.DESTINATION,HandStage.ERROR) }
            check(c.state.value.stage==HandStage.DESTINATION)
            check(HandRecordingStore(app).list().map { it.uri }.toSet()==galleryBefore)
            report.put("destinationBeforePublication",true).put("musicSource","SYNTHETIC_READY_THEN_REAL_CONTROLLER_TOUCH_NOT_OPTICAL")
            // Create a new QA-only SAF destination through the real Android picker.
            val title="Kinetic_06R3_QA_${System.currentTimeMillis()}.mp4"
            runOnMainSync { launcher!!.launch(Intent(Intent.ACTION_CREATE_DOCUMENT).setType("video/mp4").addCategory(Intent.CATEGORY_OPENABLE).putExtra(Intent.EXTRA_TITLE,title)) }
            fun all(n: AccessibilityNodeInfo): List<AccessibilityNodeInfo> = listOf(n)+(0 until n.childCount).flatMap { n.getChild(it)?.let(::all) ?: emptyList() }
            fun nodes(): List<AccessibilityNodeInfo> { uiAutomation.clearCache();return uiAutomation.rootInActiveWindow?.let(::all) ?: emptyList() }
            await(30) { nodes().any { it.className?.toString()=="android.widget.EditText" } }
            val edit=nodes().first { it.className?.toString()=="android.widget.EditText" }
            check(edit.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT,Bundle().apply { putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE,title) }))
            var save: AccessibilityNodeInfo?=null
            await(15) { save=nodes().firstOrNull { n -> n.isVisibleToUser && n.isEnabled && (n.viewIdResourceName?.endsWith("/button1")==true || n.viewIdResourceName?.endsWith("/menu_save")==true || n.text?.toString()?.equals("Save",true)==true) };save!=null }
            var button=save!!;while(!button.isClickable && button.parent!=null) button=button.parent
            check(button.performAction(AccessibilityNodeInfo.ACTION_CLICK));await(30) { returned }
            val uri=checkNotNull(destination);created+=uri
            runOnMainSync { c.saveRecording(uri) };await(120) { c.state.value.stage in listOf(HandStage.RESULT,HandStage.ERROR,HandStage.DESTINATION) }
            check(c.state.value.stage==HandStage.RESULT)
            targetContext.contentResolver.openInputStream(uri)!!.use { input -> copy.outputStream().use { input.copyTo(it) } }
            HandRecordingMux().verify(copy);report.put("safSavedDecoded",true).put("signature",signature(copy))
            val store=HandRecordingStore(app);val gallery=store.publish(copy) { false };created+=gallery
            HandRecordingMux().verify(copy);report.put("gallerySaved",true)
            runOnMainSync { controller!!.close() };await { !vm.engine.playing }
            // Launch an installed native external player with the QA media; never send to another person.
            val view=Intent(Intent.ACTION_VIEW).setDataAndType(gallery,"video/mp4").addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_ACTIVITY_NEW_TASK)
                .setPackage("com.mxtech.videoplayer.pro") // Verified installed on the owner's POCO; QA only, no default-player change.
            runOnMainSync { activity.startActivity(view) }
            await(20) { uiAutomation.rootInActiveWindow?.packageName?.toString()=="com.mxtech.videoplayer.pro" }
            Thread.sleep(1000)
            report.put("externalPlayerPackage",uiAutomation.rootInActiveWindow?.packageName?.toString())
            uiAutomation.takeScreenshot()?.let { b -> File(out,"external_player.png").outputStream().use { b.compress(Bitmap.CompressFormat.PNG,100,it) };b.recycle() }
            runOnMainSync { activity.startActivity(Intent(targetContext,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_REORDER_TO_FRONT)) }
            report.put("externalViewLaunched",true)
        } finally {
            runOnMainSync { launcher?.unregister();controller?.close() }
            created.forEach { uri -> runCatching { HandRecordingStore(app).deleteCreatedUri(uri) } }
            val prefs=app.getSharedPreferences("hand_result_documents",android.content.Context.MODE_PRIVATE)
            val old=JSONArray(prefs.getString("results","[]"));val kept=JSONArray()
            for(i in 0 until old.length()) if(created.none { it.toString()==old.getJSONObject(i).optString("uri") }) kept.put(old.getJSONObject(i))
            prefs.edit().putString("results",kept.toString()).commit()
        }
    }
    private fun record(front: Boolean): JSONObject {
        lateinit var preview: PreviewView;lateinit var host: FrameLayout
        runOnMainSync {
            host=FrameLayout(activity);preview=PreviewView(activity).apply { implementationMode=PreviewView.ImplementationMode.COMPATIBLE;scaleType=PreviewView.ScaleType.FILL_CENTER }
            host.addView(preview,FrameLayout.LayoutParams(-1,-1));activity.addContentView(host,ViewGroup.LayoutParams(-1,-1))
        }
        Thread.sleep(300)
        val token=if(front) 63901L else 63902L;val origin=SystemClock.elapsedRealtimeNanos()
        var session: HandCameraSession?=null;var capture: VideoCapture<Recorder>?=null;var failed=false
        var recording: Recording?=null;var finalized=false;var recordStart=0L;var error=-1
        var firstNs=0L;var lastNs=0L;var callbacks=0L
        val input=File(out,"hand_${front}_camera.mp4");val output=File(out,"hand_${front}_signature.mp4")
        val settings=HandSettings(accompaniment=AccompanimentSettings(true,AccompanimentStyle.ARPEGGIO))
        val events=ArrayList<MusicCommand>();val machine=StableGestureStateMachine(token,settings)
        vm.engine.startHand(token,origin)
        try {
            runOnMainSync {
                session=HandCameraSession(app,activity,preview,token,origin,front,onReady={ _,vc->capture=vc },onError={ failed=true },onFrame={ raw ->
                    callbacks++;val ns=SystemClock.elapsedRealtimeNanos();if(firstNs==0L) firstNs=ns;lastNs=ns
                    // Real CameraX/MediaPipe/encoder, deliberately synthetic stable hand for overlay proof.
                    val h=fixture(raw.frame.timeUs,token,PhysicalHand.LEFT,0f)
                    session?.renderSample(raw.copy(frame=HandFrame(raw.frame.timeUs,token,listOf(h))))
                    val decision=machine.accept(HandFrame(raw.frame.timeUs,token,listOf(h)),(ns-origin)/1000)
                    session?.overlayDecision(raw.frame.timeUs,decision)
                }).also { it.start() }
            }
            await { capture!=null || failed };check(!failed)
            runOnMainSync {
                recordStart=(SystemClock.elapsedRealtimeNanos()-origin)/1000
                recording=capture!!.output.prepareRecording(app,FileOutputOptions.Builder(input).build()).start(ContextCompat.getMainExecutor(app)) { event ->
                    if(event is VideoRecordEvent.Status && event.recordingStats.recordedDurationNanos>0)
                        recordStart=session!!.renderedFrameUs-event.recordingStats.recordedDurationNanos/1000
                    if(event is VideoRecordEvent.Finalize) { error=event.error;finalized=true }
                }
            }
            // Idle then actual touch activation through the same state machine, ledger and AudioEngine.
            repeat(15) { n ->
                if(n in listOf(3,6,10,13)) runOnMainSync {
                    val now=(SystemClock.elapsedRealtimeNanos()-origin)/1000
                    val commands=if(n==3 || n==10) machine.touchPlay(now) else machine.touchRelease(now)
                    check(commands.isNotEmpty()) { "Touch fixture must be READY" }
                    for(e in commands) { val target=e.copy(timeUs=e.timeUs+vm.engine.handLookaheadUs)
                        events+=target;session!!.overlayCommands(listOf(target));check(vm.engine.handCommand(token,target)) }
                }
                Thread.sleep(1000)
            }
            runOnMainSync { recording!!.stop() };await { finalized };check(error==0)
            val diagnostics=session!!.diagnostics()
            runOnMainSync { session!!.close() };vm.engine.endHand(token);await { !vm.engine.playing }
            val proof=HandRecordingMux().render(input,output,events,recordStart.coerceAtLeast(0))
            val silent=File(out,"silent_${front}.mp4")
            check(runCatching { HandRecordingMux().render(input,silent,emptyList(),recordStart.coerceAtLeast(0)) }.exceptionOrNull() is NoRecordedMusicException)
            check(!silent.exists())
            return JSONObject().put("front",front).put("signature",signature(output)).put("camera",JSONObject(diagnostics))
                .put("videoSamples",proof.videoSamples).put("durationUs",proof.durationUs).put("pcmPeak",proof.pcmPeak)
                .put("encodedFps",(proof.videoSamples-1)*1e6/(proof.lastVideoUs-proof.firstVideoUs))
                .put("callbackFps",(callbacks-1)*1e9/(lastNs-firstNs)).put("idleLedgerRejectedWithoutPublication",true)
                .put("liveAudio",JSONObject(vm.engine.diagnosticsJson())).put("music",JSONArray(events.map { it.kind.name }))
                .put("accompaniment",HandSettingsCodec.backingFields(settings.accompaniment))
        } finally {
            vm.engine.endHand(token)
            runOnMainSync { recording?.close();session?.close();(host.parent as? ViewGroup)?.removeView(host) }
            input.delete()
        }
    }
    private fun signature(file: File): JSONObject {
        val retriever=MediaMetadataRetriever();val frames=JSONArray()
        try {
            retriever.setDataSource(file.path)
            val duration=checkNotNull(retriever.extractMetadata(MediaMetadataRetriever.METADATA_KEY_DURATION)).toLong()*1000
            for((index,t) in listOf(0L,duration/2,(duration-100_000).coerceAtLeast(0)).withIndex()) {
                val b=checkNotNull(retriever.getFrameAtTime(t,MediaMetadataRetriever.OPTION_CLOSEST))
                // Signature safe-area pixels only; ignore top HUD and actual hand skeleton.
                val left=(b.width*.605f).toInt();val right=(b.width*.965f).toInt()
                val bottom=(b.height-maxOf(b.width*.035f,b.height*.045f)).toInt();val top=bottom-(b.width*.078f).toInt()
                var cyan=0;var violet=0;var white=0
                for(y in top until bottom) for(x in left until right) {
                    val p=b.getPixel(x,y);val r=Color.red(p);val g=Color.green(p);val blue=Color.blue(p)
                    if(g>140 && blue>140 && r<125) cyan++
                    if(r>60 && blue>150 && blue>r+20 && r>g+15) violet++
                    if(r>170 && g>170 && blue>170) white++
                }
                check(cyan>3 && violet>3) { "Missing violet/cyan signature: ${file.name} $index $cyan/$violet" }
                File(out,"${file.nameWithoutExtension}_$index.png").outputStream().use { b.compress(Bitmap.CompressFormat.PNG,100,it) }
                frames.put(JSONObject().put("timeUs",t).put("width",b.width).put("height",b.height).put("cyan",cyan).put("violet",violet).put("white",white));b.recycle()
            }
        } finally { retriever.release() }
        return JSONObject().put("file",file.name).put("frames",frames)
    }
}
