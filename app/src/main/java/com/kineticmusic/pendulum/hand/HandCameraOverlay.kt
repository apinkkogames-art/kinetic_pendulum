package com.kineticmusic.pendulum.hand

import android.content.Context
import android.graphics.*
import androidx.camera.effects.Frame
import com.kineticmusic.pendulum.R
import com.kineticmusic.pendulum.video.ExportSignature
import java.util.ArrayDeque
import kotlin.math.abs
import kotlin.math.min

/** Bounded, ephemeral camera-time timeline. No bitmap history, files, identifiers or audio-thread work. */
internal class HandCameraOverlay(context: Context,private val originNanos: Long) {
    private val samples=ArrayDeque<CameraSample>(64)
    private val music=ArrayDeque<MusicCommand>(256)
    private var olderChord: MusicCommand?=null
    private val left=context.getString(R.string.hand_left)
    private val right=context.getString(R.string.hand_right)
    private val silence=context.getString(R.string.hand_silence)
    private val major=context.getString(R.string.hand_major)
    private val minor=context.getString(R.string.hand_minor)
    private val programLabels=com.kineticmusic.pendulum.music.InstrumentPrograms.entries.associate {
        it.timbre to context.getString(com.kineticmusic.pendulum.ui.programName(it.timbre))
    }
    private val paint=Paint(Paint.ANTI_ALIAS_FLAG)
    private val signature=ExportSignature()
    private val readyText=context.getString(R.string.hand_ready_quiet)
    private val strumText=context.getString(R.string.hand_strum_attack)
    private val openStop=context.getString(R.string.hand_open_stop)
    private data class Selection(val timeUs: Long,val chord: Triad?,val count: Int?)
    private val selections=ArrayDeque<Selection>(64)
    @Synchronized fun decision(timeUs: Long,value: GestureDecision) {
        if(selections.size==64) selections.removeFirst()
        selections.addLast(Selection(timeUs,value.readyChord,value.count))
    }
    @Volatile var lastFrameUs=0L;private set
    @Volatile var rendered=0L;private set
    @Volatile var completedFrames=0L;private set
    @Volatile var skeletonFrames=0L;private set
    @Volatile var staleFrames=0L;private set
    @Volatile var firstMatchedCameraNs=0L;private set
    private var originOffsetNs: Long?=null
    private val ages=ArrayList<Double>(4096)
    private val presentationAges=ArrayList<Double>(4096)
    @Synchronized fun add(sample: CameraSample) {
        if(samples.lastOrNull()?.cameraTimestampNs?.let { it>=sample.cameraTimestampNs }==true) return
        if(samples.size==64) samples.removeFirst()
        samples.addLast(sample)
        // Image arrival is an estimate of sensor -> monotonic offset on non-REALTIME cameras.
        val offset=sample.frame.timeUs*1000-sample.cameraTimestampNs
        originOffsetNs=minOf(originOffsetNs ?: offset,offset)
    }
    @Synchronized fun commands(events: List<MusicCommand>) {
        events.forEach {
            if(music.size==256) {
                val removed=music.removeFirst()
                if(removed.kind in listOf(CommandKind.CHORD,CommandKind.RELEASE,CommandKind.STOP)) olderChord=removed
            }
            music.addLast(it)
        }
    }
    @Synchronized fun diagnostics(): Map<String,Any> {
        val a=synchronized(ages) { ages.sorted() }
        val wall=synchronized(presentationAges) { presentationAges.sorted() }
        return mapOf("effectFrames" to rendered,"skeletonFrames" to skeletonFrames,"staleOverlayFrames" to staleFrames,
            "overlayAgeP95Ms" to (if(a.isEmpty()) 0.0 else a[((a.size-1)*.95).toInt()]),
            "effectFrameAgeP95Ms" to (if(wall.isEmpty()) 0.0 else wall[((wall.size-1)*.95).toInt()]),
            "firstMatchedCameraNs" to firstMatchedCameraNs,"projection" to "upright-to-sensor-to-effect-buffer",
            "clockMapping" to "sensor timestamp + minimum observed analyzer arrival offset; estimated, not acoustic")
    }
    @Synchronized fun clear() { samples.clear();music.clear();selections.clear();olderChord=null }
    private data class Snapshot(val samples: List<CameraSample>,val music: List<MusicCommand>,
        val olderChord: MusicCommand?,val offset: Long?,val selections: List<Selection>)
    fun draw(frame: Frame): Boolean {
        // Never hold the producer lock across Canvas/GL calls: a slow graphics driver must
        // not block model-result delivery, live controls, accessibility or camera shutdown.
        val snapshot=synchronized(this) { Snapshot(samples.toList(),music.toList(),olderChord,originOffsetNs,selections.toList()) }
        val samples=snapshot.samples;val music=snapshot.music
        val canvas=frame.overlayCanvas
        canvas.drawColor(Color.TRANSPARENT,PorterDuff.Mode.CLEAR)
        rendered++
        val offset=snapshot.offset
        lastFrameUs=if(offset==null) 0L else ((frame.timestampNanos+offset)/1000).coerceAtLeast(0)
        synchronized(presentationAges) {
            if(presentationAges.size<4096) presentationAges+=(android.os.SystemClock.elapsedRealtimeNanos()-originNanos)/1e6-lastFrameUs/1000.0
        }
        val sample=samples.lastOrNull { it.cameraTimestampNs<=frame.timestampNanos }
        val age=sample?.let { (frame.timestampNanos-it.cameraTimestampNs)/1e6 }
        val crop=frame.cropRect
        canvas.save();canvas.clipRect(crop)
        val maxAgeMs=if(sample?.compatibilityTiming==true)450 else 100
        if(sample!=null && age!=null && age<=maxAgeMs && sample.frame.hands.isNotEmpty()) {
            if(firstMatchedCameraNs==0L) firstMatchedCameraNs=frame.timestampNanos
            skeletonFrames++
            synchronized(ages) { if(ages.size<4096) ages+=age }
            val projection=Matrix().apply { setConcat(frame.sensorToBufferTransform,sample.uprightToSensor) }
            val radius=min(crop.width(),crop.height())*.004f
            for(hand in sample.frame.hands) {
                if(hand.landmarks.size!=21 || hand.confidence<.65f) continue
                val previous=samples.lastOrNull { it.cameraTimestampNs<sample.cameraTimestampNs &&
                    sample.cameraTimestampNs-it.cameraTimestampNs<=66_000_000 }?.frame?.hands?.firstOrNull { it.trackId==hand.trackId }
                // 15% of one preceding frame, only for small movements: bounded smoothing, never extrapolation.
                val points=hand.landmarks.mapIndexed { i,p ->
                    val old=previous?.landmarks?.getOrNull(i)
                    if(old!=null && (p-old).length()<.08f) Vec3(p.x*.85f+old.x*.15f,p.y*.85f+old.y*.15f,p.z)
                    else p
                }
                val xy=FloatArray(42) { i -> if(i%2==0) points[i/2].x*sample.width else points[i/2].y*sample.height }
                projection.mapPoints(xy)
                paint.color=if(hand.physical==PhysicalHand.LEFT) 0xFFFF2BB5.toInt() else 0xFF19F1FF.toInt()
                paint.strokeWidth=radius;paint.strokeCap=Paint.Cap.ROUND
                for(chain in CHAINS) for(i in 0 until chain.size-1) {
                    val a=chain[i]*2;val b=chain[i+1]*2
                    canvas.drawLine(xy[a],xy[a+1],xy[b],xy[b+1],paint)
                }
                paint.color=Color.WHITE
                for(i in 0..20) canvas.drawCircle(xy[i*2],xy[i*2+1],radius*1.25f,paint)
                // Text is counter-rotated/mirrored independently; points follow the actual camera pixels.
                canvas.save();canvas.translate(xy[0],xy[1]);canvas.rotate(-frame.rotationDegrees.toFloat())
                if(frame.isMirroring) canvas.scale(-1f,1f)
                paint.textSize=radius*7;canvas.drawText(if(hand.physical==PhysicalHand.LEFT) left else right,0f,radius*11,paint)
                canvas.restore()
            }
        } else staleFrames++
        // Counter-transform the HUD into upright, readable crop coordinates.
        canvas.translate(crop.exactCenterX(),crop.exactCenterY());canvas.rotate(-frame.rotationDegrees.toFloat())
        if(frame.isMirroring) canvas.scale(-1f,1f)
        val swapped=frame.rotationDegrees%180!=0
        val w=if(swapped) crop.height().toFloat() else crop.width().toFloat()
        val h=if(swapped) crop.width().toFloat() else crop.height().toFloat()
        val event=music.lastOrNull { it.timeUs<=lastFrameUs }
        val chordEvent=music.lastOrNull { it.timeUs<=lastFrameUs && it.kind in listOf(CommandKind.CHORD,CommandKind.RELEASE,CommandKind.STOP) }
            ?: snapshot.olderChord?.takeIf { it.timeUs<=lastFrameUs }
        val chord=chordEvent?.chord
        val selection=snapshot.selections.lastOrNull { it.timeUs<=lastFrameUs && lastFrameUs-it.timeUs<=320_000 }
        val ready=selection?.chord
        val displayed=chord ?: ready
        val text=if(displayed==null) { if(selection?.count==5) openStop else silence } else "${Chords.noteNames[displayed.a%12]} ${displayed.roman}  ·  ${if(chord==null) readyText else if(lastFrameUs-(chordEvent?.timeUs ?: 0)<180_000) strumText else displayed.pitches.joinToString(" / ") { Chords.noteNames[it%12] }}"
        paint.color=0x99000000.toInt();canvas.drawRoundRect(-w*.47f,-h*.48f,w*.47f,-h*.48f+w*.14f,w*.02f,w*.02f,paint)
        paint.color=Color.WHITE;paint.textSize=w*.032f
        canvas.drawText(text,-w*.43f,-h*.48f+w*.05f,paint)
        val settings=event?.settings ?: HandSettings()
        paint.textSize=w*.023f;paint.color=0xFF19F1FF.toInt()
        canvas.drawText("${Chords.noteNames[settings.root]} · ${if(settings.scale==ChordScale.MAJOR) major else minor} · ${settings.bank.name} · ${programLabels[settings.program.canonical]}",
            -w*.43f,-h*.48f+w*.10f,paint)
        // The counter-transform above makes front/rear encoded signature text readable and upright.
        canvas.save();canvas.translate(-w/2,-h/2);signature.draw(canvas,w,h);canvas.restore()
        canvas.restore()
        completedFrames++
        return true
    }
    companion object {
        val CHAINS=arrayOf(intArrayOf(0,1,2,3,4),intArrayOf(0,5,6,7,8),intArrayOf(5,9,10,11,12),
            intArrayOf(9,13,14,15,16),intArrayOf(13,17,18,19,20),intArrayOf(17,0))
    }
}
