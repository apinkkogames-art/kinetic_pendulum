package com.kineticmusic.pendulum.ui

import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.*
import com.kineticmusic.pendulum.R
import com.kineticmusic.pendulum.audio.AudioExportState
import com.kineticmusic.pendulum.music.WavFormat

@Composable internal fun ExportStatusPill(text: String) {
    Row(Modifier.padding(top=8.dp).clip(RoundedCornerShape(50)).background(Accent.copy(alpha=.07f))
        .border(1.dp,Accent.copy(alpha=.22f),RoundedCornerShape(50)).padding(horizontal=12.dp,vertical=8.dp),
        verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(8.dp)) {
        Box(Modifier.size(5.dp).background(Accent,RoundedCornerShape(50)))
        Text(text,color=Secondary,fontSize=10.sp,lineHeight=15.sp,fontWeight=FontWeight.SemiBold,letterSpacing=.8.sp)
    }
}

/** All values/arc lengths come from frames written; decorative Lottie never drives it. */
@Composable internal fun ExportRenderProgress(s: AudioExportState) {
    val total=WavFormat.frames(s.seconds)
    val progress=(s.frames.toFloat()/total).coerceIn(0f,1f)
    PremiumPanel(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(18.dp),verticalArrangement=Arrangement.spacedBy(12.dp)) {
            Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(12.dp)) {
                Text(stringResource(R.string.export_time_progress,(s.frames/WavFormat.SAMPLE_RATE).toInt(),s.seconds),
                    Modifier.weight(1f),color=Secondary,fontSize=13.sp,lineHeight=19.sp)
                Text(stringResource(R.string.export_percent,(s.frames*100/total).toInt()),color=White,fontSize=30.sp,fontWeight=FontWeight.Bold)
            }
            Canvas(Modifier.fillMaxWidth().height(5.dp).clip(RoundedCornerShape(5.dp))) {
                drawLine(QuietBorder,Offset(0f,center.y),Offset(size.width,center.y),size.height)
                if(progress>0) drawLine(Brush.horizontalGradient(listOf(Accent,Highlight)),Offset(0f,center.y),Offset(size.width*progress,center.y),size.height)
            }
            Text(stringResource(R.string.export_format),color=Secondary,fontSize=11.sp)
        }
    }
}

@Composable internal fun ExportAction(text: String,onClick: ()->Unit,modifier: Modifier=Modifier,
    primary: Boolean=false,enabled: Boolean=true) {
    val shape=RoundedCornerShape(12.dp)
    val fill=if(primary) StudioPrimaryBrush else StudioControlBrush
    Box(modifier.fillMaxWidth().shadow(0.dp,shape,
        spotColor=Accent.copy(alpha=.2f)).clip(shape).background(fill)
        .border(1.dp,if(primary && enabled) Accent.copy(alpha=.65f) else QuietBorder,shape)
        .clickable(enabled=enabled,role=Role.Button,onClick=onClick).heightIn(min=48.dp)
        .padding(horizontal=12.dp,vertical=10.dp),contentAlignment=Alignment.Center) {
        Text(text,color=if(enabled) White else Secondary,fontSize=13.sp,lineHeight=18.sp,
            fontWeight=FontWeight.SemiBold,textAlign=TextAlign.Center)
    }
}
