package com.kineticmusic.pendulum.music

import org.junit.Assert.*
import org.junit.Test
import java.io.ByteArrayOutputStream

class ScoreEditorTest {
    @Test fun sixtyFourChangesUndoRedoAreExactAndBranchesClearRedo() {
        val h=ScoreHistory(ScoreEdits.blank());val states=mutableListOf(h.current)
        repeat(40) { i -> h.edit { s -> val n=s.notes.first();ScoreEdits.replace(s,n,n.copy(velocity=70+i)) };states+=h.current }
        assertEquals(40,h.undoCount)
        for(i in 39 downTo 0) { assertTrue(h.undo());assertEquals(states[i],h.current) }
        assertFalse(h.undo())
        for(i in 1..40) { assertTrue(h.redo());assertEquals(states[i],h.current) }
        assertFalse(h.redo());h.undo()
        h.edit { ScoreEdits.transpose(it,listOf(it.notes.first()),1) };assertFalse(h.canRedo)
    }
    @Test fun failedEditsAreAtomicAndDoNotConsumeHistory() {
        val h=ScoreHistory(ScoreEdits.blank());val initial=h.current
        val invalid=listOf(SongNote(-120,120,60),SongNote(1,120,60),SongNote(0,0,60),SongNote(0,-120,60),
            SongNote(1800,240,60),SongNote(0,120,97),SongNote(0,120,60,128),SongNote(0,120,-1,88))
        for(n in invalid) { assertTrue(runCatching { h.edit { ScoreEdits.add(it,n) } }.isFailure);assertEquals(initial,h.current) }
        assertFalse(h.canUndo);assertTrue(runCatching { ScoreEdits.delete(initial,initial.notes) }.isFailure)
        assertTrue(runCatching { ScoreEdits.add(initial,initial.notes.first()) }.isFailure)
    }
    @Test fun noteRestPositionDurationVelocityAndLayerRoundTrip() {
        val h=ScoreHistory(ScoreEdits.blank())
        val n=SongNote(120,240,73,43,2);h.edit { ScoreEdits.add(it,n) }
        h.edit { ScoreEdits.replace(it,n,n.copy(tick=240,length=480,midi=72,velocity=104,layer=1)) }
        val rest=SongNote(840,120,-1,0);h.edit { ScoreEdits.add(it,rest) }
        assertEquals(h.current,SongScoreCodec.decode(SongScoreCodec.encode(h.current)))
        h.edit { ScoreEdits.delete(it,listOf(rest)) };h.undo();assertTrue(rest in h.current.notes)
    }
    @Test fun pasteReplaceAndCrossSectionOperationsParticipateInHistory() {
        val h=ScoreHistory(ScoreEdits.blank());val original=h.current
        val phrase=ScoreEdits.copy(original,0,1920)
        assertTrue(runCatching { ScoreEdits.paste(original,phrase,0) }.isFailure)
        h.edit { ScoreEdits.paste(it,phrase,1920,true) };val pasted=h.current
        h.undo();assertEquals(original,h.current);h.redo();assertEquals(pasted,h.current)
        h.edit { ScoreEdits.transpose(it,it.notes.filter { n -> n.tick in 1920 until 3840 },2) }
        assertTrue(runCatching { ScoreEdits.paste(h.current,phrase,1800) }.isFailure)
        h.undo();assertEquals(pasted,h.current)
    }
    @Test fun editedPcmChangesAndBlocksVideoAndWavShareExactSchedule() {
        val source=SongCatalog.entries.first().defaults;val original=source.arrangement!!
        val edited=ScoreEdits.transpose(original,original.notes.filter { it.midi>=0 },1)
        val c=source.copy(arrangement=edited)
        fun render(c: Composition,block: Int): ByteArray {
            val out=ByteArrayOutputStream();OfflinePcmRenderer(block).render(c,15,RenderCancellation(),sink={ b,n -> out.write(b,0,n) });return out.toByteArray()
        }
        val pcm=render(c,512)
        assertFalse(pcm.contentEquals(render(source,512)))
        assertArrayEquals(pcm,render(c,4096))
        val events=PhaseSnapshot(c).events(0,15_000_000_000)
        assertEquals(events,SongTimeline.events(c,0,15_000_000_000))
        assertEquals(original,SongCatalog.entries.first().score)
        assertEquals(c,StoredComposition.decode(StoredComposition.encode(c)))
    }
    @Test fun historyCapacityAndNewSessionBoundaries() {
        val h=ScoreHistory(ScoreEdits.blank())
        repeat(80) { i -> h.edit { s -> val n=s.notes.first();ScoreEdits.replace(s,n,n.copy(velocity=40+i)) } }
        assertEquals(64,h.undoCount)
        val restored=ScoreHistory(SongScoreCodec.decode(SongScoreCodec.encode(h.current)))
        assertFalse(restored.canUndo);assertFalse(restored.canRedo);assertEquals(h.current,restored.current)
    }
}
