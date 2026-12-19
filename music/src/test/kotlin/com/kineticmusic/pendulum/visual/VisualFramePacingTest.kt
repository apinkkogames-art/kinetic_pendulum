package com.kineticmusic.pendulum.visual

import org.junit.Assert.*
import org.junit.Test

class VisualFramePacingTest {
    private fun policy(hz: Double, mode: AnimationFrameRate) = VisualFramePacing().apply {
        display(hz, 0); select(mode, 0)
    }
    private fun requests(hz: Double, mode: AnimationFrameRate): List<Long> {
        val p = policy(hz, mode)
        return (0 until (hz * 10).toInt()).map { (it * 1e9 / hz).toLong() }.filter(p::shouldRequest)
    }
    @Test fun integerCadencesAreEvenAndCapped() {
        for (hz in listOf(60.0, 120.0)) for (mode in listOf(AnimationFrameRate.FPS_30, AnimationFrameRate.FPS_60)) {
            val times = requests(hz, mode)
            val fps = if (mode == AnimationFrameRate.FPS_30) 30 else 60
            assertEquals(fps * 10, times.size)
            assertTrue(times.zipWithNext { a, b -> b - a }.all { kotlin.math.abs(it - 1e9 / fps) < 2 })
        }
    }
    @Test fun ninetyExplicitSixtyUsesOneTwoCadenceAndAutoPrefersThirty() {
        val times = requests(90.0, AnimationFrameRate.FPS_60)
        assertEquals(600, times.size)
        val gaps = times.zipWithNext { a, b -> (b - a) / 1e6 }
        assertTrue(gaps.any { it in 11.0..11.2 }); assertTrue(gaps.any { it in 22.1..22.3 })
        assertEquals(300, requests(90.0, AnimationFrameRate.AUTO).size)
    }
    @Test fun irregularVsyncDoesNotBurstOrDriftAndNeverExceedsDisplay() {
        val p = policy(144.0, AnimationFrameRate.FPS_60)
        var now = 0L; var count = 0
        repeat(1440) { i ->
            now += if (i % 2 == 0) 6_800_000 else 7_088_889
            if (p.shouldRequest(now)) count++
        }
        assertTrue(count in 599..601)
        val slow = policy(24.0, AnimationFrameRate.FPS_60)
        assertEquals(24.0, slow.effectiveFps, .001)
        slow.display(Double.NaN, now); assertEquals(30.0, slow.effectiveFps, .001)
    }
    @Test fun nineFpsFallsBackHonestlyWithoutClaimingThirty() {
        val p = policy(60.0, AnimationFrameRate.AUTO)
        for (second in listOf(2L, 4L, 6L))
            p.observe(FrameDelivery(2.0, 18, 9.0, 110.0, 140.0, 1.0), second * 1_000_000_000)
        assertEquals(AnimationFrameRate.AUTO, p.selection)
        assertEquals(30.0, p.effectiveFps, .001); assertTrue(p.limited)
        for (second in 8L..40L step 2)
            p.observe(FrameDelivery(2.0, 18, 9.0, 110.0, 140.0, 1.0), second * 1_000_000_000)
        assertFalse(p.probing); assertEquals(30.0, p.effectiveFps, .001)
    }
    @Test fun recoveryRequiresDwellHealthyLowWindowsAndBoundedProbe() {
        val p = policy(60.0, AnimationFrameRate.AUTO)
        val bad = FrameDelivery(2.0, 18, 9.0, 110.0, 140.0, 1.0)
        for (second in listOf(2L, 4L, 6L)) p.observe(bad, second * 1_000_000_000)
        for (second in 8L..34L step 2) p.observe(FrameDelivery(2.0, 60, 30.0, 33.3, 34.0, 0.0), second * 1_000_000_000)
        assertFalse(p.probing)
        p.observe(FrameDelivery(2.0, 60, 30.0, 33.3, 34.0, 0.0), 36_000_000_000)
        assertTrue(p.probing)
        for (second in listOf(38L, 40L, 42L)) p.observe(bad, second * 1_000_000_000)
        assertFalse(p.probing); assertEquals(30.0, p.effectiveFps, .001)
    }
    @Test fun explicitSixtyDegradesAndChoiceDisplayResumeClearStaleCadence() {
        val p = policy(60.0, AnimationFrameRate.FPS_60)
        for (second in listOf(2L, 4L, 6L)) p.observe(FrameDelivery(2.0, 0, 0.0, 0.0, 0.0, 1.0), second * 1_000_000_000)
        assertEquals(AnimationFrameRate.FPS_60, p.selection); assertEquals(30.0, p.effectiveFps, .001)
        p.display(120.0, 7_000_000_000); assertEquals(60.0, p.effectiveFps, .001)
        p.select(AnimationFrameRate.FPS_30, 8_000_000_000); assertEquals(30.0, p.effectiveFps, .001)
        assertTrue(p.shouldRequest(8_000_000_000)); assertFalse(p.shouldRequest(8_001_000_000))
        p.restart(9_000_000_000); assertTrue(p.shouldRequest(9_000_000_000))
        assertEquals(AnimationFrameRate.AUTO, AnimationFrameRate.decode("future"))
        assertEquals(AnimationFrameRate.AUTO, AnimationFrameRate.decode(null))
        assertEquals(AnimationFrameRate.FPS_30, AnimationFrameRate.decode("FPS_30"))
    }
}
