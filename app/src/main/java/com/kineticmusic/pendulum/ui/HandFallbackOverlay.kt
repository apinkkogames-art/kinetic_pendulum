package com.kineticmusic.pendulum.ui

import android.graphics.Matrix
import android.os.SystemClock
import androidx.camera.view.PreviewView
import androidx.compose.foundation.Canvas
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import com.kineticmusic.pendulum.hand.*
import kotlinx.coroutines.delay

/** Real landmarks only, for cameras that cannot bind Preview+Analysis+Video+effect.
 * Sensor-to-view includes the actual crop, rotation and front-camera mirroring. */
@Composable internal fun HandFallbackOverlay(sample: CameraSample,preview: PreviewView?,modifier: Modifier) {
    var now by remember(sample) {mutableLongStateOf(SystemClock.elapsedRealtimeNanos())}
    LaunchedEffect(sample) {
        delay((450-sample.frameToResultMs).toLong().coerceAtLeast(1))
        now=SystemClock.elapsedRealtimeNanos()
    }
    Canvas(modifier) {
        val extraMs=(maxOf(now,SystemClock.elapsedRealtimeNanos())-sample.resultArrivalNs)/1e6
        if(sample.resultArrivalNs==0L || sample.frameToResultMs+extraMs>450) return@Canvas
        val sensorToView=preview?.sensorToViewTransform ?: return@Canvas
        val projection=Matrix().apply {setConcat(sensorToView,sample.uprightToSensor)}
        val radius=size.minDimension*.004f
        for(hand in sample.frame.hands) {
            if(hand.landmarks.size!=21 || hand.confidence<.65f)continue
            val xy=FloatArray(42) {i -> if(i%2==0)hand.landmarks[i/2].x*sample.width else hand.landmarks[i/2].y*sample.height}
            projection.mapPoints(xy)
            val color=if(hand.physical==PhysicalHand.LEFT)Color(0xFFFF2BB5) else Color(0xFF19F1FF)
            for(chain in HandCameraOverlay.CHAINS)for(i in 0 until chain.size-1) {
                val a=chain[i]*2;val b=chain[i+1]*2
                drawLine(color,Offset(xy[a],xy[a+1]),Offset(xy[b],xy[b+1]),radius,StrokeCap.Round)
            }
            for(i in 0..20)drawCircle(Color.White,radius*1.25f,Offset(xy[i*2],xy[i*2+1]))
        }
    }
}
