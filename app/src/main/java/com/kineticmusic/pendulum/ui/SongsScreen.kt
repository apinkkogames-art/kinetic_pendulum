package com.kineticmusic.pendulum.ui

import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.res.pluralStringResource
import androidx.compose.ui.semantics.*
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.*
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.kineticmusic.pendulum.R
import com.kineticmusic.pendulum.music.*
import kotlinx.coroutines.delay
import java.util.Locale

private val titles=listOf(R.string.song_neon_nocturne,R.string.song_glass_horizon,R.string.song_electric_bloom,
    R.string.song_moonlit_clock,R.string.song_solar_waltz,R.string.song_rain_ribbon,R.string.song_violet_drift,
    R.string.song_golden_tide,R.string.song_orbit_runner,R.string.song_midnight_arcade,R.string.song_lumen_garden,R.string.song_paper_comet)
private val descriptions=listOf(R.string.song_desc_neon_nocturne,R.string.song_desc_glass_horizon,R.string.song_desc_electric_bloom,
    R.string.song_desc_moonlit_clock,R.string.song_desc_solar_waltz,R.string.song_desc_rain_ribbon,R.string.song_desc_violet_drift,
    R.string.song_desc_golden_tide,R.string.song_desc_orbit_runner,R.string.song_desc_midnight_arcade,R.string.song_desc_lumen_garden,R.string.song_desc_paper_comet)
internal fun songTitle(song: SongDefinition)=titles[SongCatalog.entries.indexOf(song)]
private fun songDescription(song: SongDefinition)=descriptions[SongCatalog.entries.indexOf(song)]
private fun songCategory(id: String)=when(id) {
    "ambient" -> R.string.song_ambient
    "relax" -> R.string.r3r1_relax
    "groove" -> R.string.r3r1_groove
    else -> R.string.r3r1_classic
}
private fun clock(nanos: Long): String {
    val seconds=nanos.coerceAtLeast(0)/1_000_000_000
    return String.format(Locale.ROOT,"%d:%02d",seconds/60,seconds%60)
}

@Composable private fun SongFavorite(song: SongDefinition,selected: Boolean,toggle: ()->Unit) {
    val label=stringResource(if(selected) R.string.song_unfavorite else R.string.song_favorite,stringResource(songTitle(song)))
    StudioTextButton(onClick=toggle,modifier=Modifier.heightIn(min=48.dp).semantics {
        contentDescription=label;this.selected=selected
    }) { StudioIcon("favorite",if(selected) Accent else Secondary,Modifier.size(22.dp)) }
}

@Composable internal fun SongsScreen(model: PendulumViewModel,detail: Boolean,back: ()->Unit) {
    val favorites by model.songFavorites.collectAsStateWithLifecycle()
    val selected by model.selectedSong.collectAsStateWithLifecycle()
    val preview by model.previewSongId.collectAsStateWithLifecycle()
    val audio by model.engine.status.collectAsStateWithLifecycle()
    var query by rememberSaveable { mutableStateOf("") }
    var category by rememberSaveable { mutableStateOf("all") }
    var favoritesOnly by rememberSaveable { mutableStateOf(false) }
    var position by remember { mutableLongStateOf(0) }
    LaunchedEffect(preview,audio.playing) {
        do { position=model.engine.positionNanos();delay(100) } while(audio.playing)
    }
    val song=if(detail) SongCatalog.find(selected ?: "") else null
    val names=SongCatalog.entries.associate { it.id to (stringResource(songTitle(it)) to stringResource(songDescription(it))) }
    val filtered=SongCatalog.entries.filter {
        (category=="all" || it.category==category) && (!favoritesOnly || it.id in favorites) &&
            (names.getValue(it.id).toList().any { value -> value.contains(query.trim(),ignoreCase=true) })
    }
    Column(Modifier.fillMaxSize().imePadding().padding(horizontal=18.dp)) {
        Header(if(song==null) stringResource(R.string.songs) else names.getValue(song.id).first,back)
        if(song==null) {
            // A single bounded scroll viewport keeps the catalog reachable when
            // search, filters and accessibility text exceed a short window.
            LazyColumn(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(12.dp),contentPadding=PaddingValues(bottom=24.dp)) {
            item(key="catalog_controls") {
            Box(Modifier.fillMaxWidth().heightIn(min=80.dp).padding(bottom=12.dp)) {
                Image(painterResource(R.drawable.bg_songs_premium),null,Modifier.matchParentSize(),contentScale=ContentScale.Crop)
                Column(Modifier.fillMaxWidth(.7f).padding(vertical=10.dp)) {
                    Eyebrow(stringResource(R.string.studio_catalog))
                    Text(stringResource(R.string.studio_songs_note),color=Secondary,fontSize=13.sp,lineHeight=20.sp,modifier=Modifier.padding(top=8.dp))
                }
            }
            OutlinedTextField(query,{ query=it },label={ Text(stringResource(R.string.song_search)) },singleLine=true,
                modifier=Modifier.fillMaxWidth(),shape=RoundedCornerShape(14.dp),leadingIcon={ StudioIcon("search",Secondary,Modifier.size(20.dp)) },trailingIcon={ if(query.isNotEmpty()) StudioTextButton(onClick={ query="" }) { Text(stringResource(R.string.song_clear)) } })
            Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                listOf("all","ambient","relax","groove","classic").forEach { id ->
                    StudioFilterChip(category==id,{ category=id },label={ Text(stringResource(if(id=="all") R.string.r3r1_all else songCategory(id))) },modifier=Modifier.heightIn(min=48.dp))
                }
            }
            Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically) {
                StudioFilterChip(favoritesOnly,{ favoritesOnly=!favoritesOnly },label={ Text(stringResource(R.string.song_favorites)) },modifier=Modifier.width(128.dp).heightIn(min=48.dp))
                Text(pluralStringResource(R.plurals.song_count,filtered.size,filtered.size),Modifier.weight(1f).padding(start=12.dp),
                    color=Secondary,fontSize=12.sp,maxLines=1,textAlign=androidx.compose.ui.text.style.TextAlign.End)
            }
            }
                if(filtered.isEmpty()) item { Text(stringResource(if(favoritesOnly && query.isBlank()) R.string.song_empty_favorites else R.string.song_no_results),Modifier.padding(vertical=36.dp),color=Secondary) }
                items(filtered,key={ it.id }) { s ->
                    PremiumPanel(Modifier.fillMaxWidth()) {
                        Column(Modifier.padding(12.dp)) {
                            Row(verticalAlignment=Alignment.CenterVertically) {
                                val art=stringResource(R.string.song_art,names.getValue(s.id).first)
                                KineticPreview(s.defaults,Modifier.size(52.dp).semantics { contentDescription=art })
                                Column(Modifier.weight(1f).padding(start=10.dp)) {
                                    Text(names.getValue(s.id).first,fontWeight=FontWeight.SemiBold,fontSize=14.sp)
                                    Text(stringResource(songCategory(s.category)),color=Secondary,fontSize=11.sp)
                                    Text(stringResource(programName(s.defaults.timbre)),color=Secondary,fontSize=12.sp)
                                }
                                SongFavorite(s,s.id in favorites) { model.favoriteSong(s.id) }
                            }
                            Text(stringResource(R.string.song_meta,s.defaults.bpm,"${s.score.meter}/4",clock(s.score.durationNanos(s.defaults.bpm))),color=Secondary,fontSize=11.sp)
                            Text(names.getValue(s.id).second,color=Secondary,fontSize=12.sp,lineHeight=18.sp,maxLines=2,overflow=androidx.compose.ui.text.style.TextOverflow.Ellipsis,modifier=Modifier.padding(vertical=10.dp))
                            Row(horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                                StudioOutlineButton(onClick={ model.previewSong(s) },modifier=Modifier.weight(1f).heightIn(min=48.dp)) {
                                    Text(stringResource(if(preview==s.id && audio.playing) R.string.pause else R.string.song_preview))
                                }
                                StudioOutlineButton(onClick={ model.songDetail(s.id) },modifier=Modifier.weight(1f).heightIn(min=48.dp)) { Text(stringResource(R.string.song_open)) }
                            }
                            if(preview==s.id) SongProgress(position,s,model::stopSongPreview)
                        }
                    }
                    if (com.kineticmusic.pendulum.ads.AdOpportunities.nativeEveryFourth(filtered.indexOf(s), filtered.size))
                        NativeAdSlot("SONGS_NATIVE", slotKey=s.id, layout=NativeAdLayout.COMPACT)
                }
            }
        } else {
            val title=names.getValue(song.id).first
            Column(Modifier.weight(1f).verticalScroll(rememberScrollState()),verticalArrangement=Arrangement.spacedBy(14.dp)) {
                KineticPreview(song.defaults,Modifier.fillMaxWidth().height(136.dp).semantics { contentDescription=title })
                Row(verticalAlignment=Alignment.CenterVertically) {
                    Column(Modifier.weight(1f)) {
                        Text(stringResource(songCategory(song.category)),color=Highlight)
                        Text(stringResource(programName(song.defaults.timbre)),color=Secondary)
                        Text(stringResource(R.string.song_meta,song.defaults.bpm,"${song.score.meter}/4",clock(song.score.durationNanos(song.defaults.bpm))),color=Secondary,fontSize=13.sp)
                    }
                    SongFavorite(song,song.id in favorites) { model.favoriteSong(song.id) }
                }
                Text(names.getValue(song.id).second,color=Secondary)
                Eyebrow(stringResource(R.string.studio_song_sections))
                val sectionNames=listOf(R.string.editor_intro,R.string.editor_main,R.string.editor_variation,R.string.editor_outro)
                song.score.sections.forEachIndexed { i,s ->
                    Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(12.dp)).background(StudioSurfaceBrush).padding(14.dp),verticalAlignment=Alignment.CenterVertically) {
                        Text("0${i+1}",color=Highlight,fontSize=11.sp,modifier=Modifier.padding(end=14.dp))
                        Text(stringResource(sectionNames[i]),Modifier.weight(1f),fontWeight=FontWeight.Medium)
                        Text(clock(ScoreTime(s.start.toLong(),0,0,song.defaults.bpm).nanos())+" ? "+clock(ScoreTime(s.end.toLong(),0,0,song.defaults.bpm).nanos()),color=Secondary,fontSize=12.sp)
                    }
                }
                Text(stringResource(R.string.song_loop_policy),color=Secondary,fontSize=12.sp,lineHeight=18.sp)
                Row(horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                    StudioOutlineButton(onClick={ model.previewSong(song) },modifier=Modifier.weight(1f).heightIn(min=48.dp)) {
                        Text(stringResource(if(preview==song.id && audio.playing) R.string.pause else R.string.song_preview))
                    }
                    StudioOutlineButton(onClick=model::stopSongPreview,modifier=Modifier.weight(1f).heightIn(min=48.dp)) { Text(stringResource(R.string.song_stop)) }
                }
                if(preview==song.id) SongProgress(position,song,model::stopSongPreview)
                if(audio.error) Text(stringResource(R.string.audio_error),color=Danger)
                Primary(stringResource(R.string.song_use),{ model.useSong(song,title) },Modifier.fillMaxWidth())
                EditorAction(R.string.edit_arrangement,{ model.useSong(song,title);model.openArrangement() },modifier=Modifier.fillMaxWidth(),glyph="note")
                Spacer(Modifier.height(24.dp))
            }
        }
    }
}

@Composable private fun SongProgress(position: Long,song: SongDefinition,stop: ()->Unit) {
    val duration=song.score.durationNanos(song.defaults.bpm)
    Column(Modifier.padding(top=10.dp)) {
        LinearProgressIndicator(progress={ (position.toDouble()/duration).toFloat().coerceIn(0f,1f) },modifier=Modifier.fillMaxWidth(),color=Secondary)
        Row(verticalAlignment=Alignment.CenterVertically) {
            Text(stringResource(R.string.song_progress,clock(position),clock(duration)),Modifier.weight(1f),color=Secondary,fontSize=12.sp)
            StudioTextButton(onClick=stop,modifier=Modifier.heightIn(min=48.dp)) { Text(stringResource(R.string.song_stop)) }
        }
    }
}
