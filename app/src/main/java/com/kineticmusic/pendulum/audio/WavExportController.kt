package com.kineticmusic.pendulum.audio

import android.content.ContentValues
import android.content.Context
import android.net.Uri
import android.os.Environment
import android.provider.DocumentsContract
import android.provider.MediaStore
import android.provider.OpenableColumns
import com.kineticmusic.pendulum.R
import com.kineticmusic.pendulum.music.*
import kotlinx.coroutines.*
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import java.security.MessageDigest
import java.util.UUID
import java.util.concurrent.CancellationException
import java.util.concurrent.atomic.AtomicReference

enum class ExportStage { READY, PICKING, RENDERING, SAVING, SUCCESS, CANCELLED, ERROR }
data class AudioExportState(
    val visible: Boolean = false, val recovering: Boolean = true,
    val stage: ExportStage = ExportStage.READY, val name: String = "", val seconds: Int = 30,
    val composition: Composition = Composition(), val frames: Long = 0,
    val uri: Uri? = null, val location: String? = null, val result: WavRenderResult? = null,
    val error: Int? = null, val backgroundCancelled: Boolean = false,
    val cleanupIncomplete: Boolean = false
) {
    val active get() = stage in listOf(ExportStage.PICKING, ExportStage.RENDERING, ExportStage.SAVING)
}

object ExportNames {
    fun sanitize(raw: String): String = raw.removeSuffix(".wav")
        .replace(Regex("[\\\\/:*?\"<>|\\p{Cntrl}]"), "_").trim().trim('.')
        .codePoints().limit(64).toArray().let { String(it, 0, it.size) }
    fun valid(raw: String): Boolean = raw.isNotBlank() && sanitize(raw) == raw && raw.toByteArray().size <= 192
    fun unique(raw: String): String = "${sanitize(raw)}_${UUID.randomUUID().toString().take(8)}.wav"
}

/** Application-owned single export; rotation attaches to the same state/job. Foreground
 * only: Activity.onStop cancels unless changing configuration. No Room writes or live
 * AudioTrack operations. A journal only ever cleans this app's still-pending media. */
class WavExportController(context: Context, private val gate: ExportGate) {
    private val app = context.applicationContext
    private val resolver = app.contentResolver
    private val journal = app.getSharedPreferences("wav_export_pending_v1", Context.MODE_PRIVATE)
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    private val mutable = MutableStateFlow(AudioExportState())
    val state = mutable.asStateFlow()
    private var cancellation = RenderCancellation()
    // Once COMMITTING wins, the last cancel button tap cannot undo a finished file.
    private enum class Commit { OPEN, CANCELLED, COMMITTING }
    private val commit = AtomicReference(Commit.OPEN)
    private var pickerSnapshot: Composition? = null

    init { scope.launch {
        var cleanupFailed = false
        val interrupted = journal.getStringSet("uris", emptySet())!!.toSet()
        for (raw in interrupted) {
            try {
                val uri = Uri.parse(raw)
                check(uri.authority == MediaStore.AUTHORITY)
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
        mutable.value = AudioExportState(visible = true, recovering = false,
            name = ExportNames.sanitize(title), composition = composition.copy())
    }
    fun dismiss() { if (!gate.active) mutable.update { it.copy(visible = false) } }
    fun name(value: String) { if (!gate.active) mutable.update { it.copy(name = value) } }
    fun duration(value: Int) { if (!gate.active && value in WavFormat.durations) mutable.update { it.copy(seconds = value) } }
    fun retry() { if (!gate.active) mutable.update { it.copy(stage = ExportStage.READY, frames = 0, uri = null, result = null, error = null, backgroundCancelled = false) } }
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
        pickerSnapshot = composition.copy()
        mutable.update { it.copy(composition = composition.copy(), frames = 0, uri = null, result = null, error = null, cleanupIncomplete = false, backgroundCancelled = false) }
        return true
    }
    fun start(composition: Composition, beforeRender: () -> Unit = {}) {
        if (acquire(composition)) { beforeRender(); launch(null) }
    }
    fun preparePicker(composition: Composition): String? {
        if (!acquire(composition)) return null
        mutable.update { it.copy(stage = ExportStage.PICKING) }
        return ExportNames.unique(state.value.name)
    }
    fun pickerResult(uri: Uri?) {
        if (state.value.stage != ExportStage.PICKING) {
            // A result can arrive after process death without its immutable request.
            // Never render the default composition into that selected document.
            if (uri != null) scope.launch {
                val removed = runCatching { DocumentsContract.deleteDocument(resolver, uri) }.getOrDefault(false)
                mutable.update { it.copy(visible = true, stage = ExportStage.CANCELLED,
                    cleanupIncomplete = !removed, error = if (removed) null else R.string.export_cleanup_error) }
            }
            return
        }
        if (uri == null) { pickerSnapshot = null; gate.release(); mutable.update { it.copy(stage = ExportStage.READY) }; return }
        launch(uri)
    }
    fun pickerUnavailable() {
        pickerSnapshot = null; gate.release()
        mutable.update { it.copy(stage = ExportStage.ERROR, error = R.string.export_picker_error) }
    }
    private fun launch(document: Uri?) {
        val request = state.value
        val snapshot = pickerSnapshot ?: request.composition
        pickerSnapshot = null
        mutable.update { it.copy(stage = ExportStage.RENDERING) }
        scope.launch {
            var owned: Uri? = document
            var published = false
            try {
                cancellation.check()
                if (document == null) {
                    val values = ContentValues().apply {
                        put(MediaStore.Audio.Media.DISPLAY_NAME, ExportNames.unique(request.name))
                        put(MediaStore.Audio.Media.MIME_TYPE, "audio/wav")
                        put(MediaStore.Audio.Media.RELATIVE_PATH, Environment.DIRECTORY_MUSIC + "/Kinetic Music/")
                        put(MediaStore.Audio.Media.IS_PENDING, 1)
                    }
                    owned = resolver.insert(MediaStore.Audio.Media.getContentUri(MediaStore.VOLUME_EXTERNAL_PRIMARY), values)
                        ?: error("MediaStore insert failed")
                    rememberPending(checkNotNull(owned))
                }
                val uri = checkNotNull(owned)
                val output = resolver.openOutputStream(uri, "w") ?: error("Cannot open output")
                var lastPercent = -1
                val result = OfflineWavRenderer().render(snapshot, request.seconds, output, cancellation) { frames, total ->
                    val percent = (frames * 100 / total).toInt()
                    if (percent != lastPercent || frames == total) {
                        lastPercent = percent; mutable.update { it.copy(frames = frames) }
                    }
                }
                mutable.update { it.copy(stage = ExportStage.SAVING) }
                verify(uri, request.seconds, result)
                cancellation.check()
                var actualName = ""; var location: String? = null
                val columns = if (document == null) arrayOf(OpenableColumns.DISPLAY_NAME, MediaStore.Audio.Media.RELATIVE_PATH) else arrayOf(OpenableColumns.DISPLAY_NAME)
                resolver.query(uri, columns, null, null, null)?.use { c ->
                    check(c.moveToFirst()); actualName = c.getString(0)
                    if (document == null) location = c.getString(1)
                } ?: error("Cannot read output name")
                check(actualName.isNotBlank())
                if (!commit.compareAndSet(Commit.OPEN, Commit.COMMITTING)) throw CancellationException()
                if (document == null) {
                    check(resolver.update(uri, ContentValues().apply { put(MediaStore.Audio.Media.IS_PENDING, 0) }, null, null) == 1)
                    resolver.query(uri, arrayOf(MediaStore.Audio.Media.IS_PENDING), null, null, null)?.use {
                        check(it.moveToFirst() && it.getInt(0) == 0)
                    } ?: error("Cannot verify publication")
                }
                published = true
                if (document == null) runCatching { forgetPending(uri) }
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
                        if (document != null) DocumentsContract.deleteDocument(resolver, incompleteUri)
                        else resolver.delete(incompleteUri, null, null) == 1
                    }.getOrDefault(false)
                    if (document == null && !cleanupIncomplete) runCatching { forgetPending(incompleteUri) }
                }
                android.util.Log.w("PendulumExport", "Export failed: ${e.javaClass.simpleName}; cleanupIncomplete=$cleanupIncomplete")
                mutable.update { it.copy(stage = if (e is CancellationException) ExportStage.CANCELLED else ExportStage.ERROR,
                    error = if (cleanupIncomplete) R.string.export_cleanup_error else R.string.export_write_error,
                    cleanupIncomplete = cleanupIncomplete) }
            } finally { gate.release() }
        }
    }
    private fun verify(uri: Uri, seconds: Int, expected: WavRenderResult) {
        val digest = MessageDigest.getInstance("SHA-256")
        var count = 0L
        resolver.openInputStream(uri)?.use { input ->
            val header = ByteArray(44); var n = 0
            while (n < header.size) { val got = input.read(header, n, header.size - n); check(got > 0); n += got }
            check(header.contentEquals(WavFormat.header(seconds))); digest.update(header); count += 44
            val buffer = ByteArray(16384)
            while (true) {
                cancellation.check(); val read = input.read(buffer); if (read < 0) break
                digest.update(buffer, 0, read); count += read
            }
        } ?: error("Cannot verify output")
        check(count == expected.bytes)
        check(digest.digest().joinToString("") { "%02x".format(it) } == expected.sha256)
    }
}
