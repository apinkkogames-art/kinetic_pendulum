package com.kineticmusic.pendulum.music

/** Editing keeps the v1 wire contract. Integer ticks are exact; no rounding/clipping. */
object ScoreEdits {
    const val GRID = SongArrangement.PPQ / 4
    private val order = compareBy<SongNote> { it.tick }.thenBy { it.layer }.thenBy { it.midi }
    fun rebuild(s: SongArrangement, notes: List<SongNote>): SongArrangement {
        require(notes.size in 8..SongArrangement.MAX_NOTES) { "Keep between 8 and 384 events in the score." }
        require(notes.distinct().size==notes.size) { "An identical event already exists. Choose another beat, pitch or layer." }
        require(s.sections.all { section -> notes.any { it.midi>=0 && it.tick in section.start until section.end } }) {
            "Keep at least one sounding note in every section."
        }
        return SongArrangement(s.songId,s.revision,s.meter,s.sourceRoot,s.sourceScale,s.totalTicks,s.sections,notes.sortedWith(order))
    }
    private fun validate(s: SongArrangement,n: SongNote) {
        require(n.tick % GRID == 0) { "Use the 1/16-note position grid." }
        val section=s.sections.firstOrNull { n.tick in it.start until it.end }
        require(section!=null && n.length>0 && n.tick.toLong()+n.length<=section.end) { "Keep the event within its section." }
        require(n.layer in 0..2 && (n.midi in 24..96 && n.velocity in 1..127 || n.midi == -1 && n.velocity==0)) { "Pitch, layer or velocity is outside its range." }
    }
    fun add(s: SongArrangement,n: SongNote): SongArrangement {
        require(n.length%GRID==0) { "New durations use 1/16-note steps." }
        validate(s,n);return rebuild(s,s.notes+n)
    }
    fun replace(s: SongArrangement,old: SongNote,next: SongNote): SongArrangement {
        require(old in s.notes)
        require((next.length-old.length)%GRID==0) { "Change duration in 1/16-note steps; original articulation is preserved." }
        validate(s,next);return rebuild(s,s.notes-old+next)
    }
    fun delete(s: SongArrangement,events: List<SongNote>): SongArrangement {
        require(events.isNotEmpty() && s.notes.containsAll(events))
        return rebuild(s,s.notes-events.toSet())
    }
    /** Range contains events by onset; copied durations must fit the destination. */
    fun copy(s: SongArrangement,start: Int,end: Int): ScorePhrase {
        require(start>=0 && end>start && end<=s.totalTicks && start%GRID==0 && end%GRID==0)
        val events=s.notes.filter { it.tick in start until end }
        require(events.isNotEmpty()) { "Select a range containing notes." }
        require(events.all { it.tick.toLong()+it.length<=end }) { "Expand the range to include complete notes." }
        return ScorePhrase(end-start,events.map { it.copy(tick=it.tick-start) })
    }
    fun paste(s: SongArrangement,p: ScorePhrase,at: Int,replaceRange: Boolean=false): SongArrangement {
        require(at%GRID==0 && at>=0)
        val section=s.sections.firstOrNull { at in it.start until it.end }
        require(section!=null && at.toLong()+p.span<=section.end) { "The phrase must fit inside the destination section." }
        val incoming=p.notes.map { it.copy(tick=it.tick+at) };incoming.forEach { validate(s,it) }
        val existing=if(replaceRange) s.notes.filterNot { it.tick in at until at+p.span } else s.notes
        require(incoming.none { it in existing }) { "Identical events already exist. Choose Replace range explicitly." }
        return rebuild(s,existing+incoming)
    }
    fun transpose(s: SongArrangement,events: List<SongNote>,semitones: Int): SongArrangement {
        require(events.isNotEmpty() && s.notes.containsAll(events))
        val moved=events.map { if(it.midi<0) it else it.copy(midi=it.midi+semitones) }
        moved.forEach { validate(s,it) };return rebuild(s,s.notes-events.toSet()+moved)
    }
    fun blank(): SongArrangement {
        val bar=4*SongArrangement.PPQ
        return SongArrangement("my_arrangement",1,4,0,Scale.MAJOR,bar*4,
            listOf("intro","main","variation","outro").mapIndexed { i,name -> SongSection(name,i*bar,(i+1)*bar) },
            (0..7).map { i -> SongNote(i*SongArrangement.PPQ*2,SongArrangement.PPQ,60+(i%4)*2) })
    }
}

class ScorePhrase(val span: Int,notes: List<SongNote>) {
    val notes: List<SongNote> = java.util.Collections.unmodifiableList(notes.toList())
    init { require(span>0 && this.notes.isNotEmpty() && this.notes.all { it.tick>=0 && it.tick.toLong()+it.length<=span }) }
}

/** 64 exact snapshots, independent per open session; failed/no-op edits never enter history. */
class ScoreHistory(initial: SongArrangement) {
    var current=initial; private set
    private val past=ArrayDeque<SongArrangement>()
    private val future=ArrayDeque<SongArrangement>()
    val canUndo get()=past.isNotEmpty()
    val canRedo get()=future.isNotEmpty()
    val undoCount get()=past.size
    fun edit(operation: (SongArrangement)->SongArrangement): Boolean {
        val next=operation(current)
        if(next==current) return false
        past.addLast(current);if(past.size>64) past.removeFirst()
        current=next;future.clear();return true
    }
    fun undo(): Boolean {
        if(!canUndo) return false
        future.addLast(current);current=past.removeLast();return true
    }
    fun redo(): Boolean {
        if(!canRedo) return false
        past.addLast(current);current=future.removeLast();return true
    }
}
