package com.kineticmusic.pendulum

import android.content.Context
import android.media.*
import android.net.Uri
import com.kineticmusic.pendulum.music.*
import org.json.JSONArray
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.nio.ByteOrder
import kotlin.math.*

/** QA only: decode actual AAC and correlate with original PCM around deterministic crossings. */
internal object AvSyncMeasurement {
    fun measure(context: Context, uri: Uri, c: Composition, seconds: Int): JSONObject {
        val extractor=MediaExtractor(); var decoder: MediaCodec?=null
        val decoded=ByteArrayOutputStream(); var decodedChannels=2; var firstOutputPts=-1L
        try {
            context.contentResolver.openFileDescriptor(uri,"r")!!.use { extractor.setDataSource(it.fileDescriptor) }
            val index=(0 until extractor.trackCount).first { extractor.getTrackFormat(it).getString(MediaFormat.KEY_MIME)=="audio/mp4a-latm" }
            val f=extractor.getTrackFormat(index); extractor.selectTrack(index)
            val codec=MediaCodec.createDecoderByType("audio/mp4a-latm").also { decoder=it }
            codec.configure(f,null,null,0); codec.start()
            var inputEnded=false; var ended=false; val bi=MediaCodec.BufferInfo()
            var deadline=System.nanoTime()+30_000_000_000L
            while(!ended) {
                var advanced=false
                if(!inputEnded) {
                    val ix=codec.dequeueInputBuffer(1000)
                    if(ix>=0) {
                        val buffer=checkNotNull(codec.getInputBuffer(ix)); buffer.clear()
                        val n=extractor.readSampleData(buffer,0)
                        if(n<0) { codec.queueInputBuffer(ix,0,0,seconds*1_000_000L,MediaCodec.BUFFER_FLAG_END_OF_STREAM); inputEnded=true }
                        else { codec.queueInputBuffer(ix,0,n,extractor.sampleTime,0); extractor.advance() }
                        advanced=true
                    }
                }
                val ox=codec.dequeueOutputBuffer(bi,1000)
                if(ox==MediaCodec.INFO_OUTPUT_FORMAT_CHANGED) {
                    val format=codec.outputFormat; check(format.getInteger(MediaFormat.KEY_SAMPLE_RATE)==48000)
                    decodedChannels=format.getInteger(MediaFormat.KEY_CHANNEL_COUNT)
                    if(format.containsKey(MediaFormat.KEY_PCM_ENCODING)) check(format.getInteger(MediaFormat.KEY_PCM_ENCODING)==2)
                    advanced=true
                }
                if(ox>=0) {
                    try {
                        if(bi.size>0) {
                            if(firstOutputPts<0) firstOutputPts=bi.presentationTimeUs
                            val buffer=checkNotNull(codec.getOutputBuffer(ox)); buffer.position(bi.offset);buffer.limit(bi.offset+bi.size)
                            val bytes=ByteArray(bi.size); buffer.get(bytes); decoded.write(bytes)
                        }
                        ended=bi.flags and MediaCodec.BUFFER_FLAG_END_OF_STREAM!=0
                    } finally { codec.releaseOutputBuffer(ox,false) }
                    advanced=true
                }
                if(advanced) deadline=System.nanoTime()+30_000_000_000L
                check(System.nanoTime()<deadline)
            }
        } finally { runCatching { decoder?.stop() }; decoder?.release(); extractor.release() }
        check(decodedChannels==2)
        val original=ByteArrayOutputStream()
        OfflinePcmRenderer().renderFrames(c,seconds*48000L,RenderCancellation(),sink={b,n -> original.write(b,0,n)})
        fun mono(bytes: ByteArray): ShortArray {
            val b=java.nio.ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN)
            return ShortArray(bytes.size/4) { val left=b.short; b.short; left }
        }
        val reference=mono(original.toByteArray()); val actual=mono(decoded.toByteArray())
        if(c.masterVolume==0) {
            val peak=actual.maxOf { abs(it.toInt()) }
            check(peak<=2) { "Decoded AAC at master zero must be silent: $peak" }
            return JSONObject().put("decodedFrames",actual.size).put("decodedPeakPcm16",peak).put("intentionalSilence",true)
        }
        val phase=PhaseSnapshot(c); val points=JSONArray(); val lags=mutableListOf<Int>()
        MediaMetadataRetriever().use { retriever ->
            retriever.setDataSource(context,uri)
            for(target in listOf(1.0,seconds/2.0,seconds-1.0)) {
                val targetNs=(target*1e9).toLong()
                val event=phase.events((targetNs-700_000_000L).coerceAtLeast(0),targetNs+700_000_000L)
                    .minBy { abs(it.timeNanos-targetNs) }
                val center=(event.timeNanos*48000L/1_000_000_000L).toInt()
                val start=(center-256).coerceAtLeast(2200); val size=2048
                fun correlation(lag: Int): Double {
                    var xy=0.0;var xx=0.0;var yy=0.0
                    for(k in 0 until size step 2) {
                        val x=reference[start+k].toDouble(); val y=actual[start+k+lag].toDouble()
                        xy+=x*y; xx+=x*x; yy+=y*y
                    }
                    return if(xx*yy>0) xy/sqrt(xx*yy) else 0.0
                }
                var lag=0; var best=-2.0
                for(candidate in -2048..2048 step 4) {
                    val score=correlation(candidate); if(score>best) { best=score;lag=candidate }
                }
                for(candidate in (lag-4)..(lag+4)) {
                    val score=correlation(candidate); if(score>best) { best=score;lag=candidate }
                }
                check(best>.70) { "AAC/source correlation too low: $best" }; lags+=lag
                val frame=(event.timeNanos*30/1_000_000_000.0).roundToLong()
                val frameNs=VideoTimeline.frameNanos(frame)
                val bitmap=checkNotNull(retriever.getFrameAtTime(frameNs/1000,MediaMetadataRetriever.OPTION_CLOSEST))
                val position=PatternGeometry.position(AnimationPattern.resolve(c.pattern),event.ballIndex,c.balls,phase.phase(event.ballIndex,frameNs),KineticPoint())
                val px=(360+position.x*.93*360).roundToInt(); val py=(640-position.y*.93*360).roundToInt()
                var maxBrightness=0
                for(y in (py-20).coerceAtLeast(0)..(py+20).coerceAtMost(1279))
                    for(x in (px-20).coerceAtLeast(0)..(px+20).coerceAtMost(719)) {
                        val pixel=bitmap.getPixel(x,y);maxBrightness=max(maxBrightness,((pixel shr 16) and 255)+((pixel shr 8) and 255)+(pixel and 255))
                    }
                bitmap.recycle(); check(maxBrightness>150) { "Expected moving orb absent at shared phase" }
                val lagUs=lag*1_000_000.0/48000
                val visualRoundingUs=(frameNs-event.timeNanos)/1000.0
                val avError=abs(lagUs+firstOutputPts-visualRoundingUs)
                check(avError<=33334) { "A/V offset exceeds one video frame: $avError; lag=$lag; firstPts=$firstOutputPts; videoRounding=$visualRoundingUs; correlation=$best" }
                points.put(JSONObject().put("targetSeconds",target).put("eventNanos",event.timeNanos).put("ball",event.ballIndex)
                    .put("nearestVideoFrame",frame).put("visualRoundingUs",visualRoundingUs)
                    .put("audioLagSamples",lag).put("audioLagUs",lagUs).put("correlation",best)
                    .put("expectedOrbPixel",JSONArray(listOf(px,py))).put("orbNeighborhoodMaxBrightness",maxBrightness)
                    .put("combinedAvErrorUs",avError))
            }
        }
        val drift=(lags.max()-lags.min())*1_000_000.0/48000
        check(drift<=33334)
        return JSONObject().put("method","Android AAC decoder; PCM cross-correlation +/-2048 samples, deterministic PhaseSnapshot crossings and actual video orb pixels")
            .put("decodedFrames",actual.size).put("firstDecodedAudioPtsUs",firstOutputPts)
            .put("toleranceUs",33334).put("measuredLagRangeDriftUs",drift).put("points",points)
    }
}
