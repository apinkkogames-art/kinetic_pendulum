package com.kineticmusic.pendulum.audio

import android.content.Context
import android.media.*
import android.os.Handler
import android.os.Looper
import android.os.Process
import android.util.Log
import com.kineticmusic.pendulum.music.*
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import java.util.concurrent.LinkedBlockingQueue
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicReference
import kotlin.math.max
import org.json.JSONObject
import com.kineticmusic.pendulum.hand.*
import java.util.concurrent.ArrayBlockingQueue
import com.kineticmusic.pendulum.face.*

data class AudioStatus(val playing: Boolean=false, val error: Boolean=false, val underruns: Int=0)

/** One owner thread for the AudioTrack and mixer. GL reads actual consumed sample time.
 * No note scheduling occurs in UI or renderer callbacks. Live edits preserve crossing phase. */
class AudioEngine(context: Context): Transport {
    @Volatile private var faceToken=0L
    @Volatile private var workerFaceToken=0L
    private var faceSynth: FaceArrangementRenderer?=null
    private data class FaceEvent(val token: Long,val command: FaceMusicCommand,val enqueueNs: Long)
    private val faceCommands=ArrayBlockingQueue<FaceEvent>(256)
    private var nextFace: FaceEvent?=null
    private var faceOrigin=0L
    private var faceEndFrame=Long.MAX_VALUE
    private val faceLatency=LongArray(1024)
    private var faceRendered=0L;private var faceRejected=0L
    private var faceLastAttacks=0L;private var faceLastBranches=0L;private var faceLastFills=0L;private var faceLastLate=0L
    private var faceLastPreGuardPeak=0.0;private var faceLastGuardSamples=0L
    val faceLookaheadUs get()=maxOf(60_000L,activeFrames*1_000_000L/48000+25_000)
    fun isFacePlaying(token: Long)=faceToken==token && workerFaceToken==token && session!=null && playing
    fun startFace(token: Long,origin: Long,mix: FaceMix) {
        require(token>0);faceToken=token
        val snapshot=mix.frozen()
        commands.offer {
            if(faceToken!=token) return@offer
            if(handSynth!=null) { handToken=0;finishHand() }
            auditionUntil=0;previewEndNanos=0;stopTrack()
            if(composerResume==null) composerResume=Triple(frozenFrame,frozenNanos,frozenRate)
            frozenFrame=0;frozenNanos=0;frozenRate=48000
            faceOrigin=origin;workerFaceToken=token;faceEndFrame=Long.MAX_VALUE;nextFace=null
            faceRendered=0;faceRejected=0;faceLatency.fill(0)
            faceLastAttacks=0;faceLastBranches=0;faceLastFills=0;faceLastLate=0
            faceLastPreGuardPeak=0.0;faceLastGuardSamples=0
            faceSynth=FaceArrangementRenderer(snapshot);startTrack()
        }
    }
    fun faceCommand(token: Long,command: FaceMusicCommand): Boolean {
        val ok=token==faceToken && token!=0L && faceCommands.offer(FaceEvent(token,command,android.os.SystemClock.elapsedRealtimeNanos()))
        if(!ok) faceRejected++
        return ok
    }
    fun endFace(token: Long) {
        if(faceToken!=token) return
        faceToken=0
        commands.offer { if(workerFaceToken==token) {
            nextFace=null;faceSynth?.apply(FaceMusicCommand(FaceTime.us(cursor),FaceCommandKind.MUSIC_STOP),cursor)
            faceEndFrame=cursor+4800
            if(session==null) finishFace()
        } }
    }
    private fun finishFace() {
        faceSynth?.let { faceLastAttacks=it.attacks;faceLastBranches=it.branchChanges;faceLastFills=it.fills;faceLastLate=it.lateCommands
            faceLastPreGuardPeak=it.preGuardPeak;faceLastGuardSamples=it.guardSamples }
        stopTrack();faceSynth=null;workerFaceToken=0;nextFace=null;faceEndFrame=Long.MAX_VALUE
        composerResume?.let { frozenFrame=it.first;frozenNanos=it.second;frozenRate=it.third };composerResume=null
    }
    private fun pollFace(): FaceEvent? {
        while(true) { val e=faceCommands.poll() ?: return null;if(e.token==workerFaceToken) return e }
    }
    @Volatile private var handToken=0L
    private var handOriginNanos=0L
    // Absolute session timeline target. Buffer occupancy is measured separately, not added twice.
    @Volatile private var handSchedulingUs=45_000L
    val handLookaheadUs: Long get()=handSchedulingUs
    private var handSynth: HandPcmSynth?=null
    private data class HandEvent(val token: Long,val command: MusicCommand,val enqueuedNs: Long)
    private val handCommands=ArrayBlockingQueue<HandEvent>(256)
    @Volatile private var workerHandToken=0L
    fun isHandPlaying(token: Long)=handToken==token && workerHandToken==token && session!=null && playing
    private var nextHand: MusicCommand?=null
    private var nextHandEnqueueNs=0L
    private val handQueueLatency=LongArray(512)
    private val handRenderLatency=LongArray(512)
    private val handTargetOffset=LongArray(512)
    private var handDequeued=0L;private var handRendered=0L;private var handQueuePeak=0
    private var handRejected=0L;private var handLate=0L;private var handVoicePeak=0
    private var handEndFrame=Long.MAX_VALUE
    private var handAccompanimentAttacks=0;private var handAccompanimentVoicePeak=0
    private var handClockOffsetFrames=0L
    private var handClockChecks=0L
    private val handTimeline=LongArray(512*5)
    private var composerResume: Triple<Long,Long,Int>?=null
    /** Same worker/output, exclusive owner. Composer state is restored paused on release. */
    fun startHand(token: Long,originNanos: Long=android.os.SystemClock.elapsedRealtimeNanos()) {
        require(token>0);handToken=token;handSchedulingUs=45_000
        commands.offer {
            if(handToken!=token) return@offer
            if(faceSynth!=null) { faceToken=0;finishFace() }
            mutableStatus.value=AudioStatus()
            auditionUntil=0;previewEndNanos=0;stopTrack()
            if(composerResume==null) composerResume=Triple(frozenFrame,frozenNanos,frozenRate)
            frozenFrame=0;frozenNanos=0;frozenRate=48000
            workerHandToken=token;nextHand=null;handEndFrame=Long.MAX_VALUE;handClockOffsetFrames=0;handClockChecks=0
            handOriginNanos=originNanos;handSynth=HandPcmSynth()
            handDequeued=0;handRendered=0;handQueuePeak=0;handRejected=0;handLate=0;handVoicePeak=0
            handAccompanimentAttacks=0;handAccompanimentVoicePeak=0
            startTrack()
        }
    }
    fun handCommand(token: Long,value: MusicCommand): Boolean {
        val accepted=token==handToken && handToken!=0L && handCommands.offer(HandEvent(token,value,android.os.SystemClock.elapsedRealtimeNanos()))
        if(!accepted) handRejected++
        return accepted
    }
    fun endHand(token: Long) {
        if(handToken!=token) return
        handToken=0
        commands.offer {
            if(workerHandToken!=token) return@offer
            nextHand=null
            // Render a short release and allow it to be consumed before ending the stream.
            // No sleep, wait or extra AudioTrack on the audio worker.
            handSynth?.apply(MusicCommand(HandTimebase.timeUs(cursor),CommandKind.STOP),cursor)
            handEndFrame=cursor+2880
            if(session==null) finishHand()
        }
    }
    private fun finishHand() {
        stopTrack();handSynth=null;nextHand=null;workerHandToken=0L;handEndFrame=Long.MAX_VALUE
        composerResume?.let { frozenFrame=it.first;frozenNanos=it.second;frozenRate=it.third }
        composerResume=null
    }
    private fun pollHand(): MusicCommand? {
        while(true) {
            val event=handCommands.peek() ?: return null
            if(event.token!=workerHandToken && event.token==handToken) return null
            handCommands.poll()
            if(event.token==workerHandToken) {
                nextHandEnqueueNs=event.enqueuedNs
                handQueueLatency[(handDequeued++%512).toInt()]=android.os.SystemClock.elapsedRealtimeNanos()-event.enqueuedNs
                handQueuePeak=maxOf(handQueuePeak,handCommands.size+1)
                return event.command
            }
        }
    }
    private fun renderBlock(frame: Long,output: FloatArray) {
        faceSynth?.let { direct ->
            if(nextFace==null && faceEndFrame==Long.MAX_VALUE) nextFace=pollFace()
            for(i in output.indices) {
                while(nextFace!=null && FaceTime.frame(nextFace!!.command.timeUs)<=frame+i) {
                    val e=nextFace!!
                    faceLatency[(faceRendered++%faceLatency.size).toInt()]=android.os.SystemClock.elapsedRealtimeNanos()-e.enqueueNs
                    direct.apply(e.command,frame+i);nextFace=pollFace()
                }
                output[i]=direct.sample(frame+i)
            }
            return
        }
        val direct=handSynth
        if(direct==null) { synth!!.render(frame,output);return }
        session?.let { s ->
            // Hand commands/ledger use session monotonic time; AudioTrack's cold start and
            // hardware sample clock have a separate origin. Map through the consumed head.
            // Never change Composer's musical clock or recorded event timestamps.
            val consumed=s.baseFrame+(s.track.playbackHeadPosition.toLong() and 0xffffffffL)
            val wallFrames=(android.os.SystemClock.elapsedRealtimeNanos()-handOriginNanos)*48000/1_000_000_000
            handClockOffsetFrames=consumed-wallFrames;handClockChecks++
        }
        // Poll an empty synchronized queue once per block, never 48,000 times per second.
        if(nextHand==null && handEndFrame==Long.MAX_VALUE) nextHand=pollHand()
        for(i in output.indices) {
            while(nextHand!=null && HandTimebase.frame(nextHand!!.timeUs)+handClockOffsetFrames<=frame+i) {
                val e=nextHand!!;val renderNs=android.os.SystemClock.elapsedRealtimeNanos()
                val slot=(handRendered++%512).toInt()
                handRenderLatency[slot]=renderNs-nextHandEnqueueNs
                val target=HandTimebase.frame(e.timeUs)+handClockOffsetFrames
                handTargetOffset[slot]=(frame+i-target).coerceAtLeast(0)*1_000_000_000/48000
                val offset=slot*5
                handTimeline[offset]=e.kind.ordinal.toLong();handTimeline[offset+1]=e.timeUs
                handTimeline[offset+2]=(nextHandEnqueueNs-handOriginNanos)/1000
                handTimeline[offset+3]=(renderNs-handOriginNanos)/1000
                handTimeline[offset+4]=HandTimebase.timeUs(frame+i)
                if(handTargetOffset[slot]>0) handLate++
                direct.apply(e,frame+i,target);handVoicePeak=maxOf(handVoicePeak,direct.voices);nextHand=pollHand()
            }
            output[i]=direct.sample(frame+i)
        }
        handAccompanimentAttacks=direct.accompanimentAttacks
        handAccompanimentVoicePeak=maxOf(handAccompanimentVoicePeak,direct.accompanimentVoices)
        handVoicePeak=maxOf(handVoicePeak,direct.voices)
    }
    private val manager=context.getSystemService(AudioManager::class.java)
    private val attributes=AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA)
        .setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build()
    private val commands=LinkedBlockingQueue<() -> Unit>()
    private val pending=AtomicReference<Composition?>(null)
    private var lastPreviewNanos=0L
    @Volatile private var scenes=listOf(PhaseSnapshot(Composition()))
    private var trackStarts=0
    private val renderTimes=LongArray(4096)
    private val writeTimes=LongArray(4096)
    private var measuredBlocks=0L
    private var renderCpuNanos=0L
    private var partialWrites=0L
    private var writeErrors=0L
    private var bufferGrowths=0
    private var minimumFrames=0
    private var capacityFrames=0
    private var activeFrames=0
    private var measuredRate=48000
    private var measuredPerformanceMode=AudioTrack.PERFORMANCE_MODE_NONE
    private var measuredBurstFrames=0
    private var measuredUnderruns=0
    private var peak=0.0
    private var squares=0.0
    private var measuredSamples=0L
    /** Read after pause for a stable snapshot. JSON/sorting never runs on PCM worker. */
    fun diagnosticsJson(): String {
        check(!playing) { "Pause before collecting diagnostics" }
        fun summary(source: LongArray): JSONObject {
            val values=source.take(minOf(measuredBlocks,source.size.toLong()).toInt()).sorted()
            fun p(q: Double)=if(values.isEmpty()) 0.0 else values[(kotlin.math.ceil(q*values.size).toInt()-1).coerceAtLeast(0)]/1e6
            return JSONObject().put("samples",values.size).put("p50Ms",p(.5)).put("p95Ms",p(.95)).put("p99Ms",p(.99)).put("maxMs",p(1.0))
                .put("overBlockBudgetPct",if(values.isEmpty()) 0.0 else values.count { it>512e9/measuredRate }*100.0/values.size)
        }
        fun handSummary(values: LongArray,count: Long): JSONObject {
            val data=values.take(minOf(count,values.size.toLong()).toInt()).sorted()
            fun p(q: Double)=if(data.isEmpty()) 0.0 else data[(kotlin.math.ceil(data.size*q).toInt()-1).coerceAtLeast(0)]/1e6
            return JSONObject().put("samples",data.size).put("p50Ms",p(.5)).put("p95Ms",p(.95)).put("maxMs",p(1.0))
        }
        val timeline=org.json.JSONArray()
        for(i in 0 until minOf(handRendered,512).toInt()) {
            val j=i*5
            timeline.put(JSONObject().put("kind",handTimeline[j]).put("commandTargetUs",handTimeline[j+1])
                .put("enqueueUs",handTimeline[j+2]).put("pcmRenderUs",handTimeline[j+3]).put("pcmLocalSampleUs",handTimeline[j+4]))
        }
        return JSONObject().put("faceCommandsRendered",faceRendered).put("faceRejected",faceRejected)
            .put("faceEnqueueToPcmRender",handSummary(faceLatency,faceRendered)).put("faceLateCommands",faceSynth?.lateCommands ?: faceLastLate)
            .put("faceAttacks",faceSynth?.attacks ?: faceLastAttacks).put("faceBranchChanges",faceSynth?.branchChanges ?: faceLastBranches).put("faceFills",faceSynth?.fills ?: faceLastFills)
            .put("facePreGuardPeak",faceSynth?.preGuardPeak ?: faceLastPreGuardPeak).put("faceGuardSamples",faceSynth?.guardSamples ?: faceLastGuardSamples)
            .put("handLookaheadUs",handLookaheadUs).put("handDequeue",handSummary(handQueueLatency,handDequeued))
            .put("handClockOffsetFrames",handClockOffsetFrames).put("handClockChecks",handClockChecks).put("handTimeline",timeline)
            .put("handEnqueueToPcmRender",handSummary(handRenderLatency,handRendered))
            .put("handTargetLateness",handSummary(handTargetOffset,handRendered)).put("handLateCommands",handLate)
            .put("handQueuePeak",handQueuePeak).put("handRejected",handRejected).put("handVoicePeak",handVoicePeak)
            .put("handAccompanimentAttacks",handAccompanimentAttacks).put("handAccompanimentVoicePeak",handAccompanimentVoicePeak)
            .put("handOwnerActive",handToken!=0L).put("trackStarts",trackStarts).put("acousticLatency","NOT_MEASURED")
            .put("sampleRate",measuredRate).put("blockFrames",block.size).put("budgetMs",block.size*1000.0/measuredRate)
            .put("blocks",measuredBlocks).put("render",summary(renderTimes)).put("write",summary(writeTimes))
            .put("renderCpuMs",renderCpuNanos/1e6).put("partialWrites",partialWrites).put("writeErrors",writeErrors)
            .put("minimumFrames",minimumFrames).put("capacityFrames",capacityFrames).put("activeFrames",activeFrames)
            .put("performanceMode",measuredPerformanceMode).put("platformBurstFrames",measuredBurstFrames)
            .put("bufferGrowths",bufferGrowths).put("underruns",measuredUnderruns).put("peak",peak)
            .put("rms",if(measuredSamples==0L) 0.0 else kotlin.math.sqrt(squares/measuredSamples)).toString()
    }
    fun angle(ball: Int,nanos: Long): Double {
        val values=scenes
        val scene=values.lastOrNull { it.anchorNanos<=nanos } ?: values.first()
        return scene.angle(ball,nanos)
    }
    fun phase(ball: Int,nanos: Long): Double {
        val values=scenes
        return (values.lastOrNull { it.anchorNanos<=nanos } ?: values.first()).phase(ball,nanos)
    }
    fun mediaLevel()=manager.getStreamVolume(AudioManager.STREAM_MUSIC) to manager.getStreamMaxVolume(AudioManager.STREAM_MUSIC)
    // Explicit audition shares the current worker/output; paused preview pauses again.
    private var auditionUntil=0L
    private var previewEndNanos=0L
    fun playSongPreview(value: Composition) {
        if(handToken!=0L || faceToken!=0L) return
        require(value.arrangement!=null)
        reset(); configure(value)
        if(!closed) commands.offer { previewEndNanos=checkNotNull(value.arrangement).durationNanos(value.bpm); startTrack() }
    }
    fun noteEvents(from: Long,to: Long): List<MusicEvent> {
        val values=scenes
        return values.flatMapIndexed { i,s ->
            val a=maxOf(from,s.anchorNanos);val b=minOf(to,values.getOrNull(i+1)?.anchorNanos ?: to)
            if(b>a) s.events(a,b) else emptyList()
        }
    }
    fun audition() = auditionLayer(0)
    fun auditionLayer(layerIndex: Int) { require(layerIndex in 0..2);if(!closed && handToken==0L && faceToken==0L) commands.offer {
        val wasPlaying=session!=null && auditionUntil==0L
        applyPreview(true);startTrack();synth?.audition(cursor,layerIndex)
        if(!wasPlaying) auditionUntil=System.nanoTime()+1_700_000_000L
    } }
    /** O(1) mailbox; no blocking call, serialization or track operation on the UI thread. */
    fun preview(value: Composition) { if(!closed) { composition=value; pending.set(value) } }
    private fun applyPreview(force: Boolean=false) {
        val now=System.nanoTime()
        if(!force && now-lastPreviewNanos<50_000_000L) return
        val value=pending.getAndSet(null) ?: return
        lastPreviewNanos=now
        val frame=if(session!=null) cursor else frozenFrame
        val next=synth?.update(value,frame) ?: scenes.last().transition(value,frozenNanos)
        val predecessor=scenes.lastOrNull { it.anchorNanos<next.anchorNanos-800_000_000L }
        val keep=scenes.filter { it.anchorNanos>=next.anchorNanos-800_000_000L && it.anchorNanos<next.anchorNanos }
        scenes=(predecessor?.let { listOf(it) } ?: emptyList())+keep+next
    }
    private val mutableStatus=MutableStateFlow(AudioStatus())
    val status=mutableStatus.asStateFlow()
    override val playing: Boolean get() = mutableStatus.value.playing
    @Volatile var composition=Composition(); private set
    private data class Session(val track: AudioTrack,val baseFrame: Long,val rate: Int)
    @Volatile private var session: Session?=null
    @Volatile private var frozenNanos=0L
    private var frozenFrame=0L
    private var frozenRate=48000
    @Volatile private var closed=false
    private var synth: PcmSynth?=null
    private var cursor=0L
    private val block=FloatArray(512)
    private val focusRequest=AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN)
        .setAudioAttributes(attributes).setAcceptsDelayedFocusGain(false)
        .setOnAudioFocusChangeListener({ change -> if (change != AudioManager.AUDIOFOCUS_GAIN) pause() }, Handler(Looper.getMainLooper())).build()

    private val worker=Thread({
        Process.setThreadPriority(Process.THREAD_PRIORITY_AUDIO)
        while (!closed) {
            try {
                if (session==null) commands.poll(25,TimeUnit.MILLISECONDS)?.invoke()
                while (true) (commands.poll() ?: break).invoke()
                if(handSynth==null && faceSynth==null) applyPreview()
                if(previewEndNanos>0 && positionNanos()>=previewEndNanos) { stopTrack();previewEndNanos=0 }
                if(auditionUntil>0 && System.nanoTime()>=auditionUntil) { auditionUntil=0;stopTrack() }
                val s=session ?: continue
                val renderStart=System.nanoTime()
                val cpuStart=android.os.Debug.threadCpuTimeNanos()
                renderBlock(cursor,block)
                val slot=(measuredBlocks%renderTimes.size).toInt()
                renderTimes[slot]=System.nanoTime()-renderStart
                renderCpuNanos+=android.os.Debug.threadCpuTimeNanos()-cpuStart
                for(value in block) {
                    val sample=value.toDouble();peak=maxOf(peak,kotlin.math.abs(sample));squares+=sample*sample
                }
                measuredSamples+=block.size
                if(previewEndNanos>0) {
                    val endFrame=(previewEndNanos*s.rate+999_999_999L)/1_000_000_000L
                    for(i in block.indices) if(cursor+i>=endFrame) block[i]=0f
                }
                var offset=0
                val writeStart=System.nanoTime()
                while (offset<block.size && !closed) {
                    val written=s.track.write(block,offset,block.size-offset,AudioTrack.WRITE_BLOCKING)
                    if(written<=0) writeErrors++
                    check(written>0) { "AudioTrack.write=$written" }
                    if(written<block.size-offset) partialWrites++
                    offset+=written
                }
                writeTimes[slot]=System.nanoTime()-writeStart
                measuredBlocks++
                cursor+=block.size
                val count=s.track.underrunCount
                val growthCeiling=if(handSynth!=null || faceSynth!=null) minOf(capacityFrames,s.rate/16) else capacityFrames
                if(count>measuredUnderruns && activeFrames<growthCeiling) {
                    // Keep bounded reserve; grow only after an observed underrun.
                    val resized=s.track.setBufferSizeInFrames(minOf(growthCeiling,activeFrames+block.size))
                    if(resized>0) {
                        activeFrames=resized;bufferGrowths++
                        if(handSynth!=null) handSchedulingUs=maxOf(45_000,activeFrames*1_000_000L/s.rate+20_000)
                    }
                }
                measuredUnderruns=count
                if (count!=mutableStatus.value.underruns) mutableStatus.value=mutableStatus.value.copy(underruns=count)
                if(faceEndFrame!=Long.MAX_VALUE && s.baseFrame+(s.track.playbackHeadPosition.toLong() and 0xffffffffL)>=faceEndFrame) finishFace()
                if(handEndFrame!=Long.MAX_VALUE && s.baseFrame+(s.track.playbackHeadPosition.toLong() and 0xffffffffL)>=handEndFrame) finishHand()
            } catch (e: Exception) {
                Log.e("PendulumAudio","Audio output stopped",e)
                stopTrack()
                mutableStatus.value=AudioStatus(error=true)
            }
        }
        stopTrack()
    },"PendulumPCM").apply { start() }

    override fun positionNanos(): Long {
        val s=session ?: return frozenNanos
        return try {
            // unsigned playback-head counter; a new track is created on each resume/reset.
            val frames=s.track.playbackHeadPosition.toLong() and 0xffffffffL
            (s.baseFrame+frames)*1_000_000_000L/s.rate
        } catch (_: IllegalStateException) { frozenNanos }
    }
    private fun stopTrack() {
        val old=session
        if (old!=null) {
            // Dead/disconnected outputs must still be released. Publish no active
            // session before teardown so readers never query a released track.
            session=null
            val consumed=runCatching {
                old.track.pause()
                old.track.playbackHeadPosition.toLong() and 0xffffffffL
            }.getOrElse { (cursor-old.baseFrame-activeFrames).coerceAtLeast(0) }
            frozenFrame=old.baseFrame+consumed
            frozenRate=old.rate
            frozenNanos=frozenFrame*1_000_000_000L/frozenRate
            runCatching { old.track.flush() };runCatching { old.track.release() }
            if(handSynth==null && faceSynth==null) synth?.seek(frozenFrame)
            if(handSynth==null && faceSynth==null) scenes=scenes.filter { it.anchorNanos<=frozenNanos }.ifEmpty { listOf(PhaseSnapshot(composition)) }
        }
        manager.abandonAudioFocusRequest(focusRequest)
        mutableStatus.value=mutableStatus.value.copy(playing=false)
    }
    private fun startTrack() {
        if (session!=null) return
        if (manager.requestAudioFocus(focusRequest)!=AudioManager.AUDIOFOCUS_REQUEST_GRANTED) {
            mutableStatus.value=AudioStatus(error=true); return
        }
        val rate=if(handSynth!=null || faceSynth!=null) 48000 else AudioTrack.getNativeOutputSampleRate(AudioManager.STREAM_MUSIC).takeIf { it in 8000..192000 } ?: 48000
        val format=AudioFormat.Builder().setSampleRate(rate).setEncoding(AudioFormat.ENCODING_PCM_FLOAT)
            .setChannelMask(AudioFormat.CHANNEL_OUT_MONO).build()
        val minimum=AudioTrack.getMinBufferSize(rate,AudioFormat.CHANNEL_OUT_MONO,AudioFormat.ENCODING_PCM_FLOAT)
        check(minimum>0)
        val builder=AudioTrack.Builder().setAudioAttributes(attributes).setAudioFormat(format)
            .setTransferMode(AudioTrack.MODE_STREAM).setBufferSizeInBytes(max(minimum,rate/4*4))
        if(handSynth!=null || faceSynth!=null) builder.setPerformanceMode(AudioTrack.PERFORMANCE_MODE_LOW_LATENCY)
        val track=builder.build()
        if (track.state!=AudioTrack.STATE_INITIALIZED) { track.release(); error("AudioTrack initialization") }
        measuredRate=rate;minimumFrames=(minimum+3)/4;capacityFrames=track.bufferCapacityInFrames
        // The measured ~91 ms candidate underruns under GL+Sitar stress. Keep the
        // proven baseline 200 ms starting reserve, with a bounded 250 ms ceiling.
        measuredBurstFrames=manager.getProperty(AudioManager.PROPERTY_OUTPUT_FRAMES_PER_BUFFER)?.toIntOrNull()?.takeIf { it in 16..4096 } ?: 256
        measuredPerformanceMode=track.performanceMode
        // Hand requests 25 ms (at least three platform bursts), then observes the actual accepted size.
        // getMinBufferSize is a legacy streaming recommendation, not a low-latency buffer-size floor.
        val target=if(handSynth!=null || faceSynth!=null) maxOf(rate/40,measuredBurstFrames*3) else max(minimumFrames,rate/5)
        val resized=track.setBufferSizeInFrames(target.coerceAtMost(capacityFrames))
        if(resized<=0) { track.release();error("AudioTrack buffer=$resized") }
        activeFrames=resized;bufferGrowths=0;measuredUnderruns=0;measuredBlocks=0
        if(handSynth!=null) handSchedulingUs=maxOf(45_000,activeFrames*1_000_000L/rate+20_000)
        renderCpuNanos=0;partialWrites=0;writeErrors=0;peak=0.0;squares=0.0;measuredSamples=0
        renderTimes.fill(0);writeTimes.fill(0)
        check(track.setVolume(1f)==AudioTrack.SUCCESS)
        // Preserve exact consumed frame on same-rate resume: ns -> sample flooring would
        // otherwise lose one sample for fractional-nanosecond boundaries at 48 kHz.
        val base=if(faceSynth!=null) ((android.os.SystemClock.elapsedRealtimeNanos()-faceOrigin).coerceAtLeast(0)*rate/1_000_000_000L)
            else if(handSynth!=null) ((android.os.SystemClock.elapsedRealtimeNanos()-handOriginNanos).coerceAtLeast(0)*rate/1_000_000_000L)
            else if(rate==frozenRate) frozenFrame else (frozenFrame*rate+frozenRate/2)/frozenRate
        cursor=base
        if(handSynth==null && faceSynth==null) {
        if(synth==null || rate!=frozenRate) synth=PcmSynth(composition,rate,base)
        else synth!!.seek(base)
        scenes=scenes.filter { it.anchorNanos<=base*1_000_000_000L/rate }.ifEmpty { listOf(PhaseSnapshot(composition)) }
        // Reapply latest draft at the consumed frame after a pause, including queued changes.
        scenes=scenes+synth!!.update(composition,base)
        }
        pending.set(null)
        // Prime the measured 200 ms active buffer; retain up to 250 ms capacity.
        // This allocation occurs once per transport start, never on the GL/main thread.
        val prime=FloatArray(track.bufferSizeInFrames)
        renderBlock(cursor,prime)
        val attackFrames=minOf(prime.size,rate/100)
        for(i in 0 until attackFrames) prime[i]*=i.toFloat()/attackFrames
        var primed=0
        while (primed<prime.size) {
            val written=track.write(prime,primed,prime.size-primed,AudioTrack.WRITE_BLOCKING)
            if (written<=0) { track.release(); error("AudioTrack prime=$written") }
            primed+=written
        }
        cursor+=prime.size
        session=Session(track,base,rate)
        track.play()
        trackStarts++
        mutableStatus.value=AudioStatus(playing=true)
        Log.i("PendulumAudio","PCM started sampleRate=$rate float mono MUSIC gain=1 buffer=${track.bufferSizeInFrames} base=$base tracks=$trackStarts media=${manager.getStreamVolume(AudioManager.STREAM_MUSIC)}/${manager.getStreamMaxVolume(AudioManager.STREAM_MUSIC)} mute=${manager.isStreamMute(AudioManager.STREAM_MUSIC)} route=${track.routedDevice?.type}")
    }
    override fun play() { if (!closed && handToken==0L && faceToken==0L) commands.offer { if(handToken==0L && faceToken==0L) { auditionUntil=0;startTrack() } } }
    override fun pause() { if (!closed) commands.offer {
        auditionUntil=0
        if(faceSynth!=null) { faceToken=0;finishFace() } else if(handSynth!=null) { handToken=0;finishHand() } else stopTrack()
    } }
    override fun reset() { if (!closed) commands.offer { if(faceSynth!=null) { faceToken=0;finishFace() };if(handSynth!=null) { handToken=0;finishHand() }; auditionUntil=0;previewEndNanos=0;stopTrack(); frozenNanos=0; frozenFrame=0; synth=null; scenes=listOf(PhaseSnapshot(composition)); mutableStatus.value=AudioStatus() } }
    // Document loads explicitly reset; slider edits never use this path.
    fun configure(value: Composition) { if (!closed) commands.offer {
        if(faceSynth!=null) { faceToken=0;finishFace() };if(handSynth!=null) { handToken=0;finishHand() }
        val resume=session!=null
        auditionUntil=0;stopTrack(); pending.set(null); frozenNanos=0; frozenFrame=0; synth=null
        composition=value; scenes=listOf(PhaseSnapshot(value)); mutableStatus.value=AudioStatus()
        if (resume) startTrack()
    } }
    fun close() { if (!closed) commands.offer { closed=true } }
}
