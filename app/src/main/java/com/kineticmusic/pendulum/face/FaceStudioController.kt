package com.kineticmusic.pendulum.face

import android.content.Context
import android.net.Uri
import android.os.*
import androidx.camera.video.*
import androidx.camera.view.PreviewView
import androidx.core.content.ContextCompat
import androidx.lifecycle.LifecycleOwner
import com.kineticmusic.pendulum.R
import com.kineticmusic.pendulum.audio.AudioEngine
import com.kineticmusic.pendulum.music.*
import kotlinx.coroutines.*
import kotlinx.coroutines.flow.*
import java.io.File
import java.util.concurrent.atomic.AtomicBoolean
import java.util.concurrent.atomic.AtomicLong

enum class FaceStage { HUB, LOADING, LIVE, RECORDING, STOPPING, FINALIZING, DESTINATION, SAVING, RESULT, ERROR, INTERRUPTED }
data class FaceStudioState(val mix: FaceMix=FaceMix(),val stage: FaceStage=FaceStage.HUB,
    val decision: FaceDecision?=null,val elapsedSeconds: Int=0,val progress: Float=0f,
    val status: Int=R.string.face_ready,val recordingAvailable: Boolean=false,val front: Boolean=true,val cameraReady: Boolean=false,val performanceReady: Boolean=false,
    val result: FaceRecording?=null,val gallery: List<FaceRecording> = emptyList(),val custom: List<FaceCustomPreset> = emptyList())

/** Main-thread camera owner; only immutable score snapshots/commands enter the PCM worker. */
class FaceStudioController(private val context: Context,private val engine: AudioEngine): AutoCloseable {
    companion object { private val generation=AtomicLong(100000) }
    private val mutable=MutableStateFlow(FaceStudioState());val state=mutable.asStateFlow()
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
    private val store=FaceRecordingStore(context);private val presets=FacePresetStore(context)
    private var camera: FaceCameraSession?=null;private var capture: VideoCapture<Recorder>?=null
    private var machine: FaceGestureMachine?=null;private var ledger=FaceLedger()
    private var token=0L;private var origin=0L;private var active=false;private var cameraReady=false
    private var audioStarted=false;private var closed=false
    internal var syntheticInput=false
    private var recordingOpportunity = ""
    private var recordingManualStop = false
    private var recording: Recording?=null;private var recordStart=0L;private var requestStart=0L
    private var temp: File?=null;private var pendingOutput: File?=null
    private var frozen: List<FaceMusicCommand> = emptyList();private var frozenMix=FaceMix()
    private val cancelled=AtomicBoolean(false);private var finalizing: Job?=null
    private val clockEstimates=ArrayList<Long>(16)
    var clockSpreadUs=0L;private set
    var lastCameraDiagnostics: Map<String,Any> = emptyMap();private set
    var lastProof: FaceMediaProof?=null;private set
    val elapsedUs get()=((SystemClock.elapsedRealtimeNanos()-origin)/1000).coerceAtLeast(0)
    init { refreshGallery();refreshPresets() }
    fun configure(mix: FaceMix) {
        if(state.value.stage!=FaceStage.HUB) return
        mutable.value=state.value.copy(mix=mix.frozen())
    }
    fun volume(value: Int) {
        val mix=state.value.mix.copy(volume=value.coerceIn(0,100));mutable.value=state.value.copy(mix=mix)
        if(active) submit(listOf(FaceMusicCommand(elapsedUs,FaceCommandKind.VOLUME,mix.volume/100f)))
    }
    fun refreshPresets() { scope.launch { try {
        // Read the latest stage AFTER I/O. Capturing state.value as the copy()
        // receiver before suspension can overwrite an already-started camera.
        val loaded=withContext(Dispatchers.IO) { presets.list() }
        mutable.value=state.value.copy(custom=loaded)
    }
        catch(_: Exception) { mutable.value=state.value.copy(status=R.string.face_custom_error) } } }
    fun saveCustom(mix: FaceMix,id: String?=null) { scope.launch { try {
        val saved=withContext(Dispatchers.IO) { presets.save(mix,id) };configure(saved.mix);refreshPresets()
    } catch(_: Exception) { mutable.value=state.value.copy(status=R.string.face_custom_error) } } }
    fun deleteCustom(id: String) { scope.launch { try { withContext(Dispatchers.IO) { presets.delete(id) };refreshPresets() }
        catch(_: Exception) { mutable.value=state.value.copy(status=R.string.face_custom_error) } } }
    fun start(owner: LifecycleOwner,preview: PreviewView,front: Boolean=true) {
        if(active || closed || finalizing?.isActive==true || state.value.stage !in listOf(FaceStage.HUB,FaceStage.INTERRUPTED,FaceStage.ERROR,FaceStage.LOADING)) return
        adSession.start(java.util.UUID.randomUUID().toString()); completedSession=null
        token=generation.incrementAndGet();origin=SystemClock.elapsedRealtimeNanos();active=true;cameraReady=false;audioStarted=false
        cancelled.set(false);ledger=FaceLedger();machine=FaceGestureMachine(state.value.mix);frozenMix=state.value.mix.frozen()
        engine.startFace(token,origin,frozenMix)
        mutable.value=state.value.copy(stage=FaceStage.LOADING,status=R.string.hand_model_loading,decision=null,result=null,recordingAvailable=false,cameraReady=false,performanceReady=false)
        val current=token
        camera=FaceCameraSession(context,owner,preview,current,origin,front,
            onReady={ facing,vc->if(active && token==current) { capture=vc;cameraReady=true
                mutable.value=state.value.copy(front=facing,recordingAvailable=vc!=null,cameraReady=true) } },
            onFrame={ sample->if(active && token==current) {
                camera?.renderSample(sample)
                if(!syntheticInput && engine.isFacePlaying(token)) process(sample.observation)
            } },onError={ model->if(active && token==current) {
                cancelRecording();stopAudioCamera();mutable.value=state.value.copy(stage=FaceStage.ERROR,status=if(model) R.string.face_model_failed else R.string.hand_camera_failed)
            } }).also { it.overlayMix(frozenMix);it.start() }
        main.post(tick)
    }
    private fun process(observation: FaceObservation) {
        val decision=machine?.accept(observation,elapsedUs) ?: return
        submit(decision.commands)
        mutable.value=state.value.copy(decision=decision,performanceReady=machine?.readyToPerform==true,status=when(decision.state) {
            FaceMusicState.CALIBRATING->R.string.face_calibrate
            FaceMusicState.ACTIVE,FaceMusicState.RELEASE_PENDING->R.string.face_playing
            FaceMusicState.START_PENDING->R.string.face_start_pending
            FaceMusicState.FACE_LOST->R.string.face_lost
            FaceMusicState.PAUSED->R.string.face_stopped
            else->R.string.face_silent
        })
    }
    /** Test-only callers inject measurements, never substitute them for optical acceptance. */
    internal fun fixture(observation: FaceObservation) { if(active) process(observation) }
    internal fun ledgerForTest()=ledger.snapshot()
    internal fun gestureDiagnosticsForTest()=machine?.diagnostics() ?: emptyMap()
    internal fun closeOpticalForFixture() { camera?.close();camera=null }
    fun stopMusic() {
        if(active) submit(machine?.stop(elapsedUs) ?: emptyList())
        mutable.value=state.value.copy(status=R.string.face_stopped,decision=null,performanceReady=false)
    }
    fun transition() { if(machine?.active==true) submit(listOf(FaceMusicCommand(elapsedUs,FaceCommandKind.FILL_REQUEST))) }
    private fun submit(values: List<FaceMusicCommand>) {
        try { for(value in values) {
            val e=value.copy(timeUs=value.timeUs+engine.faceLookaheadUs)
            if(value.kind in listOf(FaceCommandKind.MUSIC_START, FaceCommandKind.BRANCH_SET, FaceCommandKind.REGISTER_LIFT, FaceCommandKind.ENERGY_CHANGE, FaceCommandKind.FILL_REQUEST)) adSession.music(value.timeUs)
            check(engine.faceCommand(token,e)) { "Face audio queue rejected" };ledger.add(e);camera?.overlayCommands(listOf(e))
        } } catch(_: Exception) { cancelRecording();stopAudioCamera();mutable.value=state.value.copy(stage=FaceStage.ERROR,status=R.string.hand_audio_failed) }
    }
    private val tick=object: Runnable {
        override fun run() {
            if(!active) return
            if(engine.isFacePlaying(token)) audioStarted=true
            else if(audioStarted || engine.status.value.error) { interrupt();return }
            if(cameraReady && state.value.stage==FaceStage.LOADING && audioStarted) mutable.value=state.value.copy(stage=FaceStage.LIVE,status=R.string.face_calibrate)
            submit(machine?.tick(elapsedUs) ?: emptyList())
            if(machine?.state==FaceMusicState.FACE_LOST) mutable.value=state.value.copy(status=R.string.face_lost,decision=null,performanceReady=false)
            if(elapsedUs>890_000_000) { interrupt();return }
            if(state.value.stage==FaceStage.RECORDING) mutable.value=state.value.copy(elapsedSeconds=((elapsedUs-recordStart)/1_000_000).toInt().coerceAtLeast(0))
            main.postDelayed(this,50)
        }
    }
    fun switchCamera(owner: LifecycleOwner,preview: PreviewView) {
        if(state.value.stage!=FaceStage.LIVE || !preview.isAttachedToWindow) return
        val front=!state.value.front;val old=camera;camera=null;stopAudioCamera()
        mutable.value=state.value.copy(stage=FaceStage.LOADING,status=R.string.hand_switching,decision=null)
        val current=token
        old?.closeAfter { if(!closed && token==current && preview.isAttachedToWindow && state.value.stage==FaceStage.LOADING) start(owner,preview,front) }
            ?: start(owner,preview,front)
    }
    fun startRecording() {
        if(state.value.stage!=FaceStage.LIVE || capture==null) return
        adSession.output(); completedSession=null
        recordingOpportunity=java.util.UUID.randomUUID().toString(); recordingManualStop=false
        val dir=File(context.cacheDir,"face_music").apply { mkdirs() }
        if(dir.usableSpace<200L*1024*1024) { mutable.value=state.value.copy(status=R.string.hand_storage_full);return }
        val file=File(dir,"camera_${token}.mp4");temp=file;cancelled.set(false);requestStart=elapsedUs;clockEstimates.clear()
        mutable.value=state.value.copy(stage=FaceStage.STOPPING,status=R.string.hand_starting_record)
        val current=token
        try {
            val options=FileOutputOptions.Builder(file).setDurationLimitMillis(120000).setFileSizeLimit(200L*1024*1024).build()
            recording=capture!!.output.prepareRecording(context,options).start(ContextCompat.getMainExecutor(context)) { event->
                if(current!=token || closed) { if(event is VideoRecordEvent.Finalize) file.delete();return@start }
                when(event) {
                    is VideoRecordEvent.Start->{recordStart=elapsedUs
                        if(cancelled.get()) recording?.stop() else mutable.value=state.value.copy(stage=FaceStage.RECORDING,status=R.string.hand_recording,elapsedSeconds=0) }
                    is VideoRecordEvent.Status->{val duration=event.recordingStats.recordedDurationNanos/1000
                        val rendered=camera?.renderedFrameUs ?: 0
                        if(duration>0 && rendered>duration && clockEstimates.size<16) {
                            clockEstimates+=rendered-duration;val sorted=clockEstimates.sorted()
                            recordStart=sorted[sorted.size/2].coerceAtLeast(requestStart-200000);clockSpreadUs=sorted.last()-sorted.first()
                        } }
                    is VideoRecordEvent.Finalize->{recording=null
                        if(cancelled.get()) { file.delete();temp=null;stopAudioCamera();mutable.value=state.value.copy(stage=FaceStage.HUB,status=R.string.hand_cancelled);return@start }
                        if(event.hasError() && event.error !in listOf(VideoRecordEvent.Finalize.ERROR_DURATION_LIMIT_REACHED,VideoRecordEvent.Finalize.ERROR_FILE_SIZE_LIMIT_REACHED)) {
                            file.delete();temp=null;stopAudioCamera();mutable.value=state.value.copy(stage=FaceStage.ERROR,status=R.string.hand_record_failed);return@start
                        }
                        // Preserve the final UI master volume in the command stream; initial snapshot stays immutable.
                        frozen=ledger.snapshot();stopAudioCamera();finalizeRecording()
                    }
                }
            }
        } catch(_: Exception) { file.delete();temp=null;recording=null;mutable.value=state.value.copy(stage=FaceStage.LIVE,status=R.string.hand_record_failed) }
    }
    fun stopRecording() { if(state.value.stage==FaceStage.RECORDING) { recordingManualStop=true;mutable.value=state.value.copy(stage=FaceStage.STOPPING,status=R.string.hand_stopping);recording?.stop() } }
    private fun finalizeRecording() {
        val input=temp ?: return;mutable.value=state.value.copy(stage=FaceStage.FINALIZING,status=R.string.hand_finalizing,decision=null)
        finalizing=scope.launch {
            val output=File(input.parentFile,"final_${input.name}")
            try {
                lastProof=withContext(Dispatchers.IO) { FaceRecordingMux().render(input,output,frozen,recordStart,frozenMix,cancelled::get,
                    progress={ p->main.post { if(!closed) mutable.value=state.value.copy(progress=p) } }) }
                if(cancelled.get() || closed) throw CancellationException()
                pendingOutput=output
                val proof=checkNotNull(lastProof)
                check(output.isFile && output.length()>0 && proof.durationUs>=250_000 && proof.videoSamples>1 && proof.audioSamples>0)
                (context.applicationContext as com.kineticmusic.pendulum.PendulumApplication).privacy.ads.trace(
                    "MEDIA_VERIFIED", "IN-06", "duration_us=${proof.durationUs};bytes=${output.length()};manual_stop=$recordingManualStop")
                (context.applicationContext as com.kineticmusic.pendulum.PendulumApplication).privacy.ads.verifiedRecording(recordingOpportunity, "face", recordingManualStop) {
                    if(!closed && !cancelled.get()) mutable.value=state.value.copy(stage=FaceStage.DESTINATION,status=R.string.hand_choose_destination)
                }
            } catch(_: CancellationException) { output.delete();input.delete();temp=null;mutable.value=state.value.copy(stage=FaceStage.HUB,status=R.string.hand_cancelled) }
            catch(_: NoFaceMusicException) { output.delete();input.delete();temp=null;frozen=emptyList();mutable.value=state.value.copy(stage=FaceStage.ERROR,status=R.string.face_no_music) }
            catch(error: Exception) { android.util.Log.e("FaceMusicRecord","Finalize",error);output.delete();mutable.value=state.value.copy(stage=FaceStage.ERROR,status=R.string.hand_record_failed) }
        }
    }
    fun shareRecording(ready: (Uri?)->Unit) {
        if(state.value.stage!=FaceStage.DESTINATION || lastProof==null) return
        val output=pendingOutput ?: return
        mutable.value=state.value.copy(stage=FaceStage.SAVING,status=R.string.hand_saving)
        finalizing=scope.launch {
            try {
                val uri=withContext(Dispatchers.IO) { com.kineticmusic.pendulum.video.RecordingShare.prepare(context,output) }
                if(!closed && !cancelled.get()) {
                    mutable.value=state.value.copy(stage=FaceStage.DESTINATION,status=R.string.hand_choose_destination)
                    ready(uri)
                }
            } catch(_: Exception) {
                if(!closed) mutable.value=state.value.copy(stage=FaceStage.DESTINATION,status=R.string.hand_save_failed)
                ready(null)
            }
        }
    }
    fun saveRecording(target: Uri?=null) {
        if(state.value.stage!=FaceStage.DESTINATION) return
        val output=pendingOutput ?: return;val proof=lastProof ?: return
        mutable.value=state.value.copy(stage=FaceStage.SAVING,status=R.string.hand_saving)
        finalizing=scope.launch {
            try {
                val entry=withContext(Dispatchers.IO) {
                    val uri=if(target==null) store.publish(output,cancelled::get) else { store.copyVerified(output,target,cancelled::get);target }
                    if(target!=null) store.rememberDocument(uri,proof.durationUs/1000)
                    FaceRecording(uri,store.displayName(uri),proof.durationUs/1000)
                }
                // Keep the private command ledger for Export WAV until this result is dismissed.
                temp?.delete();temp=null;output.delete();pendingOutput=null;refreshGallery()
                mutable.value=state.value.copy(stage=FaceStage.RESULT,status=R.string.hand_saved,result=entry)
            } catch(_: Exception) { mutable.value=state.value.copy(stage=FaceStage.DESTINATION,status=R.string.hand_save_failed) }
        }
    }
    fun exportWav(target: Uri) {
        val duration=lastProof?.durationUs ?: return
        if(state.value.stage !in listOf(FaceStage.RESULT,FaceStage.DESTINATION)) return
        val prior=state.value.stage;mutable.value=state.value.copy(stage=FaceStage.SAVING,status=R.string.hand_rendering_audio)
        finalizing=scope.launch {
            val file=File(context.cacheDir,"face_music/wav_${token}.wav")
            try {
                withContext(Dispatchers.IO) { FaceWav.write(file,frozenMix,frozen,recordStart,duration,cancelled::get);store.copyVerified(file,target,cancelled::get) }
                (context.applicationContext as com.kineticmusic.pendulum.PendulumApplication).privacy.ads.verifiedExport(target.toString(), "face") {
                    mutable.value=state.value.copy(stage=prior,status=R.string.face_wav_saved)
                }
            } catch(_: Exception) { mutable.value=state.value.copy(stage=prior,status=R.string.hand_save_failed) }
            finally { file.delete() }
        }
    }
    fun refreshGallery() { scope.launch { val list=withContext(Dispatchers.IO) { runCatching { store.list() }.getOrDefault(emptyList()) };mutable.value=state.value.copy(gallery=list) } }
    fun deleteRecording(entry: FaceRecording,done: (Boolean)->Unit) { scope.launch {
        val ok=withContext(Dispatchers.IO) { runCatching { store.deleteSaved(entry.uri) }.getOrDefault(false) };refreshGallery();done(ok)
    } }
    private fun cancelRecording() { cancelled.set(true);recording?.stop();finalizing?.cancel() }
    private fun stopAudioCamera() {
        active=false;main.removeCallbacks(tick);camera?.let { lastCameraDiagnostics=it.diagnostics();it.close() };camera=null;capture=null
        mutable.value=state.value.copy(cameraReady=false,performanceReady=false)
        engine.endFace(token)
    }
    fun hub() {
        if(state.value.stage==FaceStage.LIVE) completedSession=adSession.take()
        else if(state.value.stage!=FaceStage.HUB) { adSession.cancel(); completedSession=null }
        cancelRecording();stopAudioCamera();val job=finalizing
        mutable.value=state.value.copy(stage=if(recording!=null || job?.isActive==true) FaceStage.STOPPING else FaceStage.HUB,status=R.string.face_ready,decision=null,result=null)
        scope.launch { job?.join();pendingOutput?.delete();pendingOutput=null;frozen=emptyList()
            if(!closed && cancelled.get() && recording==null) mutable.value=state.value.copy(stage=FaceStage.HUB) }
    }
    fun interrupt() {
        adSession.cancel(); completedSession=null
        if(!active && state.value.stage !in listOf(FaceStage.FINALIZING,FaceStage.SAVING)) return
        cancelRecording();stopAudioCamera();mutable.value=state.value.copy(stage=FaceStage.INTERRUPTED,status=R.string.hand_interrupted,decision=null)
    }
    override fun close() {
        if(closed) return
        cancelRecording();stopAudioCamera();closed=true
        scope.launch { finalizing?.join();temp?.delete();pendingOutput?.delete();scope.cancel() }
    }
}
