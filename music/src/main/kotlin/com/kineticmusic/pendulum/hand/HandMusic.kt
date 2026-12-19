package com.kineticmusic.pendulum.hand

import com.kineticmusic.pendulum.music.Timbre
import kotlin.math.*

enum class HandMode { ONE, TWO }
enum class ChordScale(val intervals: List<Int>) { MAJOR(listOf(0,2,4,5,7,9,11)), MINOR(listOf(0,2,3,5,7,8,10)) }
enum class ChordBank { A, B }
enum class PhysicalHand { LEFT, RIGHT, UNKNOWN }
enum class ChordQuality { MAJOR, MINOR, DIMINISHED }
data class HandSettings(val root: Int=0,val scale: ChordScale=ChordScale.MAJOR,val bank: ChordBank=ChordBank.A,
    val mode: HandMode=HandMode.ONE,val program: Timbre=Timbre.PIANO,val volume: Int=70,val brightness: Float=.65f,
    val accompaniment: AccompanimentSettings=AccompanimentSettings()) {
    init { require(root in 0..11 && volume in 0..100 && brightness.isFinite() && brightness in 0f..1f) }
}
data class Triad(val degree: Int,val a: Int,val b: Int,val c: Int,val quality: ChordQuality) {
    val pitches get()=listOf(a,b,c)
    val roman: String get() {
        val base=listOf("I","II","III","IV","V","VI","VII")[degree]
        return if(quality==ChordQuality.MAJOR) base else base.lowercase()+if(quality==ChordQuality.DIMINISHED) "°" else ""
    }
}
object Chords {
    val noteNames=listOf("C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B")
    fun triad(count: Int,settings: HandSettings): Triad? {
        if(count !in 1..5) return null
        val d=(if(settings.bank==ChordBank.A) listOf(0,1,2,3,4) else listOf(5,6,0,3,4))[count-1]
        fun pitch(degree: Int)=48+settings.root+settings.scale.intervals[degree%7]+12*(degree/7)
        val a=pitch(d);val b=pitch(d+2);val c=pitch(d+4)
        val quality=when { b-a==4 -> ChordQuality.MAJOR; c-a==6 -> ChordQuality.DIMINISHED; else -> ChordQuality.MINOR }
        return Triad(d,a,b,c,quality)
    }
}
data class HandPreset(val id: Int,val settings: HandSettings)
object HandPresets {
    val entries=listOf(HandPreset(0,HandSettings()),
        HandPreset(1,HandSettings(root=9,scale=ChordScale.MINOR,program=Timbre.WARM_GLASS,volume=60,brightness=.35f)),
        HandPreset(2,HandSettings(root=4,scale=ChordScale.MINOR,program=Timbre.MARIMBA,volume=76,brightness=.95f)))
}
data class Vec3(val x: Float,val y: Float,val z: Float=0f) {
    operator fun minus(v: Vec3)=Vec3(x-v.x,y-v.y,z-v.z)
    fun length()=sqrt(x*x+y*y+z*z)
}
data class ImageTransform(val rotationDegrees: Int=0,val inputMirrored: Boolean=false,val previewMirrored: Boolean=true) {
    init { require(rotationDegrees in listOf(0,90,180,270)) }
    fun upright(v: Vec3): Vec3=when(rotationDegrees) {
        90 -> Vec3(1-v.y,v.x,v.z);180 -> Vec3(1-v.x,1-v.y,v.z);270 -> Vec3(v.y,1-v.x,v.z);else -> v
    }
    fun preview(v: Vec3): Vec3 { val p=upright(v);return if(inputMirrored!=previewMirrored) p.copy(x=1-p.x) else p }
}
/** Tasks HandLandmarker labels refer to the subject in unmirrored input (not legacy Solutions). */
object HandednessResolver {
    fun physical(modelLabel: PhysicalHand,transform: ImageTransform): PhysicalHand =
        if(!transform.inputMirrored || modelLabel==PhysicalHand.UNKNOWN) modelLabel
        else if(modelLabel==PhysicalHand.LEFT) PhysicalHand.RIGHT else PhysicalHand.LEFT
}
class HandObservation(val timeUs: Long,val session: Long,val modelLabel: PhysicalHand,val confidence: Float,
    landmarks: List<Vec3>,val transform: ImageTransform=ImageTransform(),val trackId: Int=modelLabel.ordinal,
    val imageAspectRatio: Float=1f,private val stablePhysical: PhysicalHand?=null) {
    init { require(imageAspectRatio.isFinite() && imageAspectRatio>0) }
    val landmarks: List<Vec3> = java.util.Collections.unmodifiableList(ArrayList(landmarks))
    val physical get()=stablePhysical ?: HandednessResolver.physical(modelLabel,transform)
    val palm: Vec3 get() {
        val indices=listOf(0,5,9,13,17)
        return Vec3(indices.sumOf { landmarks[it].x.toDouble() }.toFloat()/5,
            indices.sumOf { landmarks[it].y.toDouble() }.toFloat()/5)
    }
}
/** Spatial continuity preserves a previously labelled track; it never derives anatomy from x position.
 * Ambiguous crossing is suppressed rather than silently exchanging musical roles. */
class HandTrackStabilizer {
    private data class Track(val id: Int,var hand: PhysicalHand,var palm: Vec3,var seen: Long,
        var candidate: PhysicalHand=PhysicalHand.UNKNOWN,var candidateSince: Long=0,var candidateFrames: Int=0)
    private val tracks=ArrayList<Track>(2)
    private var nextId=1
    fun accept(observations: List<HandObservation>,timeUs: Long): List<HandObservation> {
        tracks.removeAll { timeUs-it.seen>250_000 }
        val used=HashSet<Int>()
        val result=ArrayList<HandObservation>(2)
        for(h in observations.sortedByDescending { it.confidence }) {
            if(h.landmarks.size!=21 || h.confidence<.72f) continue
            val distances=tracks.filter { it.id !in used }.map { it to (it.palm-h.palm).length() }.sortedBy { it.second }
            val nearby=distances.firstOrNull()?.takeIf { it.second<.30f }
            // At an unresolved crossing, wait for separation. Existing notes expire in the state machine.
            if(nearby!=null && distances.size>1 && abs(distances[1].second-nearby.second)<.025f) continue
            val track=nearby?.first ?: Track(nextId++,h.physical,h.palm,timeUs).also { tracks.add(it) }
            // Correct a persistently wrong initial label; never retain a duplicate role forever.
            // A single model-label glitch still cannot exchange the established anatomical side.
            if(h.physical!=track.hand && h.physical!=PhysicalHand.UNKNOWN && h.confidence>=.85f) {
                if(track.candidate!=h.physical) {
                    track.candidate=h.physical;track.candidateSince=timeUs;track.candidateFrames=1
                } else track.candidateFrames++
                if(track.candidateFrames>=3 && timeUs-track.candidateSince>=100_000) {
                    track.hand=h.physical;track.candidateFrames=0
                }
            } else { track.candidate=PhysicalHand.UNKNOWN;track.candidateFrames=0 }
            used+=track.id
            track.palm=h.palm;track.seen=timeUs
            result+=HandObservation(h.timeUs,h.session,h.modelLabel,h.confidence,h.landmarks,h.transform,
                track.id,h.imageAspectRatio,track.hand)
        }
        // The input and retained tracks are strictly bounded to two detected hands.
        while(tracks.size>2) tracks.removeAt(tracks.indices.minBy { tracks[it].seen })
        return result
    }
}
class HandFrame(val timeUs: Long,val session: Long,observations: List<HandObservation>) {
    val hands: List<HandObservation> = java.util.Collections.unmodifiableList(ArrayList(observations))
}
data class FingerCount(val count: Int,val ambiguous: Boolean)
object FingerExtensionClassifier {
    private fun angle(a: Vec3,b: Vec3,c: Vec3): Double {
        val u=a-b;val v=c-b;val norm=u.length()*v.length()
        if(norm<.00001f) return 0.0
        return acos(((u.x*v.x+u.y*v.y+u.z*v.z)/norm).toDouble().coerceIn(-1.0,1.0))*180/PI
    }
    fun classify(h: HandObservation): FingerCount {
        // x/z are normalized by image width; y by image height. Restore isotropic geometry.
        val p=h.landmarks.map { it.copy(y=it.y/h.imageAspectRatio) }
        if(h.confidence<.72f || !h.confidence.isFinite() || p.size!=21 || p.any {
            !it.x.isFinite() || !it.y.isFinite() || !it.z.isFinite() || it.x !in 0f..1f || it.y !in 0f..(1f/h.imageAspectRatio) || abs(it.z)>2
        }) return FingerCount(0,true)
        val palm=(p[9]-p[0]).length()
        if(palm<.035f || (p[17]-p[5]).length()<.02f) return FingerCount(0,true)
        var count=0
        for(mcp in listOf(5,9,13,17)) {
            val a=angle(p[mcp],p[mcp+1],p[mcp+2]);val b=angle(p[mcp+1],p[mcp+2],p[mcp+3])
            val ratio=(p[mcp+3]-p[0]).length()/(p[mcp+1]-p[0]).length().coerceAtLeast(.001f)
            if(a>150 && b>145 && ratio>1.08) count++
            else if(!(a<142 || b<137 || ratio<1.03)) return FingerCount(0,true)
        }
        val thumbStraight=angle(p[1],p[2],p[3])>145 && angle(p[2],p[3],p[4])>150
        val spread=(p[4]-p[5]).length()/palm
        val thumbReach=(p[4]-p[0]).length()/(p[3]-p[0]).length().coerceAtLeast(.001f)
        if(thumbStraight && spread>.58 && thumbReach>1.06) count++
        else if(thumbStraight && spread>.53 && thumbReach>1.04) return FingerCount(0,true)
        return FingerCount(count,false)
    }
}
data class Expression(val volume: Float=1f,val brightness: Float=.65f) {
    init { require(volume.isFinite() && brightness.isFinite() && volume in 0f..1f && brightness in 0f..1f) }
}
class ExpressionMapper(private val neutral: Expression=Expression()) {
    var value=neutral;private set
    private var lastTime=-1L;private var lastSeen=-1L
    fun update(nowUs: Long,palm: Vec3?): Expression {
        if(nowUs<=lastTime) return value
        val dt=if(lastTime<0) .033 else ((nowUs-lastTime)/1e6).coerceAtMost(.1)
        lastTime=nowUs
        if(palm!=null) lastSeen=nowUs
        val target=if(palm!=null) Expression(((.9f-palm.y)/.8f).coerceIn(.25f,1f),((palm.x-.1f)/.8f).coerceIn(0f,1f))
            else if(lastSeen>=0 && nowUs-lastSeen<300_000) value else neutral
        val alpha=(1-exp(-dt/.16)).toFloat()
        fun step(a: Float,b: Float)=if(abs(b-a)<.008f) a else (a+(b-a)*alpha).coerceIn(0f,1f)
        value=Expression(step(value.volume,target.volume),step(value.brightness,target.brightness))
        return value
    }
}
enum class CommandKind { START, CHORD, RELEASE, EXPRESSION, STOP }
data class MusicCommand(val timeUs: Long,val kind: CommandKind,val count: Int=0,val chord: Triad?=null,
    val settings: HandSettings=HandSettings(),val expression: Expression=Expression(),val carriedAgeUs: Long=0) {
    init { require(timeUs>=0 && count in 0..5 && carriedAgeUs in 0..3_600_000_000);require((kind==CommandKind.CHORD)==(chord!=null));require(carriedAgeUs==0L || kind==CommandKind.CHORD) }
}
enum class StrumState { SEARCHING, READY_QUIET, STRUM_ATTACK, SUSTAIN, REARM, RELEASED, TRACK_LOST, ERROR }
data class GestureDecision(val count: Int?,val chord: Triad?,val hands: Int,val uncertain: Boolean,val commands: List<MusicCommand>,
    val readyChord: Triad?=null,val state: StrumState=StrumState.SEARCHING)
/** Phase-local musical intention gates. Distances are palm lengths in upright isotropic coordinates. */
data class StrumThresholds(val readyUs: Long=120_000,val lossUs: Long=320_000,val maxAgeUs: Long=180_000,
    val maxGapUs: Long=160_000,val windowUs: Long=450_000,val minimumStrokeUs: Long=60_000,
    val downPalms: Float=.30f,val upPalms: Float=.22f,val velocity: Float=.9f,val cooldownUs: Long=220_000)

/** One cold slow frame must not change the accepted fast-device gesture profile. */
class HandLatencyGate {
    private var consecutive=0
    var compatibility=false;private set
    fun observe(ageMs: Double): Boolean {
        consecutive=if(ageMs>180 && ageMs<=450) (consecutive+1).coerceAtMost(4) else 0
        if(consecutive==4)compatibility=true
        return compatibility
    }
}
/** Owner revision: stable 1–4 poses play continuously; open five stops; closure plays chord five. */
class StableGestureStateMachine(val session: Long,settings: HandSettings,val thresholds: StrumThresholds=StrumThresholds()) {
    var settings=settings;private set
    var state=StrumState.SEARCHING;private set
    val readyChord get()=if(candidate==5) null else Chords.triad(activeCount,settings)
    val heldChord get()=active
    private var lastFrame=-1L;private var lastValid=-1L;private var candidate=-1;private var since=0L;private var frames=0
    private var selectedId: Int?=null;private var activeCount=0;private var active: Triad?=null;private var stopped=false
    private var selectedHand=PhysicalHand.UNKNOWN;private var selectedTransform: ImageTransform?=null
    private var selectedRaw=-1;private var openIntentUs=-1L;private var touchMutedRaw=-1
    private val observedCounts=LongArray(6)
    private var ambiguousFrames=0L;private var countChanges=0L;private var lastGate="SEARCHING"
    private fun musicalCount(raw: Int)=when(raw) { 0->5;5->0;else->raw }
    fun diagnostics(): Map<String,Any> = mapOf("state" to state.name,"candidate" to candidate,
        "selectedCount" to activeCount,"activation" to "STABLE_FINGER_POSE","stableFrames" to frames,
        "countHistogram" to observedCounts.toList(),"ambiguousFrames" to ambiguousFrames,
        "countChanges" to countChanges,"lastGate" to lastGate,"touchMuted" to (touchMutedRaw==candidate))
    private var expression=ExpressionMapper(Expression(brightness=settings.brightness))
    private var sentExpression=expression.value;private var expressionSent=-1L
    private fun command(now: Long,kind: CommandKind,count: Int=0,chord: Triad?=null)=
        MusicCommand(now.coerceAtLeast(0),kind,count,chord,settings,sentExpression)
    private fun release(now: Long,resetCount: Boolean=true): List<MusicCommand> {
        val result=if(active!=null) listOf(command(now,CommandKind.RELEASE)) else emptyList()
        active=null;if(resetCount) activeCount=0
        return result
    }
    private fun clearSelection() {
        selectedId=null;selectedRaw=-1;candidate=-1;frames=0;lastValid=-1;openIntentUs=-1;touchMutedRaw=-1
    }
    private fun attack(now: Long): List<MusicCommand> {
        val chord=readyChord ?: return emptyList()
        active=chord;state=StrumState.STRUM_ATTACK
        return listOf(command(now,CommandKind.CHORD,activeCount,chord))
    }
    fun configure(value: HandSettings,now: Long): List<MusicCommand> {
        if(stopped || value==settings) return emptyList()
        val old=settings;settings=value
        expression=ExpressionMapper(Expression(brightness=value.brightness));sentExpression=expression.value
        val commands=ArrayList<MusicCommand>()
        if(old.mode!=value.mode) {
            commands+=release(now);clearSelection();state=StrumState.RELEASED
        } else if(active!=null && (old.root!=value.root || old.scale!=value.scale || old.bank!=value.bank || old.program!=value.program)) {
            // A CHORD atomically releases the old synth voice with its eased tail and starts the
            // new triad. No separate RELEASE/silent READY interval between musical changes.
            commands+=attack(now)
        }
        commands+=command(now,CommandKind.EXPRESSION)
        return commands
    }
    fun touchPlay(now: Long): List<MusicCommand> {
        if(stopped || readyChord==null || lastValid<0 || now-lastValid>thresholds.lossUs || musicalCount(candidate)!=activeCount) return emptyList()
        touchMutedRaw=-1;lastGate="TOUCH_AUDITION"
        return attack(now)
    }
    fun audition(count: Int,now: Long): List<MusicCommand> {
        if(stopped || count !in 1..5) return emptyList()
        activeCount=count;candidate=if(count==5) 0 else count;selectedRaw=candidate;lastValid=now
        return touchPlay(now)
    }
    fun touchRelease(now: Long): List<MusicCommand> {
        if(stopped) return emptyList()
        val commands=release(now,resetCount=false);openIntentUs=-1;state=StrumState.RELEASED
        touchMutedRaw=selectedRaw;lastGate="TOUCH_RELEASE"
        return commands
    }
    fun stop(now: Long): List<MusicCommand> {
        if(stopped) return emptyList();stopped=true;state=StrumState.RELEASED
        return release(now)+command(now,CommandKind.STOP)
    }
    fun tick(now: Long,allowExpression: Boolean=true): List<MusicCommand> {
        if(stopped) return emptyList()
        val commands=ArrayList<MusicCommand>()
        if(lastValid>=0 && now-lastValid>thresholds.lossUs) {
            commands+=release(now);clearSelection();state=StrumState.TRACK_LOST;lastGate="TRACK_TIMEOUT"
        }
        if(allowExpression && settings.mode==HandMode.TWO) updateExpression(now,null,commands)
        return commands
    }
    private fun updateExpression(now: Long,palm: Vec3?,commands: MutableList<MusicCommand>) {
        val value=expression.update(now,palm)
        if(now-expressionSent>=50_000 && (abs(value.volume-sentExpression.volume)>.005 || abs(value.brightness-sentExpression.brightness)>.005)) {
            sentExpression=value;expressionSent=now;commands+=command(now,CommandKind.EXPRESSION)
        }
    }
    fun accept(frame: HandFrame,now: Long): GestureDecision {
        if(stopped || frame.session!=session || frame.timeUs<=lastFrame || frame.timeUs>now+20_000 || now-frame.timeUs>thresholds.maxAgeUs) {
            openIntentUs=-1;lastGate="INVALID_FRAME"
            return GestureDecision(null,active,0,true,tick(now),readyChord,state)
        }
        lastFrame=frame.timeUs
        val commands=ArrayList<MusicCommand>();commands+=tick(now,false)
        val valid=frame.hands.filter { it.session==session && it.timeUs==frame.timeUs && it.confidence>=.72f && it.landmarks.size==21 && it.physical!=PhysicalHand.UNKNOWN }
        val duplicate=valid.groupBy { it.physical }.any { it.value.size>1 }
        val eligible=if(duplicate) emptyList() else if(settings.mode==HandMode.TWO) valid.filter { it.physical==PhysicalHand.LEFT } else valid
        val chosen=eligible.firstOrNull { it.trackId==selectedId } ?: if(selectedId==null) eligible.sortedBy { it.physical.ordinal }.firstOrNull() else null
        if(settings.mode==HandMode.TWO) {
            val right=if(duplicate) null else valid.singleOrNull { it.physical==PhysicalHand.RIGHT }
            updateExpression(now,right?.palm?.let { right.transform.preview(it) },commands)
        }
        val result=chosen?.let(FingerExtensionClassifier::classify)
        if(result==null || result.ambiguous) {
            ambiguousFrames++;lastGate=if(result==null) "NO_ELIGIBLE_HAND" else "AMBIGUOUS_FINGERS"
            // Keep the held voice through brief classification uncertainty, but require fresh
            // stable observations before another selection. Timeout still releases safely.
            candidate=-1;frames=0
            if(result==null) openIntentUs=-1
            return GestureDecision(null,active,valid.size,true,commands.toList(),readyChord,state)
        }
        if(selectedId==null) { selectedId=chosen.trackId;selectedHand=chosen.physical;selectedRaw=-1;openIntentUs=-1 }
        if(selectedTransform!=null && selectedTransform!=chosen.transform) {
            commands+=release(now);selectedRaw=-1;candidate=-1;frames=0;openIntentUs=-1;touchMutedRaw=-1;state=StrumState.RELEASED
        }
        selectedTransform=chosen.transform
        if(selectedHand!=chosen.physical) {
            commands+=release(now);clearSelection();state=StrumState.TRACK_LOST
            return GestureDecision(null,null,valid.size,true,commands.toList(),null,state)
        }
        lastValid=frame.timeUs;observedCounts[result.count]++
        if(candidate!=result.count) {
            countChanges++;lastGate="DEBOUNCING_FINGERS";candidate=result.count;since=frame.timeUs;frames=1
        } else frames++
        if(candidate==5) {
            commands+=release(now);state=StrumState.RELEASED;lastGate="OPEN_PALM_STOP"
        }
        if(frames>=2 && frame.timeUs-since>=(if(candidate==0) 40_000 else thresholds.readyUs)) {
            val changed=selectedRaw!=candidate
            if(changed) { selectedRaw=candidate;touchMutedRaw=-1 }
            activeCount=musicalCount(candidate)
            if(candidate>0) openIntentUs=frame.timeUs
            if(candidate in 1..4) {
                if(touchMutedRaw!=candidate && (changed || active==null)) {
                    lastGate="VALIDATED_AUTO_POSE";commands+=attack(now)
                } else if(active!=null) { state=StrumState.SUSTAIN;lastGate="AUTO_POSE_HOLD" }
                else state=StrumState.READY_QUIET
            } else if(candidate==0) {
                if(changed && openIntentUs>=0 && frame.timeUs-openIntentUs<=700_000) {
                    lastGate="VALIDATED_FIST_CLOSURE";commands+=attack(now)
                } else if(active!=null) state=StrumState.SUSTAIN
                else state=StrumState.READY_QUIET
                openIntentUs=-1
            }
        }
        return GestureDecision(result.count,active,valid.size,false,commands.toList(),readyChord,state)
    }
}
/** Music only: no observation, landmark, image, identity or camera metadata is serializable here. */
class MusicLedger(val maxCommands: Int=18_000) {
    private val events=ArrayList<MusicCommand>()
    val size get()=events.size
    fun add(command: MusicCommand) {
        require(events.size<maxCommands) { "Music ledger capacity" }
        require(events.isEmpty() || command.timeUs>=events.last().timeUs) { "Out-of-order music command" }
        events.add(command)
    }
    fun snapshot(): List<MusicCommand> = java.util.Collections.unmodifiableList(ArrayList(events))
    fun encode(): String = events.joinToString("\n",prefix="HAND2\n") { e ->
        val s=e.settings;val c=e.chord
        listOf(e.timeUs,e.kind.name,e.count,c?.degree ?: -1,c?.a ?: 0,c?.b ?: 0,c?.c ?: 0,c?.quality?.name ?: "-",
            s.root,s.scale.name,s.bank.name,s.mode.name,s.program.name,s.volume,s.brightness,e.expression.volume,e.expression.brightness).joinToString("|")+"|"+
            HandSettingsCodec.backingFields(s.accompaniment)+"|"+e.carriedAgeUs
    }
    companion object {
        fun decode(raw: String): MusicLedger {
            require(raw.length<=4_000_000 && (raw.startsWith("HAND1\n") || raw.startsWith("HAND2\n")))
            val version2=raw.startsWith("HAND2\n")
            val ledger=MusicLedger()
            for(line in raw.substring(6).lineSequence().filter { it.isNotBlank() }) {
                val f=line.split('|');require(f.size==if(version2) 25 else 17)
                val s=HandSettings(f[8].toInt(),ChordScale.valueOf(f[9]),ChordBank.valueOf(f[10]),HandMode.valueOf(f[11]),Timbre.valueOf(f[12]),f[13].toInt(),f[14].toFloat(),
                    if(version2) HandSettingsCodec.backing(f,17) else AccompanimentSettings())
                val c=if(f[3]=="-1") null else Triad(f[3].toInt(),f[4].toInt(),f[5].toInt(),f[6].toInt(),ChordQuality.valueOf(f[7]))
                require(c==null || c==Chords.triad(f[2].toInt(),s))
                ledger.add(MusicCommand(f[0].toLong(),CommandKind.valueOf(f[1]),f[2].toInt(),c,s,Expression(f[15].toFloat(),f[16].toFloat()),if(version2) f[24].toLong() else 0))
            }
            return ledger
        }
    }
}
object HandTimebase {
    const val RATE=48_000
    fun frame(us: Long): Long { require(us>=0 && us<=3_600_000_000);return (us*RATE+999_999)/1_000_000 }
    fun timeUs(frame: Long)=frame*1_000_000/RATE
    fun recording(events: List<MusicCommand>,startUs: Long,durationUs: Long): List<MusicCommand> {
        require(startUs>=0 && durationUs in 1..60_000_000)
        val out=ArrayList<MusicCommand>()
        var chord: MusicCommand?=null;var latest=MusicCommand(0,CommandKind.START)
        var backing: AccompanimentSettings?=null
        for(e in events) if(e.timeUs<=startUs) {
            latest=e
            if(e.kind==CommandKind.CHORD) { chord=e;backing=e.settings.accompaniment.takeIf { it.enabled } }
            if(e.kind==CommandKind.RELEASE || e.kind==CommandKind.STOP) { chord=null;backing=null }
            if(e.kind==CommandKind.EXPRESSION && backing?.samePattern(e.settings.accompaniment)==false) backing=null
        }
        out+=latest.copy(timeUs=0,kind=CommandKind.START,chord=null,count=0,carriedAgeUs=0)
        chord?.let { out+=it.copy(timeUs=0,expression=latest.expression,
            settings=latest.settings.copy(accompaniment=latest.settings.accompaniment.copy(enabled=backing!=null)),
            carriedAgeUs=it.carriedAgeUs+startUs-it.timeUs) }
        for(e in events) if(e.timeUs>startUs && e.timeUs<startUs+durationUs) out+=e.copy(timeUs=e.timeUs-startUs)
        out+=MusicCommand(durationUs,CommandKind.STOP)
        return out.toList()
    }
}
