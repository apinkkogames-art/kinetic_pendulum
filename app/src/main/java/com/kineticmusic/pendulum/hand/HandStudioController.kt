package com.kineticmusic.pendulum.hand

import android.content.Context
import android.os.*
import android.net.Uri
import androidx.camera.video.*
import androidx.camera.view.PreviewView
import androidx.core.content.ContextCompat
import androidx.datastore.preferences.core.*
import androidx.lifecycle.LifecycleOwner
import com.kineticmusic.pendulum.R
import com.kineticmusic.pendulum.audio.AudioEngine
import com.kineticmusic.pendulum.data.preferences
import kotlinx.coroutines.*
import kotlinx.coroutines.flow.*
import java.io.File
import java.util.concurrent.atomic.AtomicBoolean
import java.util.concurrent.atomic.AtomicLong

enum class HandStage { HUB, LOADING, LIVE, RECORDING, STOPPING, FINALIZING, DESTINATION, SAVING, RESULT, ERROR, INTERRUPTED }
data class HandStudioState(val settings: HandSettings=HandSettings(),val stage: HandStage=HandStage.HUB,
    val sample: CameraSample?=null,val decision: GestureDecision?=null,val chord: Triad?=null,
    val expression: Expression=Expression(),val elapsedSeconds: Int=0,val progress: Float=0f,
    val readyChord: Triad?=null,
    val status: Int=R.string.hand_ready,val recordingAvailable: Boolean=false,val front: Boolean=true,
    val result: HandRecording?=null,val gallery: List<HandRecording> = emptyList())

/** Main-thread session owner. Only immutable musical commands cross into AudioEngine/record worker. */
class HandStudioController(private val context: Context,private val engine: AudioEngine) : AutoCloseable {
    companion object { private val generation=AtomicLong(100);private val preferenceKey=stringPreferencesKey("hand_studio_v1") }
    private val mutable=MutableStateFlow(HandStudioState());val state=mutable.asStateFlow()
    private val adSession = com.kineticmusic.pendulum.ads.PerformanceOpportunity()
    private var completedSession: String? = null
    fun finishSession(done: ()->Unit) {
        val id = completedSession; completedSession = null
        if (id == null) {
            (context.applicationContext as com.kineticmusic.pendulum.PendulumApplication).privacy.ads.trace("EXPECTED_SKIP", "NO-03", "NO_COMPLETED_PERFORMANCE")
            done(); return
        }
        scope.launch {
            // Wait only for the actual audio release tail; never wait for ad loading.
            repeat(50) { if (engine.playing) delay(10) }
            val ads = (context.applicationContext as com.kineticmusic.pendulum.PendulumApplication).privacy.ads
            ads.completedWork(id); ads.normalBoundary(id, "home", done)
        }
    }
    private val scope=CoroutineScope(SupervisorJob()+Dispatchers.Main.immediate)
    private val main=Handler(Looper.getMainLooper())
    private var camera: HandCameraSession?=null;private var capture: VideoCapture<Recorder>?=null
    private var cameraReady=false
    private var compatibilityGesture=false
    private var machine: StableGestureStateMachine?=null;private var ledger=MusicLedger()
    private var token=0L;private var origin=0L;private var active=false
    private var recordingOpportunity = ""
    private var recordingManualStop = false
    private var recording: Recording?=null;private var recordStart=0L;private var requestStart=0L
    private var temp: File?=null;private var frozen: List<MusicCommand> = emptyList()
    private val cancelled=AtomicBoolean(false);private var finalizing: Job?=null
    private val store=HandRecordingStore(context)
    var lastCameraDiagnostics: Map<String,Any> = emptyMap();private set
    var lastProof: HandMediaProof?=null;private set
    private var pendingOutput: File?=null
    private val recordingClockEstimates=ArrayList<Long>(16)
    var recordingClockSpreadUs=0L;private set
    private val frameAges=ArrayList<Double>(4096)
    private val musicalTiming=ArrayList<Map<String,Long>>(512)
    private var previousGesture=StrumState.SEARCHING
    private val debugDiagnostics=(context.applicationInfo.flags and android.content.pm.ApplicationInfo.FLAG_DEBUGGABLE)!=0
    private var diagnosticSamples=0;private var diagnosticAtUs=-1L
    var latencyDiagnostics: Map<String,Any> = emptyMap();private set
    private var closed=false
    private var audioHasPlayed=false
    val elapsedUs get()=((SystemClock.elapsedRealtimeNanos()-origin)/1000).coerceAtLeast(0)
    init {
        // Only our own abandoned private temporary files are removed. No public/owner files.
        // Temporary files are owned by this controller and removed only after its worker joins.
        scope.launch {
            try {
                val raw=context.preferences.data.first()[preferenceKey]
                if(raw!=null && raw.length<512) {
                    val s=HandSettingsCodec.decode(raw)
                    mutable.value=mutable.value.copy(settings=s)
                }
            } catch(_: Exception) { /* Unknown/old/malformed preference falls back without altering Composer. */ }
            refreshGallery()
        }
    }
    fun configure(value: HandSettings) {
        mutable.value=mutable.value.copy(settings=value)
        if(active) { submit(machine?.configure(value,elapsedUs) ?: emptyList());refreshGesture() }
        scope.launch {
            try { context.preferences.edit { it[preferenceKey]=HandSettingsCodec.encode(value) } }
            catch(_: Exception) { mutable.value=mutable.value.copy(status=R.string.preferences_error) }
        }
    }
    fun start(owner: LifecycleOwner,preview: PreviewView,front: Boolean=true) {
        if(active || closed || finalizing?.isActive==true || mutable.value.stage in listOf(HandStage.STOPPING,HandStage.FINALIZING,HandStage.SAVING,HandStage.DESTINATION)) return
        stopAudioCamera();adSession.start(java.util.UUID.randomUUID().toString()); completedSession=null
        token=generation.incrementAndGet();origin=SystemClock.elapsedRealtimeNanos();active=true
        cancelled.set(false);audioHasPlayed=false;cameraReady=false;compatibilityGesture=false;frameAges.clear();musicalTiming.clear();previousGesture=StrumState.SEARCHING
        ledger=MusicLedger();machine=StableGestureStateMachine(token,state.value.settings)
        diagnosticSamples=0;diagnosticAtUs=-1
        engine.startHand(token,origin)
        submit(listOf(MusicCommand(0,CommandKind.START,settings=state.value.settings,expression=Expression(brightness=state.value.settings.brightness))))
        mutable.value=mutable.value.copy(stage=HandStage.LOADING,status=R.string.hand_model_loading,sample=null,decision=null,chord=null,readyChord=null,result=null,recordingAvailable=false)
        val current=token
        camera=HandCameraSession(context,owner,preview,current,origin,front,
            onReady={ facing,vc -> if(active && current==token) {
                capture=vc;cameraReady=true
                val audioReady=engine.isHandPlaying(current)
                mutable.value=mutable.value.copy(stage=if(audioReady) HandStage.LIVE else HandStage.LOADING,
                    status=if(audioReady) R.string.hand_move else R.string.hand_model_loading,front=facing,recordingAvailable=vc!=null)
            } },onFrame={ sample -> if(active && current==token) process(sample) },
            onError={ model -> if(active && current==token) {
                cancelRecording();stopAudioCamera();mutable.value=mutable.value.copy(stage=HandStage.ERROR,status=if(model) R.string.hand_model_failed else R.string.hand_camera_failed,sample=null,chord=null)
            } }).also { it.start() }
        main.post(tick)
    }
    private fun process(sample: CameraSample) {
        if((sample.compatibilityOverlay || sample.compatibilityTiming) && !compatibilityGesture) {
            // Only a real two-stream fallback or four measured slow results use this budget.
            // Keep real capture timestamps and the existing modern-device profile.
            machine=StableGestureStateMachine(token,state.value.settings,
                StrumThresholds(maxAgeUs=450_000,maxGapUs=450_000,lossUs=700_000))
            compatibilityGesture=true
        }
        if(frameAges.size<4096) frameAges+=sample.frameToResultMs
        camera?.renderSample(sample)
        // Cold synth preparation can outlast camera initialization. Start gesture evidence
        // only after this generation can render, rather than enqueue a late first chord.
        if(!engine.isHandPlaying(token)) { mutable.value=mutable.value.copy(sample=sample);return }
        val decision=machine?.accept(sample.frame,elapsedUs) ?: return
        if(debugDiagnostics && diagnosticSamples<2048 && elapsedUs-diagnosticAtUs>=40_000) {
            diagnosticSamples++;diagnosticAtUs=elapsedUs
            android.util.Log.i("HandR3Gates",org.json.JSONObject(machine!!.diagnostics()).toString())
        }
        if(decision.state!=previousGesture && musicalTiming.size<512) {
            musicalTiming+=mapOf("inputFrameUs" to sample.frame.timeUs,"resultAcceptedUs" to elapsedUs,
                "state" to decision.state.ordinal.toLong(),"commandUs" to (decision.commands.firstOrNull { it.kind==CommandKind.CHORD }?.timeUs ?: -1))
            previousGesture=decision.state
            if(debugDiagnostics) android.util.Log.i("HandR3Timing", "frameUs=${sample.frame.timeUs} resultUs=$elapsedUs state=${decision.state} attackUs=${decision.commands.firstOrNull { it.kind==CommandKind.CHORD }?.timeUs ?: -1}")
        }
        submit(decision.commands)
        camera?.overlayDecision(sample.frame.timeUs,decision)
        mutable.value=mutable.value.copy(sample=sample,decision=decision,chord=decision.chord,readyChord=decision.readyChord,
            status=when {
                decision.state==StrumState.STRUM_ATTACK -> R.string.hand_strum_attack
                decision.chord!=null -> R.string.hand_chord_hold
                decision.hands==0 -> R.string.hand_tracking_lost
                state.value.settings.mode==HandMode.TWO && sample.frame.hands.any { it.physical==PhysicalHand.RIGHT } && sample.frame.hands.none { it.physical==PhysicalHand.LEFT } -> R.string.hand_right_only
                decision.uncertain -> R.string.hand_uncertain
                decision.count==5 -> R.string.hand_open_stop
                decision.readyChord!=null -> R.string.hand_ready_quiet
                decision.state==StrumState.RELEASED -> R.string.hand_released
                else -> R.string.hand_ready
            })
    }
    private fun refreshGesture() {
        val m=machine ?: return
        mutable.value=mutable.value.copy(chord=m.heldChord,readyChord=m.readyChord,status=when {
            m.state==StrumState.STRUM_ATTACK -> R.string.hand_strum_attack
            m.heldChord!=null -> R.string.hand_chord_hold
            m.readyChord!=null -> R.string.hand_ready_quiet
            else -> R.string.hand_released
        })
    }
    fun playReadyChord() {
        if(!active || state.value.stage !in listOf(HandStage.LIVE,HandStage.RECORDING)) return
        submit(machine?.touchPlay(elapsedUs) ?: emptyList());refreshGesture()
    }
    fun releaseChord() {
        if(!active) return
        submit(machine?.touchRelease(elapsedUs) ?: emptyList());refreshGesture()
    }
    private fun submit(commands: List<MusicCommand>) {
        try {
            for(raw in commands) {
                // Shared absolute target time for AudioTrack PCM and the recorded ledger/HUD.
                val e=raw.copy(timeUs=raw.timeUs+engine.handLookaheadUs)
                ledger.add(e)
                if(e.kind==CommandKind.CHORD) adSession.music(raw.timeUs)
                camera?.overlayCommands(listOf(e))
                check(engine.handCommand(token,e)) { "Audio command queue full" }
                if(e.kind==CommandKind.CHORD) mutable.value=mutable.value.copy(chord=e.chord)
                if(e.kind==CommandKind.RELEASE || e.kind==CommandKind.STOP) mutable.value=mutable.value.copy(chord=null)
                if(e.kind==CommandKind.EXPRESSION) mutable.value=mutable.value.copy(expression=e.expression)
            }
        } catch(error: Exception) { android.util.Log.e("HandMusicAudio","Command rejected",error);stopAudioCamera();mutable.value=mutable.value.copy(stage=HandStage.ERROR,status=R.string.hand_audio_failed,chord=null,sample=null) }
    }
    private val tick=object: Runnable {
        override fun run() {
            if(!active) return
            if(engine.status.value.error && elapsedUs>100_000) {
                cancelRecording();stopAudioCamera();mutable.value=mutable.value.copy(stage=HandStage.ERROR,status=R.string.hand_audio_failed,sample=null,chord=null);return
            }
            // Old generation playback can remain true while its release tail drains.
            // Only this generation's actual output may establish the interruption guard.
            if(engine.isHandPlaying(token)) audioHasPlayed=true else if(audioHasPlayed) { interrupt();return }
            if(cameraReady && state.value.stage==HandStage.LOADING && engine.isHandPlaying(token)) {
                mutable.value=mutable.value.copy(stage=HandStage.LIVE,status=R.string.hand_move)
            }
            val commands=machine?.tick(elapsedUs) ?: emptyList();submit(commands)
            if(commands.any { it.kind==CommandKind.RELEASE }) refreshGesture()
            if(elapsedUs>900_000_000) { interrupt();return }
            if(state.value.stage==HandStage.RECORDING) {
                val seconds=((elapsedUs-recordStart)/1_000_000).toInt().coerceAtLeast(0)
                mutable.value=mutable.value.copy(elapsedSeconds=seconds)
                if(seconds>=60) stopRecording(manual=false)
            }
            main.postDelayed(this,50)
        }
    }
    fun switchCamera(owner: LifecycleOwner,preview: PreviewView) {
        if(state.value.stage!=HandStage.LIVE) return
        if(!preview.isAttachedToWindow) return
        val facing=!state.value.front
        val previous=camera;camera=null
        previous?.let { lastCameraDiagnostics=it.diagnostics() }
        stopAudioCamera()
        mutable.value=mutable.value.copy(stage=HandStage.LOADING,status=R.string.hand_switching,sample=null,chord=null)
        val current=token
        previous?.closeAfter {
            if(!closed && token==current && state.value.stage==HandStage.LOADING && preview.isAttachedToWindow)
                start(owner,preview,facing)
        } ?: start(owner,preview,facing)
    }
    fun startRecording() {
        if(state.value.stage!=HandStage.LIVE || capture==null) return
        adSession.output(); completedSession=null
        recordingOpportunity=java.util.UUID.randomUUID().toString(); recordingManualStop=false
        val dir=File(context.cacheDir,"hand_music").apply { mkdirs() }
        if(dir.usableSpace<150L*1024*1024) { mutable.value=mutable.value.copy(status=R.string.hand_storage_full);return }
        val file=File(dir,"camera_${token}.mp4");temp=file;cancelled.set(false);requestStart=elapsedUs;recordingClockEstimates.clear()
        mutable.value=mutable.value.copy(stage=HandStage.STOPPING,status=R.string.hand_starting_record)
        val current=token
        try {
            val options=FileOutputOptions.Builder(file).setDurationLimitMillis(60_000).setFileSizeLimit(100L*1024*1024).build()
            // Intentionally VIDEO ONLY. withAudioEnabled() is never called.
            recording=capture!!.output.prepareRecording(context,options).start(ContextCompat.getMainExecutor(context)) { event ->
                if(current!=token || closed) { if(event is VideoRecordEvent.Finalize) file.delete();return@start }
                when(event) {
                    is VideoRecordEvent.Start -> {
                        recordStart=elapsedUs
                        if(cancelled.get()) recording?.stop()
                        else mutable.value=mutable.value.copy(stage=HandStage.RECORDING,status=R.string.hand_recording,elapsedSeconds=0)
                    }
                    is VideoRecordEvent.Status -> {
                        val duration=event.recordingStats.recordedDurationNanos/1000
                        val rendered=camera?.renderedFrameUs ?: 0L
                        if(duration>0 && rendered>duration && recordingClockEstimates.size<16) {
                            recordingClockEstimates+=rendered-duration
                            val sorted=recordingClockEstimates.sorted()
                            recordStart=sorted[sorted.size/2].coerceAtLeast(requestStart-200_000)
                            recordingClockSpreadUs=sorted.last()-sorted.first()
                        }
                    }
                    is VideoRecordEvent.Finalize -> {
                        recording=null
                        if(cancelled.get()) { file.delete();temp=null;stopAudioCamera();mutable.value=mutable.value.copy(stage=HandStage.HUB,status=R.string.hand_cancelled);return@start }
                        if(event.hasError() && event.error !in listOf(VideoRecordEvent.Finalize.ERROR_DURATION_LIMIT_REACHED,VideoRecordEvent.Finalize.ERROR_FILE_SIZE_LIMIT_REACHED)) {
                            file.delete();temp=null;stopAudioCamera();mutable.value=mutable.value.copy(stage=HandStage.ERROR,status=R.string.hand_record_failed);return@start
                        }
                        frozen=ledger.snapshot();stopAudioCamera();finalizeRecording()
                    }
                }
            }
        } catch(_: Exception) { file.delete();temp=null;recording=null;mutable.value=mutable.value.copy(stage=HandStage.LIVE,status=R.string.hand_record_failed) }
    }
    fun stopRecording(manual: Boolean=true) {
        if(state.value.stage!=HandStage.RECORDING) return
        recordingManualStop=manual
        mutable.value=mutable.value.copy(stage=HandStage.STOPPING,status=R.string.hand_stopping)
        recording?.stop()
    }
    private fun finalizeRecording() {
        val input=temp ?: return
        mutable.value=mutable.value.copy(stage=HandStage.FINALIZING,status=R.string.hand_finalizing,progress=0f,sample=null,chord=null)
        finalizing=scope.launch {
            val output=File(input.parentFile,"final_${input.name}")
            try {
                withContext(Dispatchers.IO) {
                    val proof=HandRecordingMux().render(input,output,frozen,recordStart,cancelled::get,
                        phase={ status -> main.post { if(!closed && !cancelled.get()) mutable.value=mutable.value.copy(status=status) } }) { progress ->
                        main.post { if(!closed && !cancelled.get()) mutable.value=mutable.value.copy(progress=progress) }
                    }
                    lastProof=proof
                    if(cancelled.get()) throw CancellationException()
                }
                if(cancelled.get() || closed) throw CancellationException()
                pendingOutput=output
                val proof=checkNotNull(lastProof)
                check(output.isFile && output.length()>0 && proof.durationUs>=250_000 && proof.videoSamples>1 && proof.audioSamples>0)
                (context.applicationContext as com.kineticmusic.pendulum.PendulumApplication).privacy.ads.trace(
                    "MEDIA_VERIFIED", "IN-05", "duration_us=${proof.durationUs};bytes=${output.length()};manual_stop=$recordingManualStop")
                (context.applicationContext as com.kineticmusic.pendulum.PendulumApplication).privacy.ads.verifiedRecording(recordingOpportunity, "hand", recordingManualStop) {
                    if(!closed && !cancelled.get()) mutable.value=mutable.value.copy(stage=HandStage.DESTINATION,status=R.string.hand_choose_destination,progress=1f)
                }
            } catch(_: CancellationException) { output.delete();input.delete();temp=null;mutable.value=mutable.value.copy(stage=HandStage.HUB,status=R.string.hand_cancelled) }
            catch(_: NoRecordedMusicException) {
                output.delete();input.delete();temp=null;frozen=emptyList()
                mutable.value=mutable.value.copy(stage=HandStage.ERROR,status=R.string.hand_no_music)
            }
            catch(error: Exception) { android.util.Log.e("HandMusicRecord","Finalization failed",error);output.delete();mutable.value=mutable.value.copy(stage=HandStage.ERROR,status=R.string.hand_record_failed) }
        }
    }
    /** Verified private result is retained until a destination succeeds or the owner discards it. */
    fun shareRecording(ready: (Uri?)->Unit) {
        if(state.value.stage!=HandStage.DESTINATION || lastProof==null) return
        val output=pendingOutput ?: return
        mutable.value=state.value.copy(stage=HandStage.SAVING,status=R.string.hand_saving)
        finalizing=scope.launch {
            try {
                val uri=withContext(Dispatchers.IO) { com.kineticmusic.pendulum.video.RecordingShare.prepare(context,output) }
                if(!closed && !cancelled.get()) {
                    mutable.value=state.value.copy(stage=HandStage.DESTINATION,status=R.string.hand_choose_destination)
                    ready(uri)
                }
            } catch(_: Exception) {
                if(!closed) mutable.value=state.value.copy(stage=HandStage.DESTINATION,status=R.string.hand_save_failed)
                ready(null)
            }
        }
    }
    fun saveRecording(target: Uri?=null) {
        if(state.value.stage!=HandStage.DESTINATION) return
        val output=pendingOutput ?: return
        val proof=lastProof ?: return
        cancelled.set(false)
        mutable.value=mutable.value.copy(stage=HandStage.SAVING,status=R.string.hand_saving)
        finalizing=scope.launch {
            var saved: Uri?=null
            try {
                val entry=withContext(Dispatchers.IO) {
                    val uri=if(target==null) store.publish(output,cancelled::get) else {
                        store.copyVerified(output,target,cancelled::get);target
                    }
                    saved=uri
                    if(cancelled.get()) throw CancellationException()
                    if(target!=null) store.rememberDocument(uri,proof.durationUs/1000)
                    HandRecording(uri,store.displayName(uri),proof.durationUs/1000)
                }
                temp?.delete();temp=null;output.delete();pendingOutput=null;frozen=emptyList();refreshGallery()
                mutable.value=mutable.value.copy(stage=HandStage.RESULT,status=R.string.hand_saved,result=entry,progress=1f)
            } catch(_: CancellationException) {
                saved?.let { withContext(Dispatchers.IO) { runCatching { store.deleteCreatedUri(it) }
                    .onFailure { error -> android.util.Log.w("HandMusicRecord","New destination cleanup failed",error) } } }
                temp?.delete();temp=null;output.delete();pendingOutput=null;frozen=emptyList()
                mutable.value=mutable.value.copy(stage=HandStage.HUB,status=R.string.hand_cancelled)
            } catch(error: Exception) {
                android.util.Log.e("HandMusicRecord","Destination save failed",error)
                mutable.value=mutable.value.copy(stage=HandStage.DESTINATION,status=R.string.hand_save_failed)
            }
        }
    }
    fun retry() { if(temp?.isFile==true && frozen.isNotEmpty()) { cancelled.set(false);finalizeRecording() } else hub() }
    fun cancelRecording() {
        cancelled.set(true)
        recording?.stop()
        if(recording==null && finalizing?.isActive!=true) { temp?.delete();temp=null;pendingOutput?.delete();pendingOutput=null;frozen=emptyList() }
    }
    fun hub() {
        if(state.value.stage==HandStage.LIVE) completedSession=adSession.take()
        else if(state.value.stage!=HandStage.HUB) { adSession.cancel(); completedSession=null }
        cancelRecording();stopAudioCamera()
        val worker=finalizing
        val stopping=recording!=null || worker?.isActive==true
        mutable.value=mutable.value.copy(stage=if(stopping) HandStage.STOPPING else HandStage.HUB,
            status=if(stopping) R.string.hand_stopping else R.string.hand_ready,chord=null,sample=null,result=null)
        if(worker?.isActive==true) scope.launch {
            worker.join()
            if(!closed && cancelled.get() && state.value.stage==HandStage.STOPPING)
                mutable.value=mutable.value.copy(stage=HandStage.HUB,status=R.string.hand_cancelled)
        }
        refreshGallery()
    }
    fun interrupt() {
        adSession.cancel(); completedSession=null
        if(!active && state.value.stage !in listOf(HandStage.FINALIZING,HandStage.SAVING,HandStage.LOADING)) return
        cancelRecording();stopAudioCamera();mutable.value=mutable.value.copy(stage=HandStage.INTERRUPTED,status=R.string.hand_interrupted,chord=null,sample=null)
    }
    private fun stopAudioCamera() {
        main.removeCallbacks(tick)
        if(active) { machine?.stop(elapsedUs)?.let { commands -> for(e in commands) runCatching { ledger.add(e.copy(timeUs=e.timeUs+engine.handLookaheadUs)) } } }
        active=false
        camera?.let { lastCameraDiagnostics=it.diagnostics();it.close() };camera=null;capture=null
        if(frameAges.isNotEmpty()) {
            val a=frameAges.sorted()
            latencyDiagnostics=mapOf("samples" to a.size,"frameToResultP50Ms" to a[a.size/2],
                "frameToResultP95Ms" to a[((a.size-1)*.95).toInt()],"audioLookaheadMs" to engine.handLookaheadUs/1000.0,
                "readyMinimumMs" to 120,"clockOriginSpreadUs" to recordingClockSpreadUs,
                "musicalTransitions" to musicalTiming.toList(),"acousticLatency" to "NOT_MEASURED")
        }
        if(token!=0L) engine.endHand(token)
        mutable.value=mutable.value.copy(chord=null,readyChord=null,decision=null)
        if(debugDiagnostics && frameAges.isNotEmpty()) {
            android.util.Log.i("HandR3Session","camera=${org.json.JSONObject(lastCameraDiagnostics)} latency=${org.json.JSONObject(latencyDiagnostics)} gates=${org.json.JSONObject(machine?.diagnostics() ?: emptyMap<String,Any>())}")
            scope.launch {
                repeat(20) {
                    if(!engine.playing) { android.util.Log.i("HandR3Session","audio=${engine.diagnosticsJson()}");return@launch }
                    delay(50)
                }
            }
        }
    }
    fun audition(count: Int) {
        if(state.value.stage in listOf(HandStage.FINALIZING,HandStage.STOPPING,HandStage.LOADING,HandStage.DESTINATION,HandStage.SAVING)) return
        if(active) {
            playReadyChord()
            return
        }
        adSession.start(java.util.UUID.randomUUID().toString()); completedSession=null
        token=generation.incrementAndGet();val current=token;val settings=state.value.settings
        origin=SystemClock.elapsedRealtimeNanos();ledger=MusicLedger();machine=StableGestureStateMachine(current,settings)
        engine.startHand(current,origin)
        submit(machine!!.audition(count,0))
        mutable.value=mutable.value.copy(chord=Chords.triad(count,settings))
        main.postDelayed({ if(current==token) { submit(machine?.touchRelease(elapsedUs) ?: emptyList());
            main.postDelayed({ if(current==token) { engine.endHand(current);mutable.value=mutable.value.copy(chord=null,readyChord=null) } },100) } },1000)
    }
    fun refreshGallery() { scope.launch {
        val list=withContext(Dispatchers.IO) { runCatching { store.list() }.getOrDefault(emptyList()) }
        mutable.value=mutable.value.copy(gallery=list)
    } }
    fun deleteRecording(entry: HandRecording,complete: (Boolean)->Unit) { scope.launch {
        val deleted=withContext(Dispatchers.IO) { runCatching { store.deleteSaved(entry.uri) }.getOrDefault(false) }
        if(deleted) {
            val gallery=withContext(Dispatchers.IO) { store.list() }
            val removedResult=state.value.result?.uri==entry.uri
            mutable.value=mutable.value.copy(gallery=gallery,result=if(removedResult) null else state.value.result,
                stage=if(removedResult && state.value.stage==HandStage.RESULT) HandStage.HUB else state.value.stage)
        }
        complete(deleted)
    } }
    override fun close() {
        if(closed) return
        cancelRecording();stopAudioCamera();closed=true
        // Finalization observes cancellation before publish; do not abandon an IO cleanup coroutine.
        scope.launch { finalizing?.join();temp?.delete();pendingOutput?.delete();scope.cancel() }
    }
}
