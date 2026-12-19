package com.kineticmusic.pendulum.ui

import android.graphics.ColorMatrixColorFilter
import androidx.compose.ui.graphics.ColorFilter
import androidx.compose.ui.graphics.ColorMatrix

/** UI decoration only. Never apply to a parent containing EGL, camera or media.
 * Luminance -> shell mint (#61F7AE), preserving black, dimensions, geometry
 * and alpha. The original bundled artwork remains lossless and reusable.
 * Preallocated filters: no decoding/allocation in any realtime callback.
 */
private val studioArtMatrix=floatArrayOf(
    .2126f * (97f/255f), .7152f * (97f/255f), .0722f * (97f/255f), 0f, 0f,
    .2126f * (247f/255f), .7152f * (247f/255f), .0722f * (247f/255f), 0f, 0f,
    .2126f * (174f/255f), .7152f * (174f/255f), .0722f * (174f/255f), 0f, 0f,
    0f, 0f, 0f, 1f, 0f
)
internal val StudioArtColorFilter=ColorFilter.colorMatrix(ColorMatrix(studioArtMatrix))
internal val StudioLottieColorFilter=ColorMatrixColorFilter(studioArtMatrix)
