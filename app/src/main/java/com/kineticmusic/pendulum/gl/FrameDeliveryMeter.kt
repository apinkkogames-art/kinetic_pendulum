package com.kineticmusic.pendulum.gl

import com.kineticmusic.pendulum.visual.FrameDelivery
import kotlin.math.ceil

data class VisualFrameStatus(
    val displayHz: Double? = null, val supportedHz: List<Double> = emptyList(),
    val effectiveFps: Double = 30.0, val measuredGlFps: Double? = null,
    val p50Ms: Double? = null, val p95Ms: Double? = null,
    val limited: Boolean = false, val probing: Boolean = false
)

/** One bounded write per GL callback. Copy under lock, sort only on Default dispatcher.
 * Start-to-start includes framework swap/scheduling; GL work excludes swap. No present claim.
 */
internal class FrameDeliveryMeter {
    private val intervals = LongArray(512)
    private var previous = 0L
    private var count = 0
    private var callbacks = 0
    private var started = 0L
    private var enabled = false
    @Synchronized fun reset(now: Long, active: Boolean) {
        previous = 0; count = 0; callbacks = 0; started = now; enabled = active
    }
    @Synchronized fun record(start: Long) {
        if (!enabled) return
        if (previous > 0 && count < intervals.size) intervals[count++] = start - previous
        previous = start; callbacks++
    }
    fun sample(now: Long, target: Double): FrameDelivery {
        val values: LongArray
        val frames: Int
        val seconds: Double
        synchronized(this) {
            values = intervals.copyOf(count); frames = callbacks
            seconds = (now - started) / 1e9
            count = 0; callbacks = 0; started = now
        }
        values.sort()
        fun p(q: Double) = if (values.isEmpty()) 0.0 else values[(ceil(values.size * q).toInt() - 1).coerceAtLeast(0)] / 1e6
        val longGaps = if (values.isEmpty()) 1.0 else values.count { it > 1.5e9 / target }.toDouble() / values.size
        return FrameDelivery(seconds, frames, if (seconds > 0) frames / seconds else 0.0, p(.5), p(.95), longGaps)
    }
}
