package com.kineticmusic.pendulum.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.kineticmusic.pendulum.R
import com.kineticmusic.pendulum.gl.VisualFrameStatus
import com.kineticmusic.pendulum.visual.AnimationFrameRate

@Composable internal fun AnimationFrameRateControl(
    selection: AnimationFrameRate, metrics: VisualFrameStatus, select: (AnimationFrameRate)->Unit
) {
    Column(Modifier.fillMaxWidth().padding(vertical=4.dp),verticalArrangement=Arrangement.spacedBy(4.dp)) {
        Text(stringResource(R.string.animation_fps_title),color=White,fontSize=12.sp)
        Row(Modifier.fillMaxWidth().selectableGroup(),horizontalArrangement=Arrangement.spacedBy(6.dp)) {
            AnimationFrameRate.entries.forEach { mode ->
                val label=when(mode) {
                    AnimationFrameRate.AUTO -> R.string.animation_fps_auto
                    AnimationFrameRate.FPS_30 -> R.string.animation_fps_30
                    AnimationFrameRate.FPS_60 -> R.string.animation_fps_60
                }
                val shape=RoundedCornerShape(12.dp)
                val description=stringResource(when(mode) {
                    AnimationFrameRate.AUTO -> R.string.animation_fps_auto_description
                    AnimationFrameRate.FPS_30 -> R.string.animation_fps_30_description
                    AnimationFrameRate.FPS_60 -> R.string.animation_fps_60_description
                })
                Box(Modifier.weight(1f).clip(shape).background(StudioControlBrush)
                    .border(1.dp,if(selection==mode) Accent else QuietBorder,shape)
                    .selectable(selection==mode,role=Role.RadioButton) { select(mode) }
                    .semantics { contentDescription=description }
                    .heightIn(min=48.dp).padding(horizontal=4.dp,vertical=8.dp),contentAlignment=Alignment.Center) {
                    Text(stringResource(label),color=White,fontSize=12.sp,
                        textAlign=androidx.compose.ui.text.style.TextAlign.Center)
                }
            }
        }
        Text(stringResource(R.string.animation_fps_hint),color=Secondary,fontSize=11.sp,lineHeight=15.sp)
        Text(stringResource(if(selection==AnimationFrameRate.AUTO) R.string.animation_fps_auto_target else R.string.animation_fps_target,
            metrics.effectiveFps),color=Secondary,fontSize=11.sp)
        val hz=metrics.displayHz
        val fps=metrics.measuredGlFps
        Text(if(hz!=null && fps!=null) stringResource(R.string.animation_fps_measured,hz,fps)
            else if(hz!=null) stringResource(R.string.animation_fps_measuring_display,hz)
            else stringResource(R.string.animation_fps_measuring),color=Secondary,fontSize=11.sp,lineHeight=15.sp)
        if(selection==AnimationFrameRate.FPS_60 && metrics.effectiveFps<59.0)
            Text(stringResource(R.string.animation_fps_reduced,metrics.effectiveFps),color=Secondary,fontSize=11.sp,lineHeight=15.sp)
        else if(metrics.limited)
            Text(stringResource(R.string.animation_fps_limited),color=Secondary,fontSize=11.sp,lineHeight=15.sp)
    }
}
