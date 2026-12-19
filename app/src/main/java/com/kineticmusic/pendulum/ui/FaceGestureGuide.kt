package com.kineticmusic.pendulum.ui

import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.*
import androidx.compose.ui.semantics.*
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.*
import com.kineticmusic.pendulum.R

private val guideImages=listOf(R.drawable.face_guide_neutral,R.drawable.face_guide_smile,R.drawable.face_guide_head,
    R.drawable.face_guide_brows,R.drawable.face_guide_mouth,R.drawable.face_guide_eyes)
private val guideTitles=listOf(R.string.face_guide_title_0,R.string.face_guide_title_1,R.string.face_guide_title_2,
    R.string.face_guide_title_3,R.string.face_guide_title_4,R.string.face_guide_title_5)
private val guideCaptions=listOf(R.string.face_guide_caption_0,R.string.face_guide_caption_1,R.string.face_guide_caption_2,
    R.string.face_guide_caption_3,R.string.face_guide_caption_4,R.string.face_guide_caption_5)

@Composable internal fun FaceCameraReadiness(ready: Boolean,cameraConnected: Boolean,status: Int) {
    val label=stringResource(if(ready) R.string.face_camera_ready else if(!cameraConnected) R.string.face_camera_preparing else status)
    Row(Modifier.clip(PanelShape).background(Color.Black.copy(alpha=.86f)).border(1.dp,FaceAccent.copy(alpha=.5f),PanelShape)
        .padding(horizontal=8.dp,vertical=5.dp).semantics(mergeDescendants=true) { liveRegion=LiveRegionMode.Polite;stateDescription=label },
        verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(6.dp)) {
        if(ready) Canvas(Modifier.size(15.dp).clearAndSetSemantics { }) {
            drawCircle(FaceAccent)
            drawLine(White,Offset(size.width*.22f,size.height*.5f),Offset(size.width*.43f,size.height*.7f),1.7.dp.toPx())
            drawLine(White,Offset(size.width*.43f,size.height*.7f),Offset(size.width*.8f,size.height*.3f),1.7.dp.toPx())
        } else CircularProgressIndicator(Modifier.size(14.dp),color=FaceLight,strokeWidth=2.dp)
        Text(label,color=White,fontSize=11.sp,lineHeight=15.sp)
    }
}

@Composable internal fun FaceGestureStrip(openGuide: ()->Unit) {
    Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(8.dp)) {
        for(i in 0..5) Column(Modifier.width(94.dp).clip(PanelShape).background(StudioSurfaceBrush)
            .clickable(role=Role.Button,onClick=openGuide).padding(8.dp),horizontalAlignment=Alignment.CenterHorizontally) {
            Image(painterResource(guideImages[i]),stringResource(guideTitles[i]),Modifier.size(68.dp))
            Text(stringResource(guideTitles[i]),fontSize=10.sp,lineHeight=13.sp,color=FaceLight,
                textAlign=androidx.compose.ui.text.style.TextAlign.Center)
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable internal fun FaceHowToSheet(dismiss: ()->Unit) {
    var details by remember { mutableStateOf(false) }
    ModalBottomSheet(onDismissRequest=dismiss,containerColor=Ink,contentColor=White,
        sheetState=rememberModalBottomSheetState(skipPartiallyExpanded=true)) {
        Column(Modifier.fillMaxWidth().fillMaxHeight(.9f).navigationBarsPadding().padding(horizontal=16.dp)) {
            Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically) {
                Text(stringResource(R.string.hand_help),Modifier.weight(1f),fontSize=20.sp,fontWeight=FontWeight.SemiBold)
                StudioTextButton(onClick=dismiss) { Text(stringResource(R.string.dismiss)) }
            }
            LazyColumn(Modifier.weight(1f).fillMaxWidth(),contentPadding=PaddingValues(bottom=24.dp),verticalArrangement=Arrangement.spacedBy(10.dp)) {
                items(3) { row->
                    Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(10.dp)) {
                        for(i in row*2..row*2+1) PremiumPanel(Modifier.weight(1f)) {
                            Column(Modifier.fillMaxWidth().padding(12.dp),horizontalAlignment=Alignment.CenterHorizontally) {
                                Image(painterResource(guideImages[i]),stringResource(guideTitles[i]),Modifier.size(104.dp))
                                Text(stringResource(guideTitles[i]),fontSize=13.sp,lineHeight=18.sp,fontWeight=FontWeight.SemiBold,color=FaceLight,
                                    textAlign=androidx.compose.ui.text.style.TextAlign.Center)
                                Text(stringResource(guideCaptions[i]),Modifier.padding(top=6.dp),fontSize=11.sp,lineHeight=16.sp,color=Secondary,
                                    textAlign=androidx.compose.ui.text.style.TextAlign.Center)
                            }
                        }
                    }
                }
                item { Text(stringResource(R.string.face_blink_note),color=White,fontSize=12.sp,lineHeight=18.sp) }
                item { StudioTextButton(onClick={ details=!details }) { Text(stringResource(R.string.face_detailed_guide)) } }
                if(details) item { Text(stringResource(R.string.face_howto),color=Secondary,fontSize=12.sp,lineHeight=18.sp) }
            }
        }
    }
}
