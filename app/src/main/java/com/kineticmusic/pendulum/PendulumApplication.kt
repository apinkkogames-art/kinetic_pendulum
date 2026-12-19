package com.kineticmusic.pendulum

import android.app.Application
import androidx.room.Room
import com.kineticmusic.pendulum.data.*

class PendulumApplication: Application() {
    val privacy by lazy { com.kineticmusic.pendulum.privacy.PrivacyFoundation(this) }
    override fun onCreate() { super.onCreate(); privacy.ads.prepareStartup(); privacy.newStartup() }
    val exportGate = com.kineticmusic.pendulum.music.ExportGate()
    val wavExports by lazy { com.kineticmusic.pendulum.audio.WavExportController(this, exportGate) }
    val mp4Exports by lazy { com.kineticmusic.pendulum.video.Mp4ExportController(this, exportGate) }
    val preferences by lazy { Preferences(this) }
    val repository: CreationRepository by lazy {
        RoomCreationRepository(Room.databaseBuilder(this,CreationDatabase::class.java,"creations.db")
            .build().creations()) // Schema v1; future changes require explicit migrations, never destructive fallback.
    }
}
