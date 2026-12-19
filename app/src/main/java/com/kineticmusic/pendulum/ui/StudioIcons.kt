package com.kineticmusic.pendulum.ui
import androidx.compose.material3.Icon
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.painterResource
import com.kineticmusic.pendulum.R
@Composable internal fun StudioIcon(name: String,color: Color=White,modifier: Modifier=Modifier) {
    val id=when(name) {
        "hand_camera" -> R.drawable.studio_hand_camera
        "face_camera" -> R.drawable.studio_face_camera
        "home" -> R.drawable.studio_home
        "templates" -> R.drawable.studio_templates
        "creations" -> R.drawable.studio_creations
        "songs" -> R.drawable.studio_songs
        "favorite" -> R.drawable.studio_favorite
        "search" -> R.drawable.studio_search
        "export" -> R.drawable.studio_export
        "audio" -> R.drawable.studio_audio
        "visual" -> R.drawable.studio_visual
        "instrument" -> R.drawable.studio_instrument
        "palette" -> R.drawable.studio_palette
        "save" -> R.drawable.studio_save
        "share" -> R.drawable.studio_share
        "settings" -> R.drawable.studio_settings
        "privacy" -> R.drawable.studio_privacy
        "terms" -> R.drawable.studio_terms
        "about" -> R.drawable.studio_about
        "note" -> R.drawable.studio_note
        "phrase" -> R.drawable.studio_phrase
        "duplicate" -> R.drawable.studio_duplicate
        "undo" -> R.drawable.studio_undo
        "redo" -> R.drawable.studio_redo
        "section" -> R.drawable.studio_section
        "close" -> R.drawable.studio_close
        "back" -> R.drawable.studio_back
        "play" -> R.drawable.studio_play
        "pause" -> R.drawable.studio_pause
        "reset" -> R.drawable.studio_reset
        "language" -> R.drawable.studio_language
        else -> R.drawable.studio_about
    }
    Icon(painterResource(id),null,modifier,tint=color)
}
