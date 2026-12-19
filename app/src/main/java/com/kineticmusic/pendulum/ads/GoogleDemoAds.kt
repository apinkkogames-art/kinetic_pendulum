package com.kineticmusic.pendulum.ads

import android.app.Activity
import com.google.android.libraries.ads.mobile.sdk.common.*
import com.google.android.libraries.ads.mobile.sdk.interstitial.*
import com.google.android.libraries.ads.mobile.sdk.appopen.*

/** Compile-time units only. Production packaging rejects missing/sample units. */
object GoogleDemoAds {
    const val APP_OPEN = com.kineticmusic.pendulum.BuildConfig.AD_UNIT_APP_OPEN
    const val INTERSTITIAL = com.kineticmusic.pendulum.BuildConfig.AD_UNIT_INTERSTITIAL
    const val NATIVE = com.kineticmusic.pendulum.BuildConfig.AD_UNIT_NATIVE
}
interface FullscreenCreative {
    fun show(activity: Activity, presented: ()->Unit, impression: ()->Unit, end: (String)->Unit)
    fun destroy()
}
class GoogleFullscreenLoader {
    fun load(open: Boolean, ready: (FullscreenCreative)->Unit, failed: (String)->Unit) {
        if (open) AppOpenAd.load(AdRequest.Builder(GoogleDemoAds.APP_OPEN).build(), object: AdLoadCallback<AppOpenAd> {
            override fun onAdLoaded(ad: AppOpenAd) = ready(object: FullscreenCreative {
                override fun destroy() = ad.destroy()
                override fun show(activity: Activity, presented: ()->Unit, impression: ()->Unit, end: (String)->Unit) {
                    ad.adEventCallback = object: AppOpenAdEventCallback {
                        override fun onAdShowedFullScreenContent() = presented()
                        override fun onAdImpression() = impression()
                        override fun onAdDismissedFullScreenContent() = end("SDK_DISMISSED")
                        override fun onAdFailedToShowFullScreenContent(error: FullScreenContentError) = end("SDK_SHOW_FAILED_${error.code.name}")
                    }
                    ad.show(activity)
                }
            })
            override fun onAdFailedToLoad(error: LoadAdError) = failed(error.code.name)
        }) else InterstitialAd.load(AdRequest.Builder(GoogleDemoAds.INTERSTITIAL).build(), object: AdLoadCallback<InterstitialAd> {
            override fun onAdLoaded(ad: InterstitialAd) = ready(object: FullscreenCreative {
                override fun destroy() = ad.destroy()
                override fun show(activity: Activity, presented: ()->Unit, impression: ()->Unit, end: (String)->Unit) {
                    ad.adEventCallback = object: InterstitialAdEventCallback {
                        override fun onAdShowedFullScreenContent() = presented()
                        override fun onAdImpression() = impression()
                        override fun onAdDismissedFullScreenContent() = end("SDK_DISMISSED")
                        override fun onAdFailedToShowFullScreenContent(error: FullScreenContentError) = end("SDK_SHOW_FAILED_${error.code.name}")
                    }
                    ad.show(activity)
                }
            })
            override fun onAdFailedToLoad(error: LoadAdError) = failed(error.code.name)
        })
    }
}
