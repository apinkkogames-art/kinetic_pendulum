package com.kineticmusic.pendulum.music

import kotlin.math.*

enum class AnimationPattern(val id: String) {
    PENDULUM("pendulum"), HALF_DISC("half_disc"), DISC("disc"), BOUNDING("bounding"),
    WAVE("wave"), SPIRAL("spiral"), ROUNDABOUT("roundabout"), TUNNEL("tunnel"),
    ORBIT("orbit"), FLOWER("flower"), STAR("star"), HEART("heart"), INFINITY("infinity"),
    SPOKE("spoke"), FAN("fan"), AURORA_RIBBON("aurora_ribbon"), LISSAJOUS_LOOM("lissajous_loom"),
    TIDAL_INTERFERENCE("tidal_interference"), HELIX_BLOOM("helix_bloom");
    companion object { fun resolve(id: String)=entries.find { it.id==id } ?: PENDULUM }
}

/** Normalized coordinates, positive Y up, shared by native GL and Compose thumbnails.
 * Phase comes from the consumed-sample transport. No integration, randomness or frame clock.
 * Mutable output avoids allocation in the GL frame loop. */
class KineticPoint(var x: Double=0.0,var y: Double=0.0)
object PatternGeometry {
    fun position(p: AnimationPattern,i: Int,count: Int,phase: Double,out: KineticPoint): KineticPoint {
        val u=i.toDouble()/(count-1).coerceAtLeast(1)
        val t=PI*phase; val a=2*PI*u; var x: Double; var y: Double
        when(p) {
            AnimationPattern.PENDULUM -> {
                val angle=-.82*cos(t); val length=.82+.65*u
                x=length*sin(angle)*.78; y=.72-length*cos(angle)
            }
            AnimationPattern.HALF_DISC -> {
                val angle=PI*(.5+.5*sin(t+PI*u)); val radius=.42+.39*u
                x=radius*cos(angle); y=-.36+radius*sin(angle)
            }
            AnimationPattern.DISC -> {
                val r=.76; val q=t+2*PI*i/count
                x=r*cos(q); y=r*sin(q)
            }
            AnimationPattern.BOUNDING -> {
                fun triangle(v: Double)=2/PI*asin(sin(v))
                x=.76*triangle(t+a); y=.68*triangle(t*1.37+a*.43)
            }
            AnimationPattern.WAVE -> { x=-.82+1.64*u; y=.58*sin(t-2*PI*u) }
            AnimationPattern.SPIRAL -> {
                val r=.18+.61*(.5+.5*sin(t*.37+a)); val angle=t*1.2+a*1.8
                x=r*cos(angle); y=r*sin(angle)
            }
            AnimationPattern.ROUNDABOUT -> {
                val r=.33+.2*(i%3); val angle=t*(if(i%2==0) 1.0 else -.7)+a
                x=r*cos(angle); y=r*sin(angle)
            }
            AnimationPattern.TUNNEL -> {
                val depth=.5+.5*sin(t*.55+a); val r=.14+.64*depth
                x=r*cos(a+t*.23); y=r*sin(a+t*.23)*.73+.12*(1-depth)
            }
            AnimationPattern.ORBIT -> {
                x=.19*cos(a)+(.35+.25*u)*cos(t+a)
                y=.15*sin(a)+(.22+.25*(1-u))*sin(t+a)
            }
            AnimationPattern.FLOWER -> {
                val angle=t*.5+a; val r=.53+.26*cos(5*angle)
                x=r*cos(angle); y=r*sin(angle)
            }
            AnimationPattern.STAR -> {
                val angle=t*.45+a; val r=.36+.44*(1-abs(sin(2.5*angle)))
                x=r*cos(angle); y=r*sin(angle)
            }
            AnimationPattern.HEART -> {
                val q=t*.5+a
                x=.047*16*sin(q).pow(3)
                y=.047*(13*cos(q)-5*cos(2*q)-2*cos(3*q)-cos(4*q))+.06
            }
            AnimationPattern.INFINITY -> {
                val q=t*.6+a; val d=1+cos(q).pow(2)
                x=.8*sin(q)/d; y=.94*sin(q)*cos(q)/d
            }
            AnimationPattern.SPOKE -> {
                val radius=.43+.34*sin(t); x=radius*cos(a); y=radius*sin(a)
            }
            AnimationPattern.FAN -> {
                val side=if(i%2==0) -1.0 else 1.0; val angle=.7*sin(t+a*.2)
                x=side*.39+(.4+.28*u)*sin(angle)
                y=side*.37-(.4+.28*u)*cos(angle)*side
            }
            AnimationPattern.AURORA_RIBBON -> {
                x=.79*sin(t*.46+a*.65); y=(-.44+.88*u)+.22*sin(t+x*3+u)
            }
            AnimationPattern.LISSAJOUS_LOOM -> {
                x=.75*sin((2+i%2)*t*.31+a); y=.66*sin(3*t*.31+a*.5)
            }
            AnimationPattern.TIDAL_INTERFERENCE -> {
                x=.68*sin(t*.6+a)+.1*sin(3*t+a)
                y=.32*(sin(t+a)+sin(t*1.13-a))
            }
            AnimationPattern.HELIX_BLOOM -> {
                val q=t*.62+a*2; val r=.47+.18*cos(t*.31+a)
                x=r*cos(q); y=.50*sin(a+t*.28)+.24*sin(q)
            }
        }
        out.x=x;out.y=y;return out
    }
    fun hasRod(p: AnimationPattern)=p in listOf(AnimationPattern.PENDULUM,AnimationPattern.FAN,AnimationPattern.SPOKE)
    fun anchor(p: AnimationPattern,i: Int,out: KineticPoint): KineticPoint {
        out.x=if(p==AnimationPattern.FAN) (if(i%2==0) -.39 else .39) else 0.0
        out.y=when(p) { AnimationPattern.PENDULUM -> .72; AnimationPattern.FAN -> if(i%2==0) -.37 else .37; else -> 0.0 }
        return out
    }
}

enum class ColorPalette(val id: String,private val stops: IntArray,val gradient: Boolean=false) {
    HYPER_MAGENTA("hyper_magenta",intArrayOf(0xFF2BB5,0x19F1FF,0x8854FF)),
    LASER_CYAN("laser_cyan",intArrayOf(0x19F1FF,0x298DFF,0x8CFFFF),true),
    ULTRAVIOLET("ultraviolet",intArrayOf(0x8854FF,0xBB6BFF,0xFF2BB5),true),
    GOLD_PULSE("gold_pulse",intArrayOf(0xFFCF58,0xFF944D,0xFFE7A0),true),
    AURORA_GRADIENT("aurora_gradient",intArrayOf(0x19F1FF,0x8854FF,0xFF2BB5),true),
    RAINBOW_SPECTRUM("rainbow_spectrum",intArrayOf(0xFF5F88,0xFFAA58,0xFFE76B,0x78F59E,0x19F1FF,0x758CFF,0xCE79FF)),
    PASTEL_DREAM("pastel_dream",intArrayOf(0xFFC8E8,0xB7F3FF,0xD7C6FF,0xFFF0B8)),
    MONOCHROME_GLOW("monochrome_glow",intArrayOf(0xFFFFFF,0xB9C6D8,0xE3E8F2),true);
    fun rgb(index: Int,count: Int): Int {
        if(!gradient) return stops[Math.floorMod(index,stops.size)]
        val f=index.coerceIn(0,(count-1).coerceAtLeast(0)).toDouble()/(count-1).coerceAtLeast(1)*(stops.size-1)
        val a=f.toInt();val b=min(a+1,stops.lastIndex);val mix=f-a
        fun channel(shift: Int)=(((stops[a] shr shift) and 255)*(1-mix)+((stops[b] shr shift) and 255)*mix).roundToInt()
        return (channel(16) shl 16) or (channel(8) shl 8) or channel(0)
    }
    companion object { fun resolve(id: String)=entries.find { it.id==id } ?: HYPER_MAGENTA }
}

data class Preset(val id: String,val category: String,val composition: Composition)
object TemplateCatalog {
    val entries=listOf(
        Preset("magenta_current","classic",Composition(pattern="pendulum",palette="hyper_magenta",timbre=Timbre.PIANO)),
        Preset("glass_garden","relax",Composition(6,64,24,0,Scale.MAJOR,Timbre.MUSIC_BOX,55,pattern="flower",palette="pastel_dream",register=12,motif=1)),
        Preset("violet_cascade","groove",Composition(10,112,12,2,Scale.NATURAL_MINOR,Timbre.KALIMBA,85,pattern="wave",palette="ultraviolet",motif=2)),
        Preset("cyan_constellation","hypnotic",Composition(12,96,8,7,Scale.MINOR_PENTATONIC,Timbre.WARM_GLASS,75,pattern="orbit",palette="laser_cyan",register=-12,motif=3)),
        Preset("amber_horizon","relax",Composition(5,72,28,5,Scale.MAJOR,Timbre.ELECTRIC_PIANO,65,pattern="half_disc",palette="gold_pulse",motif=4)),
        Preset("silver_dial","classic",Composition(8,88,20,4,Scale.MAJOR,Timbre.CELESTA,60,pattern="disc",palette="monochrome_glow",motif=5)),
        Preset("bouncing_copper","groove",Composition(7,126,18,0,Scale.MINOR_PENTATONIC,Timbre.MARIMBA,65,pattern="bounding",palette="gold_pulse",motif=6)),
        Preset("porcelain_spiral","relax",Composition(6,68,30,9,Scale.NATURAL_MINOR,Timbre.JAL_TARANG,65,pattern="spiral",palette="aurora_gradient",motif=7)),
        Preset("carousel_keys","groove",Composition(9,118,22,5,Scale.MAJOR,Timbre.XYLOPHONE,70,pattern="roundabout",palette="rainbow_spectrum",motif=8)),
        Preset("velvet_passage","hypnotic",Composition(8,80,16,2,Scale.MINOR_PENTATONIC,Timbre.SYNTH,60,pattern="tunnel",palette="ultraviolet",register=-12,motif=9)),
        Preset("stellar_chimes","classic",Composition(5,74,26,7,Scale.MAJOR,Timbre.GLOCKENSPIEL,60,pattern="star",palette="gold_pulse",motif=10)),
        Preset("carmine_strings","relax",Composition(6,62,28,0,Scale.MAJOR,Timbre.HARP,65,pattern="heart",palette="hyper_magenta",motif=11)),
        Preset("endless_breath","relax",Composition(4,58,32,4,Scale.MINOR_PENTATONIC,Timbre.FLUTE,55,pattern="infinity",palette="pastel_dream",motif=12)),
        Preset("radial_resonance","classic",Composition(7,90,24,2,Scale.NATURAL_MINOR,Timbre.TUBULAR_BELLS,65,pattern="spoke",palette="monochrome_glow",register=-12,motif=13)),
        Preset("double_sun","groove",Composition(8,108,14,9,Scale.MINOR_PENTATONIC,Timbre.STEEL_DRUM,75,pattern="fan",palette="rainbow_spectrum",motif=14)),
        Preset("aurora_plucks","relax",Composition(6,76,26,7,Scale.MAJOR,Timbre.GUITAR,65,pattern="aurora_ribbon",palette="aurora_gradient",motif=15)),
        Preset("woven_silk","hypnotic",Composition(9,92,18,0,Scale.MINOR_PENTATONIC,Timbre.KOTO,70,pattern="lissajous_loom",palette="laser_cyan",motif=16)),
        Preset("tidal_raga","hypnotic",Composition(7,86,22,2,Scale.NATURAL_MINOR,Timbre.SITAR,65,pattern="tidal_interference",palette="gold_pulse",motif=17)),
        Preset("helix_pizzicato","groove",Composition(10,104,20,5,Scale.MAJOR,Timbre.PIZZICATO_STRINGS,75,pattern="helix_bloom",palette="aurora_gradient",motif=18))
    )
    // The twentieth melodic demonstration exposes the percussion program without adding a
    // twentieth built-in card: the instrument audition has a tuned Tabla stroke sequence.
}
