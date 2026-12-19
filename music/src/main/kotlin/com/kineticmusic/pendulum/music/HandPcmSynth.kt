package com.kineticmusic.pendulum.music

import com.kineticmusic.pendulum.hand.*
import kotlin.math.*

/** Sample-aligned gesture triad + optional original accompaniment, with preallocated voice groups. */
class HandPcmSynth {
    companion object {
        private val attackRamp=DoubleArray(385) { .5-.5*cos(PI*it/384) }
        private val releaseRamp=DoubleArray(2161) { .5+.5*cos(PI*it/2160) }
    }
    private val bank=InstrumentBank.at(HandTimebase.RATE)
    init { bank.prepareHeld() }
    private val starts=LongArray(24) { -1 };private val releases=LongArray(24) { Long.MAX_VALUE }
    private val ages=LongArray(24);private val gates=LongArray(24) { Long.MAX_VALUE }
    private val frequencies=DoubleArray(24);private val patches=IntArray(24)
    private var volume=0.0;private var volumeTarget=0.0;private var brightness=.65;private var brightnessTarget=.65
    private var low=0.0
    private var backingLow=0.0;private var backingVolume=0.0;private var backingVolumeTarget=0.0
    private var backingBrightness=.35;private var backingBrightnessTarget=.35
    private var backingSettings=AccompanimentSettings()
    private val backingMidi=IntArray(3)
    private var backingPatch=0;private var patternActive=false;private var patternAnchor=0L
    private var nextStep=Long.MAX_VALUE;private var stepIndex=0L
    var accompanimentAttacks=0;private set
    var lastAccompanimentFrame=-1L;private set
    val accompanimentNotes get()=backingMidi.toList()
    val accompanimentVoices get()=(12..23).count { starts[it]>=0 }
    var attacks=0;private set
    var lateCommands=0;private set
    val voices get()=starts.count { it>=0 }
    private fun releaseGroup(frame: Long,from: Int=0,to: Int=23) {
        for(i in from..to) if(starts[i]>=0 && releases[i]==Long.MAX_VALUE) releases[i]=frame
    }
    private fun note(group: Int,midi: Int,patch: Int,frame: Long,age: Long=0,gate: Long=Long.MAX_VALUE) {
        val from=group*12;val to=from+11
        var slot=-1
        for(i in from..to) if(starts[i]<0) { slot=i;break }
        if(slot<0) { slot=from;for(i in from..to) if(starts[i]<starts[slot]) slot=i }
        starts[slot]=frame;ages[slot]=age;releases[slot]=Long.MAX_VALUE;gates[slot]=gate;patches[slot]=patch
        frequencies[slot]=440.0*2.0.pow((midi-69)/12.0)
    }
    private fun stepFrame(index: Long): Long {
        val denominator=backingSettings.bpm.toLong()*(if(backingSettings.style==AccompanimentStyle.ARPEGGIO) 2 else 1)
        return (index*HandTimebase.RATE*60+denominator-1)/denominator
    }
    private fun backingStep(frame: Long,index: Long) {
        releaseGroup(frame,12,23)
        val origin=patternAnchor+stepFrame(index)
        val end=if(backingSettings.style==AccompanimentStyle.PAD) Long.MAX_VALUE else origin+(stepFrame(index+1)-stepFrame(index))*3/4
        if(frame>=end) return
        val age=(frame-origin).coerceAtLeast(0)
        if(backingSettings.style==AccompanimentStyle.ARPEGGIO) {
            val n=when((index%4).toInt()) { 0->0;1,3->1;else->2 }
            note(1,backingMidi[n],backingPatch,frame,age,end)
        } else for(midi in backingMidi) note(1,midi,backingPatch,frame,age,end)
        accompanimentAttacks++;lastAccompanimentFrame=frame
    }
    fun apply(command: MusicCommand,frame: Long,scheduledFrame: Long=HandTimebase.frame(command.timeUs)) {
        if(frame>scheduledFrame) lateCommands++
        volumeTarget=command.settings.volume/100.0*command.expression.volume
        brightnessTarget=command.expression.brightness.toDouble()
        val a=command.settings.accompaniment
        if(!backingSettings.samePattern(a)) { patternActive=false;nextStep=Long.MAX_VALUE;releaseGroup(frame,12,23) }
        backingSettings=a;backingVolumeTarget=if(a.enabled) a.volume/100.0 else 0.0
        backingBrightnessTarget=a.brightness.toDouble()
        if(command.kind==CommandKind.CHORD || command.kind==CommandKind.RELEASE || command.kind==CommandKind.STOP) {
            releaseGroup(frame);patternActive=false;nextStep=Long.MAX_VALUE
        }
        if(command.kind==CommandKind.STOP) volumeTarget=0.0
        if(command.kind==CommandKind.CHORD) {
            val chord=checkNotNull(command.chord)
            val patch=bank.patches.indexOfFirst { it.timbre==command.settings.program.canonical }
            val age=HandTimebase.frame(command.carriedAgeUs)
            repeat(3) { n ->
                val midi=when(n) { 0->chord.a;1->chord.b;else->chord.c }
                note(0,midi,patch,frame,age)
                backingMidi[n]=midi+a.octave
            }
            if(a.enabled) {
                backingPatch=bank.patches.indexOfFirst { it.timbre==a.program.canonical }
                patternAnchor=frame-age;patternActive=true
                val denominator=a.bpm.toLong()*(if(a.style==AccompanimentStyle.ARPEGGIO) 2 else 1)
                stepIndex=if(a.style==AccompanimentStyle.PAD) 0 else age*denominator/(HandTimebase.RATE*60)
                backingStep(frame,stepIndex)
                nextStep=if(a.style==AccompanimentStyle.PAD) Long.MAX_VALUE else patternAnchor+stepFrame(++stepIndex)
            }
            attacks++
        }
    }
    /** No per-sample objects, transcendental filter coefficient or synchronization. */
    fun sample(frame: Long): Float {
        if(patternActive && frame>=nextStep) {
            backingStep(frame,stepIndex)
            nextStep=patternAnchor+stepFrame(++stepIndex)
        }
        var mixed=0.0;var backingMixed=0.0
        for(i in starts.indices) {
            if(starts[i]<0 || frame<starts[i]) continue
            if(frame>=gates[i] && releases[i]==Long.MAX_VALUE) releases[i]=gates[i]
            val releaseAge=if(releases[i]==Long.MAX_VALUE) 0 else (frame-releases[i]).coerceIn(0,2160).toInt()
            val release=if(releaseAge==2160) 0.0 else releaseRamp[releaseAge]
            if(release==0.0) { starts[i]=-1;continue }
            // Hand-only 8 ms eased attack suppresses sub-ms patch transients, preserving canonical PCM.
            val age=frame-starts[i]+ages[i]
            val attack=attackRamp[age.coerceIn(0,384).toInt()]
            val value=bank.heldTone(patches[i],age,frequencies[i])*.19*release*attack
            if(i<12) mixed+=value else backingMixed+=value
        }
        volume+=(volumeTarget-volume).coerceIn(-1.0/576,1.0/576)
        brightness+=(brightnessTarget-brightness).coerceIn(-1.0/1536,1.0/1536)
        // Stable one-pole low-pass: ~100 Hz at 0 to ~10kHz at 1; coefficient ramp per sample.
        val coefficient=.013+.72*brightness*brightness
        low+=coefficient*(mixed-low)
        backingVolume+=(backingVolumeTarget-backingVolume).coerceIn(-1.0/576,1.0/576)
        backingBrightness+=(backingBrightnessTarget-backingBrightness).coerceIn(-1.0/1536,1.0/1536)
        backingLow+=(.013+.72*backingBrightness*backingBrightness)*(backingMixed-backingLow)
        return OutputGain.sample(low*volume+backingLow*volume*backingVolume)
    }
}

/** Immutable bounded schedule, one deterministic synth shared by live and recorded output. */
class HandPcmRenderer(commands: List<MusicCommand>) {
    private val events=commands.toList()
    val synth=HandPcmSynth()
    private var next=0;private var cursor=0L
    init { require(events.size<=18_000 && events.zipWithNext().all { (a,b)->a.timeUs<=b.timeUs }) }
    fun render(output: FloatArray) {
        for(i in output.indices) {
            while(next<events.size && HandTimebase.frame(events[next].timeUs)<=cursor) synth.apply(events[next++],cursor)
            output[i]=synth.sample(cursor++)
        }
    }
}
