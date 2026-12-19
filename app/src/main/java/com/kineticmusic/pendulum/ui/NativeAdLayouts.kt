package com.kineticmusic.pendulum.ui

import android.content.Context
import android.util.TypedValue
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView
import androidx.compose.ui.graphics.toArgb
import com.google.android.libraries.ads.mobile.sdk.nativead.*
import com.google.android.libraries.ads.mobile.sdk.common.AdChoicesView
import com.kineticmusic.pendulum.R

internal enum class NativeAdLayout { STANDARD, COMPACT }

/** SDK asset tree. Compact native omits optional main media; registerNativeAd accepts null MediaView. */
internal fun buildNativeAdLayout(context: Context, ad: NativeAd, layout: NativeAdLayout, fontScale: Float): Pair<NativeAdView,MediaView?> {
    val density=context.resources.displayMetrics.density
    fun dp(value: Int)=(value*density).toInt()
    fun text(value: String?, size: Float)=TextView(context).apply {
        this.text=value;setTextColor(White.toArgb())
        setTextSize(TypedValue.COMPLEX_UNIT_PX,size*density*fontScale)
    }
    val view=NativeAdView(context)
    val content=LinearLayout(context).apply {
        orientation=LinearLayout.VERTICAL
        setPadding(dp(if(layout==NativeAdLayout.STANDARD) 16 else 12),dp(12),dp(if(layout==NativeAdLayout.STANDARD) 16 else 12),dp(12))
        setBackgroundColor(Ink.toArgb())
    }
    view.addView(content,ViewGroup.LayoutParams(-1,-2))
    if(layout==NativeAdLayout.STANDARD) {
        val media=MediaView(context).apply { imageScaleType=ImageView.ScaleType.CENTER_INSIDE }
        fun label(value: String?, size: Float=14f)=text(value,size).apply { setPadding(0,dp(6),0,dp(6));content.addView(this) }
        label(context.getString(R.string.ad_attribution),12f)
        val choices=AdChoicesView(context);content.addView(choices,LinearLayout.LayoutParams(dp(48),dp(48)));view.adChoicesView=choices
        view.headlineView=label(ad.headline,17f)
        ad.icon?.drawable?.let { icon ->
            val image=ImageView(context).apply { setImageDrawable(icon) };content.addView(image,LinearLayout.LayoutParams(dp(48),dp(48)));view.iconView=image
        }
        if(ad.mediaContent!=null) { content.addView(media,LinearLayout.LayoutParams(-1,dp(160)));media.mediaContent=ad.mediaContent } else media.visibility=View.GONE
        ad.body?.let { view.bodyView=label(it) }
        ad.advertiser?.let { view.advertiserView=label(it,12f) }
        ad.callToAction?.let { view.callToActionView=label(it).apply { minHeight=dp(48);setTextColor(Highlight.toArgb()) } }
        return view to media
    }
    // Compact icon/text native: optional main media is omitted, not hidden or shrunk.
    val header=LinearLayout(context).apply { gravity=Gravity.CENTER_VERTICAL }
    header.addView(text(context.getString(R.string.ad_attribution),12f),LinearLayout.LayoutParams(-2,-2).apply { marginEnd=dp(8) })
    val advertiser=text(ad.advertiser,12f).apply { setTextColor(Secondary.toArgb());maxLines=1 }
    header.addView(advertiser,LinearLayout.LayoutParams(0,-2,1f));if(ad.advertiser!=null) view.advertiserView=advertiser
    val choices=AdChoicesView(context);header.addView(choices,LinearLayout.LayoutParams(dp(48),dp(48)));view.adChoicesView=choices
    content.addView(header,LinearLayout.LayoutParams(-1,dp(48)))
    // Owner-selected medium height: 24dp padding + 48dp header + 88dp asset row = 160dp.
    // Text may grow with accessibility scale instead of being clipped to a fixed height.
    val row=LinearLayout(context).apply { gravity=Gravity.CENTER_VERTICAL;minimumHeight=dp(88) }
    ad.icon?.drawable?.let { icon ->
        val image=ImageView(context).apply { setImageDrawable(icon);scaleType=ImageView.ScaleType.CENTER_INSIDE }
        row.addView(image,LinearLayout.LayoutParams(dp(56),dp(56)).apply { marginEnd=dp(8) });view.iconView=image
    }
    val title=text(ad.headline,14f).apply { maxLines=4 }
    row.addView(title,LinearLayout.LayoutParams(0,-2,1f));view.headlineView=title
    ad.callToAction?.let {
        val action=text(it,14f).apply { minHeight=dp(48);gravity=Gravity.CENTER;setTextColor(Highlight.toArgb());maxLines=2 }
        row.addView(action,LinearLayout.LayoutParams(dp(88),-2).apply { marginStart=dp(8) });view.callToActionView=action
    }
    content.addView(row,LinearLayout.LayoutParams(-1,-2))
    return view to null
}
