package com.kineticmusic.pendulum.privacy

import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow

enum class ConsentStage { NOT_STARTED, UPDATING, FORM_IF_REQUIRED, RESOLVED_CAN_REQUEST_ADS, RESOLVED_NO_ADS, RECOVERABLE_ERROR }
data class ConsentState(val stage: ConsentStage = ConsentStage.NOT_STARTED,
    val canRequestAds: Boolean = false, val privacyRequired: Boolean = false,
    val formOpen: Boolean = false, val updates: Int = 0, val forms: Int = 0)

/** All calls and SDK callbacks run on main. No persisted imitation of UMP consent. */
interface ConsentDriver {
    fun eligible(): Boolean
    fun privacyRequired(): Boolean
    fun update(done: (Boolean) -> Unit)
    fun requiresForm(): Boolean = true
    // Driver rechecks the current foreground host after asynchronous loading.
    fun form(options: Boolean, done: (Boolean) -> Unit): Boolean
}
class ConsentCoordinator(private val driver: ConsentDriver) {
    private val mutable = MutableStateFlow(ConsentState())
    val state = mutable.asStateFlow()
    private var started = false
    private var updating = false
    private var pendingForm = false
    private var generation = 0
    private var disposed = false
    private var safe = false
    fun foregroundSafe(value: Boolean) { safe = value; if (safe) drain() }
    fun start(retry: Boolean = false) {
        if (disposed || updating || (started && !retry) || mutable.value.formOpen) return
        started = true; updating = true
        val token = ++generation
        val updates = mutable.value.updates + 1
        var delivered = false
        driver.update { success ->
            if (!disposed && token == generation && !delivered) {
                delivered = true; updating = false
                mutable.value = mutable.value.copy(updates = updates)
                pendingForm = success && driver.requiresForm()
                refresh(if (!success) ConsentStage.RECOVERABLE_ERROR else if (pendingForm) ConsentStage.FORM_IF_REQUIRED else null)
                drain()
            }
        }
        // UMP permits a previous valid grant after requestConsentInfoUpdate is invoked.
        if (updating) {
            // Publish prior-session SDK eligibility only AFTER invoking the official update.
            mutable.value = mutable.value.copy(updates = updates)
            refresh(ConsentStage.UPDATING)
        }
    }
    private fun refresh(stage: ConsentStage? = null) {
        val allowed = started && driver.eligible()
        mutable.value = mutable.value.copy(canRequestAds = allowed, privacyRequired = driver.privacyRequired(),
            stage = stage ?: if (allowed) ConsentStage.RESOLVED_CAN_REQUEST_ADS else ConsentStage.RESOLVED_NO_ADS)
    }
    private fun drain() {
        if (!safe || !pendingForm || updating || disposed || mutable.value.formOpen) return
        pendingForm = false
        if (!driver.requiresForm()) { refresh(); return }
        open(false)
    }
    fun privacyOptions() {
        if (!disposed && safe && !updating && !mutable.value.formOpen && mutable.value.privacyRequired) open(true)
    }
    private fun open(options: Boolean) {
        val token = generation
        mutable.value = mutable.value.copy(formOpen = true, forms = mutable.value.forms + 1)
        var delivered = false
        val accepted = driver.form(options) { success ->
            if (!disposed && token == generation && !delivered) {
                delivered = true
                mutable.value = mutable.value.copy(formOpen = false)
                if (!success && !safe && !options) {
                    pendingForm = true
                    refresh(ConsentStage.FORM_IF_REQUIRED)
                } else refresh(if (success) null else ConsentStage.RECOVERABLE_ERROR)
            }
        }
        if (!accepted) { mutable.value = mutable.value.copy(formOpen = false); pendingForm = !options }
    }
    fun dispose() { disposed = true; generation++; pendingForm = false }
}

enum class AdsState { DISABLED, CONSENT_PENDING, INITIALIZING, READY, FAILED }
interface AdsSdkGateway { suspend fun initialize() }
class AdSdkInitializationCoordinator(private val gateway: AdsSdkGateway) {
    var state = AdsState.DISABLED; private set
    private val attempted = java.util.concurrent.atomic.AtomicBoolean(false)
    private var disposed = false
    private var eligible = false
    private var initialized = false
    suspend fun update(configured: Boolean, consent: Boolean, initializationPolicyApproved: Boolean) {
        eligible = !disposed && configured && initializationPolicyApproved && consent
        if (disposed || !configured || !initializationPolicyApproved) { state = AdsState.DISABLED; return }
        if (!consent) { state = AdsState.CONSENT_PENDING; return }
        if (initialized) { state = AdsState.READY; return }
        if (!attempted.compareAndSet(false,true)) return
        state = AdsState.INITIALIZING
        try {
            gateway.initialize(); initialized = true
            state = if (disposed) AdsState.DISABLED else if (eligible) AdsState.READY else AdsState.CONSENT_PENDING
        }
        catch (_: kotlinx.coroutines.TimeoutCancellationException) { state = AdsState.FAILED }
        catch (e: kotlinx.coroutines.CancellationException) { state = AdsState.DISABLED; throw e }
        catch (_: Exception) { state = AdsState.FAILED }
    }
    fun dispose() { disposed=true; eligible=false; state=AdsState.DISABLED }
}
