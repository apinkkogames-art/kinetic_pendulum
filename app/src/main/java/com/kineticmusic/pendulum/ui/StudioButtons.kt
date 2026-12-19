package com.kineticmusic.pendulum.ui

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Shape
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.draw.clip
import androidx.compose.ui.Alignment
import androidx.compose.ui.semantics.*
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

@Composable internal fun StudioIconButton(label: String,glyph: String,action: ()->Unit,primary: Boolean=false,enabled: Boolean=true) {
    val shape=RoundedCornerShape(10.dp)
    Box(Modifier.size(48.dp).clip(shape).clickable(enabled=enabled,role=Role.Button,onClick=action)
        .semantics { contentDescription=label },contentAlignment=Alignment.Center) {
        Box(Modifier.size(36.dp).clip(shape).background(if(primary && enabled) StudioPrimaryBrush else StudioControlBrush)
            .border(1.dp,StudioBorderBrush,shape),contentAlignment=Alignment.Center) {
            StudioIcon(glyph,if(!enabled) Secondary.copy(alpha=.4f) else White,Modifier.size(18.dp))
        }
    }
}

/** Shared native states, semantics and tactile pressure for all outlined actions. */
@Composable internal fun StudioOutlineButton(onClick: ()->Unit,modifier: Modifier=Modifier,enabled: Boolean=true,
    shape: Shape=RoundedCornerShape(10.dp),contentPadding: PaddingValues=PaddingValues(horizontal=10.dp,vertical=6.dp),
    border: BorderStroke=BorderStroke(1.dp,if(enabled) QuietBorder else QuietBorder.copy(alpha=.35f)),
    colors: ButtonColors=ButtonDefaults.outlinedButtonColors(containerColor=ControlInk,contentColor=White,
        disabledContainerColor=ControlInk.copy(alpha=.4f),disabledContentColor=Secondary.copy(alpha=.5f)),
    primary: Boolean=false,destructive: Boolean=false,content: @Composable RowScope.()->Unit) {
    val interactions=remember { MutableInteractionSource() };val pressed by interactions.collectIsPressedAsState()
    val pressure by animateFloatAsState(if(pressed) .97f else 1f,label="button pressure")
    Box(modifier.heightIn(min=48.dp).clip(shape).clickable(enabled=enabled,role=Role.Button,
        interactionSource=interactions,indication=androidx.compose.foundation.LocalIndication.current,onClick=onClick),contentAlignment=Alignment.Center) {
        Row(Modifier.fillMaxWidth().graphicsLayer { scaleX=pressure;scaleY=pressure }.clip(shape)
            .background(if(primary && destructive && enabled) StudioDestructiveBrush else if(primary && enabled) StudioPrimaryBrush else StudioControlBrush)
            .border(if(enabled) BorderStroke(border.width,StudioBorderBrush) else border,shape).heightIn(min=36.dp).padding(contentPadding),
            horizontalArrangement=Arrangement.Center,verticalAlignment=Alignment.CenterVertically) {
            CompositionLocalProvider(LocalContentColor provides if(enabled) colors.contentColor else colors.disabledContentColor) {
                ProvideTextStyle(MaterialTheme.typography.labelLarge.copy(fontSize=12.sp,lineHeight=16.sp)) { content() }
            }
        }
    }
}

@Composable internal fun StudioFilterChip(selected: Boolean,onClick: ()->Unit,label: @Composable ()->Unit,
    modifier: Modifier=Modifier,enabled: Boolean=true,
    colors: SelectableChipColors=FilterChipDefaults.filterChipColors(containerColor=ControlInk,labelColor=Secondary,
        selectedContainerColor=Accent.copy(alpha=.14f),selectedLabelColor=White,
        disabledContainerColor=ControlInk,disabledLabelColor=Secondary.copy(alpha=.5f))) {
    val shape=RoundedCornerShape(8.dp)
    Box(modifier.heightIn(min=48.dp).clip(shape).toggleable(value=selected,enabled=enabled,role=Role.Checkbox,onValueChange={ onClick() })
        .semantics { this.selected=selected },contentAlignment=Alignment.Center) {
        Row(Modifier.fillMaxWidth().clip(shape).background(if(selected) StudioSelectedBrush else StudioControlBrush)
            .border(1.dp,StudioBorderBrush,shape).heightIn(min=32.dp)
            .padding(horizontal=10.dp,vertical=5.dp),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.Center) {
            CompositionLocalProvider(LocalContentColor provides if(enabled && selected) White else Secondary) {
                ProvideTextStyle(MaterialTheme.typography.labelLarge.copy(fontSize=11.sp,lineHeight=15.sp)) { label() }
            }
        }
    }
}

@Composable internal fun StudioTextButton(onClick: ()->Unit,modifier: Modifier=Modifier,enabled: Boolean=true,
    content: @Composable RowScope.()->Unit) {
    TextButton(onClick,modifier.heightIn(min=48.dp),enabled,shape=RoundedCornerShape(10.dp),
        colors=ButtonDefaults.textButtonColors(contentColor=White,disabledContentColor=Secondary.copy(alpha=.5f)),content=content)
}
