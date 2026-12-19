package com.kineticmusic.pendulum.music

enum class MixerMode { SINGLE, LAYERED }

data class InstrumentLayer(val program: Timbre = Timbre.PIANO, val volume: Int = 100,
                           val muted: Boolean = false, val solo: Boolean = false) {
    init { require(program in Timbre.programs && volume in 0..100) }
}

/** Three fixed immutable slots: no externally mutable List can alter an export snapshot. */
data class LayerMixer(val mode: MixerMode = MixerMode.SINGLE,
                      val melody: InstrumentLayer = InstrumentLayer(),
                      val harmony: InstrumentLayer = InstrumentLayer(),
                      val atmosphere: InstrumentLayer = InstrumentLayer()) {
    operator fun get(index: Int): InstrumentLayer = when(index) {
        0 -> melody; 1 -> harmony; 2 -> atmosphere; else -> error("Invalid audio layer")
    }
    fun withLayer(index: Int, value: InstrumentLayer): LayerMixer = when(index) {
        0 -> copy(melody=value); 1 -> copy(harmony=value); 2 -> copy(atmosphere=value)
        else -> error("Invalid audio layer")
    }
    fun gain(index: Int): Double {
        if(mode==MixerMode.SINGLE) return 1.0
        val layer=get(index)
        val anySolo=melody.solo || harmony.solo || atmosphere.solo
        return if(layer.muted || anySolo && !layer.solo) 0.0 else layer.volume/100.0
    }
    companion object {
        fun inherit(timbre: Timbre) = InstrumentLayer(timbre.canonical).let { LayerMixer(melody=it,harmony=it,atmosphere=it) }
    }
}

/** Optional v1 ASCII field. Reject invalid structure/bounds; unknown programs use the
 * legacy canonical instrument, unknown versions/modes safely select legacy Single.
 * Reading never writes a replacement into Room. */
object LayerMixerCodec {
    const val MAX_CHARS=256
    fun encode(value: LayerMixer): String = "1|${value.mode.name}|"+(0..2).joinToString(";") {
        val layer=value[it]
        "${layer.program.name},${layer.volume},${if(layer.muted) 1 else 0},${if(layer.solo) 1 else 0}"
    }
    fun decode(raw: String, fallback: Timbre): LayerMixer {
        require(raw.length<=MAX_CHARS && raw.all { it.code in 32..126 }) { "Invalid mixer size/characters" }
        val fields=raw.split('|');require(fields.size==3)
        if(fields[0]!="1") return LayerMixer.inherit(fallback)
        val mode=MixerMode.entries.firstOrNull { it.name==fields[1] } ?: return LayerMixer.inherit(fallback)
        val rows=fields[2].split(';');require(rows.size==3)
        val layers=rows.map { row ->
            val f=row.split(',');require(f.size==4)
            require(f[2] in listOf("0","1") && f[3] in listOf("0","1"))
            val program=Timbre.entries.firstOrNull { it.name==f[0] }?.canonical ?: fallback.canonical
            InstrumentLayer(program,f[1].toInt(),f[2]=="1",f[3]=="1")
        }
        return LayerMixer(mode,layers[0],layers[1],layers[2])
    }
}
