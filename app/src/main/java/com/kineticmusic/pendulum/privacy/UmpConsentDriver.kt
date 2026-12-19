package com.kineticmusic.pendulum.privacy

import android.app.Activity
import android.content.Context
import com.google.android.ump.ConsentInformation
import com.google.android.ump.ConsentRequestParameters
import com.google.android.ump.UserMessagingPlatform
import com.google.android.ump.ConsentDebugSettings
import com.kineticmusic.pendulum.BuildConfig
import java.lang.ref.WeakReference

class UmpConsentDriver(context: Context) : ConsentDriver {
    private val info by lazy { UserMessagingPlatform.getConsentInformation(context.applicationContext) }
    private var host = WeakReference<Activity>(null)
    var safe = false
    var formShowCalls = 0; private set
    // QA-readable SDK outcomes; no consent strings or personal data are recorded.
    var lastUpdateErrorCode: Int? = null; private set
    var lastUpdateErrorMessage: String? = null; private set
    var updateTimedOut = false; private set
    val statusCode get() = info.consentStatus
    fun attach(activity: Activity) { host = WeakReference(activity) }
    fun detach(activity: Activity) { if (host.get() === activity) { host.clear(); safe = false } }
    private fun activity() = host.get()?.takeUnless { it.isFinishing || it.isDestroyed || !safe }
    override fun eligible() = info.canRequestAds()
    override fun privacyRequired() = info.privacyOptionsRequirementStatus == ConsentInformation.PrivacyOptionsRequirementStatus.REQUIRED
    override fun requiresForm() = info.consentStatus == ConsentInformation.ConsentStatus.REQUIRED
    override fun update(done: (Boolean) -> Unit) {
        val activity = activity() ?: return done(false)
        val handler=android.os.Handler(android.os.Looper.getMainLooper())
        lastUpdateErrorCode=null; lastUpdateErrorMessage=null; updateTimedOut=false
        var completed=false
        val timeout=Runnable { if(!completed) { updateTimedOut=true; completed=true; done(false) } }
        fun finish(success: Boolean) { if(!completed) { completed=true; handler.removeCallbacks(timeout); done(success) } }
        handler.postDelayed(timeout,15_000)
        val parameters = ConsentRequestParameters.Builder()
        if (BuildConfig.ADS_AUDIENCE in listOf("CHILD", "UNDER_AGE")) parameters.setTagForUnderAgeOfConsent(true)
        // Official test-device/geography mechanism, QA-only, never reset real consent.
        if (BuildConfig.DEBUG && BuildConfig.ADS_TEST_ENABLED && BuildConfig.UMP_DEBUG_GEOGRAPHY != "NONE") {
            val debug = ConsentDebugSettings.Builder(activity)
            BuildConfig.UMP_TEST_DEVICES.split(',').filter { it.isNotBlank() }.forEach { debug.addTestDeviceHashedId(it) }
            debug.setDebugGeography(when(BuildConfig.UMP_DEBUG_GEOGRAPHY) {
                "EEA" -> ConsentDebugSettings.DebugGeography.DEBUG_GEOGRAPHY_EEA
                "US" -> ConsentDebugSettings.DebugGeography.DEBUG_GEOGRAPHY_REGULATED_US_STATE
                else -> ConsentDebugSettings.DebugGeography.DEBUG_GEOGRAPHY_OTHER
            })
            parameters.setConsentDebugSettings(debug.build())
        }
        info.requestConsentInfoUpdate(activity, parameters.build(), { finish(true) }, {
            lastUpdateErrorCode=it.errorCode; lastUpdateErrorMessage=it.message
            finish(false)
        })
    }
    override fun form(options: Boolean, done: (Boolean) -> Unit): Boolean {
        val activity = activity() ?: return false
        if (options) {
            formShowCalls++
            UserMessagingPlatform.showPrivacyOptionsForm(activity) { done(it == null) }
        } else if (info.consentStatus != ConsentInformation.ConsentStatus.REQUIRED || !info.isConsentFormAvailable) done(true)
        else {
            // Split loading/showing so delayed network callbacks cannot open a form
            // over a newly entered camera/editor or an obsolete rotated Activity.
            UserMessagingPlatform.loadConsentForm(activity.applicationContext, { form ->
                if (activity() === activity) { formShowCalls++; form.show(activity) { done(it == null) } }
                else done(false)
            }, { done(false) })
        }
        return true
    }
}
