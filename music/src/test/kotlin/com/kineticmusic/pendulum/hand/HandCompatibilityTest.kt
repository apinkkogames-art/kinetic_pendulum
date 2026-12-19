package com.kineticmusic.pendulum.hand

import org.junit.Assert.*
import org.junit.Test

class HandCompatibilityTest {
    @Test fun coldSpikeAndVeryOldFramesNeverEnableCompatibility() {
        val gate=HandLatencyGate()
        for(age in listOf(300.0,50.0,200.0,210.0,60.0,600.0,Double.NaN))assertFalse(gate.observe(age))
    }
    @Test fun fourGenuinelySlowResultsEnableBoundedSessionProfile() {
        val gate=HandLatencyGate()
        repeat(3) {assertFalse(gate.observe(220.0))}
        assertTrue(gate.observe(220.0));assertTrue(gate.observe(40.0))
        assertFalse(HandLatencyGate().compatibility)
    }
    @Test fun fallbackAcceptsRealDelayedFramesWithoutChangingModernProfile() {
        val fast=StableGestureStateMachine(7,HandSettings())
        val fallback=StableGestureStateMachine(7,HandSettings(),StrumThresholds(maxAgeUs=450_000,maxGapUs=450_000,lossUs=700_000))
        for(t in listOf(0L,250_000L)) {
            assertNull(fast.accept(HandFixtures.frame(2,t),t+250_000).chord)
            fallback.accept(HandFixtures.frame(2,t),t+250_000)
        }
        assertNotNull(fallback.heldChord)
        assertEquals(180_000L,fast.thresholds.maxAgeUs)
    }
    @Test fun fallbackNeverPlaysVeryStaleInput() {
        val m=StableGestureStateMachine(7,HandSettings(),StrumThresholds(maxAgeUs=450_000,maxGapUs=450_000,lossUs=700_000))
        for(t in listOf(0L,250_000L))assertNull(m.accept(HandFixtures.frame(2,t),t+450_001).chord)
        assertNull(m.heldChord)
    }
}
