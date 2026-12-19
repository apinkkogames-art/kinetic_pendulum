package com.kineticmusic.pendulum.music

import java.io.OutputStream
import java.security.DigestOutputStream
import java.security.MessageDigest
import java.util.concurrent.CancellationException
import java.util.concurrent.atomic.AtomicBoolean
import kotlin.math.abs
import kotlin.math.roundToInt
import kotlin.math.sqrt

/** Shared by all export formats. Reject a concurrent request; never enqueue it. */
class ExportGate {
    private val busy = AtomicBoolean(false)
    fun tryAcquire(): Boolean = busy.compareAndSet(false, true)
    fun release() { busy.set(false) }
    val active: Boolean get() = busy.get()
}

class RenderCancellation {
    private val cancelled = AtomicBoolean(false)
    fun cancel() { cancelled.set(true) }
    fun check() { if (cancelled.get()) throw CancellationException("Export cancelled") }
}

object WavFormat {
    const val SAMPLE_RATE = 48_000
    const val CHANNELS = 2
    const val BITS = 16
    const val BLOCK_ALIGN = 4
    const val BYTE_RATE = SAMPLE_RATE * BLOCK_ALIGN
    const val HEADER_BYTES = 44
    const val FADE_FRAMES = SAMPLE_RATE / 5 // Last 200 ms is inside the selected duration.
    val durations = listOf(15, 30, 60, 120)
    fun frames(seconds: Int): Long {
        require(seconds in durations)
        return Math.multiplyExact(seconds.toLong(), SAMPLE_RATE.toLong())
    }
    fun bytes(seconds: Int): Long = HEADER_BYTES + Math.multiplyExact(frames(seconds), BLOCK_ALIGN.toLong())
    fun header(seconds: Int): ByteArray {
        val data = bytes(seconds) - HEADER_BYTES
        require(data + 36 <= 0xffffffffL)
        val h = ByteArray(HEADER_BYTES)
        fun text(offset: Int, value: String) = value.toByteArray(Charsets.US_ASCII).copyInto(h, offset)
        fun le(offset: Int, value: Long, count: Int) { repeat(count) { h[offset + it] = (value ushr (8 * it)).toByte() } }
        text(0, "RIFF"); le(4, data + 36, 4); text(8, "WAVE"); text(12, "fmt ")
        le(16, 16, 4); le(20, 1, 2); le(22, CHANNELS.toLong(), 2)
        le(24, SAMPLE_RATE.toLong(), 4); le(28, BYTE_RATE.toLong(), 4)
        le(32, BLOCK_ALIGN.toLong(), 2); le(34, BITS.toLong(), 2)
        text(36, "data"); le(40, data, 4)
        return h
    }
    fun pcm16(value: Float): Int {
        check(value.isFinite()) { "Non-finite PCM" }
        val bounded = value.coerceIn(-1f, 1f)
        return (bounded * if (bounded < 0) 32768f else 32767f).roundToInt()
    }
}

data class PcmRenderResult(val frames: Long, val pcmBytes: Long, val sampleRate: Int,
    val channels: Int, val peak: Double, val rms: Double)
data class WavRenderResult(val pcm: PcmRenderResult, val bytes: Long, val sha256: String)

/** Independent synth instance per immutable export. The bank is read-only and shared
 * with live playback. No Android imports, transport changes, clock or audio-device state.
 * Sink must synchronously consume [count] bytes; buffers are reused after it returns. */
class OfflinePcmRenderer(private val blockFrames: Int = 1024) {
    init { require(blockFrames in 256..8192) }
    fun render(composition: Composition, seconds: Int, cancellation: RenderCancellation,
        progress: (Long, Long) -> Unit = { _, _ -> },
        sink: (ByteArray, Int) -> Unit): PcmRenderResult {
        return renderFrames(composition, WavFormat.frames(seconds), cancellation, progress, sink)
    }
    /** Internal media development render can request 3 seconds; production duration validation stays in WavFormat/controllers. */
    fun renderFrames(composition: Composition, total: Long, cancellation: RenderCancellation,
        progress: (Long, Long) -> Unit = { _, _ -> }, sink: (ByteArray, Int) -> Unit): PcmRenderResult {
        require(total in 1..(120L * WavFormat.SAMPLE_RATE))
        cancellation.check()
        val synth = PcmSynth(composition.copy(), WavFormat.SAMPLE_RATE)
        val block = FloatArray(blockFrames)
        val remainder = (total % blockFrames).toInt().let { if (it == 0) block else FloatArray(it) }
        val bytes = ByteArray(blockFrames * WavFormat.BLOCK_ALIGN)
        var written = 0L; var peak = 0.0; var squares = 0.0
        progress(0, total)
        while (written < total) {
            cancellation.check()
            val samples = if (total - written < blockFrames) remainder else block
            synth.render(written, samples)
            for (i in samples.indices) {
                val raw = samples[i]
                check(raw.isFinite() && abs(raw) <= 1f) { "Invalid or clipping synth output" }
                val remaining = total - 1 - (written + i)
                val fade = (remaining.toDouble() / (WavFormat.FADE_FRAMES - 1)).coerceIn(0.0, 1.0)
                val value = WavFormat.pcm16((raw * fade).toFloat())
                val normalized = value / 32768.0
                peak = maxOf(peak, abs(normalized)); squares += normalized * normalized
                val offset = i * 4
                bytes[offset] = value.toByte(); bytes[offset + 1] = (value shr 8).toByte()
                bytes[offset + 2] = bytes[offset]; bytes[offset + 3] = bytes[offset + 1]
            }
            sink(bytes, samples.size * WavFormat.BLOCK_ALIGN)
            written += samples.size
            progress(written, total)
        }
        cancellation.check()
        return PcmRenderResult(written, written * WavFormat.BLOCK_ALIGN, WavFormat.SAMPLE_RATE,
            WavFormat.CHANNELS, peak, sqrt(squares / written))
    }
}

/** Owns and always closes output, including failure/cancellation. Exact header is
 * written once: forward-only Android providers need neither seeking nor patching. */
class OfflineWavRenderer(private val blockFrames: Int = 1024) {
    fun render(composition: Composition, seconds: Int, output: OutputStream,
        cancellation: RenderCancellation = RenderCancellation(),
        progress: (Long, Long) -> Unit = { _, _ -> }): WavRenderResult {
        val digest = MessageDigest.getInstance("SHA-256")
        val pcm = DigestOutputStream(output, digest).use { stream ->
            cancellation.check()
            stream.write(WavFormat.header(seconds))
            val result = OfflinePcmRenderer(blockFrames).render(composition, seconds, cancellation, progress) { b, n -> stream.write(b, 0, n) }
            cancellation.check(); stream.flush(); result
        }
        return WavRenderResult(pcm, WavFormat.HEADER_BYTES + pcm.pcmBytes,
            digest.digest().joinToString("") { "%02x".format(it) })
    }
}
