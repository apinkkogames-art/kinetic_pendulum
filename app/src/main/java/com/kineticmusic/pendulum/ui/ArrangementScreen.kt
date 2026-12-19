package com.kineticmusic.pendulum.ui

import androidx.compose.foundation.*
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.nativeCanvas
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.input.key.*
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.*
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.*
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.kineticmusic.pendulum.R
import com.kineticmusic.pendulum.music.*
import java.util.Locale

private fun beat(tick: Int)=String.format(Locale.getDefault(),"%.2f",tick.toDouble()/SongArrangement.PPQ)
private fun pitch(midi: Int): String = if(midi<0) "—" else
    listOf("C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B")[midi%12]+(midi/12-1)

@Composable internal fun ArrangementScreen(model: PendulumViewModel,s: EditorState,back: ()->Unit,save: ()->Unit) {
    val score=s.composition.arrangement ?: return
    val audio by model.engine.status.collectAsStateWithLifecycle()
    val message by model.scoreMessage.collectAsStateWithLifecycle()
    var sectionIndex by rememberSaveable { mutableIntStateOf(0) }
    var selected by remember { mutableStateOf<SongNote?>(null) }
    var cursor by rememberSaveable { mutableIntStateOf(0) }
    var tab by rememberSaveable { mutableIntStateOf(0) }
    var clipboard by remember { mutableStateOf<ScorePhrase?>(null) }
    var replace by remember { mutableStateOf(false) }
    val section=score.sections[sectionIndex]
    val events=score.notes.filter { it.tick in section.start until section.end }
    val note=selected?.takeIf { it in events }
    val bar=score.meter*SongArrangement.PPQ
    val rangeStart=section.start+((cursor-section.start)/bar)*bar
    val rangeEnd=minOf(rangeStart+bar,section.end)
    fun edit(op: (SongArrangement)->SongArrangement) { model.scoreEdit(op) }
    fun update(next: SongNote) { note?.let { old -> edit { ScoreEdits.replace(it,old,next) };selected=next } }
    Column(Modifier.fillMaxSize().imePadding().onPreviewKeyEvent {
        if(it.type==KeyEventType.KeyDown && it.isCtrlPressed && it.key==Key.Z) {
            if(it.isShiftPressed) model.redoScore() else model.undoScore();true
        } else if(it.type==KeyEventType.KeyDown && it.isCtrlPressed && it.key==Key.Y) { model.redoScore();true } else false
    }) {
        Header(stringResource(R.string.edit_arrangement),back) {
            StudioIconButton(stringResource(R.string.save),"save",save,primary=true)
        }
        Column(Modifier.fillMaxWidth().padding(horizontal=18.dp)) {
            Row(verticalAlignment=Alignment.CenterVertically) {
                Column(Modifier.weight(1f)) {
                    Eyebrow(stringResource(R.string.my_version))
                    Text(s.title.ifBlank { stringResource(R.string.untitled) },fontSize=14.sp,fontWeight=FontWeight.SemiBold)
                }
                Text("${s.composition.bpm} BPM · ${score.meter}/4",color=Secondary,fontSize=12.sp,fontFamily=FontFamily.Monospace)
            }
            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(6.dp)) {
                EditorAction(R.string.editor_undo,model::undoScore,model.canUndoScore,Modifier.weight(1f),"undo")
                EditorAction(R.string.editor_redo,model::redoScore,model.canRedoScore,Modifier.weight(1f),"redo")
                EditorAction(if(audio.playing) R.string.pause else R.string.editor_audition,
                    { if(audio.playing) model.engine.pause() else model.auditionScore() },true,Modifier.weight(1.2f),if(audio.playing) "pause" else "play")
            }
        }
        Column(Modifier.weight(1f).verticalScroll(rememberScrollState()).padding(horizontal=18.dp),verticalArrangement=Arrangement.spacedBy(10.dp)) {
            FlowRow(horizontalArrangement=Arrangement.spacedBy(6.dp)) {
                listOf(R.string.editor_intro,R.string.editor_main,R.string.editor_variation,R.string.editor_outro).forEachIndexed { i,label ->
                    StudioFilterChip(sectionIndex==i,{ sectionIndex=i;cursor=score.sections[i].start;selected=null },
                        label={ Text(stringResource(label),fontSize=12.sp) },modifier=Modifier.heightIn(min=48.dp))
                }
            }
            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween) {
                Text(stringResource(R.string.editor_section_time,beat(section.start),beat(section.end)),color=Secondary,fontSize=12.sp)
                Text(stringResource(R.string.editor_snap),color=Secondary,fontSize=11.sp,fontFamily=FontFamily.Monospace)
            }
            PianoRoll(events,note,section,score.meter,cursor,{ selected=it;cursor=it.tick },{ cursor=it })
            note?.let { n ->
                val layer=s.composition.mixer?.get(n.layer)
                val program=if(s.composition.mixer?.mode==MixerMode.LAYERED) layer!!.program else s.composition.timbre
                Text(stringResource(R.string.mixer_editor_layer,n.layer+1,stringResource(layerRole(n.layer)),
                    stringResource(programName(program))),color=Secondary,fontSize=12.sp)
            }
            Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(6.dp)) {
                events.forEach { n ->
                    StudioFilterChip(note==n,{ selected=n;cursor=n.tick },label={ Column {
                        Text(if(n.midi<0) stringResource(R.string.editor_rest) else pitch(n.midi),fontWeight=FontWeight.Bold)
                        Text(beat(n.tick-section.start),fontSize=10.sp,color=Secondary)
                    } },modifier=Modifier.heightIn(min=52.dp).semantics {
                        contentDescription="${pitch(n.midi)}, ${beat(n.tick-section.start)}, ${beat(n.length)}"
                    })
                }
            }
            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                listOf(R.string.editor_note,R.string.editor_phrase,R.string.editor_section).forEachIndexed { i,label ->
                    StudioFilterChip(tab==i,{ tab=i },label={ Text(stringResource(label)) },modifier=Modifier.weight(1f).heightIn(min=48.dp))
                }
            }
            PremiumPanel(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(12.dp),verticalArrangement=Arrangement.spacedBy(8.dp)) {
                    Stepper(stringResource(R.string.editor_insert),beat(cursor-section.start),
                        { cursor=maxOf(section.start,cursor-ScoreEdits.GRID) },{ cursor=minOf(section.end-ScoreEdits.GRID,cursor+ScoreEdits.GRID) })
                    when(tab) {
                        0 -> {
                            Row(horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                                EditorAction(R.string.editor_add_note,{ val n=SongNote(cursor,ScoreEdits.GRID,72,88,0);edit { ScoreEdits.add(it,n) };selected=n },true,Modifier.weight(1f),"note")
                                EditorAction(R.string.editor_add_rest,{ val n=SongNote(cursor,ScoreEdits.GRID,-1,0,0);edit { ScoreEdits.add(it,n) };selected=n },true,Modifier.weight(1f))
                            }
                            if(note!=null) {
                                Text(stringResource(R.string.editor_selected,pitch(note.midi)),fontSize=16.sp,fontWeight=FontWeight.Bold)
                                if(note.midi>=0) Stepper(stringResource(R.string.editor_pitch),pitch(note.midi),
                                    { update(note.copy(midi=note.midi-1)) },{ update(note.copy(midi=note.midi+1)) })
                                Stepper(stringResource(R.string.editor_position),beat(note.tick-section.start),
                                    { update(note.copy(tick=note.tick-ScoreEdits.GRID)) },{ update(note.copy(tick=note.tick+ScoreEdits.GRID)) })
                                Stepper(stringResource(R.string.editor_length),beat(note.length),
                                    { update(note.copy(length=note.length-ScoreEdits.GRID)) },{ update(note.copy(length=note.length+ScoreEdits.GRID)) })
                                if(note.midi>=0) Stepper(stringResource(R.string.editor_velocity),"${note.velocity}",
                                    { update(note.copy(velocity=note.velocity-1)) },{ update(note.copy(velocity=note.velocity+1)) })
                                Stepper(stringResource(R.string.editor_layer),"${note.layer+1}",
                                    { update(note.copy(layer=note.layer-1)) },{ update(note.copy(layer=note.layer+1)) })
                                EditorAction(R.string.editor_delete,{ edit { ScoreEdits.delete(it,listOf(note)) };selected=null })
                            } else Text(stringResource(R.string.editor_select_hint),color=Secondary,fontSize=13.sp,lineHeight=20.sp)
                        }
                        1 -> {
                            Text(stringResource(R.string.editor_range,beat(rangeStart-section.start),beat(rangeEnd-section.start)),fontWeight=FontWeight.SemiBold)
                            EditorAction(R.string.editor_copy_bar,{
                                runCatching { ScoreEdits.copy(score,rangeStart,rangeEnd) }.onSuccess { clipboard=it;model.scoreMessage.value=null }
                                    .onFailure { model.scoreMessage.value=it.message }
                            },glyph="phrase")
                            EditorAction(R.string.editor_duplicate_bar,{ edit { ScoreEdits.paste(it,ScoreEdits.copy(it,rangeStart,rangeEnd),rangeEnd) } },glyph="duplicate")
                            EditorAction(R.string.editor_clear_bar,{ edit { ScoreEdits.delete(it,it.notes.filter { n -> n.tick in rangeStart until rangeEnd }) } })
                            Row(horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                                EditorAction(R.string.editor_transpose_down,{ edit { ScoreEdits.transpose(it,events.filter { n -> n.tick in rangeStart until rangeEnd },-1) } },true,Modifier.weight(1f))
                                EditorAction(R.string.editor_transpose_up,{ edit { ScoreEdits.transpose(it,events.filter { n -> n.tick in rangeStart until rangeEnd },1) } },true,Modifier.weight(1f))
                            }
                        }
                        else -> {
                            Text(stringResource(R.string.editor_fixed_sections),color=Secondary,fontSize=13.sp,lineHeight=20.sp)
                            EditorAction(R.string.editor_copy_section,{
                                clipboard=ScoreEdits.copy(score,section.start,section.end);model.scoreMessage.value=null
                            },glyph="section")
                            Row(horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                                EditorAction(R.string.editor_transpose_down,{ edit { ScoreEdits.transpose(it,events,-1) } },true,Modifier.weight(1f))
                                EditorAction(R.string.editor_transpose_up,{ edit { ScoreEdits.transpose(it,events,1) } },true,Modifier.weight(1f))
                            }
                        }
                    }
                    if(tab>0) {
                        Text(stringResource(if(clipboard==null) R.string.editor_clipboard_empty else R.string.editor_clipboard_ready),color=Secondary,fontSize=12.sp)
                        EditorAction(R.string.editor_paste,{ clipboard?.let { p -> edit { ScoreEdits.paste(it,p,cursor) } } },clipboard!=null,glyph="duplicate")
                        EditorAction(R.string.editor_replace,{ replace=true },clipboard!=null)
                    }
                }
            }
            message?.let { Text(stringResource(R.string.editor_invalid),color=Danger,fontSize=13.sp,lineHeight=20.sp,modifier=Modifier.semantics { liveRegion=LiveRegionMode.Polite }) }
            Text(stringResource(R.string.editor_footer),color=Secondary,fontSize=11.sp,lineHeight=16.sp)
            Spacer(Modifier.height(18.dp))
        }
    }
    if(replace) PremiumDialog(onDismissRequest={ replace=false },title={ Text(stringResource(R.string.editor_replace)) },
        text={ Text(stringResource(R.string.editor_replace_confirm)) },
        confirmButton={ DialogAction(stringResource(R.string.editor_replace),{ replace=false;clipboard?.let { p -> edit { ScoreEdits.paste(it,p,cursor,true) } } },primary=true) },
        dismissButton={ DialogAction(stringResource(R.string.cancel),{ replace=false }) })
}

@Composable private fun Stepper(label: String,value: String,minus: ()->Unit,plus: ()->Unit) {
    Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(8.dp)) {
        Column(Modifier.weight(1f)) { Text(label,color=Secondary,fontSize=12.sp);Text(value,fontFamily=FontFamily.Monospace,fontSize=14.sp,fontWeight=FontWeight.Medium) }
        StudioOutlineButton(onClick=minus,modifier=Modifier.size(48.dp).semantics { contentDescription="$label −" },contentPadding=PaddingValues(0.dp),shape=RoundedCornerShape(10.dp)) { Text("−",fontSize=18.sp) }
        StudioOutlineButton(onClick=plus,modifier=Modifier.size(48.dp).semantics { contentDescription="$label +" },contentPadding=PaddingValues(0.dp),shape=RoundedCornerShape(10.dp)) { Text("+",fontSize=18.sp) }
    }
}

@Composable internal fun EditorAction(label: Int,action: ()->Unit,enabled: Boolean=true,modifier: Modifier=Modifier,glyph: String?=null) {
    StudioOutlineButton(onClick=action,enabled=enabled,modifier=modifier.heightIn(min=48.dp),shape=RoundedCornerShape(12.dp),
        contentPadding=PaddingValues(horizontal=10.dp,vertical=6.dp),border=BorderStroke(1.dp,QuietBorder),
        colors=ButtonDefaults.outlinedButtonColors(contentColor=White,containerColor=ControlInk)) {
        if(glyph!=null) { StudioIcon(glyph,if(enabled) Secondary else Secondary.copy(alpha=.4f),Modifier.size(16.dp));Spacer(Modifier.width(6.dp)) }
        Text(stringResource(label),fontSize=12.sp,textAlign=androidx.compose.ui.text.style.TextAlign.Center)
    }
}

@Composable private fun PianoRoll(notes: List<SongNote>,selected: SongNote?,section: SongSection,meter: Int,cursor: Int,select: (SongNote)->Unit,position: (Int)->Unit) {
    val width=((section.end-section.start).toFloat()/SongArrangement.PPQ*56).dp
    val low=(notes.filter { it.midi>=0 }.minOfOrNull { it.midi } ?: 60)-2
    val high=maxOf(low+12,(notes.maxOfOrNull { it.midi } ?: 72)+2)
    val hint=stringResource(R.string.editor_roll_description)
    val density=LocalDensity.current
    val ruler=remember(density) { android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG).apply {
        color=android.graphics.Color.rgb(182,177,194);textSize=with(density) { 10.sp.toPx() };typeface=android.graphics.Typeface.MONOSPACE
    } }
    Box(Modifier.fillMaxWidth().clip(RoundedCornerShape(16.dp)).background(StudioControlBrush).border(1.dp,QuietBorder,RoundedCornerShape(16.dp))) {
        Column {
            Row(Modifier.fillMaxWidth().padding(12.dp),horizontalArrangement=Arrangement.SpaceBetween) {
                Eyebrow(stringResource(R.string.editor_score));Text("${pitch(low)} — ${pitch(high)}",color=Secondary,fontSize=10.sp)
            }
            Box(Modifier.horizontalScroll(rememberScrollState())) {
                Canvas(Modifier.width(width).height(158.dp).semantics { contentDescription=hint }
                    .pointerInput(notes,section) { detectTapGestures { p ->
                        val tick=section.start+(p.x/size.width*(section.end-section.start)/ScoreEdits.GRID).toInt()*ScoreEdits.GRID
                        val midi=high-(p.y/size.height*(high-low+1)).toInt()
                        val n=notes.lastOrNull { tick>=it.tick && tick<it.tick+it.length && kotlin.math.abs(it.midi-midi)<=1 }
                        if(n!=null) select(n) else position(tick.coerceIn(section.start,section.end-ScoreEdits.GRID))
                    } }) {
                    val ticks=section.end-section.start;val row=size.height/(high-low+1)
                    for(i in 0..high-low) drawLine(QuietBorder.copy(alpha=.32f),Offset(0f,i*row),Offset(size.width,i*row),1f)
                    for(t in 0..ticks step SongArrangement.PPQ) {
                        val x=t.toFloat()/ticks*size.width
                        drawLine(QuietBorder.copy(alpha=if(t%(meter*SongArrangement.PPQ)==0) 1f else .5f),Offset(x,0f),Offset(x,size.height),1f)
                        if(t<ticks) drawContext.canvas.nativeCanvas.drawText("${t/SongArrangement.PPQ+1}",x+4.dp.toPx(),ruler.textSize+4.dp.toPx(),ruler)
                    }
                    for(n in notes) {
                        val x=(n.tick-section.start).toFloat()/ticks*size.width
                        val y=if(n.midi<0) size.height-row else (high-n.midi)*row
                        drawRoundRect(if(n==selected) White else if(n.midi<0) Secondary.copy(alpha=.45f) else if(n.layer==0) Accent else if(n.layer==1) Highlight else Secondary,
                            Offset(x+1,y+1),Size(maxOf(3f,n.length.toFloat()/ticks*size.width-2),maxOf(3f,row-2)),androidx.compose.ui.geometry.CornerRadius(3f))
                    }
                    val at=(cursor-section.start).toFloat()/ticks*size.width
                    drawLine(Accent,Offset(at,0f),Offset(at,size.height),2f)
                }
            }
        }
    }
}
