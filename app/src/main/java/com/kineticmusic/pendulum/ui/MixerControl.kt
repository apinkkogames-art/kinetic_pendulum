package com.kineticmusic.pendulum.ui

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.Alignment
import androidx.compose.ui.draw.clip
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.*
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.kineticmusic.pendulum.R
import com.kineticmusic.pendulum.music.*
import com.kineticmusic.pendulum.music.Composition

internal fun layerRole(index: Int) = when(index) {
    0 -> R.string.mixer_melody; 1 -> R.string.mixer_harmony; else -> R.string.mixer_atmosphere
}

@Composable internal fun MixerControl(model: PendulumViewModel,c: Composition) {
    val mixer=c.mixer ?: LayerMixer.inherit(c.timbre)
    Text(stringResource(R.string.mixer_mode),color=Secondary,fontSize=12.sp)
    Row(Modifier.fillMaxWidth().selectableGroup(),horizontalArrangement=Arrangement.spacedBy(8.dp)) {
        listOf(MixerMode.SINGLE to R.string.mixer_single,MixerMode.LAYERED to R.string.mixer_layered).forEach { (mode,label) ->
            val name=stringResource(label)
            val shape=RoundedCornerShape(12.dp)
            Box(Modifier.weight(1f).clip(shape).background(if(mixer.mode==mode) StudioSelectedBrush else StudioControlBrush)
                .border(1.dp,if(mixer.mode==mode) Accent else QuietBorder,shape)
                .selectable(mixer.mode==mode,role=Role.RadioButton) {
                    if(mixer.mode!=mode) model.edit(model.state.value.composition.copy(mixer=mixer.copy(mode=mode)))
                }.semantics { contentDescription=name }.heightIn(min=48.dp).padding(8.dp),contentAlignment=Alignment.Center) {
                Text(name,fontSize=12.sp)
            }
        }
    }
    if(mixer.mode==MixerMode.SINGLE) {
        Text(stringResource(R.string.mixer_single_hint),color=Secondary,fontSize=12.sp)
        InstrumentControl(c,model::edit,model.engine::audition)
    } else {
        Text(stringResource(if(c.arrangement==null) R.string.mixer_procedural_hint else R.string.mixer_score_hint),color=Secondary,fontSize=12.sp)
        for(index in 0..2) {
            val layer=mixer[index]
            val name=stringResource(R.string.mixer_layer_name,index+1,stringResource(layerRole(index)))
            fun change(next: InstrumentLayer,drag: Boolean=false) {
                val current=model.state.value.composition
                val value=current.copy(mixer=(current.mixer ?: LayerMixer.inherit(current.timbre)).withLayer(index,next))
                if(value==current) return
                if(drag) model.preview(value) else model.edit(value)
            }
            PremiumPanel(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(12.dp),verticalArrangement=Arrangement.spacedBy(4.dp)) {
                    Text(name,color=White,fontWeight=FontWeight.SemiBold,fontSize=14.sp)
                    InstrumentProgramControl(layer.program,{ change(layer.copy(program=it)) },
                        { model.engine.auditionLayer(index) },stringResource(R.string.mixer_program_description,name))
                    val volumeLabel=stringResource(R.string.mixer_volume_description,name)
                    IntControl(R.string.mixer_layer_volume,layer.volume,0,100,
                        onCommit={ if(model.state.value.dirty) model.commitEdit() },descriptionOverride=volumeLabel) {
                        val latest=(model.state.value.composition.mixer ?: mixer)[index]
                        change(latest.copy(volume=it),true)
                    }
                    Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                        val muteDescription=stringResource(R.string.mixer_mute_description,name)
                        val soloDescription=stringResource(R.string.mixer_solo_description,name)
                        StudioFilterChip(layer.muted,{ change(layer.copy(muted=!layer.muted)) },
                            label={ Text(stringResource(R.string.mixer_mute)) },
                            modifier=Modifier.weight(1f).semantics { contentDescription=muteDescription })
                        StudioFilterChip(layer.solo,{ change(layer.copy(solo=!layer.solo)) },
                            label={ Text(stringResource(R.string.mixer_solo)) },
                            modifier=Modifier.weight(1f).semantics { contentDescription=soloDescription })
                    }
                }
            }
        }
        if((0..2).all { mixer.gain(it)==0.0 }) Text(stringResource(R.string.mixer_silent),color=Secondary,fontSize=12.sp)
        Text(stringResource(R.string.mixer_solo_hint),color=Secondary,fontSize=12.sp)
    }
}
