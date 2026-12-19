package com.kineticmusic.pendulum.ui

import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.*
import androidx.compose.foundation.lazy.grid.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.*
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.*
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.*
import com.kineticmusic.pendulum.R
import com.kineticmusic.pendulum.music.*
import com.kineticmusic.pendulum.music.Composition

private val patternNames=listOf(R.string.r3r1_pattern_pendulum,R.string.r3r1_pattern_half_disc,R.string.r3r1_pattern_disc,
    R.string.r3r1_pattern_bounding,R.string.r3r1_pattern_wave,R.string.r3r1_pattern_spiral,R.string.r3r1_pattern_roundabout,
    R.string.r3r1_pattern_tunnel,R.string.r3r1_pattern_orbit,R.string.r3r1_pattern_flower,R.string.r3r1_pattern_star,
    R.string.r3r1_pattern_heart,R.string.r3r1_pattern_infinity,R.string.r3r1_pattern_spoke,R.string.r3r1_pattern_fan,
    R.string.r3r1_pattern_aurora_ribbon,R.string.r3r1_pattern_lissajous_loom,R.string.r3r1_pattern_tidal_interference,R.string.r3r1_pattern_helix_bloom)
private val paletteNames=listOf(R.string.r3r1_palette_hyper_magenta_drive,R.string.r3r1_palette_laser_cyan,
    R.string.r3r1_palette_ultraviolet,R.string.r3r1_palette_gold_pulse,R.string.r3r1_palette_aurora_gradient,
    R.string.r3r1_palette_rainbow_spectrum,R.string.r3r1_palette_pastel_dream,R.string.r3r1_palette_monochrome_glow)
private val programNames=listOf(R.string.r3r1_program_piano,R.string.r3r1_program_electric_piano,R.string.r3r1_program_music_box,
    R.string.r3r1_program_celesta,R.string.r3r1_program_jal_tarang,R.string.r3r1_program_kalimba,R.string.r3r1_program_marimba,
    R.string.r3r1_program_xylophone,R.string.r3r1_program_glockenspiel,R.string.r3r1_program_tubular_bells,
    R.string.r3r1_program_steel_drum,R.string.r3r1_program_harp,R.string.r3r1_program_guitar,R.string.r3r1_program_koto,
    R.string.r3r1_program_sitar,R.string.r3r1_program_pizzicato_strings,R.string.r3r1_program_flute,
    R.string.r3r1_program_tabla,R.string.r3r1_program_synth,R.string.r3r1_program_warm_glass)
internal fun patternName(p: AnimationPattern)=patternNames[p.ordinal]
internal fun paletteName(p: ColorPalette)=paletteNames[p.ordinal]
internal fun programName(t: Timbre)=programNames[InstrumentPrograms.entries.indexOfFirst { it.timbre==t.canonical }]
internal fun categoryName(id: String)=when(id) { "relax"->R.string.r3r1_relax;"groove"->R.string.r3r1_groove;"hypnotic"->R.string.r3r1_hypnotic;else->R.string.r3r1_classic }
internal val presetNames=listOf(R.string.template_one,R.string.template_two,R.string.template_three,R.string.template_four,
    R.string.r3r1_preset_4,R.string.r3r1_preset_5,R.string.r3r1_preset_6,R.string.r3r1_preset_7,R.string.r3r1_preset_8,
    R.string.r3r1_preset_9,R.string.r3r1_preset_10,R.string.r3r1_preset_11,R.string.r3r1_preset_12,R.string.r3r1_preset_13,
    R.string.r3r1_preset_14,R.string.r3r1_preset_15,R.string.r3r1_preset_16,R.string.r3r1_preset_17,R.string.r3r1_preset_18)
internal val presetDescriptions=listOf(R.string.r3r1_desc_0,R.string.r3r1_desc_1,R.string.r3r1_desc_2,R.string.r3r1_desc_3,
    R.string.r3r1_desc_4,R.string.r3r1_desc_5,R.string.r3r1_desc_6,R.string.r3r1_desc_7,R.string.r3r1_desc_8,
    R.string.r3r1_desc_9,R.string.r3r1_desc_10,R.string.r3r1_desc_11,R.string.r3r1_desc_12,R.string.r3r1_desc_13,
    R.string.r3r1_desc_14,R.string.r3r1_desc_15,R.string.r3r1_desc_16,R.string.r3r1_desc_17,R.string.r3r1_desc_18)

/** Representative (not independently clocked) thumbnail from the same analytic path as GL. */
@Composable internal fun KineticPreview(c: Composition,modifier: Modifier=Modifier) {
    Canvas(modifier) {
        val p=AnimationPattern.resolve(c.pattern);val palette=ColorPalette.resolve(c.palette)
        val point=KineticPoint();val anchor=KineticPoint();val scale=size.minDimension*.44f
        fun offset(pt: KineticPoint)=Offset(center.x+pt.x.toFloat()*scale,center.y-pt.y.toFloat()*scale)
        for(i in 0 until c.balls) {
            val color=Color(0xFF000000L or palette.rgb(i,c.balls).toLong())
            val path=Path()
            for(j in 0..64) {
                val at=offset(PatternGeometry.position(p,i,c.balls,j*4.0/64,point))
                if(j==0) path.moveTo(at.x,at.y) else path.lineTo(at.x,at.y)
            }
            drawPath(path,color.copy(alpha=.16f),style=Stroke(.8.dp.toPx()))
            val phase=TempoPolicy.rate(c,i)*1.23
            val end=offset(PatternGeometry.position(p,i,c.balls,phase,point))
            if(PatternGeometry.hasRod(p)) drawLine(color.copy(alpha=.46f),offset(PatternGeometry.anchor(p,i,anchor)),end,1.dp.toPx())
            val radius=(size.minDimension*.027f).coerceAtLeast(1.5f)
            drawCircle(color.copy(alpha=.14f),radius*2.8f,end);drawCircle(color,radius,end)
            drawCircle(Color.White,radius*.35f,end-Offset(radius*.2f,radius*.2f))
        }
    }
}

@Composable private fun ConfigRow(label: Int,value: String,onClick: ()->Unit,description: String?=null,preview: @Composable ()->Unit) {
    Row(Modifier.padding(vertical=4.dp).fillMaxWidth().clip(RoundedCornerShape(16.dp)).background(StudioControlBrush)
        .border(1.dp,QuietBorder,RoundedCornerShape(16.dp)).clickable(role=Role.Button,onClick=onClick)
        .semantics { description?.let { contentDescription=it } }
        .heightIn(min=64.dp).padding(12.dp),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(12.dp)) {
        Box(Modifier.size(42.dp)) { preview() }
        Column(Modifier.weight(1f)) { Text(stringResource(label),color=Secondary,fontSize=11.sp);Text(value,color=White,fontWeight=FontWeight.SemiBold) }
        Text("\u2304",color=Secondary,fontSize=22.sp)
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable private fun SelectorSheet(title: Int,dismiss: ()->Unit,content: @Composable ColumnScope.()->Unit) {
    ModalBottomSheet(onDismissRequest=dismiss,containerColor=ControlInk,contentColor=White,tonalElevation=0.dp,
        sheetState=rememberModalBottomSheetState(skipPartiallyExpanded=true)) {
        Column(Modifier.fillMaxWidth().heightIn(max=(LocalConfiguration.current.screenHeightDp*.78f).dp)
            .padding(horizontal=16.dp).padding(bottom=24.dp)) {
            Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically) {
                Text(stringResource(title),Modifier.weight(1f),fontSize=23.sp,fontWeight=FontWeight.Bold)
                StudioTextButton(onClick=dismiss) { Text(stringResource(R.string.r3r1_done)) }
            }
            content()
        }
    }
}

@Composable internal fun AnimationControl(c: Composition,edit: (Composition)->Unit) {
    var show by remember { mutableStateOf(false) }
    val active=AnimationPattern.resolve(c.pattern)
    ConfigRow(R.string.r3r1_animation,stringResource(patternName(active)),{ show=true }) { KineticPreview(c,Modifier.fillMaxSize()) }
    if(show) SelectorSheet(R.string.r3r1_animation,{ show=false }) {
        LazyVerticalGrid(columns=GridCells.Fixed(2),verticalArrangement=Arrangement.spacedBy(10.dp),horizontalArrangement=Arrangement.spacedBy(10.dp)) {
            items(AnimationPattern.entries,key={ it.id }) { p ->
                Column(Modifier.clip(PanelShape).background(Color.Black)
                    .border(1.dp,if(p==active) Accent else QuietBorder,PanelShape)
                    .clickable(role=Role.RadioButton) { edit(c.copy(pattern=p.id));show=false }
                    .semantics { selected=p==active }.padding(10.dp)) {
                    KineticPreview(c.copy(pattern=p.id),Modifier.fillMaxWidth().height(86.dp))
                    Text(stringResource(patternName(p))+(if(p==active) "  \u2713" else ""),fontSize=13.sp,color=White,
                        modifier=Modifier.heightIn(min=38.dp),fontWeight=FontWeight.Medium)
                }
            }
        }
    }
}

@Composable private fun PaletteSwatch(p: ColorPalette,modifier: Modifier=Modifier) {
    Canvas(modifier) {
        val colors=(0..11).map { Color(0xFF000000L or p.rgb(it,12).toLong()) }
        if(p.gradient) drawRect(Brush.horizontalGradient(colors)) else repeat(12) { i ->
            drawRect(colors[i],Offset(size.width*i/12,0f),androidx.compose.ui.geometry.Size(size.width/12+1,size.height))
        }
    }
}
@Composable internal fun PaletteControl(c: Composition,edit: (Composition)->Unit) {
    var show by remember { mutableStateOf(false) };val active=ColorPalette.resolve(c.palette)
    ConfigRow(R.string.r3r1_palette,stringResource(paletteName(active)),{ show=true }) { PaletteSwatch(active,Modifier.fillMaxSize().clip(RoundedCornerShape(10.dp))) }
    if(show) SelectorSheet(R.string.r3r1_palette,{ show=false }) {
        LazyColumn(verticalArrangement=Arrangement.spacedBy(8.dp)) {
            items(ColorPalette.entries,key={ it.id }) { p ->
                Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(16.dp)).background(Color.Black)
                    .border(1.dp,if(p==active) Accent else QuietBorder,RoundedCornerShape(16.dp))
                    .clickable(role=Role.RadioButton) { edit(c.copy(palette=p.id));show=false }
                    .semantics { selected=p==active }.heightIn(min=62.dp).padding(12.dp),verticalAlignment=Alignment.CenterVertically) {
                    PaletteSwatch(p,Modifier.size(74.dp,30.dp).clip(RoundedCornerShape(8.dp)))
                    Text(stringResource(paletteName(p)),Modifier.weight(1f).padding(start=12.dp),fontSize=13.sp)
                    if(p==active) Text("\u2713",color=Secondary)
                }
            }
        }
    }
}

@Composable internal fun InstrumentControl(c: Composition,edit: (Composition)->Unit,audition: ()->Unit) {
    InstrumentProgramControl(c.timbre,{ edit(c.copy(timbre=it)) },audition)
}
@Composable internal fun InstrumentProgramControl(program: Timbre,choose: (Timbre)->Unit,audition: ()->Unit,
                                                  description: String?=null) {
    var show by remember { mutableStateOf(false) };val active=program.canonical
    ConfigRow(R.string.r3r1_instrument,stringResource(programName(active)),{ show=true },description) { LineIcon(5,Accent) }
    if(show) SelectorSheet(R.string.r3r1_instrument,{ show=false }) {
        Text(stringResource(R.string.r3r1_audition_note),color=Secondary,fontSize=12.sp,modifier=Modifier.padding(bottom=8.dp))
        StudioOutlineButton(onClick=audition,modifier=Modifier.fillMaxWidth().heightIn(min=48.dp)) { Text(stringResource(R.string.r3r1_audition)) }
        if(active==Timbre.TABLA) Text(stringResource(R.string.r3r1_tabla_note),color=Secondary,fontSize=12.sp)
        LazyColumn(verticalArrangement=Arrangement.spacedBy(8.dp),contentPadding=PaddingValues(vertical=12.dp)) {
            items(InstrumentPrograms.entries,key={ it.timbre.name }) { program ->
                val t=program.timbre
                Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(16.dp)).background(Color.Black)
                    .border(1.dp,if(t==active) Accent else QuietBorder,RoundedCornerShape(16.dp))
                    .clickable(role=Role.RadioButton) { choose(t) }
                    .semantics { selected=t==active }.heightIn(min=56.dp).padding(16.dp)) {
                    Text(stringResource(programName(t)),Modifier.weight(1f),color=White)
                    if(t==active) Text("\u2713",color=Secondary)
                }
            }
        }
    }
}
