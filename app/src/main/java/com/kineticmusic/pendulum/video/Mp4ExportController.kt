package com.kineticmusic.pendulum.video

import com.kineticmusic.pendulum.audio.ExportStage
import com.kineticmusic.pendulum.audio.ExportNames
import android.system.Os
import android.system.OsConstants
import org.json.JSONObject

import android.content.ContentValues
import android.content.Context
import android.net.Uri
import android.os.Environment
import android.provider.MediaStore
import android.provider.OpenableColumns
import com.kineticmusic.pendulum.R
import com.kineticmusic.pendulum.music.*
import kotlinx.coroutines.*
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import java.util.concurrent.CancellationException
import java.util.concurrent.atomic.AtomicReference

data class VideoExportState(
    val visible: Boolean=false, val recovering: Boolean=true,
    val stage: ExportStage=ExportStage.READY, val name: String="", val seconds: Int=30,
    val composition: Composition=Composition(), val progress: Mp4Progress=Mp4Progress(),
    val uri: Uri?=null, val location: String?=null, val result: JSONObject?=null,
    val error: Int?=null, val backgroundCancelled: Boolean=false, val cleanupIncomplete: Boolean=false
) {
    val active get()=stage in listOf(ExportStage.RENDERING,ExportStage.SAVING)
}

/** Application-owned single export; rotation attaches to the same state/job. Foreground
 * only: Activity.onStop cancels unless changing configuration. No Room writes or live
 * AudioTrack operations. A journal only ever cleans this app's still-pending media. */
class Mp4ExportController(context: Context, private val gate: ExportGate) {
    private val app = context.applicationContext
    private val resolver = app.contentResolver
    private val journal = app.getSharedPreferences("mp4_export_pending_v1", Context.MODE_PRIVATE)
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    private val mutable = MutableStateFlow(VideoExportState())
    val state = mutable.asStateFlow()
    private var cancellation = RenderCancellation()
    // Once COMMITTING wins, the last cancel button tap cannot undo a finished file.
    private enum class Commit { OPEN, CANCELLED, COMMITTING }
    private val commit = AtomicReference(Commit.OPEN)

    init { scope.launch {
        var cleanupFailed = false
        val interrupted = journal.getStringSet("uris", emptySet())!!.toSet()
        for (raw in interrupted) {
            try {
                val uri = Uri.parse(raw)
                check(uri.authority == MediaStore.AUTHORITY && uri.path?.startsWith("/external_primary/video/media/") == true)
                resolver.query(uri, arrayOf(MediaStore.MediaColumns.IS_PENDING, MediaStore.MediaColumns.OWNER_PACKAGE_NAME), null, null, null)?.use { c ->
                    if (c.moveToFirst() && c.getInt(0) == 1 && c.getString(1) == app.packageName) {
                        check(resolver.delete(uri, null, null) == 1)
                    }
                } ?: error("Cannot inspect interrupted export")
                forgetPending(uri)
            } catch (_: Exception) { cleanupFailed = true }
        }
        mutable.update { it.copy(recovering = false, visible = interrupted.isNotEmpty(),
            stage = if (cleanupFailed) ExportStage.ERROR else if (interrupted.isNotEmpty()) ExportStage.CANCELLED else ExportStage.READY,
            cleanupIncomplete = cleanupFailed, error = if (cleanupFailed) R.string.export_cleanup_error else null) }
    } }

    // Synchronous durable journal writes execute only on the IO dispatcher.
    private fun rememberPending(uri: Uri) {
        val items = journal.getStringSet("uris", emptySet())!!.toSet() + uri.toString()
        check(journal.edit().putStringSet("uris", items).commit())
    }
    private fun forgetPending(uri: Uri) {
        val items = journal.getStringSet("uris", emptySet())!!.toSet() - uri.toString()
        check(journal.edit().putStringSet("uris", items).commit())
    }

    fun open(title: String, composition: Composition) {
        if (state.value.recovering || gate.active) return
        mutable.value = VideoExportState(visible = true, recovering = false,
            name = ExportNames.sanitize(title), composition = composition.copy())
    }
    fun dismiss() { if (!gate.active) mutable.update { it.copy(visible = false) } }
    fun name(value: String) { if (!gate.active) mutable.update { it.copy(name = value) } }
    fun duration(value: Int) { if (!gate.active && value in WavFormat.durations) mutable.update { it.copy(seconds = value) } }
    fun retry() { if (!gate.active) mutable.update { it.copy(stage = ExportStage.READY, progress = Mp4Progress(), uri = null, result = null, error = null, backgroundCancelled = false) } }
    fun cancel(background: Boolean = false) {
        if (state.value.stage !in listOf(ExportStage.RENDERING, ExportStage.SAVING)) return
        if (commit.compareAndSet(Commit.OPEN, Commit.CANCELLED)) {
            mutable.update { it.copy(backgroundCancelled = background) }
            cancellation.cancel()
        }
    }
    private fun acquire(composition: Composition): Boolean {
        if (state.value.recovering || !ExportNames.valid(state.value.name) || !gate.tryAcquire()) return false
        cancellation = RenderCancellation(); commit.set(Commit.OPEN)
        mutable.update { it.copy(composition = composition.copy(), progress = Mp4Progress(), uri = null, result = null, error = null, cleanupIncomplete = false, backgroundCancelled = false) }
        return true
    }
    fun start(composition: Composition, beforeRender: () -> Unit = {}) {
        if (!acquire(composition)) return
        try { beforeRender() } catch (e: Exception) { gate.release(); throw e }
        launch()
    }
    private fun launch() {
        val request = state.value
        val snapshot = request.composition
        mutable.update { it.copy(stage = ExportStage.RENDERING) }
        scope.launch {
            var owned: Uri? = null
            var published = false
            try {
                cancellation.check()
                run {
                    val values = ContentValues().apply {
                        put(MediaStore.Video.Media.DISPLAY_NAME, ExportNames.unique(request.name).removeSuffix(".wav") + ".mp4")
                        put(MediaStore.Video.Media.MIME_TYPE, "video/mp4")
                        put(MediaStore.Video.Media.RELATIVE_PATH, Environment.DIRECTORY_MOVIES + "/Kinetic Music/")
                        put(MediaStore.Video.Media.IS_PENDING, 1)
                    }
                    owned = resolver.insert(MediaStore.Video.Media.getContentUri(MediaStore.VOLUME_EXTERNAL_PRIMARY), values)
                        ?: error("MediaStore insert failed")
                    rememberPending(checkNotNull(owned))
                }
                val uri = checkNotNull(owned)
                val encoding = resolver.openFileDescriptor(uri, "rw")?.use { fd ->
                    Os.lseek(fd.fileDescriptor, 0, OsConstants.SEEK_SET) // Fail safely on non-seekable providers.
                    NativeMp4Renderer().render(fd.fileDescriptor,snapshot,request.seconds,cancellation) { p ->
                        mutable.update { it.copy(progress=p) }
                    }
                } ?: error("Cannot open seekable output")
                mutable.update { it.copy(stage = ExportStage.SAVING) }
                val result = Mp4Inspection.inspect(app,uri,request.seconds,cancellation)
                    .put("videoEncoder",encoding.videoEncoder).put("audioEncoder",encoding.audioEncoder)
                    .put("bitrate",encoding.bitrate).put("bitrateMode",encoding.bitrateMode)
                    .put("skippedPrimingPackets",encoding.skippedPrimingPackets)
                    .put("primingCompensationFrames",encoding.primingFrames)
                    .put("pcmPeak",encoding.pcm.peak).put("pcmRms",encoding.pcm.rms)
                cancellation.check()
                var actualName = ""; var location: String? = null
                val columns = arrayOf(OpenableColumns.DISPLAY_NAME, MediaStore.Video.Media.RELATIVE_PATH)
                resolver.query(uri, columns, null, null, null)?.use { c ->
                    check(c.moveToFirst()); actualName = c.getString(0)
                    location = c.getString(1)
                } ?: error("Cannot read output name")
                check(actualName.isNotBlank())
                if (!commit.compareAndSet(Commit.OPEN, Commit.COMMITTING)) throw CancellationException()
                run {
                    check(resolver.update(uri, ContentValues().apply { put(MediaStore.Video.Media.IS_PENDING, 0) }, null, null) == 1)
                    published = true // Never delete a published artifact, even if a readback provider fails.
                    resolver.query(uri, arrayOf(MediaStore.Video.Media.IS_PENDING), null, null, null)?.use {
                        check(it.moveToFirst() && it.getInt(0) == 0)
                    } ?: error("Cannot verify publication")
                }
                published = true
                runCatching { forgetPending(uri) }
                withContext(Dispatchers.Main.immediate) {
                    (app as com.kineticmusic.pendulum.PendulumApplication).privacy.ads.verifiedExport(uri.toString(), "composer") {
                        mutable.update { it.copy(stage = ExportStage.SUCCESS, name = actualName, uri = uri, location = location, result = result) }
                    }
                }
            } catch (e: Exception) {
                var cleanupIncomplete = false
                if (!published && owned != null) {
                    val incompleteUri = owned
                    cleanupIncomplete = !runCatching {
                        resolver.delete(incompleteUri, null, null) == 1
                    }.getOrDefault(false)
                    if (!cleanupIncomplete) runCatching { forgetPending(incompleteUri) }
                }
                android.util.Log.w("PendulumMp4Export", "Export failed; cleanupIncomplete=$cleanupIncomplete", e)
                mutable.update { it.copy(stage = if (e is CancellationException) ExportStage.CANCELLED else ExportStage.ERROR,
                    error = if (cleanupIncomplete) R.string.export_cleanup_error else R.string.video_write_error,
                    cleanupIncomplete = cleanupIncomplete) }
            } finally { gate.release() }
        }
    }
}
