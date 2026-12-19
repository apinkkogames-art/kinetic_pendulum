package com.kineticmusic.pendulum.ads

/** No Android/SDK/UI dependency. Time is monotonic in-process; restore is conservative. */
interface AdClock { fun now(): Long }
enum class FullscreenPlacement { NORMAL, EXPORT, RECORDING, APP_OPEN }
enum class AdSkip { NONE, CONSENT, UNSAFE, NOT_READY, ALREADY_SHOWING, SHARED_GAP, FULLSCREEN_15S, FAILED_ATTEMPT, NORMAL_GAP, ACTIONS, CAP, DUPLICATE, EXPIRED, NOT_LOADING, WARM_PROCESS, FIRST_LAUNCH, CLOCK }
data class AdHistory(val checkpoint: Long = 0, val normal: Long = 0, val ended: Long = 0,
    val impressions: List<Long> = emptyList(), val actions: Int = 0,
    val engaged: Boolean = false, val inFlight: Boolean = false, val consumed: Set<String> = emptySet(),
    val blockedUntil: Long = 0, val recordingEnded: Long = 0, val sessionEnded: Long = ended,
    val appOpenEnded: Long = 0, val lastFullscreenImpression: Long = ended, val retryAfter: Long = 0)
data class AdMoment(val eligible: Boolean, val safe: Boolean, val cachedAt: Long?,
    val natural: Boolean = false, val loading: Boolean = false, val awayMs: Long = 0,
    val firstLaunch: Boolean = true, val coldStart: Boolean = false, val entries: Int = 0)

class AdPolicy(private val clock: AdClock, restored: AdHistory = AdHistory(),
    private val interruptedRecoveryMs: Long = HOUR, private val persist: (AdHistory)->Unit = {}) {
    private var history = restored
    private var showing: String? = null
    private var placement: FullscreenPlacement? = null
    private var presented = false
    private var impressed = false
    private val rollbackUntil = maxOf(restored.blockedUntil,
        if (restored.checkpoint > clock.now()) clock.now()+HOUR
        else if(restored.inFlight) clock.now()+interruptedRecoveryMs else 0)
    val snapshot get() = history
    val isShowing get() = showing != null
    init {
        if (restored.inFlight) history = restored.copy(ended = clock.now(), inFlight = false, actions = 0)
        // Persist recovery once: a second process must not bypass or repeatedly extend it.
        if (rollbackUntil != restored.blockedUntil || restored.inFlight) {
            history = history.copy(blockedUntil = rollbackUntil)
            save()
        }
    }
    fun completed(id: String, meaningfulActions: Int = 1) {
        val key = "work:$id"
        if (key !in history.consumed) {
            history = history.copy(actions = (history.actions + meaningfulActions.coerceIn(1,2)).coerceAtMost(2), engaged = true,
                consumed = (history.consumed + key).toList().takeLast(512).toSet()); save()
        }
    }
    fun reason(kind: FullscreenPlacement, moment: AdMoment): AdSkip {
        val now = clock.now()
        if (!moment.eligible) return AdSkip.CONSENT
        if (!moment.safe) return AdSkip.UNSAFE
        if (kind != FullscreenPlacement.APP_OPEN && !moment.natural) return AdSkip.UNSAFE
        if (isShowing) return AdSkip.ALREADY_SHOWING
        if (now < rollbackUntil) return AdSkip.CLOCK
        // Every verified recording bypasses ALL 90s clocks. Universal anti-repeat
        // spacing is measured from the official SDK impression, never dismissal.
        if (kind != FullscreenPlacement.APP_OPEN && history.lastFullscreenImpression > 0 && now - history.lastFullscreenImpression < CROSS_FORMAT) return AdSkip.FULLSCREEN_15S
        if (now < history.retryAfter) return AdSkip.FAILED_ATTEMPT
        if (kind != FullscreenPlacement.APP_OPEN && history.impressions.count { now - it < HOUR } >= 8) return AdSkip.CAP
        if (kind in listOf(FullscreenPlacement.NORMAL, FullscreenPlacement.EXPORT) &&
            history.sessionEnded > 0 && now - history.sessionEnded < SHARED) return AdSkip.SHARED_GAP
        if (moment.cachedAt == null) return AdSkip.NOT_READY
        if (now < moment.cachedAt || now - moment.cachedAt >= if (kind == FullscreenPlacement.APP_OPEN) FOUR_HOURS else HOUR) return AdSkip.EXPIRED
        if (kind == FullscreenPlacement.APP_OPEN) {
            // 08C owner revision: first entry belongs to onboarding/consent. From
            // entry two, App Open does not require completed musical work.
            if (moment.firstLaunch) return AdSkip.FIRST_LAUNCH
            if (!moment.coldStart) return AdSkip.WARM_PROCESS
            if (!moment.loading) return AdSkip.NOT_LOADING
            if (moment.entries < 2) return AdSkip.FIRST_LAUNCH
        } else {
            // Valid recording includes a musical performance. Automatic completion
            // must not fabricate a manual Stop or require a second recording.
            if (kind != FullscreenPlacement.RECORDING && history.actions < if (history.impressions.isEmpty()) 1 else 2) return AdSkip.ACTIONS
            if (kind == FullscreenPlacement.NORMAL && history.normal > 0 && now - history.normal < NORMAL) return AdSkip.NORMAL_GAP
        }
        return AdSkip.NONE
    }
    /** Consume every opportunity, including a skip. No late ad over the destination. */
    fun begin(id: String, kind: FullscreenPlacement, moment: AdMoment): AdSkip {
        if (id in history.consumed) return AdSkip.DUPLICATE
        history = history.copy(consumed = (history.consumed + id).toList().takeLast(512).toSet())
        val reason = reason(kind, moment)
        if (reason == AdSkip.NONE) {
            showing = id; placement = kind; presented = false; impressed = false
            history = history.copy(inFlight = true)
        }
        save()
        return reason
    }
    fun presented(id: String) {
        if (showing != id || presented) return
        presented = true
        save()
    }
    fun impression(id: String) {
        if (showing != id || impressed) return
        presented(id); impressed = true
        history = history.copy(ended = clock.now(), lastFullscreenImpression = clock.now(),
            normal = if(placement == FullscreenPlacement.NORMAL) clock.now() else history.normal,
            recordingEnded = if(placement == FullscreenPlacement.RECORDING) clock.now() else history.recordingEnded,
            sessionEnded = if(placement != FullscreenPlacement.RECORDING) clock.now() else history.sessionEnded,
            appOpenEnded = if(placement == FullscreenPlacement.APP_OPEN) clock.now() else history.appOpenEnded)
        if (placement != FullscreenPlacement.APP_OPEN) history = history.copy(
            impressions = history.impressions.filter { clock.now() - it < HOUR } + clock.now(), actions = 0)
        save()
    }
    fun end(id: String) {
        if (showing != id) return
        showing = null; placement = null
        // Failure is not an impression. Bound rapid failures without a 90s clock.
        history = history.copy(inFlight = false, retryAfter = if(!impressed) clock.now()+1_000 else history.retryAfter)
        save()
    }
    private fun save() { history = history.copy(checkpoint = clock.now()); persist(history) }
    companion object { const val SHARED = 90_000L; const val NORMAL = 90_000L; const val CROSS_FORMAT = 15_000L; const val HOUR = 3_600_000L; const val FOUR_HOURS = 4 * HOUR }
}

/** canRequestAds never identifies PA/NPA/LTD. No app-persisted consent. */
class AdConsentGate {
    @Volatile var eligible = false; private set
    var generation = 0; private set
    private var revision = -1
    fun update(updateCalled: Boolean, flowPending: Boolean, sdkEligible: Boolean, revision: Int): Boolean {
        val next = updateCalled && !flowPending && sdkEligible
        val changed = next != eligible || revision != this.revision
        if (changed) generation++
        eligible = next; this.revision = revision
        return changed
    }
    val servingMode = "SERVING_MODE_UNVERIFIED"
}
