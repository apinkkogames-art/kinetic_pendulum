package com.kineticmusic.pendulum.privacy

enum class Feature { COMPOSER, HAND, FACE, SONGS }
enum class ExportType { WAV, MP4 }
enum class Outcome { SUCCESS, FAILED, CANCELLED }
enum class ProductEvent { HOME_FEATURE_SELECT, COMPOSER_OPEN, SONG_PREVIEW, SONG_SAVE,
    HAND_CAMERA_START, FACE_CAMERA_START, FACE_PRESET_SELECTED, RECORD_START, RECORD_COMPLETE,
    EXPORT_BEGIN, EXPORT_SUCCESS, EXPORT_FAILURE, RECORDING_OPEN }
enum class TraceName { APP_START, COMPOSER_OPEN, HAND_CAMERA_READY, FACE_CAMERA_READY, EXPORT_WAV, EXPORT_MP4 }
enum class FailureCategory { EXPORT_FAILED, CAMERA_UNAVAILABLE, PREFERENCES_UNAVAILABLE }
data class TelemetryChoice(val analytics: Boolean = false, val diagnostics: Boolean = false)
data class SafeEvent(val event: ProductEvent, val feature: Feature? = null,
    val exportType: ExportType? = null, val outcome: Outcome? = null)
interface TraceHandle { fun stop() }
interface TelemetrySink {
    fun collection(choice: TelemetryChoice)
    fun event(value: SafeEvent)
    fun failure(category: FailureCategory)
    fun trace(name: TraceName): TraceHandle
}
object DisabledTelemetry : TelemetrySink {
    override fun collection(choice: TelemetryChoice) = Unit
    override fun event(value: SafeEvent) = Unit
    override fun failure(category: FailureCategory) = Unit
    override fun trace(name: TraceName) = object : TraceHandle { override fun stop() = Unit }
}
/** No strings, titles, URIs, raw Throwables, camera inputs or per-frame entry point. */
class TelemetryGateway(private val sink: TelemetrySink, val configured: Boolean) {
    // Local SDK-dispatch count only. Never represents server/Console receipt.
    var dispatchedEvents: Long = 0; private set
    var choice = TelemetryChoice(); private set
    private val traces = mutableSetOf<TraceHandle>()
    fun collection(value: TelemetryChoice) {
        choice = if (configured) value else TelemetryChoice()
        guarded { sink.collection(choice) }
        if (!choice.diagnostics) { traces.toList().forEach { it.stop() }; traces.clear() }
    }
    fun event(value: SafeEvent) { if (choice.analytics) guarded { sink.event(value); dispatchedEvents++ } }
    fun failure(category: FailureCategory) { if (choice.diagnostics) guarded { sink.failure(category) } }
    fun trace(name: TraceName): TraceHandle {
        val delegate = if (choice.diagnostics) runCatching { sink.trace(name) }.getOrDefault(DisabledTelemetry.trace(name)) else DisabledTelemetry.trace(name)
        var stopped = false
        val handle = object : TraceHandle { override fun stop() {
            if (!stopped) { stopped = true; guarded { delegate.stop() }; traces.remove(this) }
        } }
        if (choice.diagnostics) traces.add(handle)
        return handle
    }
    private inline fun guarded(block: () -> Unit) { try { block() } catch (_: RuntimeException) { /* Vendor failure cannot break creation. */ } }
}

/** Observes verified terminal state transitions; never queues events for a later opt-in. */
class ExportTelemetry(private val gateway: TelemetryGateway, private val type: ExportType) {
    private var active = false
    private var trace: TraceHandle? = null
    fun stage(running: Boolean, outcome: Outcome? = null, verified: Boolean = false) {
        if (running && !active) {
            active = true
            trace = gateway.trace(if (type == ExportType.WAV) TraceName.EXPORT_WAV else TraceName.EXPORT_MP4)
            gateway.event(SafeEvent(ProductEvent.EXPORT_BEGIN, exportType = type))
        }
        if (active && !running) {
            active = false; trace?.stop(); trace = null
            if (outcome == Outcome.SUCCESS && verified) gateway.event(SafeEvent(ProductEvent.EXPORT_SUCCESS, exportType = type, outcome = outcome))
            else if (outcome != null && outcome != Outcome.SUCCESS) {
                gateway.event(SafeEvent(ProductEvent.EXPORT_FAILURE, exportType = type, outcome = outcome))
                if (outcome == Outcome.FAILED) gateway.failure(FailureCategory.EXPORT_FAILED)
            }
        }
    }
}
