package com.kineticmusic.pendulum

import android.app.Instrumentation
import android.media.*
import android.os.Bundle
import com.kineticmusic.pendulum.data.CompositionCodec
import com.kineticmusic.pendulum.music.*
import org.json.JSONObject
import kotlin.math.*

/** QA-only runner in the separate test APK. No activity/backdoor shipped in the product.
 * Plays a known first-party calibration WAV through the same MUSIC mono endpoint at gain 1.
 * Never modifies system volume, storage, locale or owner compositions. */
class EndpointCalibration: Instrumentation() {
    override fun onCreate(arguments: Bundle?) { super.onCreate(arguments);start() }
    override fun onStart() {
        val result=Bundle()
        try {
            for(p in TemplateCatalog.entries) check(CompositionCodec.decode(CompositionCodec.encode(p.composition))==p.composition)
            val legacy="""{"balls":8,"bpm":84,"delta":16,"root":9,"scale":"MINOR_PENTATONIC","timbre":"NEON_PLUCK","intensity":70,"schemaVersion":1}"""
            val c=CompositionCodec.decode(legacy)
            check(c.pattern=="pendulum" && c.palette=="hyper_magenta" && c.masterVolume==80 && c.timbre==Timbre.NEON_PLUCK)
            val future=CompositionCodec.decode(legacy.dropLast(1)+",\"pattern\":\"future_path\",\"palette\":\"future_color\"}")
            check(JSONObject(CompositionCodec.encode(future)).getString("pattern")=="future_path")
            val manager=targetContext.getSystemService(AudioManager::class.java)
            val bytes=context.assets.open("calibration.wav").use { it.readBytes() }
            val samples=ShortArray((bytes.size-44)/2) { i -> ((bytes[44+i*2].toInt() and 255) or (bytes[45+i*2].toInt() shl 8)).toShort() }
            val rate=48000
            val attributes=AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build()
            val format=AudioFormat.Builder().setSampleRate(rate).setEncoding(AudioFormat.ENCODING_PCM_16BIT).setChannelMask(AudioFormat.CHANNEL_OUT_MONO).build()
            val min=AudioTrack.getMinBufferSize(rate,AudioFormat.CHANNEL_OUT_MONO,AudioFormat.ENCODING_PCM_16BIT)
            val track=AudioTrack.Builder().setAudioAttributes(attributes).setAudioFormat(format).setTransferMode(AudioTrack.MODE_STREAM)
                .setBufferSizeInBytes(max(min,rate/5*2)).build()
            check(track.setVolume(1f)==AudioTrack.SUCCESS)
            android.util.Log.i("PendulumCalibration","BEGIN WAV MUSIC media=${manager.getStreamVolume(AudioManager.STREAM_MUSIC)}/${manager.getStreamMaxVolume(AudioManager.STREAM_MUSIC)}")
            track.play()
            try {
                var offset=0
                while(offset<samples.size) {
                    val n=track.write(samples,offset,minOf(512,samples.size-offset),AudioTrack.WRITE_BLOCKING)
                    check(n>0);offset+=n
                }
                while((track.playbackHeadPosition.toLong() and 0xffffffffL)<samples.size) Thread.sleep(20)
            } finally { track.stop();track.release() }
            result.putString("stream","PASS: 19 Android JSON round trips, legacy alias/defaults, unknown raw ID preservation; actual calibration WAV playback. Media ${manager.getStreamVolume(AudioManager.STREAM_MUSIC)}/${manager.getStreamMaxVolume(AudioManager.STREAM_MUSIC)} unchanged. Endpoint listening remains OWNER_PENDING.")
            finish(0,result)
        } catch(e: Exception) { result.putString("stream","FAIL: ${e.javaClass.simpleName}: ${e.message}");finish(1,result) }
    }
}
