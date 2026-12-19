package com.kineticmusic.pendulum.ui

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.*

internal val StudioTypography=Typography(
    headlineLarge=TextStyle(fontFamily=FontFamily.SansSerif,fontWeight=FontWeight.SemiBold,fontSize=26.sp,lineHeight=30.sp,letterSpacing=(-1).sp),
    headlineSmall=TextStyle(fontWeight=FontWeight.SemiBold,fontSize=20.sp,lineHeight=25.sp,letterSpacing=(-.5).sp),
    titleLarge=TextStyle(fontWeight=FontWeight.SemiBold,fontSize=18.sp,lineHeight=23.sp),
    bodyLarge=TextStyle(fontSize=14.sp,lineHeight=20.sp),
    bodyMedium=TextStyle(fontSize=13.sp,lineHeight=19.sp),
    labelLarge=TextStyle(fontWeight=FontWeight.SemiBold,fontSize=12.sp,lineHeight=16.sp,letterSpacing=.1.sp))

@Composable internal fun TransportButton(text: String,action: ()->Unit,modifier: Modifier=Modifier) {
    StudioOutlineButton(onClick=action,modifier=modifier,shape=RoundedCornerShape(12.dp),primary=true) {
        StudioIcon(if(text.lowercase().contains("pause")) "pause" else "play",White,Modifier.size(16.dp))
        Spacer(Modifier.width(8.dp));Text(text,fontWeight=FontWeight.Bold)
    }
}
