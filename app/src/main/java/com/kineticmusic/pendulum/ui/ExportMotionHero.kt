package com.kineticmusic.pendulum.ui

import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.res.painterResource
import com.airbnb.lottie.compose.*
import com.airbnb.lottie.LottieProperty
import com.kineticmusic.pendulum.R

/** Bundled first-party generated art with authored Lottie keyframes. Decorative
 * motion is independent of the actual frame-count progress shown alongside it. */
@Composable internal fun ExportMotionHero(success: Boolean, modifier: Modifier=Modifier) {
    val result=rememberLottieComposition(LottieCompositionSpec.RawRes(
        if(success) R.raw.export_success_premium else R.raw.export_loading_premium))
    val composition by result
    // Embedded sculpture only; decorative vector strokes use the authored violet
    // colors in JSON. Transforms, timing and progress remain independent.
    val colors=rememberLottieDynamicProperties(rememberLottieDynamicProperty(
        property=LottieProperty.COLOR_FILTER,value=StudioLottieColorFilter,
        keyPath=arrayOf(if(success) "Original imagegen success sculpture" else "Original imagegen loading sculpture")))
    if(composition!=null) {
        LottieAnimation(composition=composition,iterations=if(success) 1 else LottieConstants.IterateForever,
            modifier=modifier,contentScale=ContentScale.Fit,enableMergePaths=false,dynamicProperties=colors)
    } else {
        // Same actual art while the local composition decodes, never a fake operation.
        Image(painterResource(if(success) R.drawable.export_success_art else R.drawable.export_loading_art),
            contentDescription=null,modifier=modifier,contentScale=ContentScale.Fit,colorFilter=StudioArtColorFilter)
    }
}
