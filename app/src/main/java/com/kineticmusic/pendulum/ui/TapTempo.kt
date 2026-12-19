package com.kineticmusic.pendulum.ui

import android.os.SystemClock
import androidx.compose.foundation.layout.*
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.kineticmusic.pendulum.R

/** A short, bounded beat history. Only completed taps change the composition. */
internal class TapTempo {
    private var previousMs: Long? = null
    private val intervals = ArrayDeque<Long>()

    fun tap(nowMs: Long): Int? {
        val previous = previousMs
        if (previous == null || nowMs < previous || nowMs - previous > 2_000L) {
            intervals.clear()
            previousMs = nowMs
            return null
        }
        val elapsed = nowMs - previous
        if (elapsed < 333L) return null // Ignore accidental double taps.
        previousMs = nowMs
        intervals.addLast(elapsed)
        if (intervals.size > 4) intervals.removeFirst()
        val sorted = intervals.sorted()
        val middle = (sorted[(sorted.size - 1) / 2] + sorted[sorted.size / 2]) / 2.0
        return (60_000.0 / middle).toInt().coerceIn(30, 180)
    }
}

@Composable internal fun TapTempoControl(currentBpm: Int, onTempo: (Int)->Unit) {
    val detector = remember { TapTempo() }
    var tapping by remember { mutableStateOf(false) }
    Row(Modifier.fillMaxWidth().padding(vertical=4.dp),verticalAlignment=Alignment.CenterVertically,
        horizontalArrangement=Arrangement.spacedBy(12.dp)) {
        Column(Modifier.weight(1f)) {
            Text(stringResource(R.string.tap_tempo),color=White,fontSize=12.sp)
            Text(stringResource(if(tapping) R.string.tap_tempo_next else R.string.tap_tempo_hint),
                color=Secondary,fontSize=11.sp)
        }
        StudioOutlineButton(onClick={
            val bpm = detector.tap(SystemClock.elapsedRealtime())
            tapping = bpm == null
            if (bpm != null && bpm != currentBpm) onTempo(bpm)
        },modifier=Modifier.widthIn(min=112.dp)) {
            Text(stringResource(R.string.tap_tempo_action))
        }
    }
}
