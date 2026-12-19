package com.kineticmusic.pendulum.music

import java.math.BigInteger
import java.security.MessageDigest
import java.util.Collections

/** Android 11 lacks BigInteger.longValueExact. Keep the exact signed-64-bit
 * overflow check and the existing integer timeline rounding. */
internal fun BigInteger.longExactCompat(): Long {
    if(bitLength()>63) throw ArithmeticException("BigInteger out of long range")
    return toLong()
}

/** First-party score v1. PPQ is fixed; a MIDI -1 event explicitly represents a rest. */
data class SongNote(val tick: Int, val length: Int, val midi: Int, val velocity: Int = 88, val layer: Int = 0)
data class SongSection(val name: String, val start: Int, val end: Int)

class SongArrangement(val songId: String, val revision: Int, val meter: Int, val sourceRoot: Int,
    val sourceScale: Scale, val totalTicks: Int, sections: List<SongSection>, notes: List<SongNote>) {
    val sections: List<SongSection> = Collections.unmodifiableList(sections.toList())
    val notes: List<SongNote> = Collections.unmodifiableList(notes.toList())
    init {
        require(songId.matches(Regex("[a-z][a-z0-9_]{1,39}")) && revision == 1)
        require(meter in 3..4 && sourceRoot in 0..11 && totalTicks in PPQ*12..PPQ*160)
        require(this.sections.map { it.name } == listOf("intro", "main", "variation", "outro"))
        require(this.sections.first().start == 0 && this.sections.last().end == totalTicks)
        require(this.sections.all { it.start < it.end && it.start % (meter*PPQ) == 0 && it.end % (meter*PPQ) == 0 })
        require(this.sections.zipWithNext().all { (a,b) -> a.end == b.start })
        require(this.notes.size in 8..MAX_NOTES)
        require(this.notes == this.notes.sortedWith(compareBy<SongNote> { it.tick }.thenBy { it.layer }.thenBy { it.midi }))
        require(this.notes.all { it.tick >= 0 && it.length > 0 && it.tick.toLong()+it.length <= totalTicks &&
            it.layer in 0..2 && (it.midi in 24..96 && it.velocity in 1..127 || it.midi == -1 && it.velocity == 0) })
        require(this.notes.distinct().size == this.notes.size)
        require(this.sections.all { s -> this.notes.any { it.midi >= 0 && it.tick in s.start until s.end } })
    }
    fun durationNanos(bpm: Int): Long = ScoreTime(totalTicks.toLong(), 0, 0, bpm).nanos()
    fun fingerprint(section: SongSection? = null): String {
        val ns=notes.filter { section==null || it.tick in section.start until section.end }
        val base=ns.first { it.midi >= 0 }.midi
        val origin=section?.start ?: 0
        val raw=ns.joinToString(";") { "${it.tick-origin},${it.length},${if(it.midi<0) -999 else it.midi-base},${it.velocity},${it.layer}" }
        return MessageDigest.getInstance("SHA-256").digest(raw.toByteArray()).joinToString("") { "%02x".format(it) }
    }
    override fun equals(other: Any?) = other is SongArrangement && SongScoreCodec.encode(this)==SongScoreCodec.encode(other)
    override fun hashCode() = SongScoreCodec.encode(this).hashCode()
    companion object { const val PPQ=480; const val MAX_NOTES=384; const val TICK_DEN=60_000_000_000L }
}

/** Bounded ASCII wire format inside the optional JSON field; complete score, never catalog lookup. */
object SongScoreCodec {
    const val MAX_BYTES=16_384
    fun encode(s: SongArrangement): String = listOf("1",s.songId,s.revision,s.meter,s.sourceRoot,s.sourceScale.name,s.totalTicks,
        s.sections.joinToString(";") { "${it.name},${it.start},${it.end}" },
        s.notes.joinToString(";") { "${it.tick},${it.length},${it.midi},${it.velocity},${it.layer}" }).joinToString("|")
        .also { require(it.length <= MAX_BYTES) }
    fun decode(raw: String): SongArrangement {
        require(raw.length <= MAX_BYTES && raw.all { it.code in 32..126 })
        val f=raw.split('|'); require(f.size==9 && f[0]=="1")
        val sections=f[7].split(';').also { require(it.size==4) }.map { row ->
            val v=row.split(','); require(v.size==3); SongSection(v[0],v[1].toInt(),v[2].toInt()) }
        val notes=f[8].split(';').also { require(it.size<=SongArrangement.MAX_NOTES) }.map { row ->
            val v=row.split(','); require(v.size==5); SongNote(v[0].toInt(),v[1].toInt(),v[2].toInt(),v[3].toInt(),v[4].toInt()) }
        return SongArrangement(f[1],f[2].toInt(),f[3].toInt(),f[4].toInt(),Scale.valueOf(f[5]),f[6].toInt(),sections,notes)
    }
}

/** Rational tick origin survives live tempo transitions. Ceiling to the next sample/ns,
 * using checked products and BigInteger division: no incremental block/frame drift. */
data class ScoreTime(val tick: Long, val origin: Long, val anchorNanos: Long, val bpm: Int) {
    private fun scaled(units: Long): Long {
        val d=(bpm.toLong()*SongArrangement.PPQ).toBigInteger()
        val numerator=anchorNanos.toBigInteger()*d +
            (Math.multiplyExact(tick,SongArrangement.TICK_DEN)-origin).toBigInteger()
        val denominator=d*1_000_000_000L.toBigInteger()
        val n=numerator*units.toBigInteger()
        val qr=n.divideAndRemainder(denominator)
        return (qr[0]+if(qr[1]>BigInteger.ZERO) BigInteger.ONE else BigInteger.ZERO).longExactCompat()
    }
    fun nanos()=scaled(1_000_000_000L)
    fun frame(rate: Int)=scaled(rate.toLong())
}

object SongTimeline {
    fun events(c: Composition, from: Long, to: Long, origin: Long=0, anchor: Long=0): List<MusicEvent> {
        val score=c.arrangement ?: return emptyList()
        require(from>=0 && to>=from)
        val tickAtFrom=origin+Math.multiplyExact(from-anchor,c.bpm.toLong()*SongArrangement.PPQ)
        val cycleUnits=Math.multiplyExact(score.totalTicks.toLong(),SongArrangement.TICK_DEN)
        val first=Math.floorDiv(tickAtFrom,cycleUnits).coerceAtLeast(0)
        val last=Math.floorDiv(origin+Math.multiplyExact(to-anchor,c.bpm.toLong()*SongArrangement.PPQ),cycleUnits).coerceAtLeast(first)
        val out=ArrayList<MusicEvent>()
        for(cycle in first..last) for((order,n) in score.notes.withIndex()) {
            if(n.midi<0) continue
            val tick=Math.addExact(Math.multiplyExact(cycle,score.totalTicks.toLong()),n.tick.toLong())
            val start=ScoreTime(tick,origin,anchor,c.bpm); val time=start.nanos()
            if(time !in from until to) continue
            val end=ScoreTime(tick+n.length,origin,anchor,c.bpm)
            // Chromatic transposition preserves the authored intervals; scale remapping is disabled in Song UI.
            val midi=(n.midi+c.root-score.sourceRoot+c.register).coerceIn(24,108)
            out+=MusicEvent(time,n.layer % c.balls,midi,n.velocity,order,start,end,n.layer)
        }
        return out.sortedWith(compareBy<MusicEvent> { it.timeNanos }.thenBy { it.order })
    }
}
