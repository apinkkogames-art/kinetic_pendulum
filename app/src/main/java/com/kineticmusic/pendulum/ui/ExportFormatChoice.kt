package com.kineticmusic.pendulum.ui

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import com.kineticmusic.pendulum.R

@Composable internal fun ExportFormatChoice(video: Boolean, enabled: Boolean, switch: ()->Unit) {
    Row(Modifier.fillMaxWidth(), horizontalArrangement=Arrangement.spacedBy(12.dp)) {
        listOf(false,true).forEach { mp4 ->
            StudioFilterChip(selected=video==mp4,onClick={ if(video!=mp4) switch() },enabled=enabled,
                modifier=Modifier.weight(1f).heightIn(min=48.dp),
                label={Text(stringResource(if(mp4) R.string.video_choice else R.string.audio_choice))},
                colors=FilterChipDefaults.filterChipColors(containerColor=ControlInk,labelColor=Secondary,
                    selectedContainerColor=Accent.copy(alpha=.30f),selectedLabelColor=White))
        }
    }
}
