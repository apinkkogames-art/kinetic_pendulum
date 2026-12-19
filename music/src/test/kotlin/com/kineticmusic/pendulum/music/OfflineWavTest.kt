package com.kineticmusic.pendulum.music

import org.junit.Assert.*
import org.junit.Test
import java.io.*
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.security.MessageDigest
import java.util.concurrent.CancellationException
import java.util.concurrent.CountDownLatch
import java.util.concurrent.atomic.AtomicInteger

class OfflineWavTest {
    private val evidence = File("build/02a-evidence").apply { mkdirs() }
    private fun render(c: Composition = Composition(), block: Int = 1024): ByteArray =
        ByteArrayOutputStream().also { OfflineWavRenderer(block).render(c, 15, it) }.toByteArray()
    private fun hash(bytes: ByteArray) = MessageDigest.getInstance("SHA-256").digest(bytes).toList()

    @Test fun exactHeaderAllDurationsAndDigitalSilence() {
        for (seconds in WavFormat.durations) {
            val file = File(evidence, "silent_${seconds}s.wav")
            val r = OfflineWavRenderer(4096).render(Composition(masterVolume = 0), seconds, file.outputStream())
            assertEquals(44 + seconds * 192000L, file.length())
            assertEquals(seconds * 48000L, r.pcm.frames); assertEquals(file.length(), r.bytes)
            val b = ByteBuffer.wrap(file.inputStream().use { it.readNBytes(44) }).order(ByteOrder.LITTLE_ENDIAN)
            fun ascii(a: Int, n: Int) = String(b.array(), a, n, Charsets.US_ASCII)
            assertEquals("RIFF", ascii(0, 4)); assertEquals(file.length() - 8, b.getInt(4).toLong())
            assertEquals("WAVE", ascii(8, 4)); assertEquals("fmt ", ascii(12, 4))
            assertEquals(16, b.getInt(16)); assertEquals(1, b.getShort(20).toInt())
            assertEquals(2, b.getShort(22).toInt()); assertEquals(48000, b.getInt(24))
            assertEquals(192000, b.getInt(28)); assertEquals(4, b.getShort(32).toInt())
            assertEquals(16, b.getShort(34).toInt()); assertEquals("data", ascii(36, 4))
            assertEquals(seconds * 192000, b.getInt(40))
            file.inputStream().use { stream ->
                assertEquals(44L, stream.skip(44))
                val chunk = ByteArray(8192)
                while (true) { val n = stream.read(chunk); if (n < 0) break; assertTrue(chunk.take(n).all { it == 0.toByte() }) }
            }
            assertEquals(0.0, r.pcm.peak, 0.0); assertEquals(0.0, r.pcm.rms, 0.0)
        }
    }
    @Test fun repeatAndBlockSizesAreByteIdenticalIncludingDenseVoiceStealing() {
        for (c in listOf(Composition(), Composition(balls = 12, bpm = 180, delta = 4, timbre = Timbre.HARP))) {
            val reference = hash(render(c, 256))
            assertEquals(reference, hash(render(c, 256)))
            for (block in listOf(1024, 4096, 8191)) assertEquals("block=$block", reference, hash(render(c, block)))
        }
    }
    @Test fun allTwentyProgramsFiniteNonSilentDualMonoAndBounded() {
        val hashes = HashSet<String>(); val csv = StringBuilder("instrument,frames,bytes,peak,rms,sha256\n")
        for (p in InstrumentPrograms.entries) {
            val file = File(evidence, "program_${p.timbre}.wav")
            val r = OfflineWavRenderer(4096).render(Composition(timbre = p.timbre, masterVolume = 100), 15, file.outputStream())
            assertTrue(r.pcm.peak in .001.. .921); assertTrue(r.pcm.rms > .001)
            assertTrue(hashes.add(r.sha256))
            val bytes = file.readBytes()
            for (i in 44 until bytes.size step 4) {
                assertEquals(bytes[i], bytes[i + 2]); assertEquals(bytes[i + 1], bytes[i + 3])
                val value = ((bytes[i].toInt() and 255) or (bytes[i + 1].toInt() shl 8)).toShort().toInt()
                assertTrue(value != -32768 && value != 32767)
            }
            csv.append("${p.timbre},${r.pcm.frames},${r.bytes},${r.pcm.peak},${r.pcm.rms},${r.sha256}\n")
        }
        File(evidence, "programs.csv").writeText(csv.toString())
    }
    @Test fun musicalFieldsChangePcmAndVisualFieldsDoNot() {
        val c = Composition(); val baseline = hash(render(c))
        for (changed in listOf(c.copy(bpm = 107), c.copy(root = 3), c.copy(scale = Scale.MAJOR),
            c.copy(balls = 3), c.copy(delta = 7), c.copy(register = -12), c.copy(motif = 14), c.copy(masterVolume = 37))) {
            assertNotEquals(baseline, hash(render(changed)))
        }
        assertEquals(baseline, hash(render(c.copy(pattern = "helix_bloom", palette = "pastel_dream", intensity = 10))))
        for (scale in Scale.entries) for (bpm in listOf(30, 180)) {
            OfflineWavRenderer().render(c.copy(scale = scale, bpm = bpm, balls = 12, delta = 4, root = 11, register = 12), 15, OutputStream.nullOutputStream())
        }
    }
    @Test fun parityWithLiveSynthAtZeroAndFadeEndsAtDigitalZero() {
        val c = Composition(bpm = 107, timbre = Timbre.KOTO)
        val bytes = render(c); val mono = FloatArray(48000); PcmSynth(c, 48000).render(0, mono)
        val pcm = ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN)
        mono.forEachIndexed { i, v -> assertEquals(WavFormat.pcm16(v), pcm.getShort(44 + i * 4).toInt()) }
        assertTrue(mono.take(1000).all { it == 0f }) // Respect intentional opening interval.
        assertEquals(0, pcm.getInt(bytes.size - 4))
        assertTrue(kotlin.math.abs(pcm.getShort(bytes.size - 8).toInt()) <= 4)
        // Independent host artifacts for comparison with genuine Android UI files.
        val parity = StringBuilder("template,frames,bytes,sha256\n")
        for (template in TemplateCatalog.entries.take(2)) {
            val result = OfflineWavRenderer(4096).render(template.composition, 30,
                File(evidence, "parity_${template.id}_30s.wav").outputStream())
            parity.append("${template.id},${result.pcm.frames},${result.bytes},${result.sha256}\n")
        }
        File(evidence, "native_parity.csv").writeText(parity.toString())
    }
    @Test fun quantizerEndpointsAndInvalidSamplesFail() {
        assertEquals(-32768, WavFormat.pcm16(-1f)); assertEquals(32767, WavFormat.pcm16(1f))
        assertEquals(-32768, WavFormat.pcm16(-2f)); assertEquals(32767, WavFormat.pcm16(2f))
        for (v in listOf(Float.NaN, Float.POSITIVE_INFINITY, Float.NEGATIVE_INFINITY)) {
            try { WavFormat.pcm16(v); fail("must reject nonfinite") } catch (_: IllegalStateException) { }
        }
        for (s in listOf(-1, 0, 10, 121, Int.MAX_VALUE)) {
            try { WavFormat.header(s); fail("invalid duration") } catch (_: IllegalArgumentException) { }
        }
    }
    @Test fun cancelAndWriteFailureCloseOutputAndProgressCountsWrittenFrames() {
        var closed = false; var count = 0L
        val token = RenderCancellation()
        val stream = object: OutputStream() {
            override fun write(b: Int) { count++ }
            override fun write(b: ByteArray, off: Int, len: Int) { count += len }
            override fun close() { closed = true }
        }
        try {
            OfflineWavRenderer().render(Composition(), 120, stream, token) { done, _ ->
                assertEquals(44 + done * 4, count)
                if (done >= 2048) token.cancel()
            }; fail("cancelled")
        } catch (_: CancellationException) { }
        assertTrue(closed); assertEquals(44 + 2048 * 4L, count)
        closed = false
        val broken = object: OutputStream() {
            override fun write(b: Int) { throw IOException("full") }
            override fun close() { closed = true }
        }
        try { OfflineWavRenderer().render(Composition(), 15, broken); fail("write failed") } catch (_: IOException) { }
        assertTrue(closed)
    }
    @Test fun globalGateRejectsConcurrentRequestWithoutQueue() {
        val gate = ExportGate(); val ready = CountDownLatch(8); val start = CountDownLatch(1)
        val winners = AtomicInteger(0)
        val threads = (1..8).map { Thread { ready.countDown(); start.await(); if (gate.tryAcquire()) winners.incrementAndGet() }.apply { start() } }
        ready.await(); start.countDown(); threads.forEach { it.join() }
        assertEquals(1, winners.get()); assertTrue(gate.active); assertFalse(gate.tryAcquire())
        gate.release(); assertTrue(gate.tryAcquire()); gate.release()
    }
}
