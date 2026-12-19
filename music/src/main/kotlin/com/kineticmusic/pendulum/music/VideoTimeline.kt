package com.kineticmusic.pendulum.music

/** Rational timestamps; multiplication precedes division to avoid accumulated rounding. */
object VideoTimeline {
    const val WIDTH = 720
    const val HEIGHT = 1280
    const val FPS = 30
    const val BITRATE = 3_500_000
    const val AUDIO_BITRATE = 192_000
    fun frameNanos(index: Long): Long { require(index >= 0); return Math.multiplyExact(index, 1_000_000_000L) / FPS }
    fun sampleMicros(index: Long): Long { require(index >= 0); return Math.multiplyExact(index, 1_000_000L) / WavFormat.SAMPLE_RATE }
    fun frameCount(seconds: Int): Int { require(seconds in WavFormat.durations); return seconds * FPS }
}
