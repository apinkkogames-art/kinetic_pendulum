package com.kineticmusic.pendulum.music

import kotlin.math.*

enum class Scale(val intervals: List<Int>) {
    MINOR_PENTATONIC(listOf(0, 3, 5, 7, 10)),
    MAJOR(listOf(0, 2, 4, 5, 7, 9, 11)),
    NATURAL_MINOR(listOf(0, 2, 3, 5, 7, 8, 10))
}
// First two names remain valid for schema-1 R1 saves. Their improved voices alias Kalimba/Glass.
enum class Timbre {
    NEON_PLUCK, CRYSTAL_BELL, PIANO, MUSIC_BOX, KALIMBA, WARM_GLASS,
    ELECTRIC_PIANO, CELESTA, JAL_TARANG, MARIMBA, XYLOPHONE, GLOCKENSPIEL,
    TUBULAR_BELLS, STEEL_DRUM, HARP, GUITAR, KOTO, SITAR, PIZZICATO_STRINGS, FLUTE, TABLA, SYNTH;
    val canonical: Timbre get()=when(this) { NEON_PLUCK -> KALIMBA; CRYSTAL_BELL -> WARM_GLASS; else -> this }
    companion object { val programs get()=entries.filter { it!=NEON_PLUCK && it!=CRYSTAL_BELL } }
}

/** Canonical numeric fields; UI strings and stored user titles are separate. */
data class Composition(
    val balls: Int = 8, val bpm: Int = 84, val delta: Int = 16,
    val root: Int = 9, val scale: Scale = Scale.MINOR_PENTATONIC,
    val timbre: Timbre = Timbre.PIANO, val intensity: Int = 70,
    val schemaVersion: Int = 1, val masterVolume: Int = 80,
    val pattern: String = "pendulum", val palette: String = "hyper_magenta",
    val register: Int = 0, val motif: Int = 0,
    val arrangement: SongArrangement? = null,
    val mixer: LayerMixer? = null
) {
    init {
        require(balls in 2..12 && bpm in 30..180 && delta in 4..32)
        require(root in 0..11 && intensity in 10..100 && schemaVersion == 1)
        require(masterVolume in 0..100)
        require(register in -12..12 && motif in 0..18)
    }
    fun midi(ball: Int): Int = 48 + root + scale.intervals[ball % scale.intervals.size] +
        12 * (ball / scale.intervals.size)
    fun melodicMidi(ball: Int, ordinal: Long): Int {
        // Original eight-strike arch; adjacent pendulums form a diatonic broken chord.
        val contour = intArrayOf(0, 2, 4, 2, 0, -1, 2, 1)
        val stride=if(motif==0) 2 else 1+motif%3
        val degree = (ball * stride) % scale.intervals.size + contour[((ordinal+motif)%8).toInt()] +
            if(motif>0 && (ordinal/8)%4==2L) 2 else 0
        val pitch = 48 + root + 12 * Math.floorDiv(degree, scale.intervals.size) +
            scale.intervals[Math.floorMod(degree, scale.intervals.size)] - if(ball%4==3) 12 else 0
        return ((if(pitch<36) pitch+12 else pitch)+register).coerceIn(24,90)
    }
}

/** Original provisional policy: BPM is center-crossings/minute of ball zero.
 * Ball i has crossing rate BPM*(1+i/delta). Full swing frequency is half that.
 * Starts at left extremum; first crossing occurs after half a crossing period. */
object TempoPolicy {
    fun rate(c: Composition, ball: Int): Double = c.bpm / 60.0 * (1.0 + ball.toDouble() / c.delta)
    fun crossingNanos(c: Composition, ball: Int, ordinal: Long): Long =
        ((ordinal + 0.5) * 1_000_000_000.0 / rate(c, ball)).roundToLong()
    fun angle(c: Composition, ball: Int, nanos: Long): Double =
        -0.82 * cos(Math.PI * rate(c, ball) * nanos / 1_000_000_000.0)
}

data class MusicEvent(val timeNanos: Long, val ballIndex: Int, val midi: Int,
    val velocity: Int = 127, val order: Int = ballIndex,
    val scoreStart: ScoreTime? = null, val scoreEnd: ScoreTime? = null,
    val layerIndex: Int = ballIndex % 3) {
    init { require(layerIndex in 0..2) }
    fun frameAt(rate: Int) = scoreStart?.frame(rate) ?: (timeNanos*rate+999_999_999L)/1_000_000_000L
}
/** Android JSON adapter and JVM compatibility tests share this canonical field decoder. */
object StoredComposition {
    fun decode(f: Map<String,String>) = Composition(
        f.getValue("balls").toInt(), f.getValue("bpm").toInt(), f.getValue("delta").toInt(),
        f.getValue("root").toInt(), Scale.valueOf(f.getValue("scale")),
        Timbre.valueOf(f.getValue("timbre")), f.getValue("intensity").toInt(),
        f.getValue("schemaVersion").toInt(), f["masterVolume"]?.toInt() ?: 80,
        f["pattern"] ?: "pendulum", f["palette"] ?: "hyper_magenta",
        f["register"]?.toInt() ?: 0,f["motif"]?.toInt() ?: 0,
        f["arrangement"]?.let(SongScoreCodec::decode),
        f["mixer"]?.let { LayerMixerCodec.decode(it,Timbre.valueOf(f.getValue("timbre"))) })
    fun encode(c: Composition): Map<String,String> = linkedMapOf(
        "schemaVersion" to c.schemaVersion.toString(),"balls" to c.balls.toString(),
        "bpm" to c.bpm.toString(),"delta" to c.delta.toString(),"root" to c.root.toString(),
        "scale" to c.scale.name,"timbre" to c.timbre.name,"intensity" to c.intensity.toString(),
        "masterVolume" to c.masterVolume.toString(),"pattern" to c.pattern,"palette" to c.palette,
        "register" to c.register.toString(),"motif" to c.motif.toString()).also { fields ->
            c.arrangement?.let { fields["arrangement"]=SongScoreCodec.encode(it) }
            c.mixer?.let { fields["mixer"]=LayerMixerCodec.encode(it) }
        }
}
class EventTimeline(val composition: Composition) {
    /** Half-open [fromInclusive, toExclusive); stable ordering, no accumulated time. */
    fun events(fromInclusive: Long, toExclusive: Long): List<MusicEvent> {
        require(fromInclusive >= 0 && toExclusive >= fromInclusive)
        if(composition.arrangement!=null) return SongTimeline.events(composition,fromInclusive,toExclusive)
        val out = ArrayList<MusicEvent>()
        for (ball in 0 until composition.balls) {
            var n = max(0L, floor(fromInclusive / 1e9 * TempoPolicy.rate(composition, ball) - 0.5).toLong() - 1)
            while (true) {
                val ordinal=n++
                val t = TempoPolicy.crossingNanos(composition, ball, ordinal)
                if (t >= toExclusive) break
                if (t >= fromInclusive) out += MusicEvent(t, ball, composition.melodicMidi(ball,ordinal))
            }
        }
        return out.sortedWith(compareBy<MusicEvent> { it.timeNanos }.thenBy { it.ballIndex })
    }
}

fun interface MonotonicClock { fun nowNanos(): Long }
interface Transport {
    val playing: Boolean
    fun positionNanos(): Long
    fun play()
    fun pause()
    fun reset()
}
class MonotonicTransport(private val clock: MonotonicClock = MonotonicClock(System::nanoTime)) : Transport {
    private var frozen = 0L
    private var anchor = 0L
    override var playing = false; private set
    @Synchronized override fun positionNanos() = frozen + if (playing) max(0, clock.nowNanos() - anchor) else 0
    @Synchronized override fun play() { if (!playing) { anchor = clock.nowNanos(); playing = true } }
    @Synchronized override fun pause() { frozen = positionNanos(); playing = false }
    @Synchronized override fun reset() { frozen = 0; anchor = clock.nowNanos(); playing = false }
}

/** Immutable phase segment. All twelve phases continue through parameter changes, including
 * temporarily hidden balls. The audio worker applies a segment at its next unwritten frame. */
class PhaseSnapshot(val composition: Composition, val anchorNanos: Long = 0,
                    private val phases: DoubleArray = DoubleArray(12), private val songOrigin: Long = 0) {
    fun phase(ball: Int, nanos: Long): Double = phases[ball] +
        (nanos-anchorNanos)/1e9 * TempoPolicy.rate(composition,ball)
    fun angle(ball: Int, nanos: Long): Double = -0.82*cos(Math.PI*phase(ball,nanos))
    fun transition(c: Composition, nanos: Long) = PhaseSnapshot(c,nanos,
        DoubleArray(12) { phase(it,nanos) },
        if(c.arrangement==composition.arrangement) songTickOrigin(nanos) else 0)
    private fun songTickOrigin(nanos: Long) = if(composition.arrangement==null) 0 else
        Math.addExact(songOrigin,Math.multiplyExact(nanos-anchorNanos,composition.bpm.toLong()*SongArrangement.PPQ))
    fun events(from: Long, to: Long): List<MusicEvent> {
        if(composition.arrangement!=null) return SongTimeline.events(composition,from,to,songOrigin,anchorNanos)
        val out=ArrayList<MusicEvent>()
        for (ball in 0 until composition.balls) {
            val rate=TempoPolicy.rate(composition,ball)
            var ordinal=max(0L,floor(phase(ball,from)-0.5).toLong()-1)
            while (true) {
                val n=ordinal++
                val time=anchorNanos+((n+0.5-phases[ball])*1e9/rate).roundToLong()
                if (time>=to) break
                if (time>=from) out+=MusicEvent(time,ball,composition.melodicMidi(ball,n))
            }
        }
        return out.sortedWith(compareBy<MusicEvent>{ it.timeNanos }.thenBy { it.ballIndex })
    }
}

