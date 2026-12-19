package com.kineticmusic.pendulum.face

import android.content.Context
import android.graphics.*
import androidx.camera.effects.Frame
import com.kineticmusic.pendulum.video.ExportSignature
import java.util.ArrayDeque

/** Sparse contours in sensor coordinates; watermark/HUD drawn into CameraX encoded frames. */
internal class FaceCameraOverlay(context: Context,private val originNanos: Long) {
    private val samples=ArrayDeque<FaceCameraSample>(32)
    private val events=ArrayDeque<FaceMusicCommand>(512)
    private val neutral=context.getString(com.kineticmusic.pendulum.R.string.face_silent)
    private val center=context.getString(com.kineticmusic.pendulum.R.string.face_center_branch)
    private val paint=Paint(Paint.ANTI_ALIAS_FLAG)
    private val signature=ExportSignature()
    private var mix=FaceMix()
    private var offset: Long?=null
    private var olderStart=-1L;private var olderBranch=0;private var olderEnergy=0f;private var olderLift=false
    @Volatile var lastFrameUs=0L;private set
    @Volatile var completedFrames=0L;private set
    private var contourFrames=0L;private var staleFrames=0L
    private val ages=ArrayList<Double>(4096)
    @Synchronized fun configure(value: FaceMix) { mix=value.frozen() }
    @Synchronized fun add(value: FaceCameraSample) {
        if(samples.lastOrNull()?.cameraTimestampNs?.let { it>=value.cameraTimestampNs }==true) return
        if(samples.size==32) samples.removeFirst()
        samples.addLast(value)
        val candidate=value.observation.timeUs*1000-value.cameraTimestampNs
        offset=minOf(offset ?: candidate,candidate)
    }
    @Synchronized fun commands(values: List<FaceMusicCommand>) {
        values.forEach { e->
            if(events.size==512) {
                val old=events.removeFirst()
                when(old.kind) {
                    FaceCommandKind.MUSIC_START->olderStart=old.timeUs
                    FaceCommandKind.MUSIC_STOP->olderStart=-1
                    FaceCommandKind.BRANCH_SET->olderBranch=old.value.toInt()
                    FaceCommandKind.ENERGY_CHANGE->olderEnergy=old.value
                    FaceCommandKind.REGISTER_LIFT->olderLift=old.value>0
                    else->Unit
                }
            }
            events.addLast(e)
        }
    }
    @Synchronized fun clear() { samples.clear();events.clear() }
    @Synchronized fun diagnostics(): Map<String,Any> {
        val sorted=ages.sorted()
        return mapOf("effectFrames" to completedFrames,"contourFrames" to contourFrames,"staleFrames" to staleFrames,
            "contourAgeP95Ms" to (sorted.getOrNull(((sorted.size-1)*.95).toInt()) ?: 0.0),
            "clockMapping" to "sensor timestamp plus minimum observed analyzer arrival offset; uncertainty unvalidated")
    }
    private data class Snapshot(val samples: List<FaceCameraSample>,val events: List<FaceMusicCommand>,val offset: Long?,
                                val mix: FaceMix,val start: Long,val branch: Int,val energy: Float,val lift: Boolean)
    fun draw(frame: Frame): Boolean {
        val s=synchronized(this) { Snapshot(samples.toList(),events.toList(),offset,mix,olderStart,olderBranch,olderEnergy,olderLift) }
        val canvas=frame.overlayCanvas;canvas.drawColor(Color.TRANSPARENT,PorterDuff.Mode.CLEAR)
        lastFrameUs=s.offset?.let { ((frame.timestampNanos+it)/1000).coerceAtLeast(0) } ?: 0
        val sample=s.samples.lastOrNull { it.cameraTimestampNs<=frame.timestampNanos }
        val age=sample?.let { (frame.timestampNanos-it.cameraTimestampNs)/1e6 }
        val crop=frame.cropRect
        canvas.save();canvas.clipRect(crop)
        if(sample!=null && age!=null && age<=160 && sample.points.size==478) {
            contourFrames++;synchronized(this) { if(ages.size<4096) ages+=age }
            val projection=Matrix().apply { setConcat(frame.sensorToBufferTransform,sample.uprightToSensor) }
            val xy=FloatArray(478*2) { i->if(i%2==0) sample.points[i/2].first*sample.width else sample.points[i/2].second*sample.height }
            projection.mapPoints(xy)
            paint.color=0xFFB779FF.toInt();paint.strokeWidth=minOf(crop.width(),crop.height())*.0025f;paint.strokeCap=Paint.Cap.ROUND
            for(chain in CONTOURS) for(i in 0 until chain.size-1) {
                val a=chain[i]*2;val b=chain[i+1]*2;canvas.drawLine(xy[a],xy[a+1],xy[b],xy[b+1],paint)
            }
        } else staleFrames++
        canvas.translate(crop.exactCenterX(),crop.exactCenterY());canvas.rotate(-frame.rotationDegrees.toFloat())
        if(frame.isMirroring) canvas.scale(-1f,1f)
        val swap=frame.rotationDegrees%180!=0
        val w=if(swap) crop.height().toFloat() else crop.width().toFloat()
        val h=if(swap) crop.width().toFloat() else crop.height().toFloat()
        var start=s.start;var branch=s.branch;var energy=s.energy;var lift=s.lift
        for(e in s.events) if(e.timeUs<=lastFrameUs) when(e.kind) {
            FaceCommandKind.MUSIC_START->{start=e.timeUs;branch=0;energy=0f;lift=false}
            FaceCommandKind.MUSIC_STOP->start=-1
            FaceCommandKind.BRANCH_SET->{if(start>=0) {
                val barUs=60_000_000L*s.mix.let { FacePresetScoreCatalog.find(it.factoryId).meter }/s.mix.bpm
                if(lastFrameUs>=start+((e.timeUs-start)/barUs+1)*barUs) branch=e.value.toInt()
            }}
            FaceCommandKind.ENERGY_CHANGE->energy=e.value
            FaceCommandKind.REGISTER_LIFT->lift=e.value>0
            else->Unit
        }
        val preset=FacePresetScoreCatalog.find(s.mix.factoryId)
        val bar=if(start<0) 0 else (lastFrameUs-start)*s.mix.bpm/(60_000_000L*preset.meter)
        val part=if(bar<4) FacePart.INTRO else if((bar/4)%2==1L) FacePart.MAIN_A else FacePart.VARIATION_B
        val chord=preset.progression.split(" → ")[(bar%4).toInt()]
        paint.color=0xAA000000.toInt();canvas.drawRoundRect(-w*.47f,-h*.47f,w*.47f,-h*.47f+w*.17f,w*.02f,w*.02f,paint)
        paint.color=Color.WHITE;paint.textSize=w*.032f
        canvas.drawText(s.mix.name.ifBlank { preset.name },-w*.43f,-h*.47f+w*.05f,paint)
        paint.color=0xFFB779FF.toInt();paint.textSize=w*.025f
        val label=if(start<0) "NEUTRAL · SILENT" else "${part.name} · $chord · ${listOf("A",center,"B")[branch+1]} · ${(energy*100).toInt()}% ${if(lift) "↑" else ""}"
        canvas.drawText(label,-w*.43f,-h*.47f+w*.11f,paint)
        canvas.save();canvas.translate(-w/2,-h/2);signature.draw(canvas,w,h);canvas.restore()
        canvas.restore();completedFrames++;return true
    }
    companion object {
        private val CONTOURS=arrayOf(
            intArrayOf(10,109,67,103,54,21,162,127,234,93,132,58,172,136,150,149,176,148,152,377,400,378,379,365,397,288,361,323,454,356,389,251,284,332,297,338,10),
            intArrayOf(33,160,158,133,153,144,33),intArrayOf(263,387,385,362,380,373,263),
            intArrayOf(70,63,105,66,107),intArrayOf(336,296,334,293,300),
            intArrayOf(61,40,37,0,267,270,291,321,314,17,84,91,61))
    }
}
