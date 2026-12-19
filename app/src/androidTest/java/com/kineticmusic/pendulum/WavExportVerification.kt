package com.kineticmusic.pendulum

import android.app.Instrumentation
import android.media.AudioAttributes
import android.media.AudioManager
import android.media.MediaMetadataRetriever
import android.media.MediaPlayer
import android.net.Uri
import android.os.Bundle
import android.provider.MediaStore
import com.kineticmusic.pendulum.audio.*
import com.kineticmusic.pendulum.music.*
import org.json.JSONObject
import java.io.File
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.util.Base64
import com.airbnb.lottie.LottieCompositionFactory
import com.airbnb.lottie.LottieDrawable
import java.nio.ByteBuffer
import java.security.MessageDigest

/** Separate QA APK only. Uses original UI-produced template WAVs, never changes
 * system volume/Room rows. Extra cancellation export is deleted by production cleanup. */
class WavExportVerification : Instrumentation() {
    private var source: String? = null
    override fun onCreate(arguments: Bundle?) { source = arguments?.getString("uri"); super.onCreate(arguments); start() }
    private fun await(seconds: Int = 180, predicate: () -> Boolean) {
        val end = System.nanoTime() + seconds * 1_000_000_000L
        while (!predicate()) { check(System.nanoTime() < end) { "Timed out" }; Thread.sleep(25) }
    }
    override fun onStart() {
        val report = JSONObject(); val bundle = Bundle()
        try {
            val app = targetContext.applicationContext as PendulumApplication
            val exports = app.wavExports
            val manager = app.getSystemService(AudioManager::class.java)
            val volume = manager.getStreamVolume(AudioManager.STREAM_MUSIC)
            val animationReport=JSONObject()
            for((label,raw) in listOf("loading" to R.raw.export_loading_premium,"success" to R.raw.export_success_premium)) {
                val parsed=LottieCompositionFactory.fromRawResSync(app,raw)
                val composition=checkNotNull(parsed.value) { "Lottie parse: ${parsed.exception}" }
                check(composition.warnings.isEmpty()) { "Lottie warnings: ${composition.warnings}" }
                for(asset in composition.images.values) {
                    val encoded=asset.fileName.substringAfter("base64,")
                    val bytes=Base64.decode(encoded,Base64.DEFAULT)
                    asset.bitmap=BitmapFactory.decodeByteArray(bytes,0,bytes.size)
                    check(asset.bitmap!=null)
                }
                fun frameHash(progress: Float): String {
                    val drawable=LottieDrawable();drawable.setComposition(composition)
                    drawable.setBounds(0,0,512,512);drawable.progress=progress
                    val bitmap=Bitmap.createBitmap(512,512,Bitmap.Config.ARGB_8888)
                    drawable.draw(Canvas(bitmap))
                    val pixels=IntArray(512*512);bitmap.getPixels(pixels,0,512,0,0,512,512)
                    check(pixels.count { (it ushr 24)>0 }>5000) { "Empty Lottie bitmap" }
                    val buffer=ByteBuffer.allocate(pixels.size*4);pixels.forEach { buffer.putInt(it) }
                    bitmap.recycle()
                    return MessageDigest.getInstance("SHA-256").digest(buffer.array()).joinToString("") { "%02x".format(it) }
                }
                val a=frameHash(.18f);val b=frameHash(.62f);check(a!=b) { "Lottie must move" }
                animationReport.put(label,JSONObject().put("frames",composition.durationFrames)
                    .put("warnings",0).put("images",composition.images.size).put("firstFrameSha256",a)
                    .put("secondFrameSha256",b).put("distinctNonemptyRenderedFrames",true))
            }
            report.put("nativeLottieParserAndMotion",animationReport)
            await { !exports.state.value.recovering }
            val first = Composition(bpm = 107, timbre = Timbre.KOTO, masterVolume = 37, pattern = "helix_bloom")
            runOnMainSync {
                exports.open("02A_QA_cancel", first)
                exports.duration(120)
                exports.start(first)
                exports.start(first.copy(root = 1)) // Must reject rather than overwrite/queue.
            }
            check(exports.state.value.composition == first)
            await { exports.state.value.frames >= 1024 }
            val cancelledUri = Uri.parse(app.getSharedPreferences("wav_export_pending_v1", android.content.Context.MODE_PRIVATE)
                .getStringSet("uris", emptySet())!!.single())
            runOnMainSync { exports.cancel() }
            await { exports.state.value.stage == ExportStage.CANCELLED }
            check(!exports.state.value.cleanupIncomplete)
            val resolver = app.contentResolver
            resolver.query(cancelledUri, arrayOf(MediaStore.Audio.Media._ID), null, null, null)!!.use { check(it.count == 0) }
            resolver.query(MediaStore.Audio.Media.getContentUri(MediaStore.VOLUME_EXTERNAL_PRIMARY),
                arrayOf(MediaStore.Audio.Media._ID), MediaStore.Audio.Media.DISPLAY_NAME + " LIKE ?",
                arrayOf("02A_QA_cancel_%"), null)!!.use { check(it.count == 0) }
            report.put("cancelAfterFrames", exports.state.value.frames)
            report.put("cancelNoPendingOrPublishedRow", true).put("secondRequestRejectedSnapshotUnchanged", true)
            // Picker dismissal preserves the settings and does not render/save anything.
            runOnMainSync {
                exports.open("02A_QA_picker", first); exports.duration(60)
                check(exports.preparePicker(first) != null); exports.pickerResult(null)
            }
            check(exports.state.value.stage == ExportStage.READY && exports.state.value.seconds == 60)
            report.put("pickerCancellationPreservesSettings", true)
            // Provider failure is explicit. This deliberately nonexistent authority owns no
            // user data; no deletion of any existing document is attempted.
            runOnMainSync {
                check(exports.preparePicker(first) != null)
                exports.pickerResult(Uri.parse("content://com.arkhdev.kineticpendulum.qa.nonexistent/new-export"))
            }
            await { exports.state.value.stage == ExportStage.ERROR }
            check(exports.state.value.uri == null && exports.state.value.cleanupIncomplete)
            report.put("missingProviderFailureVisibleNoSuccess", true)
            report.put("providerCannotDeleteWarning", true)

            val uri = Uri.parse(checkNotNull(source) { "Pass a genuine Composer-created URI" })
            MediaMetadataRetriever().use { retriever ->
                retriever.setDataSource(app, uri)
                check(retriever.extractMetadata(MediaMetadataRetriever.METADATA_KEY_DURATION) == "30000")
                report.put("androidDecodedDurationMs", 30000)
            }
            val player = MediaPlayer()
            try {
                player.setAudioAttributes(AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA)
                    .setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build())
                player.setDataSource(app, uri); player.prepare()
                report.put("playerPreparedDurationMs",player.duration)
                check(player.duration == 30000) { "Player duration=${player.duration}" }
                player.start()
                await(15) { player.isPlaying && player.currentPosition > 0 }
                report.put("playStart", player.currentPosition)
                player.seekTo(15000L, MediaPlayer.SEEK_CLOSEST)
                await(15) { player.isPlaying && player.currentPosition in 14900..17000 }
                report.put("playMiddle", player.currentPosition)
                player.seekTo(29000L, MediaPlayer.SEEK_CLOSEST)
                await(15) { player.currentPosition >= 28900 }; report.put("playEnd", player.currentPosition)
            } finally { player.release() }
            check(volume == manager.getStreamVolume(AudioManager.STREAM_MUSIC))
            check(app.packageManager.getPackageInfo(app.packageName, android.content.pm.PackageManager.GET_PERMISSIONS)
                .requestedPermissions.orEmpty().none { it == "android.permission.RECORD_AUDIO" || it.contains("STORAGE") })
            report.put("mediaVolumeUnchanged", volume).put("noMicrophoneOrStoragePermission", true)
            report.put("status", "PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING")
            File(app.filesDir, "02a_instrumentation.json").writeText(report.toString(2))
            bundle.putString("stream", report.toString()); finish(0, bundle)
        } catch (e: Exception) {
            report.put("status", "FAIL").put("error", "${e.javaClass.simpleName}: ${e.message}")
            File(targetContext.filesDir, "02a_instrumentation.json").writeText(report.toString(2))
            bundle.putString("stream", report.toString()); finish(1, bundle)
        }
    }
}
