package com.kineticmusic.pendulum.visual

import kotlin.math.abs
import kotlin.math.floor
import kotlin.math.round

enum class AnimationFrameRate {
    AUTO, FPS_30, FPS_60;
    companion object {
        fun decode(value: String?) = entries.firstOrNull { it.name == value } ?: AUTO
    }
}

/** Callback delivery, NOT presentation/photons. Windows are collected outside audio/DSP. */
data class FrameDelivery(
    val seconds: Double, val callbacks: Int, val fps: Double,
    val p50Ms: Double, val p95Ms: Double, val longGapFraction: Double
)

/** Main-thread policy; inputs are monotonic vsync timestamps and bounded delivery windows.
 * No accumulated music time, Android dependency, sleeping, or catch-up render bursts.
 */
class VisualFramePacing {
    var selection = AnimationFrameRate.AUTO; private set
    var displayHz: Double? = null; private set
    var effectiveFps = 30.0; private set
    var limited = false; private set
    var probing = false; private set
    private var nextFrame = Double.NaN
    private var changedAt = 0L
    private var probeAt = 0L
    private var badWindows = 0
    private var goodWindows = 0
    private var reduced = false

    private fun high() = minOf(60.0, displayHz ?: 30.0)
    private fun low() = minOf(30.0, displayHz ?: 30.0)
    // Auto avoids inherent 1/2-vsync alternation at 90Hz. Explicit 60 still supports it.
    private fun highEligible(): Boolean {
        val hz = displayHz ?: return false
        return hz >= 59.0 && (selection == AnimationFrameRate.FPS_60 || abs(hz / 60 - round(hz / 60)) < .035)
    }
    fun select(value: AnimationFrameRate, now: Long) {
        if (selection == value) return
        selection = value
        restart(now)
    }
    fun display(hz: Double?, now: Long) {
        val safe = hz?.takeIf { it.isFinite() && it in 1.0..1000.0 }
        if (displayHz == safe) return
        displayHz = safe
        restart(now)
    }
    /** Resume/recreate discards stale quality samples, never touches transport. */
    fun restart(now: Long) {
        reduced = false; probing = false; limited = false
        badWindows = 0; goodWindows = 0
        changedAt = now; probeAt = now + PROBE_INTERVAL
        effectiveFps = if (selection != AnimationFrameRate.FPS_30 && highEligible()) high() else low()
        resetCadence()
    }
    fun resetCadence() { nextFrame = Double.NaN }
    fun shouldRequest(frameTimeNanos: Long): Boolean {
        val now = frameTimeNanos.toDouble()
        if (nextFrame.isNaN()) nextFrame = now
        // Tiny rounding tolerance, not a licence to request ahead of a display opportunity.
        if (now + 100_000 < nextFrame) return false
        val period = 1e9 / effectiveFps
        nextFrame += (floor(((now - nextFrame) / period).coerceAtLeast(0.0)) + 1) * period
        return true
    }
    fun observe(sample: FrameDelivery, now: Long) {
        if (sample.seconds !in 1.8..4.5) return // Ignore startup/suspension/perturbed windows.
        val period = 1000 / effectiveFps
        val displayPeriod = 1000 / (displayHz ?: 60.0)
        val healthy = sample.callbacks >= 2 && sample.fps >= effectiveFps * .92 &&
            sample.p95Ms <= period + displayPeriod * .75 && sample.longGapFraction <= .05
        val bad = sample.callbacks < 2 || sample.fps < effectiveFps * .85 ||
            sample.p95Ms > period + displayPeriod * 1.25 || sample.longGapFraction > .10
        goodWindows = if (healthy) goodWindows + 1 else 0
        badWindows = if (bad) badWindows + 1 else 0
        limited = bad
        if (selection == AnimationFrameRate.FPS_30 || !highEligible()) return
        if (effectiveFps > low() + 1) {
            if ((badWindows >= 2 && now - changedAt >= MIN_DWELL) ||
                (probing && now - changedAt >= MIN_DWELL && goodWindows < 2)) {
                effectiveFps = low(); reduced = true; probing = false; limited = true
                changedAt = now; probeAt = now + PROBE_INTERVAL
                goodWindows = 0; badWindows = 0; resetCadence()
            } else if (probing && goodWindows >= 2 && now - changedAt >= MIN_DWELL) {
                probing = false; reduced = false
            }
        } else if (reduced && now >= probeAt && goodWindows >= 2) {
            effectiveFps = high(); probing = true; changedAt = now
            goodWindows = 0; badWindows = 0; resetCadence()
        }
    }
    companion object {
        const val MIN_DWELL = 6_000_000_000L
        const val PROBE_INTERVAL = 30_000_000_000L
    }
}
