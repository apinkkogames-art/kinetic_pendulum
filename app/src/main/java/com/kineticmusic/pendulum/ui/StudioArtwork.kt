package com.kineticmusic.pendulum.ui

import android.graphics.ColorMatrixColorFilter
import androidx.compose.ui.graphics.ColorFilter
import androidx.compose.ui.graphics.ColorMatrix

/** UI decoration only. Never apply to a parent containing EGL, camera or media.
 * Luminance -> Face Music lilac (#B779FF), preserving black, dimensions, geometry
 * and alpha. The original bundled artwork remains lossless and reusable.
 * Preallocated filters: no decoding/allocation in any realtime callback.
 */
private val studioArtMatrix=floatArrayOf(
    .2126f * (183f/255f), .7152f * (183f/255f), .0722f * (183f/255f), 0f, 0f,
    .2126f * (121f/255f), .7152f * (121f/255f), .0722f * (121f/255f), 0f, 0f,
    .2126f, .7152f, .0722f, 0f, 0f,
    0f, 0f, 0f, 1f, 0f
)
internal val StudioArtColorFilter=ColorFilter.colorMatrix(ColorMatrix(studioArtMatrix))
internal val StudioLottieColorFilter=ColorMatrixColorFilter(studioArtMatrix)
