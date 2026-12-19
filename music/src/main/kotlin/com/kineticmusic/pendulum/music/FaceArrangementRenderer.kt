package com.kineticmusic.pendulum.music

import com.kineticmusic.pendulum.face.*
import kotlin.math.*

object FaceTime {
    const val RATE=48000
    fun frame(us: Long)=(us*48+999)/1000
    fun us(frame: Long)=frame*1000/48
}

/** Fixed 40-voice pool; precomputed score/patches/frequencies, allocation-free sample path.
 * One deterministic scheduler for AudioTrack, WAV and CameraX AAC. No face-frame triggers. */
class FaceArrangementRenderer(value: FaceMix,commands: List<FaceMusicCommand> = emptyList()) {
    val mix=value.frozen()
    val preset=FacePresetScoreCatalog.find(mix.factoryId)
    private val bank=InstrumentBank.at(48000)
    private val events=commands.toList()
    private var commandIndex=0
    private val patches=IntArray(3) { s->bank.patches.indexOfFirst { it.timbre==mix.programs[s] } }
    private val percussionPatch=bank.patches.indexOfFirst { it.timbre==Timbre.TABLA }
    private val frequencies=DoubleArray(128) { 440.0*2.0.pow((it-69)/12.0) }
    private val start=LongArray(40) { -1 };private val gate=LongArray(40)
    private val patch=IntArray(40);private val frequency=DoubleArray(40);private val gain=DoubleArray(40)
    private val sectionTicks=preset.meter*480*4L
    private val barTicks=preset.meter*480L
    private var anchor=-1L;private var part=0;private var phraseStart=0L;private var nextNote=0
    private var branch=1;private var desiredBranch=1;private var branchAt=Long.MAX_VALUE
    private var energy=0.0;private var energyTarget=0.0;private var lift=0.0;private var liftTarget=0.0
    private var master=mix.volume/100.0;private var masterTarget=master
    private var releasing=false;private var stopAt=Long.MAX_VALUE
    private var filter=0.0;private var frameCursor=0L
    private var fillAt=Long.MAX_VALUE;private var fillIndex=0
    // Face-only mastering; Composer / Hand PCM and phone media volume are untouched.
    private val presetGain=when(preset.id) {
        "violet_dreams"->2.6;"neon_dj_club"->1.9;"sunshine_parade"->1.9;"blue_rain"->3.2
        "midnight_groove"->1.7;"cosmic_rise"->3.0;"lofi_drizzle"->3.5;"pixel_sprint"->1.85
        "velvet_heart"->1.9;else->3.0
    }
    var preGuardPeak=0.0;private set
    var guardSamples=0L;private set
    var attacks=0L;private set
    var fills=0L;private set
    var lateCommands=0L;private set
    var branchChanges=0L;private set
    val playing get()=anchor>=0 && !releasing
    val section get()=FacePart.entries[part]
    val harmonyBranch get()=branch-1
    init { require(events.size<=18000 && events.zipWithNext().all { (a,b)->a.timeUs<=b.timeUs }) }
    private fun tickFrame(tick: Long): Long=anchor+(tick*48000*60+mix.bpm*480-1)/(mix.bpm*480)
    private fun tickAt(frame: Long)=(frame-anchor)*mix.bpm*480/(48000*60)
    private fun nextBar(frame: Long): Long {
        val tick=tickAt(frame).coerceAtLeast(0)
        return tickFrame((tick/barTicks+1)*barTicks)
    }
    fun apply(c: FaceMusicCommand,frame: Long=FaceTime.frame(c.timeUs)) {
        val scheduled=FaceTime.frame(c.timeUs)
        if(frame>scheduled) lateCommands++
        when(c.kind) {
            FaceCommandKind.MUSIC_START->{
                // START always begins Intro; macros never reset the arrangement anchor.
                start.fill(-1);anchor=scheduled;part=0;phraseStart=0;nextNote=0;branch=1;desiredBranch=1
                branchAt=Long.MAX_VALUE;fillAt=Long.MAX_VALUE;releasing=false;stopAt=Long.MAX_VALUE
                energy=0.0;energyTarget=0.0;lift=0.0;liftTarget=0.0;filter=0.0
            }
            FaceCommandKind.MUSIC_STOP->{ if(anchor>=0) { releasing=true;stopAt=frame;for(i in gate.indices) if(start[i]>=0) gate[i]=minOf(gate[i],frame) } }
            FaceCommandKind.BRANCH_SET->{if(playing) { desiredBranch=c.value.toInt()+1;branchAt=nextBar(scheduled) } }
            FaceCommandKind.REGISTER_LIFT->{if(playing) liftTarget=c.value.toDouble() }
            FaceCommandKind.ENERGY_CHANGE->{if(playing) energyTarget=c.value*mix.maxEnergy/100.0 }
            FaceCommandKind.FILL_REQUEST->{if(playing && fillAt==Long.MAX_VALUE) { fillAt=nextBar(scheduled);fillIndex=0 } }
            FaceCommandKind.VOLUME->masterTarget=c.value.toDouble()
        }
    }
    private fun note(n: FaceNote,whenFrame: Long) {
        if(n.midi<0 || mix.muted[n.stem] || n.liftOnly && lift<.35 || n.density>0 && energy<if(n.density==1) .35 else .72) return
        var slot=-1
        for(i in start.indices) if(start[i]<0) { slot=i;break }
        if(slot<0) { slot=0;for(i in start.indices) if(start[i]<start[slot]) slot=i }
        val pitch=(n.midi+mix.transpose+if(n.stem==0) mix.register else 0).coerceIn(24,108)
        start[slot]=whenFrame;gate[slot]=whenFrame+(n.length*48000L*60+mix.bpm*480-1)/(mix.bpm*480)
        patch[slot]=if(n.percussion) percussionPatch else patches[n.stem]
        frequency[slot]=frequencies[if(n.percussion) n.midi else pitch]
        val base=when(preset.id) { "zen_orbit"->.065;"lofi_drizzle"->.085;"blue_rain"->.10;else->.12 }
        gain[slot]=base*n.velocity/127.0*mix.gains[n.stem]/100.0*(if(n.liftOnly) mix.variation/100.0 else 1.0)
        attacks++
    }
    fun sample(frame: Long): Float {
        while(commandIndex<events.size && FaceTime.frame(events[commandIndex].timeUs)<=frame) apply(events[commandIndex++],frame)
        master+=(masterTarget-master).coerceIn(-1.0/960,1.0/960)
        energy+=(energyTarget-energy).coerceIn(-1.0/9600,1.0/9600)
        lift+=(liftTarget-lift).coerceIn(-1.0/9600,1.0/9600)
        if(anchor<0) return 0f
        if(!releasing) {
            if(frame>=branchAt) { branch=desiredBranch;branchAt=Long.MAX_VALUE;branchChanges++ }
            while(frame>=tickFrame(phraseStart+sectionTicks)) {
                phraseStart+=sectionTicks;part=if(part==0 || part==2) 1 else 2;nextNote=0
            }
            val notes=preset.branches[branch][part].notes
            while(nextNote<notes.size && tickFrame(phraseStart+notes[nextNote].tick)<=frame) {
                val n=notes[nextNote++];note(n,tickFrame(phraseStart+n.tick))
            }
            if(fillAt!=Long.MAX_VALUE && frame>=fillAt) {
                val fill=preset.fill
                while(fillIndex<fill.size && fillAt+(fill[fillIndex].tick*48000L*60)/(mix.bpm*480)<=frame) {
                    val n=fill[fillIndex++];note(n,fillAt+n.tick*48000L*60/(mix.bpm*480))
                }
                if(fillIndex==fill.size) { fills++;fillAt=Long.MAX_VALUE }
            }
        }
        if(releasing && frame-stopAt>=4800) {
            start.fill(-1);anchor=-1;filter=0.0;return 0f
        }
        var sum=0.0
        for(i in start.indices) {
            if(start[i]<0) continue
            val age=frame-start[i]
            val release=1-(frame-gate[i]).coerceAtLeast(0)/3840.0
            if(age>=192000 || release<=0) { start[i]=-1;continue }
            if(age<0) continue
            val attack=minOf(1.0,age/384.0)
            sum+=bank.tone(patch[i],age.toInt(),frequency[i])*gain[i]*release.coerceAtMost(1.0)*attack
        }
        val bright=.16+.45*energy
        filter+=bright*(sum-filter)
        val fade=if(releasing) (1-(frame-stopAt)/4800.0).coerceIn(0.0,1.0) else 1.0
        // Owner listening UAT: make mouth energy clearly contrast with the base mix.
        // Keep the maximum at 1.08, preserving the validated dense-output ceiling.
        val mastered=filter*master*(.50+.58*energy)*fade*presetGain
        preGuardPeak=maxOf(preGuardPeak,abs(mastered*.8));if(abs(mastered)>1) guardSamples++
        return OutputGain.sample(mastered)
    }
    fun render(out: FloatArray) { for(i in out.indices) out[i]=sample(frameCursor++) }
    /** Render and discard through the exact same state to preserve phase/tails at record start. */
    fun skipTo(frame: Long) { require(frame>=frameCursor);while(frameCursor<frame) sample(frameCursor++) }
}
