package com.kineticmusic.pendulum.ui

import androidx.compose.runtime.*
import androidx.compose.ui.platform.LocalContext
import com.kineticmusic.pendulum.PendulumApplication
import com.kineticmusic.pendulum.privacy.*
import kotlinx.coroutines.*
import kotlinx.coroutines.flow.*

/** Observe only distinct domain stage/readiness values on main, outside capture/inference.
 * Lifecycle teardown always closes traces; no tracking data is accepted by this API. */
@Composable internal fun CameraTelemetryEffects(identity: Any, feature: Feature, stages: Flow<Pair<String,Boolean>>) {
    val privacy=(LocalContext.current.applicationContext as PendulumApplication).privacy
    LaunchedEffect(identity) {
        var previous="HUB"
        var trace: TraceHandle?=null
        var deadline: Job?=null
        try {
            stages.distinctUntilChanged().collect { (stage,ready) ->
                if(stage=="LOADING" && previous!="LOADING") {
                    privacy.telemetry.event(SafeEvent(if(feature==Feature.HAND) ProductEvent.HAND_CAMERA_START else ProductEvent.FACE_CAMERA_START,feature))
                    trace?.stop()
                    trace=privacy.telemetry.trace(if(feature==Feature.HAND) TraceName.HAND_CAMERA_READY else TraceName.FACE_CAMERA_READY)
                    deadline?.cancel(); deadline=launch { delay(30_000); trace?.stop(); trace=null }
                }
                if(ready || stage in listOf("HUB","ERROR","INTERRUPTED")) { deadline?.cancel(); trace?.stop(); trace=null }
                if(stage=="RECORDING" && previous!="RECORDING") privacy.telemetry.event(SafeEvent(ProductEvent.RECORD_START,feature))
                if(stage=="RESULT" && previous!="RESULT") privacy.telemetry.event(SafeEvent(ProductEvent.RECORD_COMPLETE,feature,outcome=Outcome.SUCCESS))
                if(stage=="ERROR" && previous!="ERROR") privacy.telemetry.failure(FailureCategory.CAMERA_UNAVAILABLE)
                previous=stage
            }
        } finally { deadline?.cancel(); trace?.stop() }
    }
}
