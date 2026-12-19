package com.kineticmusic.pendulum.ui

import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.*
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.res.*
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.*
import com.kineticmusic.pendulum.R

// Shared shell identity; GL palettes, stored compositions and camera shaders stay independent.
internal val Accent=Color(0xFFFF2BB5)
internal val Highlight=Color(0xFF19F1FF)
internal val PrimaryInk=Color(0xFF9B145E)
internal val PrimaryEnd=Color(0xFFCB2689)
internal val AppBackground=Color(0xFF000000)
internal val Ink=Color(0xFF151019)
internal val ControlInk=Color(0xFF261925)
internal val Secondary=Color(0xFFD1C2CF)
internal val White=Color(0xFFFCFAFF)
internal val QuietBorder=Color(0xFF735968)
internal val Danger=Color(0xFFFF8097)
internal val PanelShape=RoundedCornerShape(12.dp)
internal val StudioSurfaceBrush=Brush.linearGradient(listOf(Color(0xFF251525),Color(0xFF130F18)))
internal val StudioControlBrush=Brush.linearGradient(listOf(Color(0xFF342134),Color(0xFF1A141F)))
internal val StudioSelectedBrush=Brush.linearGradient(listOf(Color(0xFF613050),Color(0xFF3C2340)))
internal val StudioPrimaryBrush=Brush.horizontalGradient(listOf(PrimaryInk,PrimaryEnd))
internal val StudioBorderBrush=Brush.linearGradient(listOf(QuietBorder,Accent.copy(alpha=.48f)))
internal val StudioDestructiveBrush=Brush.horizontalGradient(listOf(Color(0xFF7C1838),Color(0xFF421127)))

@Composable internal fun PremiumPanel(modifier: Modifier=Modifier,content: @Composable ColumnScope.()->Unit) {
    Column(modifier.clip(PanelShape).background(StudioSurfaceBrush)
        .border(1.dp,StudioBorderBrush,PanelShape),content=content)
}

@Composable internal fun Eyebrow(text: String,modifier: Modifier=Modifier) {
    Text(text,modifier,color=Secondary,fontSize=9.sp,letterSpacing=1.2.sp,fontWeight=FontWeight.SemiBold)
}

@Composable internal fun ArtHeader(title: String,subtitle: String,image: Int,kicker: String) {
    Box(Modifier.fillMaxWidth().heightIn(min=104.dp)) {
        Image(painterResource(image),null,Modifier.matchParentSize(),contentScale=ContentScale.Crop,colorFilter=StudioArtColorFilter)
        Box(Modifier.matchParentSize().background(Brush.horizontalGradient(listOf(Color.Black,Color.Black.copy(alpha=.5f),Color.Transparent))))
        Column(Modifier.fillMaxWidth(.76f).padding(top=16.dp,bottom=16.dp)) {
            Eyebrow(kicker)
            Text(title,Modifier.padding(top=10.dp,bottom=10.dp),fontSize=23.sp,lineHeight=27.sp,fontWeight=FontWeight.Bold)
            Text(subtitle,color=Secondary,fontSize=12.sp,lineHeight=17.sp)
        }
    }
}

@Composable internal fun PremiumNavigation(current: String,navigate: (String)->Unit) {
    Row(Modifier.navigationBarsPadding().fillMaxWidth().background(StudioSurfaceBrush).padding(horizontal=12.dp,vertical=6.dp),
        horizontalArrangement=Arrangement.spacedBy(4.dp)) {
        listOf("home" to R.string.home,"templates" to R.string.templates,"creations" to R.string.creations).forEachIndexed { index,(route,label) ->
            val active=current==route
            Column(Modifier.weight(1f).clip(RoundedCornerShape(12.dp))
                .background(if(active) Accent.copy(alpha=.13f) else Color.Transparent)
                .selectable(selected=active,role=Role.Tab,onClick={ navigate(route) })
                .heightIn(min=48.dp).padding(horizontal=4.dp,vertical=4.dp),horizontalAlignment=Alignment.CenterHorizontally,
                verticalArrangement=Arrangement.spacedBy(3.dp)) {
                LineIcon(index,if(active) Accent else Secondary)
                Text(stringResource(label),fontSize=10.sp,lineHeight=12.sp,color=if(active) White else Secondary,
                    fontWeight=if(active) FontWeight.SemiBold else FontWeight.Normal,
                    textAlign=androidx.compose.ui.text.style.TextAlign.Center)
                Box(Modifier.width(if(active) 18.dp else 6.dp).height(2.dp).background(if(active) Accent else Color.Transparent,RoundedCornerShape(2.dp)))
            }
        }
    }
}

/** Original consistent line glyphs. Decorative; labels carry accessibility semantics. */
@Composable internal fun LineIcon(index: Int,color: Color=White,modifier: Modifier=Modifier) {
    StudioIcon(when(index) { 0->"home";1->"templates";2->"creations";3->"language";4->"reset";5->"audio";6->"share";7->"favorite";else->"about" },color,modifier.size(18.dp))
}

@Composable internal fun SettingsRow(title: String,subtitle: String?=null,icon: Int=8,enabled: Boolean=true,action: ()->Unit) {
    Row(Modifier.fillMaxWidth().clickable(enabled=enabled,role=Role.Button,onClick=action)
        .heightIn(min=56.dp).padding(horizontal=14.dp,vertical=8.dp),verticalAlignment=Alignment.CenterVertically,
        horizontalArrangement=Arrangement.spacedBy(10.dp)) {
        Box(Modifier.size(30.dp).background(White.copy(alpha=.04f),RoundedCornerShape(12.dp)),contentAlignment=Alignment.Center) {
            LineIcon(icon,if(enabled) Secondary else Secondary.copy(alpha=.45f))
        }
        Column(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(4.dp)) {
            Text(title,color=if(enabled) White else Secondary,fontSize=13.sp,fontWeight=FontWeight.Medium)
            subtitle?.let { Text(it,color=Secondary,fontSize=12.sp,lineHeight=17.sp) }
        }
        if(enabled) Text("\u203a",color=Secondary,fontSize=24.sp)
    }
}

@Composable internal fun GroupLabel(label: Int) {
    Text(stringResource(label),Modifier.padding(top=18.dp,bottom=8.dp),color=Secondary,
        fontSize=12.sp,fontWeight=FontWeight.SemiBold,letterSpacing=.8.sp)
}

@Composable internal fun PanelDivider() { HorizontalDivider(Modifier.padding(horizontal=16.dp),color=QuietBorder.copy(alpha=.7f)) }

@Composable internal fun DialogAction(text: String,onClick: ()->Unit,primary: Boolean=false,destructive: Boolean=false,enabled: Boolean=true) {
    StudioOutlineButton(onClick=onClick,enabled=enabled,modifier=Modifier.fillMaxWidth(),primary=primary,destructive=destructive) {
        Text(text,fontWeight=FontWeight.SemiBold,textAlign=androidx.compose.ui.text.style.TextAlign.Center)
    }
}
