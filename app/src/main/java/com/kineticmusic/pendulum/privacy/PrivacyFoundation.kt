package com.kineticmusic.pendulum.privacy

import android.app.Activity
import com.kineticmusic.pendulum.BuildConfig
import com.kineticmusic.pendulum.PendulumApplication
import kotlinx.coroutines.*
import kotlinx.coroutines.flow.*

/** App lifetime, main-thread orchestration. Never called by audio/GL/camera callbacks. */
class PrivacyFoundation(private val app: PendulumApplication) {
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main.immediate)
    private val driver = UmpConsentDriver(app)
    val consent = ConsentCoordinator(driver)
    private val mutableChoice = MutableStateFlow(TelemetryChoice())
    val choice = mutableChoice.asStateFlow()
    private val mutableStatus = MutableStateFlow("DISABLED")
    val status = mutableStatus.asStateFlow()
    private var gateway = TelemetryGateway(DisabledTelemetry, false)
    val telemetry get() = gateway
    val ads = com.kineticmusic.pendulum.ads.AdsOrchestrator(app) { driver.eligible() }
    val adsState get() = ads.adsState
    val umpStatusCode get() = driver.statusCode
    val umpFormShowCalls get() = driver.formShowCalls
    val umpUpdateErrorCode get() = driver.lastUpdateErrorCode
    val umpUpdateErrorMessage get() = driver.lastUpdateErrorMessage
    val umpUpdateTimedOut get() = driver.updateTimedOut
    private var initialReady = false
    private val firstFrame = CompletableDeferred<Unit>()
    private val initialized = CompletableDeferred<Unit>()
    private var observingExports = false
    private var lastRoute = ""
    private var hostSafe = false
    private var uiSafe = false
    private var settingsSafe = true
    private var startupTrace: TraceHandle? = null
    private var startupComplete = false
    private var refreshStartup = true
    init {
        // Reporting SDKs are removed. Legacy hooks stay inert; ad consent is independent.
        scope.launch {
            firstFrame.await()
            initialReady = true
            initialized.complete(Unit)
        }
        scope.launch { consent.state.collect {
            if(BuildConfig.ADS_QA_DIAGNOSTICS) android.util.Log.d("Privacy08A", "UMP stage=${it.stage} updates=${it.updates} forms=${it.forms}; eligible=${it.canRequestAds}")
            ads.consent(it)
        } }
    }
    fun host(activity: Activity, safe: Boolean) {
        driver.attach(activity); hostSafe = safe; updatePresentation()
    }
    fun uiSafe(value: Boolean) { uiSafe=value; updatePresentation() }
    fun settingsSafe(value: Boolean) { settingsSafe=value; updatePresentation() }
    fun firstFrameDrawn() { firstFrame.complete(Unit); updatePresentation(); ads.consent(consent.state.value) }
    fun newStartup() { refreshStartup = true }
    private fun updatePresentation() {
        val allowed=firstFrame.isCompleted && hostSafe && uiSafe && settingsSafe
        driver.safe=allowed; consent.foregroundSafe(allowed)
        if(allowed && BuildConfig.ADMOB_APP_ID.isNotEmpty()) {
            val retry = refreshStartup; refreshStartup = false
            consent.start(retry = retry)
        }
    }
    fun detach(activity: Activity) { hostSafe=false; driver.detach(activity); consent.foregroundSafe(false) }
    fun retry() { consent.start(retry = true) }
    // Compatibility for historical QA callers; telemetry cannot be enabled in this app.
    @Suppress("UNUSED_PARAMETER")
    fun collection(analytics: Boolean? = null, diagnostics: Boolean? = null) = Unit
    fun route(route: String) {
        if (lastRoute == route) return
        val old = lastRoute; lastRoute = route
        if (route !in listOf("loading","onboarding")) {
            startupTrace?.stop(); startupTrace=null; startupComplete=true
        }
        val feature = when (route) { "composer" -> Feature.COMPOSER; "hand" -> Feature.HAND; "face" -> Feature.FACE; "songs" -> Feature.SONGS; else -> null }
        if (feature != null && old == "home") telemetry.event(SafeEvent(ProductEvent.HOME_FEATURE_SELECT, feature))
        if (route == "composer") telemetry.event(SafeEvent(ProductEvent.COMPOSER_OPEN, Feature.COMPOSER))
    }
    fun observeExports() {
        if (observingExports) return
        observingExports = true
        scope.launch {
            initialized.await()
            var observer: ExportTelemetry? = null
            app.wavExports.state.map { Triple(it.stage, it.result != null && it.uri != null,
                it.stage.name in listOf("RENDERING","SAVING")) }.distinctUntilChanged().collect { (stage, verified, active) ->
                if (observer == null) observer = ExportTelemetry(telemetry, ExportType.WAV)
                observer!!.stage(active, when (stage.name) { "SUCCESS" -> Outcome.SUCCESS; "ERROR" -> Outcome.FAILED; "CANCELLED" -> Outcome.CANCELLED; else -> null }, verified)
            }
        }
        scope.launch {
            initialized.await()
            var observer: ExportTelemetry? = null
            app.mp4Exports.state.map { Triple(it.stage, it.result != null && it.uri != null, it.active) }.distinctUntilChanged().collect { (stage, verified, active) ->
                if (observer == null) observer = ExportTelemetry(telemetry, ExportType.MP4)
                observer!!.stage(active, when (stage.name) { "SUCCESS" -> Outcome.SUCCESS; "ERROR" -> Outcome.FAILED; "CANCELLED" -> Outcome.CANCELLED; else -> null }, verified)
            }
        }
    }
}
