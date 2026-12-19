package com.kineticmusic.pendulum.ads

/** Explicit output, passive-native and owner-authorized Back navigation boundaries. */
object AdOpportunities {
    val passiveRoutes = setOf("home", "songs", "templates", "creations")
    val normal = mapOf("composer" to "IN-01", "song" to "IN-02", "songs" to "IN-02",
        "hand" to "IN-03", "face" to "IN-04")
    val exports = mapOf("hand" to "IN-05", "face" to "IN-06", "composer" to "IN-07")
    val embedded = mapOf("HOME_NATIVE" to "NA-01", "SONGS_NATIVE" to "NA-02",
        "FACE_CATALOG_NATIVE" to "NA-03", "HAND_RECORDINGS_NATIVE" to "NA-04",
        "FACE_RECORDINGS_NATIVE" to "NA-05", "TEMPLATES_NATIVE" to "NA-06", "CREATIONS_NATIVE" to "NA-06",
        "HAND_ACCOMPANIMENT_NATIVE" to "NA-08", "ONBOARDING_NATIVE" to "NA-09")
    fun normalAllowed(route: String, destination: String) = route in normal && destination in passiveRoutes
    fun nativeAfter(index: Int, count: Int) = count >= 4 && index == 3
    fun nativeEveryFourth(index: Int, count: Int) = index >= 0 && index < count && (index + 1) % 4 == 0
    fun embeddedId(placement: String, instance: String = placement) =
        (embedded[placement] ?: placement) + if(instance == placement) "" else ":$instance"
}

/** Counts musical commands, not camera time, taps or synthetic engagement. One boundary per session. */
class PerformanceOpportunity {
    private var id = ""
    private var startedUs = -1L
    private var lastUs = -1L
    private var commands = 0
    private var consumed = true
    fun start(id: String) { this.id = id; startedUs = -1; lastUs = -1; commands = 0; consumed = false }
    fun music(timeUs: Long) { if (!consumed) { if (startedUs < 0) startedUs = timeUs; lastUs = timeUs; commands++ } }
    fun output() { consumed = true }
    fun cancel() { consumed = true }
    fun take(): String? {
        if (consumed) return null
        consumed = true
        return id.takeIf { commands >= 3 && lastUs - startedUs >= 5_000_000 }
    }
}
