package com.kineticmusic.pendulum.music

data class SongDefinition(val id: String, val category: String, val defaults: Composition) {
    val score get()=checkNotNull(defaults.arrangement)
}

/** Original authored lead phrases, not the procedural Template contour. Token duration
 * is in sixteenth notes (120 ticks); r is an explicit rest; optional third field is velocity. */
private class ScoreAuthor(val id: String, val meter: Int, val root: Int, val scale: Scale, val gate: Int) {
    val sections=ArrayList<SongSection>(); val notes=ArrayList<SongNote>(); var tick=0
    fun phrase(name: String, bars: Int, data: String) {
        val start=tick
        data.split(' ').filter { it.isNotBlank() }.forEach { token ->
            val v=token.split(':'); val span=v[1].toInt()*120
            val rest=v[0]=="r"
            notes+=SongNote(tick,if(rest) span else maxOf(1,span*gate/100),if(rest) -1 else v[0].toInt(),
                if(rest) 0 else v.getOrNull(2)?.toInt() ?: 90)
            tick+=span
        }
        require(tick-start==bars*meter*480) { "$id/$name phrase has ${tick-start} ticks, expected ${bars*meter*480}" }
        sections+=SongSection(name,start,tick)
    }
    fun bass(roots: List<Int>) {
        require(roots.size*meter*480==tick)
        roots.forEachIndexed { bar,pitch -> notes+=SongNote(bar*meter*480,480*meter*3/4,pitch,58,1) }
    }
    fun waltzHarmony(chords: List<Pair<Int,Int>>) {
        require(meter==3 && chords.size*meter*480==tick)
        chords.forEachIndexed { bar,(third,fifth) ->
            for(beat in 1..2) {
                notes+=SongNote(bar*1440+beat*480,290,third,45,2)
                notes+=SongNote(bar*1440+beat*480,290,fifth,42,2)
            }
        }
    }
    fun score()=SongArrangement(id,1,meter,root,scale,tick,sections,
        notes.sortedWith(compareBy<SongNote> { it.tick }.thenBy { it.layer }.thenBy { it.midi }))
}

object SongCatalog {
    private fun song(id: String,category: String,bpm: Int,timbre: Timbre,root: Int,scale: Scale,
        pattern: String,palette: String,meter: Int=4,gate: Int=82, author: ScoreAuthor.()->Unit): SongDefinition {
        val score=ScoreAuthor(id,meter,root,scale,gate).apply(author).score()
        return SongDefinition(id,category,Composition(bpm=bpm,timbre=timbre,root=root,scale=scale,
            pattern=pattern,palette=palette,arrangement=score))
    }
    val entries: List<SongDefinition> = listOf(
        song("neon_nocturne","ambient",72,Timbre.WARM_GLASS,9,Scale.NATURAL_MINOR,"orbit","hyper_magenta",gate=96) {
            phrase("intro",2,"r:4 69:8:76 76:4:72 r:4 72:8:80 r:4")
            phrase("main",4,"69:6 72:2 76:8 r:4 74:4 72:8 69:4 r:4 72:4 76:4 79:6 76:2 72:4 r:4")
            phrase("variation",4,"77:4 76:4 72:8 r:8 74:4 76:4 81:8 r:4 79:4 77:4 74:4 71:4 r:4")
            phrase("outro",2,"72:4:80 71:4:72 69:12:68 r:12")
            bass(listOf(45,45,45,53,48,52,53,48,50,52,52,45))
        },
        song("glass_horizon","relax",78,Timbre.MUSIC_BOX,0,Scale.MAJOR,"flower","laser_cyan",gate=88) {
            phrase("intro",2,"60:4 64:4 67:4 72:8 r:4 71:2 69:2 67:4")
            phrase("main",4,"64:4 67:2 69:2 72:6 76:2 74:4 r:4 72:4 67:4 65:4 69:4 74:4 r:2 72:2 71:4 67:4 64:4 r:4")
            phrase("variation",4,"79:3 76:1 74:4 72:4 r:4 77:6 74:2 71:4 67:4 76:2 72:2 69:4 74:8 r:4 71:4 67:4 72:4")
            phrase("outro",2,"65:4:82 64:4:78 62:4:74 60:12:70 r:8")
        },
        song("electric_bloom","groove",116,Timbre.SYNTH,2,Scale.NATURAL_MINOR,"lissajous_loom","ultraviolet",gate=65) {
            phrase("intro",2,"r:2 62:2 65:2 r:2 69:4 62:2 72:2 r:4 69:2 65:2 62:4 r:4")
            phrase("main",4,"62:3:112 r:1 69:2 65:2 r:2 72:2 69:4 62:2 r:2 65:3 67:1 69:4 r:4 65:2 69:2 r:2 74:2 72:3 r:1 69:4 67:2 65:2 r:4 62:6 r:2")
            phrase("variation",4,"74:2 r:2 77:2 76:2 72:4 69:4 70:3:108 74:1 r:2 77:2 76:4 r:4 81:1 77:1 76:2 r:4 74:6 72:2 69:4 65:4 67:2 69:2 r:4")
            phrase("outro",2,"70:2 69:2 65:4 64:4 62:8:110 r:12")
            bass(listOf(38,38,38,46,41,45,46,48,43,45,45,38))
        },
        song("moonlit_clock","classic",88,Timbre.TUBULAR_BELLS,7,Scale.MAJOR,"disc","monochrome_glow",gate=62) {
            phrase("intro",2,"67:2 r:2 74:2 r:2 71:4 r:4 67:2 74:2 r:4 69:4 r:4")
            phrase("main",4,"67:2 74:2 71:4 69:2 r:2 74:4 67:2 r:2 71:2 72:2 74:4 r:4 69:2 r:2 76:4 74:2 71:2 r:4 72:2 69:2 67:4 66:4 r:4")
            phrase("variation",4,"79:4 78:2 76:2 r:2 74:2 72:4 76:2 r:2 74:4 71:4 r:4 72:3 76:1 79:4 r:4 78:2 74:2 71:4 69:2 r:2 67:4 r:4")
            phrase("outro",2,"72:2 71:2 69:4 66:4 67:8:78 r:12")
            bass(listOf(43,50,43,47,48,50,52,48,45,50,50,43))
        },
        song("solar_waltz","classic",84,Timbre.PIANO,0,Scale.MAJOR,"roundabout","gold_pulse",meter=3,gate=84) {
            phrase("intro",2,"60:4 64:4 67:4 62:4 65:4 r:4")
            phrase("main",4,"64:6 67:2 72:4 71:4 69:4 67:4 65:4 69:4 74:4 72:6 67:2 64:4")
            phrase("variation",4,"76:2 74:2 72:2 71:2 69:8 r:4 67:4 77:4 76:4 74:6 71:2 67:4 r:4")
            phrase("outro",2,"65:4:82 64:4:80 62:4:78 60:8:72 r:4")
            bass(listOf(48,43,48,45,41,48,45,41,43,43,43,48))
            waltzHarmony(listOf(64 to 67,59 to 62,64 to 67,60 to 64,57 to 60,64 to 67,
                60 to 64,57 to 60,59 to 62,59 to 62,59 to 62,64 to 67))
        },
        song("rain_ribbon","relax",76,Timbre.KALIMBA,4,Scale.NATURAL_MINOR,"tidal_interference","aurora_gradient",gate=72) {
            phrase("intro",2,"76:2 74:2 71:4 r:8 67:2 64:6 r:8")
            phrase("main",4,"76:2 74:2 71:2 67:2 r:6 69:2 71:4 r:4 67:4 64:4 74:4 71:2 69:2 67:4 r:8 66:2 64:6 r:4")
            phrase("variation",4,"67:6 r:2 71:4 74:4 r:4 78:2 76:2 74:4 r:4 69:4 r:4 72:2 76:2 79:8 r:4 76:4 71:4")
            phrase("outro",2,"69:2:82 67:2:80 66:4:76 64:12:72 r:12")
        },
        song("violet_drift","ambient",60,Timbre.FLUTE,5,Scale.NATURAL_MINOR,"infinity","pastel_dream",gate=98) {
            phrase("intro",2,"r:8 77:12:70 r:4 72:4:75 r:4")
            phrase("main",4,"77:8:84 80:4:88 79:4:80 r:8 75:8:78 72:6:82 r:2 77:8:92 75:4:85 72:4:76 r:8")
            phrase("variation",4,"84:4 82:4 80:4 77:8 r:4 79:4 80:4 82:8 r:4 79:4 75:8 72:4 r:4")
            phrase("outro",2,"75:4:78 72:4:72 77:12:68 r:12")
            bass(listOf(41,41,41,49,44,48,49,44,46,48,48,41))
        },
        song("golden_tide","relax",82,Timbre.HARP,5,Scale.MAJOR,"aurora_ribbon","gold_pulse",gate=91) {
            phrase("intro",2,"53:2 60:2 65:2 69:2 72:4 r:4 55:2 62:2 67:2 70:2 74:4 r:4")
            phrase("main",4,"57:2 60:2 65:2 69:2 72:2 69:2 65:2 60:2 58:2 62:2 65:2 70:2 74:4 72:2 r:2 60:2 64:2 67:2 72:2 76:4 74:2 72:2 53:2 60:2 65:2 69:2 72:4 r:4")
            phrase("variation",4,"74:6 70:2 67:4 62:4 76:4 r:2 72:2 69:4 65:4 77:4 74:4 70:6 67:2 r:4 72:4 69:4 65:4")
            phrase("outro",2,"62:2 65:2 67:4 64:4 65:12:74 r:8")
            bass(listOf(41,43,45,46,48,41,43,45,46,48,48,41))
        },
        song("orbit_runner","groove",120,Timbre.MARIMBA,0,Scale.MINOR_PENTATONIC,"spoke","rainbow_spectrum",gate=52) {
            phrase("intro",2,"60:2 67:2 63:2 r:2 60:2 70:2 67:2 r:2 63:2 67:2 72:4 r:4 70:2 67:2")
            phrase("main",4,"60:2:110 63:2 67:2 63:2 60:2 r:2 70:2 67:2 63:4 72:2 70:2 67:2 r:2 63:2 60:2 65:2:108 68:2 72:2 68:2 65:2 r:2 75:2 72:2 68:4 77:2 75:2 72:2 68:2 65:2 r:2")
            phrase("variation",4,"79:3 75:1 72:4 67:4 r:4 77:3 72:1 68:4 65:4 r:4 75:2 72:2 70:4 67:2 63:2 r:4 72:6 67:2 63:4 r:4")
            phrase("outro",2,"65:2 67:2 70:2 67:2 63:4 60:4:114 r:16")
            bass(listOf(36,43,36,41,44,43,44,41,46,43,43,36))
        },
        song("midnight_arcade","groove",112,Timbre.ELECTRIC_PIANO,4,Scale.NATURAL_MINOR,"tunnel","ultraviolet",gate=66) {
            phrase("intro",2,"r:4 64:3 71:1 74:4 71:2 r:2 67:4 66:4 64:4 r:4")
            phrase("main",4,"64:3:110 67:1 71:4 r:2 74:2 71:4 67:3 r:1 66:2 67:2 71:4 64:4 66:2 69:2 72:4 r:4 76:2 72:2 71:6 67:2 64:4 r:4")
            phrase("variation",4,"83:2 79:2 78:2 76:2 r:4 79:4 81:6 78:2 74:4 r:4 76:4 r:2 79:2 83:4 81:4 78:2 74:2 71:4 67:4 r:4")
            phrase("outro",2,"72:2 71:2 69:4 66:4 64:8:106 r:12")
            bass(listOf(40,47,40,43,45,47,48,45,42,47,47,40))
        },
        song("lumen_garden","ambient",66,Timbre.CELESTA,2,Scale.MAJOR,"star","laser_cyan",gate=80) {
            phrase("intro",2,"r:4 74:2:78 r:6 81:4:74 r:8 78:2:80 r:6")
            phrase("main",4,"74:4 r:4 78:2 81:2 r:8 76:4 r:4 73:4 71:2 r:6 78:4 r:4 81:2 83:2 81:4 r:8")
            phrase("variation",4,"86:6 r:2 83:4 79:4 r:4 81:2 78:2 r:8 83:4 81:4 r:4 78:4 76:2 r:2 73:4 74:4 r:4")
            phrase("outro",2,"78:2:80 r:2 76:4:76 73:4:72 74:8:68 r:12")
        },
        song("paper_comet","classic",108,Timbre.PIZZICATO_STRINGS,9,Scale.NATURAL_MINOR,"helix_bloom","hyper_magenta",gate=45) {
            phrase("intro",2,"69:2 72:2 r:4 76:2 72:2 69:4 67:2 r:2 64:4 69:4 r:4")
            phrase("main",4,"69:2:108 72:2 76:4 72:2 69:2 r:4 67:3 71:1 74:4 71:2 67:2 r:4 65:2 69:2 72:4 r:2 74:2 76:4 71:2 67:2 64:4 69:4 r:4")
            phrase("variation",4,"81:4 79:2 77:2 76:2 r:2 74:4 72:6 76:2 71:4 r:4 77:3 76:1 74:2 72:2 r:4 71:4 67:2 69:2 72:4 71:4 r:4")
            phrase("outro",2,"72:2:108 71:2 69:2 r:2 64:2 67:2 68:4:112 69:4:120 r:12")
        }
    )
    fun find(id: String)=entries.firstOrNull { it.id==id }
    fun safeFavorites(ids: Set<String>)=ids.intersect(entries.map { it.id }.toSet())
}
