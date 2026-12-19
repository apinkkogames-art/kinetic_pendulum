package com.kineticmusic.pendulum.ads

/** One opportunity per genuine fresh task/activity entry, never per resume. */
class AppEntryBoundary {
    var prepared = false; private set
    var active = false; private set
    var consumed = false; private set
    private var onboarding = false
    private var firstEver = true
    private var deadline = 0L
    private var drawn = false
    val onboarded get() = onboarding
    fun prepare(firstEver: Boolean, now: Long = 0): Boolean {
        if (active) return false
        prepared = true; active = true; consumed = false; drawn = false; this.firstEver = firstEver
        deadline = now + STARTUP_BUDGET_MS
        return true
    }
    fun firstFrame(now: Long): Boolean {
        if(!active || drawn) return false
        drawn=true;deadline=now+STARTUP_BUDGET_MS
        return true
    }
    fun onboarding(completed: Boolean) { onboarding = completed }
    fun remaining(now: Long) = (deadline-now).coerceAtLeast(0)
    fun canLoad(now: Long = 0) = active && !consumed && !firstEver && onboarding && remaining(now)>0
    fun claim(eligible: Boolean, ready: Boolean, safe: Boolean, now: Long = 0): Boolean {
        if (!active || consumed || firstEver || !onboarding || !drawn || now<deadline || !eligible || !ready || !safe) return false
        consumed = true
        return true
    }
    fun close() { active = false }
    companion object { const val STARTUP_BUDGET_MS = 4_000L }
}
