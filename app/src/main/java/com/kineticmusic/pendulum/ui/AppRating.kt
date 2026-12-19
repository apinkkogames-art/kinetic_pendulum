package com.kineticmusic.pendulum.ui

import android.content.ActivityNotFoundException
import android.content.Context
import android.content.Intent
import android.net.Uri
import com.kineticmusic.pendulum.BuildConfig

/** Always target the production listing, including when the UI runs in isolated QA. */
internal fun openAppRating(context: Context): Boolean {
    val packageId = BuildConfig.PLAY_APPLICATION_ID
    fun launch(intent: Intent): Boolean = try {
        context.startActivity(intent)
        true
    } catch (_: ActivityNotFoundException) { false }
      catch (_: SecurityException) { false }
    return launch(Intent(Intent.ACTION_VIEW, Uri.parse("market://details?id=$packageId"))
        .setPackage("com.android.vending")) ||
        launch(Intent(Intent.ACTION_VIEW, Uri.parse("https://play.google.com/store/apps/details?id=$packageId")))
}
