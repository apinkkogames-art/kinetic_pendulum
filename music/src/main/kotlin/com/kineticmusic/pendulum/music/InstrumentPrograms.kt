package com.kineticmusic.pendulum.music

import kotlin.math.*

/** Original synthesis recipes, not sampled recordings. Partial ratios, excitation and
 * decay describe different resonating materials. Names describe modeled character. */
data class InstrumentProgram(
    val timbre: Timbre, val attack: Double, val decay: Double, val transientDecay: Double,
    val secondRatio: Double, val thirdRatio: Double, val secondLevel: Double, val thirdLevel: Double,
    val harmonics: DoubleArray, val noise: Double=0.0, val fm: Double=0.0,
    val pitchSweep: Double=0.0, val level: Double=1.0
)
object InstrumentPrograms {
    val entries=listOf(
        InstrumentProgram(Timbre.PIANO,.004,1.65,7.0,2.004,3.01,.34,.16,doubleArrayOf(1.0,.28,.10,.045),noise=.012),
        InstrumentProgram(Timbre.ELECTRIC_PIANO,.007,1.15,2.8,1.0,14.0,.14,.035,doubleArrayOf(1.0,.04,.11),fm=1.65),
        InstrumentProgram(Timbre.MUSIC_BOX,.003,1.3,3.4,2.756,5.404,.40,.12,doubleArrayOf(1.0,.0,.12)),
        InstrumentProgram(Timbre.CELESTA,.002,1.85,4.1,2.01,4.06,.38,.20,doubleArrayOf(1.0,.13,.04),level=.94),
        InstrumentProgram(Timbre.JAL_TARANG,.009,1.0,2.3,2.32,4.25,.40,.16,doubleArrayOf(1.0,.03),fm=.08),
        InstrumentProgram(Timbre.KALIMBA,.004,2.3,11.0,3.99,6.32,.31,.09,doubleArrayOf(1.0,.42,.0,.13),noise=.015),
        InstrumentProgram(Timbre.MARIMBA,.006,2.6,13.0,4.0,10.0,.44,.09,doubleArrayOf(1.0,.055),level=1.16),
        InstrumentProgram(Timbre.XYLOPHONE,.0015,4.0,7.8,3.93,9.7,.58,.23,doubleArrayOf(1.0,.15),noise=.025,level=1.08),
        InstrumentProgram(Timbre.GLOCKENSPIEL,.001,1.0,1.4,2.76,5.43,.48,.28,doubleArrayOf(1.0,.025),level=.83),
        InstrumentProgram(Timbre.TUBULAR_BELLS,.005,.82,1.6,1.414,2.757,.54,.26,doubleArrayOf(1.0,.12,.08),fm=.12,level=.78),
        InstrumentProgram(Timbre.STEEL_DRUM,.003,2.0,5.8,2.0,3.0,.63,.24,doubleArrayOf(1.0,.09,.16),pitchSweep=.06),
        InstrumentProgram(Timbre.HARP,.004,.88,4.5,2.002,4.01,.24,.17,doubleArrayOf(1.0,.035,.24,.025,.13,.015),level=.88),
        InstrumentProgram(Timbre.GUITAR,.0025,2.45,8.0,2.0,3.0,.33,.22,doubleArrayOf(.72,.08,.44,.025,.20,.015,.10),noise=.065,level=1.10),
        InstrumentProgram(Timbre.KOTO,.0015,2.3,5.4,2.015,4.04,.42,.25,doubleArrayOf(1.0,.25,.32,.12,.16),pitchSweep=.045,noise=.025),
        InstrumentProgram(Timbre.SITAR,.003,1.3,3.0,1.005,2.01,.39,.27,doubleArrayOf(1.0,.48,.30,.23,.17,.13,.11),fm=.14,level=.74),
        InstrumentProgram(Timbre.PIZZICATO_STRINGS,.008,3.4,14.0,2.0,3.005,.37,.19,doubleArrayOf(1.0,.27,.31,.08,.12),noise=.025,level=1.12),
        InstrumentProgram(Timbre.FLUTE,.105,.72,1.1,2.0,3.0,.10,.025,doubleArrayOf(1.0,.10,.035),noise=.10,level=.88),
        InstrumentProgram(Timbre.TABLA,.0015,5.2,18.0,1.48,2.13,.65,.25,doubleArrayOf(1.0,.10),noise=.22,pitchSweep=.75,level=1.23),
        InstrumentProgram(Timbre.SYNTH,.025,.9,1.4,1.004,.5,.31,.22,doubleArrayOf(1.0,.24,.19,.13,.09),fm=.32,level=.77),
        InstrumentProgram(Timbre.WARM_GLASS,.035,.95,1.8,2.41,4.62,.38,.14,doubleArrayOf(1.0,.17,.08),fm=.07,level=.95)
    )
    fun get(t: Timbre)=entries.first { it.timbre==t.canonical }
    /** An original playable demonstration for every family, including Tabla. These are
     * audition configurations, separate from the 19 one-pattern-each library cards. */
    fun demonstration(t: Timbre): Composition {
        val i=entries.indexOfFirst { it.timbre==t.canonical }
        return Composition(timbre=t.canonical,motif=i%19,root=i%12,balls=4+i%5,bpm=64+i*3,
            delta=16+i%12,scale=Scale.entries[i%Scale.entries.size],register=if(t==Timbre.TUBULAR_BELLS) -12 else 0)
    }
}

internal class InstrumentBank(val rate: Int) {
    private val sine=DoubleArray(4097) { sin(2*PI*it/4096) }
    val patches=InstrumentPrograms.entries
    val body=patches.map { p -> DoubleArray(4097) { i ->
        p.harmonics.withIndex().sumOf { (h,amp) -> amp*sin(2*PI*i*(h+1)/4096) }
    } }
    val envelopes=patches.map { p -> FloatArray(rate*4) { age ->
        val t=age.toDouble()/rate
        (min(1.0,t/p.attack)*exp(-p.decay*t)*min(1.0,(4-t)/.12)*p.level).toFloat()
    } }
    val transients=patches.map { p -> FloatArray(rate*4) { age -> exp(-age.toDouble()/rate*p.transientDecay).toFloat() } }
    private val heldEnvelopes by lazy { patches.map { p -> FloatArray(rate*4) { age ->
        val t=age.toDouble()/rate
        (min(1.0,t/p.attack)*(.28+.72*exp(-p.decay*t))*p.level).toFloat()
    } } }
    fun prepareHeld() { heldEnvelopes.size }
    val noise=FloatArray(65536).also { values ->
        var seed=271828183
        for(i in values.indices) { seed=seed*1664525+1013904223;values[i]=((seed ushr 8)/8388608f-1f) }
    }
    // Identical age-dependent excursion formerly recomputed with exp for every
    // sample of every struck string/membrane voice. Shared read-only per rate.
    private val sweep=DoubleArray(rate*4) { age -> 1-exp(-age.toDouble()/rate*60) }
    fun lookup(table: DoubleArray,cycles: Double): Double {
        // Validated note/4-second voice bounds keep cycles far inside Int range.
        // Preserve mathematical floor for negative FM excursions without a
        // Math.floor call in each of the per-voice, per-sample table lookups.
        val integer=cycles.toInt();val whole=if(cycles<integer) integer-1 else integer
        val f=(cycles-whole)*4096;val i=f.toInt()
        return table[i]+(table[i+1]-table[i])*(f-i)
    }
    fun tone(k: Int,age: Int,frequency: Double): Double {
        val p=patches[k]; val t=age.toDouble()/rate; val transient=transients[k][age].toDouble()
        // Decaying pitch excursion models struck membrane/string attack, not detuning the score.
        var cycles=frequency*t
        if(p.pitchSweep>0) cycles+=frequency*p.pitchSweep*sweep[age]/60
        if(p.timbre==Timbre.FLUTE) cycles+=.005*lookup(sine,t*5.1)
        val modulation=if(p.fm>0) p.fm*transient*lookup(sine,cycles*2) else 0.0
        val carrier=lookup(body[k],cycles+modulation)
        val modes=lookup(sine,cycles*p.secondRatio)*p.secondLevel+
            lookup(sine,cycles*p.thirdRatio)*p.thirdLevel
        val breath=noise[(age+(frequency*11).toInt()) and 65535]*p.noise*
            if(p.timbre==Timbre.FLUTE) .55 else transient
        val bodyResonance=when(p.timbre) {
            Timbre.GUITAR -> (.21*lookup(sine,t*110)+.12*lookup(sine,t*220))*transient
            Timbre.PIANO -> .11*lookup(sine,cycles*7.018)*transient
            else -> 0.0
        }
        return (carrier+modes*transient+breath+bodyResonance)*envelopes[k][age]
    }
    /** Hand-only held envelope; canonical struck-note tone() and all old PCM stay unchanged. */
    fun heldTone(k: Int,age: Long,frequency: Double): Double {
        val p=patches[k];val t=age.toDouble()/rate
        val index=age.coerceAtMost((rate*4-1).toLong()).toInt()
        val transient=transients[k][index].toDouble()
        var cycles=frequency*t
        if(p.pitchSweep>0) cycles+=frequency*p.pitchSweep*sweep[index]/60
        if(p.timbre==Timbre.FLUTE) cycles+=.005*lookup(sine,t*5.1)
        val modulation=if(p.fm>0) p.fm*transient*lookup(sine,cycles*2) else 0.0
        val carrier=lookup(body[k],cycles+modulation)
        val modes=lookup(sine,cycles*p.secondRatio)*p.secondLevel+lookup(sine,cycles*p.thirdRatio)*p.thirdLevel
        val breath=noise[(age.toInt()+(frequency*11).toInt()) and 65535]*p.noise*if(p.timbre==Timbre.FLUTE) .55 else transient
        val resonance=when(p.timbre) {
            Timbre.GUITAR -> (.21*lookup(sine,t*110)+.12*lookup(sine,t*220))*transient
            Timbre.PIANO -> .11*lookup(sine,cycles*7.018)*transient
            else -> 0.0
        }
        val envelope=heldEnvelopes[k][index].toDouble()
        return (carrier+modes*transient+breath+resonance)*envelope
    }
    companion object {
        // One bounded active-rate bank; live program edits never allocate/rebuild a bank.
        private var cached: InstrumentBank?=null
        @Synchronized fun at(rate: Int): InstrumentBank {
            if(cached?.rate!=rate) cached=InstrumentBank(rate)
            return cached!!
        }
    }
}

/** Sample-aligned 48 voices + 16 short steal-release slots. New programs affect future
 * strikes; existing tails retain their patch. No UI/GL scheduling, samples or background song. */
class PcmSynth(c: Composition,val sampleRate: Int,startFrame: Long=0) {
    private data class Voice(val frame: Long,val frequency: Double,val program: Int,val gain: Double,
                             var releaseFrame: Long=Long.MAX_VALUE, val gateEnd: Long=Long.MAX_VALUE,
                             val layer: Int=0)
    private val bank=InstrumentBank.at(sampleRate)
    private var snapshot=PhaseSnapshot(c)
    private val history=ArrayList<PhaseSnapshot>().apply { add(snapshot) }
    private val voices=ArrayList<Voice>(64)
    private val auditions=ArrayList<MusicEvent>(4)
    private var volume=c.masterVolume/100.0
    private var targetVolume=volume
    private val patchIds=IntArray(3)
    private val layerGains=DoubleArray(3) { c.mixer?.gain(it) ?: 1.0 }
    private val targetLayerGains=layerGains.copyOf()
    private fun configureMixer(value: Composition) {
        for(i in 0..2) {
            val program=if(value.mixer?.mode==MixerMode.LAYERED) value.mixer[i].program else value.timbre.canonical
            patchIds[i]=bank.patches.indexOfFirst { it.timbre==program }
            targetLayerGains[i]=value.mixer?.gain(i) ?: 1.0
        }
    }
    private fun eventFrame(e: MusicEvent)=e.frameAt(sampleRate)
    private fun add(e: MusicEvent) {
        val frame=eventFrame(e)
        voices.removeAll { frame-it.frame>=sampleRate*4L ||
            (it.releaseFrame!=Long.MAX_VALUE && frame-it.releaseFrame>=sampleRate*.006) ||
            (it.gateEnd!=Long.MAX_VALUE && frame-it.gateEnd>=sampleRate*.08) }
        if(voices.count { it.releaseFrame==Long.MAX_VALUE }>=48) {
            var quiet: Voice?=null;var level=Double.MAX_VALUE
            for(v in voices) if(v.releaseFrame==Long.MAX_VALUE) {
                val age=(frame-v.frame).toInt().coerceIn(0,sampleRate*4-1)
                val amplitude=v.gain*bank.envelopes[v.program][age]
                if(amplitude<level) { quiet=v;level=amplitude }
            }
            quiet?.releaseFrame=frame
        }
        if(voices.size>=64) voices.removeAt(0)
        val k=patchIds[e.layerIndex]
        val gain=if(e.scoreStart!=null) .24*(e.velocity/127.0) else
            .38/sqrt(snapshot.composition.balls/4.0)*(if(e.ballIndex%3==0) 1.0 else .78)
        val midi=if(bank.patches[k].timbre==Timbre.TABLA) 45+(e.midi%7) else e.midi
        voices.add(Voice(frame,440.0*2.0.pow((midi-69)/12.0),k,gain,
            gateEnd=e.scoreEnd?.frame(sampleRate) ?: Long.MAX_VALUE,layer=e.layerIndex))
    }
    init {
        configureMixer(c)
        val from=max(0,startFrame-sampleRate*4L)
        snapshot.events(from*1_000_000_000L/sampleRate,startFrame*1_000_000_000L/sampleRate+1)
            .filter { eventFrame(it)<startFrame }.forEach(::add)
    }
    fun audition(frame: Long,layerIndex: Int=0) {
        require(layerIndex in 0..2)
        auditions.clear()
        val current=snapshot.composition
        val program=if(current.mixer?.mode==MixerMode.LAYERED) current.mixer[layerIndex].program else current.timbre
        val demo=InstrumentPrograms.demonstration(program).copy(root=current.root,scale=current.scale)
        repeat(4) { i -> auditions+=MusicEvent((frame+i*sampleRate/5)*1_000_000_000L/sampleRate+1,i,
            demo.melodicMidi(i,i.toLong()),layerIndex=layerIndex) }
    }
    fun update(value: Composition,frame: Long): PhaseSnapshot {
        snapshot=snapshot.transition(value,frame*1_000_000_000L/sampleRate)
        if(history.last().anchorNanos==snapshot.anchorNanos) history.removeAt(history.lastIndex)
        history.add(snapshot)
        while(history.size>1 && history[1].anchorNanos<snapshot.anchorNanos-5_000_000_000L) history.removeAt(0)
        targetVolume=value.masterVolume/100.0
        configureMixer(value)
        return snapshot
    }
    fun seek(frame: Long) {
        voices.clear();auditions.clear()
        val end=frame*1_000_000_000L/sampleRate;val from=max(0,end-4_000_000_000L)
        val active=history.lastOrNull { it.anchorNanos<=end } ?: history.first()
        for(i in history.indices) {
            val segment=history[i];val a=max(from,segment.anchorNanos)
            val b=min(end+1,history.getOrNull(i+1)?.anchorNanos ?: end+1)
            if(b<=a) continue
            snapshot=segment;configureMixer(segment.composition)
            segment.events(a,b).filter { eventFrame(it)<frame }.forEach(::add)
        }
        history.removeAll { it.anchorNanos>end };snapshot=active
        configureMixer(active.composition)
        for(i in 0..2) layerGains[i]=targetLayerGains[i]
        volume=active.composition.masterVolume/100.0;targetVolume=volume
    }
    fun render(startFrame: Long,output: FloatArray) {
        // Expired voices contribute exactly zero. Prune once per block/event,
        // rather than scanning/removing all voices for each individual sample.
        voices.removeAll { startFrame-it.frame>=sampleRate*4L ||
            (it.releaseFrame!=Long.MAX_VALUE && startFrame-it.releaseFrame>=sampleRate*.006) ||
            (it.gateEnd!=Long.MAX_VALUE && startFrame-it.gateEnd>=sampleRate*.08) }
        val end=startFrame+output.size
        val events=(snapshot.events(max(0,startFrame*1_000_000_000L/sampleRate-1),end*1_000_000_000L/sampleRate+1)+
            auditions.filter { eventFrame(it) in startFrame until end })
            .filter { eventFrame(it) in startFrame until end }.sortedWith(compareBy<MusicEvent> { it.timeNanos }.thenBy { it.ballIndex })
        auditions.removeAll { eventFrame(it)<end }
        var next=0
        for(index in output.indices) {
            val frame=startFrame+index
            while(next<events.size && eventFrame(events[next])<=frame) add(events[next++])
            for(layer in 0..2) if(layerGains[layer]!=targetLayerGains[layer]) {
                val step=1.0/(sampleRate*.012)
                layerGains[layer]+=(targetLayerGains[layer]-layerGains[layer]).coerceIn(-step,step)
            }
            var mixed=0.0
            if(volume!=0.0 || targetVolume!=0.0) for(vIndex in voices.indices) {
                val v=voices[vIndex];val age=(frame-v.frame).toInt()
                if(age<0 || age>=sampleRate*4) continue
                val release=if(v.releaseFrame==Long.MAX_VALUE) 1.0 else (1-(frame-v.releaseFrame)/(sampleRate*.006)).coerceIn(0.0,1.0)
                val gate=if(v.gateEnd==Long.MAX_VALUE) 1.0 else
                    (1-(frame-v.gateEnd).coerceAtLeast(0)/(sampleRate*.08)).coerceIn(0.0,1.0)
                if(release==0.0 || gate==0.0) continue
                val layerGain=layerGains[v.layer]
                if(layerGain==0.0) continue
                mixed+=bank.tone(v.program,age,v.frequency)*v.gain*release*gate*layerGain
            }
            if(volume!=targetVolume) {
                val step=1.0/(sampleRate*.012);volume+=(targetVolume-volume).coerceIn(-step,step)
            }
            output[index]=OutputGain.sample(mixed*volume)
        }
    }
}

/** Linear -1.94 dB headroom; a C1 continuous overload guard acts only above 0.8.
 * This is deliberately NOT described as a transparent lookahead limiter. The
 * stateless knee preserves exact sample timing, block-size equality and seeks.
 * Dense overloads still require listening review; normal signals no longer pass
 * through the baseline's always-active tanh waveshaper. Same stage in all outputs. */
object OutputGain {
    fun sample(input: Double): Float {
        val linear=input*.80
        val magnitude=abs(linear)
        if(magnitude<=.80) return linear.toFloat()
        val guarded=.80+.12*tanh((magnitude-.80)/.12)
        return (if(linear<0) -guarded else guarded).toFloat()
    }
}
