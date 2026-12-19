package com.kineticmusic.pendulum

import android.app.Activity
import android.app.Instrumentation
import android.graphics.*
import android.media.MediaMetadataRetriever
import android.os.Bundle
import com.kineticmusic.pendulum.music.Composition
import com.kineticmusic.pendulum.music.RenderCancellation
import com.kineticmusic.pendulum.video.*
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.FileOutputStream
import kotlin.math.*

/** Watermark-only QA: native Canvas and actual 3s Composer encoder. No camera,
 * MediaStore publishing, user compositions, preferences or global setting edits. */
class R7WatermarkVerification: Instrumentation() {
    private var before=false
    override fun onCreate(arguments: Bundle?) { super.onCreate(arguments);before=arguments?.getString("mode")=="before";start() }
    override fun onStart() {
        val output=File(targetContext.getExternalFilesDir(null),"arkhdev_r7_watermark").apply { mkdirs() }
        val report=JSONObject();val result=Bundle()
        fun save(bitmap: Bitmap,name: String) {
            File(output,name).outputStream().use { bitmap.compress(Bitmap.CompressFormat.PNG,100,it) }
        }
        fun colors(bitmap: Bitmap,rect: RectF): JSONObject {
            var violet=0;var cyan=0;var magenta=0
            for(y in floor(rect.top).toInt().coerceAtLeast(0) until ceil(rect.bottom).toInt().coerceAtMost(bitmap.height))
                for(x in floor(rect.left).toInt().coerceAtLeast(0) until ceil(rect.right).toInt().coerceAtMost(bitmap.width)) {
                    val p=bitmap.getPixel(x,y);if(Color.alpha(p)<64) continue
                    val r=Color.red(p);val g=Color.green(p);val b=Color.blue(p)
                    if(r>60 && b>150 && b>r+20 && r>g+15) violet++
                    if(g>130 && b>150 && r<130) cyan++
                    if(r>220 && b>120 && g<100 && r>b+20) magenta++
                }
            return JSONObject().put("violet",violet).put("cyan",cyan).put("magenta",magenta)
        }
        fun checkColors(row: JSONObject) {
            check(row.getInt("violet")>3 && row.getInt("cyan")>3 && row.getInt("magenta")==0) { row.toString() }
        }
        try {
            check(BuildConfig.DEBUG && BuildConfig.ADMOB_DEMO_ONLY)
            val signature=ExportSignature()
            val badge=Bitmap.createBitmap(1024,224,Bitmap.Config.ARGB_8888)
            val badgeBounds=RectF(0f,0f,1024f,224f)
            signature.drawIn(Canvas(badge),badgeBounds)
            save(badge,if(before) "before_watermark_native.png" else "after_watermark_native.png")
            report.put("badge",colors(badge,badgeBounds))
            if(before) {
                report.put("status","BASELINE_CAPTURED_FROM_INSTALLED_R7_APK")
            } else {
                checkColors(report.getJSONObject("badge"));badge.recycle()
                val profiles=JSONArray()
                for((w,h) in listOf(720 to 1280,1080 to 1920,1280 to 720,1080 to 1080))
                    for(opposite in listOf(false,true)) for(bg in listOf(Color.BLACK,Color.WHITE)) {
                        val frame=Bitmap.createBitmap(w,h,Bitmap.Config.ARGB_8888);frame.eraseColor(bg)
                        val rect=signature.bounds(w.toFloat(),h.toFloat(),opposite)
                        check(rect.left>=0 && rect.top>=0 && rect.right<=w && rect.bottom<=h)
                        signature.draw(Canvas(frame),w.toFloat(),h.toFloat(),opposite)
                        val pixels=IntArray(w*h);frame.getPixels(pixels,0,w,0,0,w,h)
                        for(i in pixels.indices) if(pixels[i]!=bg) {
                            val x=i%w;val y=i/w
                            check(x>=floor(rect.left).toInt()-1 && x<=ceil(rect.right).toInt()+1 &&
                                y>=floor(rect.top).toInt()-1 && y<=ceil(rect.bottom).toInt()+1) { "Watermark outside bounds" }
                        }
                        val row=colors(frame,rect);checkColors(row)
                        row.put("width",w).put("height",h).put("opposite_corner",opposite).put("white_background",bg==Color.WHITE)
                        profiles.put(row)
                        if(w==720 && !opposite) save(frame,if(bg==Color.WHITE) "canvas_bright_720.png" else "canvas_black_720.png")
                        frame.recycle()
                    }
                report.put("canvas_profiles",profiles).put("outside_watermark_pixels_unchanged",true)
                val file=File(output,"composer_watermark_3s.mp4")
                val encoding=FileOutputStream(file).use { NativeMp4Renderer().render(it.fd,Composition(),3,RenderCancellation()) }
                report.put("encoder",encoding.videoEncoder).put("video_samples",encoding.videoSamples)
                    .put("audio_packets",encoding.audioPackets)
                val retriever=MediaMetadataRetriever();val frames=JSONArray()
                try {
                    retriever.setDataSource(file.path)
                    val duration=checkNotNull(retriever.extractMetadata(MediaMetadataRetriever.METADATA_KEY_DURATION)).toLong()*1000
                    for((index,time) in listOf(0L,duration/2,(duration-100_000).coerceAtLeast(0)).withIndex()) {
                        val frame=checkNotNull(retriever.getFrameAtTime(time,MediaMetadataRetriever.OPTION_CLOSEST))
                        check(frame.width==720 && frame.height==1280)
                        val rect=signature.bounds(frame.width.toFloat(),frame.height.toFloat())
                        val row=colors(frame,rect);checkColors(row);row.put("time_us",time);frames.put(row)
                        save(frame,"encoded_frame_$index.png")
                        val crop=Bitmap.createBitmap(frame,floor(rect.left).toInt(),floor(rect.top).toInt(),
                            ceil(rect.width()).toInt(),ceil(rect.height()).toInt())
                        save(crop,"encoded_watermark_$index.png");crop.recycle();frame.recycle()
                    }
                    report.put("duration_us",duration).put("encoded_frames",frames)
                } finally { retriever.release() }
                report.put("status","PASS_NATIVE_CANVAS_AND_ENCODED_MP4_OWNER_UAT_PENDING")
                    .put("hand_face","Shared ExportSignature callsites inspected; camera recording not rerun")
                    .put("owner_data_read_or_written",false)
            }
        } catch(e: Throwable) { report.put("status","PARTIAL").put("error",e.javaClass.simpleName).put("detail",e.message?.take(300)) }
        File(output,if(before) "before_result.json" else "result.json").writeText(report.toString(2))
        result.putString("watermark",report.toString())
        finish(if(report.optString("status").startsWith("PASS") || before) Activity.RESULT_OK else Activity.RESULT_CANCELED,result)
    }
}
