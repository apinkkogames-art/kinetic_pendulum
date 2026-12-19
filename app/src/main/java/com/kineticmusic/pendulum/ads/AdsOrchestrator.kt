package com.kineticmusic.pendulum.ads

import android.app.Activity
import android.content.Context
import android.os.SystemClock
import android.os.Handler
import android.os.Looper
import com.google.android.libraries.ads.mobile.sdk.MobileAds
import com.google.android.libraries.ads.mobile.sdk.initialization.InitializationConfig
import com.google.android.libraries.ads.mobile.sdk.common.RequestConfiguration
import com.kineticmusic.pendulum.BuildConfig
import com.kineticmusic.pendulum.privacy.*
import kotlinx.coroutines.*
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import org.json.JSONObject
import org.json.JSONArray
import java.lang.ref.WeakReference
import java.security.MessageDigest
import kotlin.coroutines.resume

/** Single app-lifetime owner. All policy and SDK callbacks are serialized on main. */
class AdsOrchestrator(private val context: Context, private val currentConsent: ()->Boolean) {
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main.immediate)
    private val main = Handler(Looper.getMainLooper())
    private val journal = context.getSharedPreferences("ads_08b_safety", Context.MODE_PRIVATE)
    private val elapsed = SystemClock.elapsedRealtime()
    private val boot = runCatching { android.provider.Settings.Global.getInt(context.contentResolver, android.provider.Settings.Global.BOOT_COUNT) }.getOrDefault(-1)
    private val sameBoot = boot >= 0 && boot == journal.getInt("boot", -2) && elapsed >= journal.getLong("elapsed", Long.MAX_VALUE)
    private val wall = if (sameBoot) journal.getLong("checkpoint", System.currentTimeMillis()) + elapsed - journal.getLong("elapsed", elapsed) else System.currentTimeMillis()
    private val clock = object: AdClock { override fun now() = wall + SystemClock.elapsedRealtime() - elapsed }
    private val gate = AdConsentGate()
    private val policy = AdPolicy(clock, readHistory()) { writeHistory(it) }
    // Separate persisted policy: export/recording/App Open cannot reset navigation's
    // count, impression clock, hourly budget, work counter or failed-attempt clock.
    private val navigationPolicy = AdPolicy(clock, readHistory("navigation_history")) { writeHistory(it, "navigation_history") }
    private val appOpenPolicy = AdPolicy(clock, readHistory("app_open_history"), interruptedRecoveryMs=0) { writeHistory(it, "app_open_history") }
    private val backCounter = BackTransitionCounter(journal.getLong("back_exits", 0)) {
        journal.edit().putLong("back_exits", it).commit()
    }
    private val loader = GoogleFullscreenLoader()
    private var host = WeakReference<Activity>(null)
    @Volatile private var foreground = false
    private var route = "unknown"
    @Volatile private var safeSurface = false
    @Volatile private var audio = false
    @Volatile private var liveAudio: (()->Boolean)? = null
    // SDK decisions must not wait for a Compose frame/StateFlow collection to observe audio.
    private val audioActive get() = audio || runCatching { liveAudio?.invoke() == true }.getOrDefault(true)
    @Volatile private var dialog = false
    private val overlays = mutableSetOf<Any>()
    @Volatile private var featureSafe = false
    var slotEpoch = 0; private set
    private var routeRevision = 0
    private var awayAt = 0L
    private var awayMs = 0L
    private var firstLaunch = !journal.getBoolean("seen", false)
    private var entries = journal.getInt("entries", 0)
    private var countedEntry = false
    private var coldStart = true
    private var transition = false
    private var loadingOpportunity = false
    private var resumeInteractive = true
    private val entryBoundary = AppEntryBoundary()
    private var startupDone: (()->Unit)? = null
    private var startupDrawn = false
    private var startupContent = false
    private var startupConsentUnavailable = false
    private var startupDecision = false
    private var startupLoadFailure: String? = null
    private val startupDeadline = Runnable {
        startupDecision=true
        maybeStartupAd()
    }
    private val loadingFormats = mutableSetOf<Boolean>()
    private var startupAt = 0L
    private var startupConsentPending = false
    private var consentUpdates = 0
    private var initialized = false
    private var initializationFailed = false
    private var initializeAttempted = false
    private var initTicket = 0
    private var openAd: Pair<FullscreenCreative,Long>? = null
    private var interstitial: Pair<FullscreenCreative,Long>? = null
    private var navigationAd: Pair<FullscreenCreative,Long>? = null
    private var navigationLoading = false
    private val attempts = mutableSetOf<String>()
    private val releases = mutableSetOf<()->Unit>()
    private var finishShowing: (()->Unit)? = null
    private var showingActivity = WeakReference<Activity>(null)
    private val mutable = MutableStateFlow(0)
    val revision = mutable.asStateFlow()
    val fullscreen get() = policy.isShowing || navigationPolicy.isShowing || appOpenPolicy.isShowing
    val servingMode get() = gate.servingMode
    var initializeCount = 0; private set
    var requestCount = 0; private set
    var impressionCount = 0; private set
    val configured get() = BuildConfig.ADS_ENABLED && BuildConfig.ADMOB_APP_ID.isNotEmpty() &&
        (BuildConfig.ADMOB_DEMO_ONLY || BuildConfig.ADS_AUDIENCE != "UNKNOWN")
    val eligible get() = configured && !startupConsentPending && gate.eligible && runCatching { currentConsent() }.getOrDefault(false)
    private val safeRoute get() = safeSurface || featureSafe || (route == "loading" && entryBoundary.active)
    val embeddedAllowed get() = eligible && initialized && foreground && safeRoute && !audioActive && !dialog && overlays.isEmpty() && !fullscreen && !transition && activity() != null
    val adsState get() = when { !configured -> AdsState.DISABLED; !eligible -> AdsState.CONSENT_PENDING
        initialized -> AdsState.READY; initializationFailed -> AdsState.FAILED; initializeAttempted -> AdsState.INITIALIZING; else -> AdsState.DISABLED }
    fun diagnostic(event: String) {
        if (BuildConfig.ADS_QA_DIAGNOSTICS) {
            android.util.Log.d("Ads08B", "$event; init=$initializeCount requests=$requestCount impressions=$impressionCount; $servingMode")
            trace(event, "", "SDK_OR_LIFECYCLE")
        }
    }
    fun trace(event: String, placement: String, reason: String = "", adAgeMs: Long? = null, kind: FullscreenPlacement? = null, opportunityId: String? = null) {
        if (!BuildConfig.ADS_QA_DIAGNOSTICS) return
        val h = when { placement == "IN-08" || placement == "NAV_INVENTORY" -> navigationPolicy.snapshot
            kind == FullscreenPlacement.APP_OPEN || placement == "AO-02" -> appOpenPolicy.snapshot
            else -> policy.snapshot }; val now = clock.now()
        val familyEnd=if(kind == FullscreenPlacement.RECORDING || kind == FullscreenPlacement.APP_OPEN) 0L else h.sessionEnded
        val row = JSONObject().put("timestamp", System.currentTimeMillis()).put("route", route)
            .put("policy_domain", when { placement == "IN-08" || placement == "NAV_INVENTORY" -> "NAVIGATION"; kind == FullscreenPlacement.APP_OPEN || placement == "AO-02" -> "APP_OPEN"; else -> "OUTPUT" })
            .put("entry_count", entries).put("first_launch", firstLaunch).put("sdk_initialized", initialized)
            .put("placement_id", placement).put("event", event).put("reason", reason)
            .put("opportunity_id", opportunityId ?: JSONObject.NULL).put("elapsed_ms", SystemClock.elapsedRealtime())
            .put("since_last_fullscreen_ms", if(h.lastFullscreenImpression==0L) JSONObject.NULL else now-h.lastFullscreenImpression)
            .put("eligible", eligible).put("privacy_generation", gate.generation).put("foreground", foreground)
            .put("safe_surface", safeRoute && !audioActive && !dialog && !transition && overlays.isEmpty())
            .put("ad_age_ms", adAgeMs ?: JSONObject.NULL).put("away_ms", awayMs).put("normal_gap_remaining_ms", if(h.normal == 0L) 0 else (AdPolicy.NORMAL - (now-h.normal)).coerceAtLeast(0))
            .put("shared_gap_remaining_ms", if(familyEnd == 0L) 0 else (AdPolicy.SHARED - (now-familyEnd)).coerceAtLeast(0))
            .put("recording_gap_remaining_ms", 0)
            .put("pid", android.os.Process.myPid()).put("cold_start", coldStart)
            .put("loading_active", entryBoundary.active).put("opportunity_consumed", entryBoundary.consumed)
            .put("session_gap_remaining_ms", if(h.sessionEnded==0L) 0 else (AdPolicy.SHARED-(now-h.sessionEnded)).coerceAtLeast(0))
            .put("cross_format_gap_remaining_ms", if(h.lastFullscreenImpression==0L) 0 else (AdPolicy.CROSS_FORMAT-(now-h.lastFullscreenImpression)).coerceAtLeast(0))
            .put("meaningful_actions_since_impression", h.actions)
            .put("interstitial_impressions_last_hour", h.impressions.count { now-it < AdPolicy.HOUR })
            .put("clock_block_remaining_ms", (h.blockedUntil-now).coerceAtLeast(0))
            .put("journal_same_boot", sameBoot).put("startup_remaining_ms", entryBoundary.remaining(SystemClock.elapsedRealtime()))
        android.util.Log.d("Ads08BR1", row.toString())
        // R6: explicit format/module events; no device IDs, media paths or raw consent.
        val channel = when (placement) { "AO-02" -> "APP_OPEN"; "IN-05" -> "HAND"; "IN-06" -> "FACE"; "INVENTORY" -> "HAND|FACE"; else -> null }
        val qaEvent = when(event) {
            "OPPORTUNITY" -> if(reason == "NONE") "ELIGIBLE" else "SKIP_$reason"
            "PRESENTED" -> "SDK_SHOW"
            "SDK_DISMISSED" -> "DISMISS"
            "LOADING_CLOSED" -> if(reason == "SDK_FINISHED") "CLOSED" else "SKIP_$reason"
            else -> event
        }
        if(channel != null) android.util.Log.d("AdsR6", "$channel: $qaEvent; $row")
    }
    fun transitioning(value: Boolean) {
        if (transition == value) return
        transition = value
        if (value) { clearEmbedded(); slotEpoch++ } else reconcile()
        changed()
    }
    private fun changed() { mutable.value++ }
    private fun activity() = host.get()?.takeUnless { it.isFinishing || it.isDestroyed }
    fun consent(state: ConsentState) {
        startupConsentUnavailable = state.formOpen ||
            state.stage in listOf(ConsentStage.FORM_IF_REQUIRED, ConsentStage.RESOLVED_NO_ADS) ||
            (state.stage == ConsentStage.RECOVERABLE_ERROR && !state.canRequestAds)
        if(state.updates > consentUpdates) startupConsentPending = false
        consentUpdates = state.updates
        val pending = state.formOpen || state.stage in listOf(ConsentStage.NOT_STARTED, ConsentStage.FORM_IF_REQUIRED)
        if (gate.update(state.updates > 0, pending, state.canRequestAds, state.forms)) {
            invalidate()
            diagnostic(if (gate.eligible) "REQUEST_ELIGIBLE" else "REQUEST_INELIGIBLE_OR_PENDING")
        }
        reconcile()
        // Eligibility changes never shorten the owner-requested four-second Lottie.
    }
    /** Only a newly created fresh task calls this, never onResume/rotation. */
    fun prepareStartup() {
        if(fullscreen) return
        firstLaunch=!journal.getBoolean("seen",false)
        if (!entryBoundary.prepare(firstLaunch, SystemClock.elapsedRealtime())) return
        startupDrawn=false;startupContent=false;startupDecision=false;startupDone=null;startupLoadFailure=null
        main.removeCallbacks(startupDeadline)
        countedEntry = true; entries++
        journal.edit().putInt("entries", entries).apply()
        coldStart=true; resumeInteractive=false
        startupConsentPending=!(gate.eligible && runCatching { currentConsent() }.getOrDefault(false))
        startupAt=SystemClock.elapsedRealtime()
        surface("loading",true,false,false)
        loadingOpportunity=true
        trace("TASK_ENTRY_PREPARED", "AO-02", if(firstLaunch) "FIRST_INSTALL_EXCLUDED" else "FRESH_ACTIVITY_ENTRY")
    }
    fun startupOnboarding(completed: Boolean) {
        entryBoundary.onboarding(completed)
        reconcile()
    }
    fun startupFirstFrame(done: ()->Unit) {
        startupDrawn=true
        if(entryBoundary.firstFrame(SystemClock.elapsedRealtime())) {
            trace("LOADING_FIRST_FRAME","AO-02","LOTTIE_4S_STARTED")
            main.postDelayed(startupDeadline,AppEntryBoundary.STARTUP_BUDGET_MS)
        }
        done()
    }
    /** Content may become ready earlier; keep Lottie until the four-second decision. */
    fun startupContentReady(done: ()->Unit) {
        startupContent=true; startupDone=done
        if(!entryBoundary.active && !fullscreen) { finishStartup("LOADING_ALREADY_CLOSED"); return }
        trace("CONTENT_READY", "AO-02", "WAIT_FOUR_SECOND_DECISION")
        reconcile(); maybeStartupAd()
    }
    private fun finishStartup(reason: String) {
        main.removeCallbacks(startupDeadline)
        entryBoundary.close(); loadingOpportunity=false
        // Keep a valid late/unused creative for the next genuine entry only.
        trace("LOADING_CLOSED", "AO-02", reason)
        if(!fullscreen) startupDone?.also { startupDone=null; it() }
    }
    private fun maybeStartupAd() {
        if (!startupDecision || !entryBoundary.active || !startupDrawn || route != "loading") return
        if(!startupContent) { finishStartup("LOCAL_CONTENT_NOT_READY_AT_4S"); return }
        val safe=foreground && activity()!=null && !audioActive && !dialog && overlays.isEmpty() && !transition
        if (!entryBoundary.claim(eligible, openAd!=null && initialized, safe, SystemClock.elapsedRealtime())) {
            finishStartup(when {
                firstLaunch -> "FIRST_LAUNCH"
                startupConsentUnavailable || !eligible -> "CONSENT_NOT_ELIGIBLE_OR_FORM_REQUIRED"
                !configured || initializationFailed -> "SDK_UNAVAILABLE"
                !safe -> "UNSAFE_AT_4S"
                else -> startupLoadFailure ?: "NOT_READY_AT_4S"
            });return
        }
        main.removeCallbacks(startupDeadline)
        show("open:entry:$entries", FullscreenPlacement.APP_OPEN, false, "AO-02", done = {
            finishStartup("SDK_FINISHED")
        })
    }
    fun attach(activity: Activity, audioPlaying: ()->Boolean = { false }) {
        liveAudio=audioPlaying
        val returning=!foreground
        host=WeakReference(activity); foreground=true
        if (returning) {
            attempts.removeAll { it.startsWith("embedded:") || it.startsWith("full:") || it.startsWith("nav:") }
            slotEpoch++
            trace("ENTRY", "AO-02", if(entryBoundary.active) "COLD_LOADING" else "SKIP_WARM_PROCESS")
        }
        changed(); reconcile(); maybeStartupAd()
    }
    fun userLeaving() = Unit
    fun stopped(activity: Activity) = Unit
    fun pause(activity: Activity) {
        if(host.get() !== activity) return
        foreground=false; awayAt=clock.now()
        // SDK fullscreen itself pauses the Activity. All other interruptions close
        // startup permanently, so a permission/background return cannot create a show.
        if(!fullscreen && entryBoundary.active) {
            finishStartup("BACKGROUND_OR_PERMISSION_INTERRUPTION")
        }
        clearEmbedded(); changed()
    }
    fun destroy(activity: Activity) {
        if (showingActivity.get() === activity) finishShowing?.invoke()
        if (host.get() === activity) { host.clear(); liveAudio = null; foreground = false; clearEmbedded(); changed() }
    }
    fun surface(route: String, safe: Boolean, audio: Boolean, dialog: Boolean) {
        if (this.route != route) {
            this.route = route; routeRevision++; attempts.clear(); featureSafe = false; clearEmbedded(); slotEpoch++
            if (route == "loading" && entryBoundary.active) loadingOpportunity = true
            if (route != "loading") { loadingOpportunity = false; entryBoundary.close(); main.removeCallbacks(startupDeadline) }
            if (route !in listOf("loading", "onboarding", "unknown")) {
                resumeInteractive = true
                if(startupAt>0) { trace("INTERACTIVE", "AO-02", "elapsed_ms=${SystemClock.elapsedRealtime()-startupAt}"); startupAt=0 }
                journal.edit().putBoolean("seen", true).apply()
                firstLaunch=false
            }
        }
        val differs = safeSurface != safe || this.audio != audio || this.dialog != dialog
        safeSurface = safe; this.audio = audio; this.dialog = dialog
        if (differs || !embeddedAllowed) clearEmbedded()
        if (differs) changed()
        reconcile()
    }
    fun featureSurface(expectedRoute: String, safe: Boolean) {
        if (route != expectedRoute || featureSafe == safe) return
        featureSafe = safe; clearEmbedded(); slotEpoch++; changed(); reconcile()
    }
    fun overlay(token: Any, open: Boolean) {
        val altered = if (open) overlays.add(token) else overlays.remove(token)
        if (altered) { clearEmbedded(); slotEpoch++; changed(); reconcile() }
    }
    private fun reconcile() {
        if (!eligible || !foreground || activity() == null || audioActive || dialog || overlays.isNotEmpty() || transition) return
        if (!initialized && !initializeAttempted && safeRoute) {
            initializeAttempted = true
            val ticket = ++initTicket
            scope.launch {
                // Check on main immediately before dispatch; init can itself preload.
                if (!eligible || !foreground || !safeRoute || audioActive || dialog) { initializeAttempted = false; return@launch }
                try {
                    val completed = withContext(Dispatchers.IO) {
                        if (!eligible || !foreground || !safeRoute || audioActive || dialog) return@withContext false
                        withTimeout(35_000) {
                            suspendCancellableCoroutine<Unit> { continuation ->
                                initializeCount++; diagnostic("INITIALIZING")
                                MobileAds.initialize(context, InitializationConfig.Builder(BuildConfig.ADMOB_APP_ID)
                                    .setRequestConfiguration(audience()).disableMediationAdapterInitialization().apply {
                                        // SDK layout validation was captured with its popup enabled.
                                        // Official QA-only switch keeps diagnostic balloons off owner controls.
                                        if(BuildConfig.ADMOB_DEMO_ONLY)
                                            setNativeValidatorDisabled()
                                    }.build()) {
                                    if (continuation.isActive) continuation.resume(Unit)
                                }
                            }
                        }
                        true
                    }
                    if (!completed) { initializeAttempted = false; return@launch }
                    if (ticket == initTicket) { initialized = true; changed(); diagnostic("INITIALIZED"); reconcile() }
                } catch (_: Exception) { initializationFailed = true; changed(); diagnostic("INITIALIZATION_FAILED") }
            }
        }
        if (embeddedAllowed) {
            // Separate inventory: App Open never delays Interstitial readiness.
            if(!firstLaunch && entryBoundary.onboarded) preload(true)
            if(route!="loading") { preload(false);preloadNavigation() }
            maybeStartupAd()
        }
    }

    private fun audience(): RequestConfiguration {
        val builder = RequestConfiguration.Builder()
        when (BuildConfig.ADS_AUDIENCE) {
            "CHILD" -> builder.setTagForChildDirectedTreatment(RequestConfiguration.TagForChildDirectedTreatment.TAG_FOR_CHILD_DIRECTED_TREATMENT_TRUE)
            "UNDER_AGE" -> builder.setTagForUnderAgeOfConsent(RequestConfiguration.TagForUnderAgeOfConsent.TAG_FOR_UNDER_AGE_OF_CONSENT_TRUE)
            "GENERAL" -> {
                // Owner declares a general-audience app, not age-verified users.
                builder.setAgeRestrictedTreatment(com.google.android.libraries.ads.mobile.sdk.common.AgeRestrictedTreatment.UNSPECIFIED)
            }
        }
        return builder.build()
    }
    private fun preload(open: Boolean) {
        val cached = if (open) openAd else interstitial
        if (cached != null && clock.now() - cached.second >= if (open) AdPolicy.FOUR_HOURS else AdPolicy.HOUR) {
            cached.first.destroy(); if (open) openAd = null else interstitial = null
        }
        if (!embeddedAllowed || (open && (firstLaunch || !entryBoundary.onboarded)) || (if (open) openAd else interstitial) != null || open in loadingFormats) return
        val key = "full:$open:${gate.generation}:$routeRevision"
        if (!attempts.add(key)) return
        val generation = gate.generation
        loadingFormats.add(open)
        requestCount++; diagnostic("REQUEST_${if(open) "APP_OPEN" else "INTERSTITIAL"}")
        trace(if(open) "LOAD" else "PRELOAD", if(open) "AO-02" else "INVENTORY", "OFFICIAL_SDK_DEMO=${BuildConfig.ADMOB_DEMO_ONLY}")
        try { loader.load(open, { ad -> main.post {
            loadingFormats.remove(open)
            if (!eligible || generation != gate.generation) { ad.destroy(); diagnostic("STALE_CREATIVE"); reconcile() }
            else { if (open) openAd = ad to clock.now() else interstitial = ad to clock.now(); diagnostic("LOADED_${if(open) "APP_OPEN" else "INTERSTITIAL"}"); trace("READY", if(open) "AO-02" else "INVENTORY", "OFFICIAL_SDK_LOADED"); changed(); reconcile() }
        } }, { code -> main.post { loadingFormats.remove(open); diagnostic("FULLSCREEN_LOAD_${if(open) "APP_OPEN" else "INTERSTITIAL"}_$code"); if(open) {startupLoadFailure="APP_OPEN_LOAD_FAILED_$code";trace("LOAD_FAILED","AO-02",code)}; reconcile() } }) }
        catch (_: RuntimeException) { loadingFormats.remove(open); diagnostic("FULLSCREEN_LOAD_UNAVAILABLE"); if(open) startupLoadFailure="APP_OPEN_LOAD_UNAVAILABLE" }
    }
    /** Navigation never consumes the cached creative reserved for a verified output. */
    private fun preloadNavigation() {
        navigationAd?.takeIf { clock.now()-it.second >= AdPolicy.HOUR }?.let { it.first.destroy(); navigationAd=null }
        if(!embeddedAllowed || navigationAd!=null || navigationLoading) return
        val key="nav:${gate.generation}:$routeRevision"
        if(!attempts.add(key)) return
        val generation=gate.generation
        navigationLoading=true;requestCount++
        trace("PRELOAD","NAV_INVENTORY","OFFICIAL_SDK_DEMO=${BuildConfig.ADMOB_DEMO_ONLY}")
        try { loader.load(false, { ad -> main.post {
            navigationLoading=false
            if(!eligible || generation!=gate.generation) ad.destroy()
            else {navigationAd=ad to clock.now();trace("READY","NAV_INVENTORY","OFFICIAL_SDK_LOADED");changed()}
            reconcile()
        } }, { code -> main.post {
            navigationLoading=false;trace("LOAD_FAILED","NAV_INVENTORY",code);reconcile()
        } }) } catch(_: RuntimeException) { navigationLoading=false;trace("LOAD_FAILED","NAV_INVENTORY","UNAVAILABLE") }
    }
    /** Called only after a real committed/verified output, before publishing Result UI. */
    fun verifiedExport(mediaId: String, expectedRoute: String, done: ()->Unit) {
        val token = "export:" + digest(mediaId)
        policy.completed(token)
        show(token, FullscreenPlacement.EXPORT, route == expectedRoute && !audioActive && !dialog, AdOpportunities.exports[expectedRoute] ?: "IN-07", done)
    }
    /** Verified private MP4 after actual capture/mux, before Save/Share destination becomes interactive.
     * Manual Start + Stop are two real recording actions, counted only after successful verification. */
    fun verifiedRecording(sessionId: String, expectedRoute: String, manualStop: Boolean, done: ()->Unit) {
        val id = "recording:" + digest(sessionId)
        trace("VERIFIED_RECORDING", if(expectedRoute=="hand") "IN-05" else "IN-06", "VERIFIED_NEW_FILE;manual_stop=$manualStop", kind=FullscreenPlacement.RECORDING, opportunityId=id)
        policy.completed(id, if(manualStop) 2 else 1)
        show(id, FullscreenPlacement.RECORDING, route == expectedRoute && !audioActive && !dialog,
            if(expectedRoute == "hand") "IN-05" else "IN-06", done)
    }
    fun completedWork(id: String) { policy.completed(id) }
    /** Called once after Back is confirmed and audio has stopped, before committing its route. */
    fun navigationBoundary(source: String, destination: String, done: ()->Unit) {
        val token = backCounter.exit(source, destination)
        trace("BACK_EXIT", "IN-08", "count=${backCounter.total};third=${token != null}")
        if (token == null) { done(); return }
        navigationPolicy.completed(token, 2)
        show(token, FullscreenPlacement.NORMAL, source == route && !audioActive && !dialog,
            "IN-08", done, navigationPolicy)
    }
    fun normalBoundary(id: String, destination: String, done: ()->Unit) {
        // Completed work still contributes to export eligibility. Back advertising
        // now belongs exclusively to navigationBoundary, avoiding a second trigger.
        done()
    }
    private fun show(id: String, kind: FullscreenPlacement, natural: Boolean, placementId: String, done: ()->Unit,
        ownerPolicy: AdPolicy = if(kind == FullscreenPlacement.APP_OPEN) appOpenPolicy else policy) {
        val navigation = ownerPolicy === navigationPolicy
        val ad = (if(navigation) navigationAd else if (kind == FullscreenPlacement.APP_OPEN) openAd else interstitial).takeIf { initialized }
        val host = activity()
        val safe = foreground && host != null && !fullscreen && !audioActive && !dialog && overlays.isEmpty() && !transition && (natural || route == "loading")
        val reason = ownerPolicy.begin(id, kind, AdMoment(eligible, safe, ad?.second, natural,
            route == "loading" && entryBoundary.active && loadingOpportunity, awayMs, firstLaunch, coldStart, entries))
        trace("OPPORTUNITY", placementId, reason.name, ad?.let { clock.now()-it.second }, kind, id)
        if (reason != AdSkip.NONE || ad == null || host == null) { diagnostic("SKIP_$reason"); done(); return }
        if(navigation) navigationAd=null else if (kind == FullscreenPlacement.APP_OPEN) openAd = null else interstitial = null
        clearEmbedded(); changed(); showingActivity = WeakReference(host)
        var ended = false
        var impressed = false
        val finish = {
            if (!ended) {
                ended = true; ownerPolicy.end(id); finishShowing = null; showingActivity.clear()
                runCatching { ad.first.destroy() }; changed(); diagnostic("DISMISSED_OR_FAILED"); trace("ENDED", placementId, "SDK_END", kind=kind, opportunityId=id); done()
                attempts.removeAll { it.startsWith("full:") || it.startsWith("nav:") }; reconcile()
            }
        }
        finishShowing = finish
        trace("SHOW_ATTEMPT", placementId, "OFFICIAL_SDK_SHOW", kind=kind, opportunityId=id)
        try {
            ad.first.show(host, { main.post { if (!ended) { ownerPolicy.presented(id); diagnostic("PRESENTED_$kind"); trace("PRESENTED", placementId, "SDK_SHOW", kind=kind, opportunityId=id) } } },
                { main.post { if (!ended && !impressed) { impressed = true; ownerPolicy.impression(id); impressionCount++; diagnostic("SDK_IMPRESSION_$kind"); trace("SDK_IMPRESSION", placementId, "SDK_IMPRESSION", kind=kind, opportunityId=id) } } },
                { reason -> main.post { trace(reason, placementId, reason, kind=kind, opportunityId=id); finish() } })
        } catch (_: RuntimeException) { trace("SHOW_FAILED", placementId, "RUNTIME_EXCEPTION", kind=kind, opportunityId=id); finish() }
    }
    /** At most one request per placement/route/generation. No retry loop/recomposition load. */
    fun claimEmbedded(placement: String, instance: String = placement): Int? {
        if (!embeddedAllowed || !attempts.add("embedded:$placement:$instance:${gate.generation}:$routeRevision")) return null
        requestCount++; diagnostic("REQUEST_$placement"); trace("REQUESTED", AdOpportunities.embeddedId(placement, instance))
        return gate.generation
    }
    fun valid(generation: Int) = embeddedAllowed && generation == gate.generation
    fun own(release: ()->Unit): ()->Unit { releases.add(release); return { releases.remove(release); release() } }
    private fun clearEmbedded() { val old = releases.toList(); releases.clear(); old.forEach { runCatching { it() } } }
    private fun invalidate() {
        attempts.removeAll { it.startsWith("full:") || it.startsWith("nav:") }
        slotEpoch++
        clearEmbedded(); openAd?.first?.destroy(); openAd = null; interstitial?.first?.destroy(); interstitial = null
        navigationAd?.first?.destroy();navigationAd=null
        changed()
    }
    private fun digest(id: String) = MessageDigest.getInstance("SHA-256").digest(id.toByteArray()).joinToString("") { "%02x".format(it) }
    private fun readHistory(key: String = "history"): AdHistory = runCatching {
        val j = JSONObject(journal.getString(key, "{}")!!)
        val impressions = j.optJSONArray("impressions") ?: JSONArray()
        val consumed = j.optJSONArray("consumed") ?: JSONArray()
        AdHistory(j.optLong("checkpoint"), j.optLong("normal"), j.optLong("ended"),
            List(impressions.length()) { impressions.getLong(it) }, j.optInt("actions"), j.optBoolean("engaged"),
            j.optBoolean("inFlight") || (key!="app_open_history" && !sameBoot && j.optLong("checkpoint") > 0), List(consumed.length()) { consumed.getString(it) }.toSet(), j.optLong("blockedUntil"), j.optLong("recordingEnded"), if(j.has("sessionEnded")) j.optLong("sessionEnded") else j.optLong("ended"), j.optLong("appOpenEnded"), if(j.has("lastFullscreenImpression")) j.optLong("lastFullscreenImpression") else j.optLong("ended"), j.optLong("retryAfter"))
    }.getOrElse { AdHistory(checkpoint = Long.MAX_VALUE) }
    private fun writeHistory(value: AdHistory, key: String = "history") {
        val j = JSONObject().put("checkpoint", value.checkpoint).put("normal", value.normal).put("ended", value.ended)
            .put("impressions", JSONArray(value.impressions)).put("actions", value.actions).put("engaged", value.engaged)
            .put("inFlight", value.inFlight).put("consumed", JSONArray(value.consumed.toList())).put("blockedUntil", value.blockedUntil).put("recordingEnded", value.recordingEnded).put("sessionEnded", value.sessionEnded).put("appOpenEnded", value.appOpenEnded).put("lastFullscreenImpression", value.lastFullscreenImpression).put("retryAfter", value.retryAfter)
        journal.edit().putString(key, j.toString()).putLong("checkpoint", value.checkpoint)
            .putLong("elapsed", SystemClock.elapsedRealtime()).putInt("boot", boot).commit()
    }
}
