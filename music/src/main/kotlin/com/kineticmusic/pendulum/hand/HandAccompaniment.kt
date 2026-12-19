package com.kineticmusic.pendulum.hand

import com.kineticmusic.pendulum.music.Timbre

enum class AccompanimentStyle { PAD, PULSE, ARPEGGIO }
data class AccompanimentSettings(val enabled: Boolean=false,val style: AccompanimentStyle=AccompanimentStyle.PAD,
    val program: Timbre=Timbre.WARM_GLASS,val volume: Int=30,val brightness: Float=.35f,val bpm: Int=96,val octave: Int=-12) {
    init { require(volume in 0..100 && brightness.isFinite() && brightness in 0f..1f && bpm in 60..160 && octave in listOf(-24,-12,0)) }
    fun samePattern(other: AccompanimentSettings)=enabled==other.enabled && style==other.style && program==other.program && bpm==other.bpm && octave==other.octave
}

/** Hand-only preference versioning; the seven-field R1/R2 preference remains readable. */
object HandSettingsCodec {
    fun backingFields(a: AccompanimentSettings)=listOf(a.enabled,a.style.name,a.program.name,a.volume,a.brightness,a.bpm,a.octave).joinToString("|")
    fun backing(fields: List<String>,offset: Int): AccompanimentSettings = runCatching {
        AccompanimentSettings(fields[offset].toBooleanStrict(),AccompanimentStyle.valueOf(fields[offset+1]),
            Timbre.valueOf(fields[offset+2]).canonical,fields[offset+3].toInt(),fields[offset+4].toFloat(),fields[offset+5].toInt(),fields[offset+6].toInt())
    }.getOrDefault(AccompanimentSettings())
    fun encode(s: HandSettings)="HS2|"+listOf(s.root,s.scale.name,s.bank.name,s.mode.name,s.program.name,s.volume,s.brightness).joinToString("|")+"|"+backingFields(s.accompaniment)
    fun decode(raw: String): HandSettings = runCatching {
        require(raw.length<512)
        val versioned=raw.startsWith("HS2|");val f=raw.removePrefix("HS2|").split('|')
        require(f.size==if(versioned) 14 else 7)
        HandSettings(f[0].toInt(),ChordScale.valueOf(f[1]),ChordBank.valueOf(f[2]),HandMode.valueOf(f[3]),
            Timbre.valueOf(f[4]).canonical,f[5].toInt(),f[6].toFloat(),if(versioned) backing(f,7) else AccompanimentSettings())
    }.getOrDefault(HandSettings())
}
