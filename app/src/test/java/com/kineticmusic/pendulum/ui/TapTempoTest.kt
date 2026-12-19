package com.kineticmusic.pendulum.ui

import org.junit.Assert.*
import org.junit.Test

class TapTempoTest {
    @Test fun followsBeatAndSmoothsFourRecentIntervals() {
        val tempo = TapTempo()
        assertNull(tempo.tap(1000))
        assertEquals(120, tempo.tap(1500))
        assertEquals(117, tempo.tap(2020))
        assertEquals(120, tempo.tap(2500))
        assertEquals(120, tempo.tap(3000))
    }

    @Test fun ignoresDoubleTapAndResetsAfterPause() {
        val tempo = TapTempo()
        assertNull(tempo.tap(1000))
        assertNull(tempo.tap(1100))
        assertEquals(120, tempo.tap(1500))
        assertNull(tempo.tap(4000))
        assertEquals(60, tempo.tap(5000))
    }
}
