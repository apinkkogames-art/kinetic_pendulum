package com.kineticmusic.pendulum.ui

import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.viewinterop.AndroidView
import androidx.compose.foundation.layout.*
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.google.android.libraries.ads.mobile.sdk.common.*
import com.google.android.libraries.ads.mobile.sdk.nativead.*
import com.kineticmusic.pendulum.PendulumApplication
import com.kineticmusic.pendulum.R
import com.kineticmusic.pendulum.ads.GoogleDemoAds

/** SDK owns asset clicks, media and AdChoices. No clickable Compose parent. */
@Composable internal fun NativeAdSlot(placement: String, slotKey: String = placement, layout: NativeAdLayout = NativeAdLayout.STANDARD) {
    val context = LocalContext.current
    val ads = (context.applicationContext as PendulumApplication).privacy.ads
    val revision by ads.revision.collectAsStateWithLifecycle()
    val eventId = com.kineticmusic.pendulum.ads.AdOpportunities.embeddedId(placement, slotKey)
    val fontScale = LocalDensity.current.fontScale
    var ad by remember(placement, slotKey) { mutableStateOf<NativeAd?>(null) }
    val allowed = ads.embeddedAllowed
    @Suppress("UNUSED_VARIABLE") val observe = revision
    DisposableEffect(ads, allowed, placement, slotKey, ads.slotEpoch) {
        var removed = false
        var owned: NativeAd? = null
        val generation = ads.claimEmbedded(placement, slotKey)
        val release = ads.own { removed = true; owned?.destroy(); owned = null; ad = null }
        if (generation != null) runCatching { NativeAdLoader.load(NativeAdRequest.Builder(GoogleDemoAds.NATIVE,
            listOf(NativeAd.NativeAdType.NATIVE)).build(), object: NativeAdLoaderCallback {
            override fun onNativeAdLoaded(nativeAd: NativeAd) {
                android.os.Handler(android.os.Looper.getMainLooper()).post {
                    if (removed || !ads.valid(generation)) nativeAd.destroy()
                    else { owned = nativeAd; ad = nativeAd; ads.diagnostic("LOADED_NATIVE_$placement"); ads.trace("LOADED", eventId, "SDK_NATIVE") }
                }
            }
            override fun onAdFailedToLoad(error: LoadAdError) {
                ads.diagnostic("NATIVE_LOAD_${error.code.name}")
                ads.trace("LOAD_FAILED",eventId,error.code.name)
            }
        }) }.onFailure { ads.diagnostic("NATIVE_SDK_UNAVAILABLE") }
        onDispose { release() }
    }
    val creative = ad
    if (allowed && creative != null) key(creative, layout, fontScale) {
        val bounds = Modifier.fillMaxWidth().padding(vertical=if(layout==NativeAdLayout.COMPACT) 8.dp else 12.dp)
        AndroidView(modifier=bounds, factory={ ctx ->
            val (view,media)=buildNativeAdLayout(ctx,creative,layout,fontScale)
            view.tag="native:$eventId:$layout"
            creative.adEventCallback=object: NativeAdEventCallback {
                override fun onAdImpression() { ads.diagnostic("SDK_IMPRESSION_NATIVE_$placement");ads.trace("SDK_IMPRESSION",eventId,"SDK_NATIVE") }
            }
            view.registerNativeAd(creative,media)
            var measured=false
            view.addOnLayoutChangeListener { _,l,t,r,b,_,_,_,_ ->
                if(!measured && r>l && b>t) {
                    measured=true
                    ads.trace("NATIVE_LAYOUT",eventId,"$layout width_px=${r-l} height_px=${b-t} font_scale=$fontScale")
                }
            }
            ads.diagnostic("RENDERED_NATIVE_$placement");ads.trace("RENDERED",eventId,"SDK_NATIVE")
            view
        },onRelease={ runCatching { it.destroy() } })
    }

}

@Composable internal fun AdOverlayBlocker(open: Boolean) {
    val context = LocalContext.current
    val ads = (context.applicationContext as PendulumApplication).privacy.ads
    val token = remember { Any() }
    SideEffect { ads.overlay(token, open) }
    DisposableEffect(ads, token) { onDispose { ads.overlay(token, false) } }
}
