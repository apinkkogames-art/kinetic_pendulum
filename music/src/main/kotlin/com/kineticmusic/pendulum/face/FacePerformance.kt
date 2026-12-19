package com.kineticmusic.pendulum.face

import kotlin.math.abs

enum class FaceCommandKind { MUSIC_START, MUSIC_STOP, BRANCH_SET, REGISTER_LIFT, ENERGY_CHANGE, FILL_REQUEST, VOLUME }
data class FaceMusicCommand(val timeUs: Long,val kind: FaceCommandKind,val value: Float=0f) {
    init { require(timeUs in 0..901_000_000 && value.isFinite());require(when(kind) {
        FaceCommandKind.BRANCH_SET->value in -1f..1f && value%1f==0f
        FaceCommandKind.REGISTER_LIFT->value==0f || value==1f
        else->value in 0f..1f
    }) }
}
class FaceLedger {
    private val events=ArrayList<FaceMusicCommand>()
    fun add(e: FaceMusicCommand) { require(events.size<18000 && (events.lastOrNull()?.timeUs ?: 0)<=e.timeUs);events+=e }
    fun snapshot(): List<FaceMusicCommand> = java.util.Collections.unmodifiableList(events.toList())
}
enum class FaceMusicState { CALIBRATING, SILENT_NEUTRAL, START_PENDING, ACTIVE, RELEASE_PENDING, FACE_LOST, PAUSED, ERROR }
/** Measurements are session-local controls, never an identity or emotion profile. Yaw is subject-left positive. */
data class FaceObservation(val timeUs: Long,val visible: Boolean=true,val smile: Float=0f,val jaw: Float=0f,
                           val brow: Float=0f,val eyeLeft: Float=0f,val eyeRight: Float=0f,val yaw: Float=0f) {
    fun valid()=listOf(smile,jaw,brow,eyeLeft,eyeRight,yaw).all { it.isFinite() } &&
        listOf(smile,jaw,brow,eyeLeft,eyeRight).all { it in 0f..1f } && abs(yaw)<=90
}
data class FaceDecision(val state: FaceMusicState,val commands: List<FaceMusicCommand>,val energy: Float,val branch: Int,val lift: Boolean,val calibrationProgress: Float=0f)

class FaceGestureMachine(private val mix: FaceMix) {
    var state=FaceMusicState.CALIBRATING;private set
    var active=false;private set
    private var last=-1L;private var lastVisible=-1L;private var lastAccepted=-1L
    private var calibrationAt=-1L;private var calibrationCount=0
    private var calibrated=false
    private var sumSmile=0.0;private var sumJaw=0.0;private var sumBrow=0.0;private var sumYaw=0.0
    private var baseSmile=0f;private var baseJaw=0f;private var baseBrow=0f;private var baseYaw=0f
    private var calLast=-1L
    private var calMinSmile=0f;private var calMaxSmile=0f;private var calMinJaw=0f;private var calMaxJaw=0f
    private var calMinBrow=0f;private var calMaxBrow=0f;private var calMinYaw=0f;private var calMaxYaw=0f
    private var startAt=-1L;private var stopAt=-1L;private var startCount=0
    private var branchAt=-1L;private var pendingBranch=0;private var branch=0
    private var liftAt=-1L;private var pendingLift=false;private var lift=false
    private var eyesAt=-1L;private var eyesArmed=true;private var fillAt=-3_000_000L
    private var energy=0f;private var lastEnergy=-1f;private var energyAt=-1L
    private var smoothAt=-1L
    private var needNeutral=false
    private var neutralStops=0;private var lostStops=0;private var manualStops=0
    val calibrationProgress get()=if(calibrated) 1f else if(calibrationAt<0) 0f else minOf((calLast-calibrationAt)/1_200_000f,calibrationCount/6f).coerceIn(0f,1f)
    val readyToPerform get()=calibrated && !needNeutral && state !in listOf(FaceMusicState.CALIBRATING,FaceMusicState.FACE_LOST,FaceMusicState.PAUSED,FaceMusicState.ERROR)
    fun diagnostics(): Map<String,Any> = mapOf("neutralStops" to neutralStops,"faceLostStops" to lostStops,"manualStops" to manualStops,
        "neutralRequiresCenteredHead" to true,"neutralSmileOffThreshold" to .16,"lossGraceMs" to 400,"calibrated" to calibrated,"calibrationSamples" to calibrationCount)
    private fun command(t: Long,k: FaceCommandKind,v: Float=0f)=FaceMusicCommand(t,k,v)
    private fun resetCalibration() {
        calibrationAt=-1;calibrationCount=0;calLast=-1;sumSmile=0.0;sumJaw=0.0;sumBrow=0.0;sumYaw=0.0
    }
    fun stop(now: Long,reason: String="MANUAL"): List<FaceMusicCommand> {
        val was=active;active=false;needNeutral=true;startAt=-1;stopAt=-1;startCount=0;branch=0;lift=false
        if(was) when(reason) { "NEUTRAL"->neutralStops++;"LOST"->lostStops++;else->manualStops++ }
        state=FaceMusicState.PAUSED
        return if(was) listOf(command(now,FaceCommandKind.MUSIC_STOP)) else emptyList()
    }
    fun tick(now: Long): List<FaceMusicCommand> {
        if(lastVisible>=0 && now-lastVisible>400_000) {
            val result=stop(now,"LOST");state=FaceMusicState.FACE_LOST;eyesAt=-1;return result
        }
        return emptyList()
    }
    fun accept(o: FaceObservation,now: Long=o.timeUs): FaceDecision {
        fun result(events: List<FaceMusicCommand> = emptyList())=FaceDecision(state,events,energy,branch,lift,calibrationProgress)
        if(o.timeUs<=last || o.timeUs>now || now-o.timeUs>250_000 || !o.valid()) return result(tick(now))
        val gap=lastAccepted>=0 && o.timeUs-lastAccepted>400_000
        last=o.timeUs;lastAccepted=o.timeUs
        if(!o.visible) { startAt=-1;startCount=0;return result(tick(now)) }
        val output=ArrayList<FaceMusicCommand>()
        if(gap && active) output+=stop(now,"LOST")
        lastVisible=o.timeUs
        if(!calibrated) {
            state=FaceMusicState.CALIBRATING
            // Natural brow/jaw baselines differ. Learn a relaxed STABLE window instead
            // of repeatedly rejecting a person for an absolute brow coefficient.
            if(o.smile>.55f || o.jaw>.50f || abs(o.yaw)>25) { resetCalibration();return result() }
            // A natural blink skips its measurement rather than resetting a whole window.
            if(o.eyeLeft>.6f || o.eyeRight>.6f) return result()
            val unstable=calibrationCount>0 && (
                maxOf(calMaxSmile,o.smile)-minOf(calMinSmile,o.smile)>.16f ||
                maxOf(calMaxJaw,o.jaw)-minOf(calMinJaw,o.jaw)>.16f ||
                maxOf(calMaxBrow,o.brow)-minOf(calMinBrow,o.brow)>.22f ||
                maxOf(calMaxYaw,o.yaw)-minOf(calMinYaw,o.yaw)>8)
            if(calLast>=0 && o.timeUs-calLast>400_000 || unstable) resetCalibration()
            if(calibrationAt<0) {
                calibrationAt=o.timeUs;calMinSmile=o.smile;calMaxSmile=o.smile;calMinJaw=o.jaw;calMaxJaw=o.jaw
                calMinBrow=o.brow;calMaxBrow=o.brow;calMinYaw=o.yaw;calMaxYaw=o.yaw
            }
            calMinSmile=minOf(calMinSmile,o.smile);calMaxSmile=maxOf(calMaxSmile,o.smile)
            calMinJaw=minOf(calMinJaw,o.jaw);calMaxJaw=maxOf(calMaxJaw,o.jaw)
            calMinBrow=minOf(calMinBrow,o.brow);calMaxBrow=maxOf(calMaxBrow,o.brow)
            calMinYaw=minOf(calMinYaw,o.yaw);calMaxYaw=maxOf(calMaxYaw,o.yaw);calLast=o.timeUs
            calibrationCount++;sumSmile+=o.smile;sumJaw+=o.jaw;sumBrow+=o.brow;sumYaw+=o.yaw
            if(o.timeUs-calibrationAt>=1_200_000 && calibrationCount>=6) {
                baseSmile=(sumSmile/calibrationCount).toFloat();baseJaw=(sumJaw/calibrationCount).toFloat()
                baseBrow=(sumBrow/calibrationCount).toFloat();baseYaw=(sumYaw/calibrationCount).toFloat();calibrated=true;state=FaceMusicState.SILENT_NEUTRAL
            }
            return result()
        }
        val smile=((o.smile-baseSmile)/(1-baseSmile).coerceAtLeast(.2f)).coerceIn(0f,1f)
        val jaw=((o.jaw-baseJaw)/(1-baseJaw).coerceAtLeast(.2f)).coerceIn(0f,1f)
        val brow=((o.brow-baseBrow)/(1-baseBrow).coerceAtLeast(.2f)).coerceIn(0f,1f)
        val closed=o.eyeLeft>.7f && o.eyeRight>.7f
        // Head turns change smile coefficients. A turned head is a harmony gesture,
        // never evidence of calibrated neutral. Actual tracking loss still releases safely.
        val neutral=smile<.16f && jaw<.16f && brow<.18f && !closed && abs(o.yaw-baseYaw)<12
        if(needNeutral) { if(neutral) { needNeutral=false;state=FaceMusicState.SILENT_NEUTRAL };return result(output) }
        if(!active) {
            val threshold=listOf(.48f,.60f,.70f)[mix.sensitivity]
            if(smile>=threshold && !closed) {
                if(startAt<0) { startAt=o.timeUs;startCount=0 };startCount++;state=FaceMusicState.START_PENDING
                if(o.timeUs-startAt>=300_000 && startCount>=3) {
                    active=true;state=FaceMusicState.ACTIVE;branch=0;lift=false;energy=0f;lastEnergy=-1f;eyesAt=-1;eyesArmed=true;smoothAt=o.timeUs
                    output+=command(now,FaceCommandKind.MUSIC_START)
                }
            } else { startAt=-1;startCount=0;state=FaceMusicState.SILENT_NEUTRAL }
            if(!active) return result(output)
        }
        // Mouth/brows and deliberate eye closure cannot force STOP during a smiling performance.
        if(neutral) {
            if(stopAt<0) stopAt=o.timeUs
            state=FaceMusicState.RELEASE_PENDING
            if(o.timeUs-stopAt>=700_000) { output+=stop(now,"NEUTRAL");needNeutral=false;state=FaceMusicState.SILENT_NEUTRAL;return result(output) }
        } else { stopAt=-1;state=FaceMusicState.ACTIVE }
        if(mix.gestures and 1!=0) {
            val yaw=o.yaw-baseYaw
            val target=when { yaw>20->-1;yaw< -20->1;abs(yaw)<12->0;else->branch }
            if(target!=pendingBranch) { pendingBranch=target;branchAt=o.timeUs }
            if(target!=branch && branchAt>=0 && o.timeUs-branchAt>=250_000) { branch=target;output+=command(now,FaceCommandKind.BRANCH_SET,branch.toFloat()) }
        }
        if(mix.gestures and 2!=0) {
            val target=if(lift) brow>.18f else brow>.30f
            if(target!=pendingLift) { pendingLift=target;liftAt=o.timeUs }
            if(target!=lift && liftAt>=0 && o.timeUs-liftAt>=220_000) { lift=target;output+=command(now,FaceCommandKind.REGISTER_LIFT,if(lift) 1f else 0f) }
        }
        val target=if(mix.gestures and 4!=0) ((jaw-.06f)/.55f).coerceIn(0f,1f) else 0f
        // Bounded event-time smoothing, independent of inference FPS.
        val alpha=if(smoothAt<0) 1f else (1-kotlin.math.exp(-(o.timeUs-smoothAt)/150_000.0)).toFloat()
        energy+=(target-energy)*alpha;smoothAt=o.timeUs
        if(energyAt<0 || o.timeUs-energyAt>=100_000 && abs(energy-lastEnergy)>=.04f) {
            output+=command(now,FaceCommandKind.ENERGY_CHANGE,energy);lastEnergy=energy;energyAt=o.timeUs
        }
        if(mix.gestures and 8!=0) {
            if(closed) {
                if(eyesAt<0) eyesAt=o.timeUs
                if(eyesArmed && o.timeUs-eyesAt>=650_000 && o.timeUs-fillAt>=2_500_000) {
                    output+=command(now,FaceCommandKind.FILL_REQUEST);fillAt=o.timeUs;eyesArmed=false
                }
            } else { eyesAt=-1;if(o.eyeLeft<.35f && o.eyeRight<.35f) eyesArmed=true }
        }
        return result(output)
    }
}
