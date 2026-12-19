package com.kineticmusic.pendulum.ads

/** Confirmed in-app Back exits only. A skipped third exit is never queued for later. */
class BackTransitionCounter(restored: Long = 0, private val persist: (Long)->Unit = {}) {
    var total = restored.coerceAtLeast(0); private set
    fun exit(source: String, destination: String): String? {
        if (source == destination || source !in routes || destination !in routes) return null
        total = if (total == Long.MAX_VALUE) 1 else total + 1
        persist(total)
        return if (total % 3L == 0L) "navigation:$total" else null
    }
    companion object {
        private val routes = setOf("home", "composer", "arrangement", "settings", "song", "songs",
            "templates", "creations", "hand", "face")
    }
}
