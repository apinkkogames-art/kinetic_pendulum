package com.kineticmusic.pendulum.video

import android.content.Context
import android.media.MediaExtractor
import android.media.MediaFormat
import android.net.Uri
import com.kineticmusic.pendulum.music.*
import org.json.JSONArray
import org.json.JSONObject
import java.security.MessageDigest

/** Independent container readback, before publication. No success from encoder counters alone. */
object Mp4Inspection {
    fun inspect(context: Context, uri: Uri, seconds: Int, cancel: RenderCancellation = RenderCancellation()): JSONObject {
        val ex=MediaExtractor()
        val tracks=JSONArray()
        var measuredDurationUs=0L
        try {
            context.contentResolver.openFileDescriptor(uri,"r")!!.use { ex.setDataSource(it.fileDescriptor) }
            check(ex.trackCount==2) { "Expected exactly two media tracks" }
            var video=0; var audio=0
            for(i in 0 until ex.trackCount) {
                cancel.check(); val f=ex.getTrackFormat(i); val mime=checkNotNull(f.getString(MediaFormat.KEY_MIME))
                val isVideo=mime=="video/avc"
                if(isVideo) {
                    video++; check(f.getInteger(MediaFormat.KEY_WIDTH)==720 && f.getInteger(MediaFormat.KEY_HEIGHT)==1280)
                } else {
                    check(mime=="audio/mp4a-latm"); audio++
                    check(f.getInteger(MediaFormat.KEY_SAMPLE_RATE)==48000 && f.getInteger(MediaFormat.KEY_CHANNEL_COUNT)==2)
                }
                val duration=f.getLong(MediaFormat.KEY_DURATION)
                measuredDurationUs=maxOf(measuredDurationUs,duration)
                check(kotlin.math.abs(duration-seconds*1_000_000L)<=80_000) { "Track duration outside 80ms packet tolerance: $duration" }
                ex.selectTrack(i); ex.seekTo(0,MediaExtractor.SEEK_TO_PREVIOUS_SYNC)
                var count=0; var first=-1L; var last=-1L; var maxCadenceError=0L
                while(ex.sampleTime>=0) {
                    cancel.check(); val pts=ex.sampleTime
                    check(pts>last)
                    if(first<0) first=pts
                    if(isVideo) maxCadenceError=maxOf(maxCadenceError,kotlin.math.abs(pts-VideoTimeline.frameNanos(count.toLong())/1000))
                    last=pts; count++; if(!ex.advance()) break
                }
                ex.unselectTrack(i)
                check(count>0 && first>=0)
                if(isVideo) check(count==seconds*30 && maxCadenceError<=2) { "Missing frames or incorrect deterministic cadence" }
                tracks.put(JSONObject().put("mime",mime).put("format",f.toString()).put("samples",count)
                    .put("firstPtsUs",first).put("lastPtsUs",last).put("durationUs",duration)
                    .put("maxVideoCadenceErrorUs",if(isVideo) maxCadenceError else JSONObject.NULL))
            }
            check(video==1 && audio==1)
        } finally { ex.release() }
        val digest=MessageDigest.getInstance("SHA-256"); var bytes=0L
        context.contentResolver.openInputStream(uri)!!.use { stream ->
            val b=ByteArray(65536)
            while(true) { cancel.check(); val n=stream.read(b); if(n<0) break; digest.update(b,0,n); bytes+=n }
        }
        return JSONObject().put("uri",uri.toString()).put("bytes",bytes)
            .put("sha256",digest.digest().joinToString("") { "%02x".format(it) })
            .put("width",720).put("height",1280).put("fps",30).put("trackCount",2)
            .put("selectedSeconds",seconds).put("durationToleranceUs",80000).put("tracks",tracks)
            .put("measuredDurationUs",measuredDurationUs)
    }
}
