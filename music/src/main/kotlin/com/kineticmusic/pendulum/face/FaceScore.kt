package com.kineticmusic.pendulum.face

import com.kineticmusic.pendulum.music.Timbre
import java.security.MessageDigest
import java.util.Collections

enum class FacePart { INTRO, MAIN_A, VARIATION_B, OUTRO }
data class FaceNote(val tick: Int,val length: Int,val midi: Int,val stem: Int,val velocity: Int=85,
                    val density: Int=0,val liftOnly: Boolean=false,val percussion: Boolean=false)
class FacePhrase(val part: FacePart,notes: List<FaceNote>,val ticks: Int) {
    val notes: List<FaceNote> = Collections.unmodifiableList(notes.sortedWith(compareBy<FaceNote> { it.tick }.thenBy { it.stem }.thenBy { it.midi }))
    init { require(ticks>0 && this.notes.size in 8..2048);require(this.notes.all { it.tick>=0 && it.length>0 && it.tick+it.length<=ticks && it.midi in -1..108 && it.stem in 0..2 && it.density in 0..2 }) }
}
class FacePreset(val id: String,val name: String,val genre: String,val bpm: Int,val meter: Int,val root: Int,
                 programs: List<Timbre>,val groove: String,val progression: String,
                 branches: List<List<FacePhrase>>,fill: List<FaceNote>) {
    val programs=Collections.unmodifiableList(programs.toList())
    val branches: List<List<FacePhrase>> = Collections.unmodifiableList(branches.map { Collections.unmodifiableList(it.toList()) })
    val fill: List<FaceNote> = Collections.unmodifiableList(fill.toList())
    init {
        require(id.matches(Regex("[a-z][a-z0-9_]{1,39}")) && bpm in 30..180 && meter in 3..4 && root in 0..11)
        require(programs.size==3 && this.branches.size==3 && this.branches.all { it.map { p->p.part }==FacePart.entries })
        require(this.branches.flatten().all { it.ticks==meter*480*4 && (0..2).all { stem->it.notes.any { n->n.stem==stem && n.midi>=0 && !n.liftOnly } } })
        require(fill.isNotEmpty() && fill.all { it.tick+it.length<=meter*480 })
    }
    fun fingerprint(melody: Boolean=false): String {
        val notes=branches[1].flatMapIndexed { s,p->p.notes.filter { !melody || it.stem==0 }.map { n->n.copy(tick=n.tick+s*p.ticks) } }
        val base=notes.first { it.midi>=0 }.midi
        return digest(notes.joinToString(";") { "${it.tick},${it.length},${if(it.midi<0) -999 else it.midi-base},${it.stem},${it.velocity},${it.density},${it.liftOnly},${it.percussion}" })
    }
    companion object { const val REVISION=1;fun digest(s: String)=MessageDigest.getInstance("SHA-256").digest(s.toByteArray()).joinToString("") { "%02x".format(it) } }
}

/** Separate versioned snapshot. Legacy Composition/Room and its PCM recipes stay untouched.
 * Catalog revision 1 is frozen in source; unknown versions fail without deleting the stored copy. */
data class FaceMix(val factoryId: String="violet_dreams",val name: String="",val bpm: Int=FacePresetScoreCatalog.find(factoryId).bpm,
                   val transpose: Int=0,val register: Int=0,val volume: Int=80,
                   val programs: List<Timbre> = FacePresetScoreCatalog.find(factoryId).programs,
                   val gains: List<Int> = listOf(90,65,75),val muted: List<Boolean> = listOf(false,false,false),
                   val maxEnergy: Int=100,val sensitivity: Int=1,val gestures: Int=15,val variation: Int=100,
                   val schema: Int=1,val revision: Int=1) {
    init {
        require(schema==1 && revision==1 && name.length<=60 && bpm in 30..180 && transpose in -11..11 && register in -12..12 && register%12==0)
        require(volume in 0..100 && programs.size==3 && programs.all { it in Timbre.programs } && gains.size==3 && gains.all { it in 0..100 } && muted.size==3)
        require(maxEnergy in 0..100 && sensitivity in 0..2 && gestures in 0..15 && variation in 0..100)
        FacePresetScoreCatalog.find(factoryId)
    }
    fun frozen()=copy(programs=Collections.unmodifiableList(programs.toList()),gains=Collections.unmodifiableList(gains.toList()),muted=Collections.unmodifiableList(muted.toList()))
}

/** Authoring DSL: each literal melody bar sums to the meter; units are sixteenth notes.
 * Chord banks are complete A/base/B voicings, not pose-to-MIDI triggers. */
internal fun authored(id: String,name: String,genre: String,bpm: Int,meter: Int,root: Int,programs: List<Timbre>,
                      groove: String,progression: String,chords: String,melodies: List<String>,
                      harmony: List<Int>,bass: List<Int>,fillPitches: List<Int>,dance: Boolean=false): FacePreset {
    val bank=chords.split('|').map { bar->bar.trim().split(' ').map(String::toInt) }
    require(bank.size==4 && melodies.size==4)
    val ticks=meter*480*4
    val branches=(0..2).map { branch->FacePart.entries.mapIndexed { section,part->
        val out=ArrayList<FaceNote>()
        val bars=melodies[section].split('|');require(bars.size==4)
        for(bar in 0..3) {
            var slot=0
            for(token in bars[bar].trim().split(' ').filter(String::isNotBlank)) {
                val f=token.split(':');val pitch=if(f[0]=="r") -1 else f[0].toInt();val length=f[1].toInt()*120
                out+=FaceNote(bar*meter*480+slot,length,pitch,0,if(section==0) 72 else if(section==3) 65 else 92)
                slot+=length
            }
            require(slot==meter*480) { "$id $part bar $bar: $slot" }
            // Intro is spacious, variation interlocks, outro resolves with long voicings.
            val order=when(section) { 0->listOf(0,0,1,3);2->listOf(2,1,0,3);3->listOf(1,3,0,0);else->listOf(0,1,2,3) }
            val chord=bank[order[bar]]
            val voiced=when(branch) { 0->chord.drop(1)+listOf(chord[0]+12);2->listOf(chord.last()-12)+chord.dropLast(1);else->chord }
            val positions=if(section==3) listOf(0) else harmony
            for((k,pos) in positions.withIndex()) {
                val t=bar*meter*480+pos*120
                val duration=minOf(if(section==3) meter*480 else if(section==0) 720 else 360,meter*480-pos*120)
                val pitches=if(section==0 || id in listOf("violet_dreams","zen_orbit","lofi_drizzle","velvet_heart")) listOf(voiced[k%voiced.size]) else voiced
                for(pitch in pitches) out+=FaceNote(t,duration,pitch,1,if(section==3) 52 else 68)
                if(section!=3) out+=FaceNote(t,minOf(200,meter*480-pos*120),voiced[(k+1)%voiced.size]+12,1,54,1)
            }
            // Authored bass roots follow the complete harmonic branch, with octave-safe groove.
            val bp=if(section in listOf(0,3)) listOf(0,meter*2) else bass
            for((k,pos) in bp.withIndex()) out+=FaceNote(bar*meter*480+pos*120,
                minOf(if(section in listOf(0,3)) 660 else 240,meter*480-pos*120),
                (if(k%3==2) voiced[1] else voiced[0])-24,2,if(section==0) 58 else 85)
            out+=FaceNote(bar*meter*480+meter*480-120,120,-1,2,0)
            if(section!=3) {
                out+=FaceNote(bar*meter*480+240,360,chord[1]+12,1,58,0,true)
                out+=FaceNote(bar*meter*480+meter*480-480,360,chord.last()+12,0,62,1,true)
            }
            if(dance && section!=3) for(beat in 0 until meter) {
                out+=FaceNote(bar*meter*480+beat*480,160,36,2,100,0,false,true)
                out+=FaceNote(bar*meter*480+beat*480+240,100,76,2,48,1,false,true)
                if(section==2) out+=FaceNote(bar*meter*480+beat*480+360,80,83,2,42,2,false,true)
            }
        }
        FacePhrase(part,out,ticks)
    } }
    val fill=fillPitches.mapIndexed { i,p->FaceNote(i*meter*480/fillPitches.size,maxOf(60,meter*480/fillPitches.size-30),p,if(dance) 2 else 0,100,percussion=dance && i%2==0) }
    return FacePreset(id,name,genre,bpm,meter,root,programs,groove,progression,branches,fill)
}
