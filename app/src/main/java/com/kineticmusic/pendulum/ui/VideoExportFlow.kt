package com.kineticmusic.pendulum.ui

import android.content.ActivityNotFoundException
import android.content.ClipData
import android.content.Intent
import android.graphics.drawable.ColorDrawable
import android.widget.Toast
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.*
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import androidx.compose.ui.window.DialogWindowProvider
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.kineticmusic.pendulum.R
import com.kineticmusic.pendulum.audio.*
import com.kineticmusic.pendulum.music.WavFormat
import com.kineticmusic.pendulum.video.*
import java.text.NumberFormat

/** Native full-height export surface; scrollable content + IME-aware primary actions. */
@Composable internal fun VideoExportFlow(model: PendulumViewModel) {
    val controller = model.videoExports
    val s by controller.state.collectAsStateWithLifecycle()
    val editor by model.state.collectAsStateWithLifecycle()
    val context = LocalContext.current
    val untitled = stringResource(R.string.untitled)
    val shareTitle = stringResource(R.string.export_share)
    if (!s.visible) return
    fun external(share: Boolean) {
        val uri = s.uri ?: return
        try {
            val intent = Intent(if (share) Intent.ACTION_SEND else Intent.ACTION_VIEW).apply {
                type = "video/mp4"
                if (share) putExtra(Intent.EXTRA_STREAM, uri) else setDataAndType(uri, "video/mp4")
                clipData = ClipData.newRawUri("", uri)
                addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
            }
            context.startActivity(if (share) Intent.createChooser(intent, shareTitle) else intent)
        } catch (_: ActivityNotFoundException) {
            Toast.makeText(context, R.string.export_no_player, Toast.LENGTH_LONG).show()
        } catch (_: SecurityException) {
            Toast.makeText(context, R.string.export_open_error, Toast.LENGTH_LONG).show()
        }
    }
    Dialog(onDismissRequest={ if (s.active) controller.cancel() else controller.dismiss() },
        properties=DialogProperties(usePlatformDefaultWidth=false, decorFitsSystemWindows=true,
            dismissOnClickOutside=false)) {
        val dialogView=LocalView.current
        DisposableEffect(dialogView) {
            val window=(dialogView.parent as? DialogWindowProvider)?.window
            // The full export page is opaque, so it needs neither a translucent
            // window nor a dimmed GL SurfaceView underlay during animated redraws.
            window?.setBackgroundDrawable(ColorDrawable(android.graphics.Color.BLACK))
            window?.setDimAmount(0f)
            onDispose { }
        }
        CompositionLocalProvider(LocalContentColor provides White) {
        Column(Modifier.fillMaxSize().background(Color.Black).safeDrawingPadding().imePadding()) {
            Header(stringResource(R.string.video_choice), { if (s.active) controller.cancel() else controller.dismiss() })
            Column(Modifier.weight(1f).verticalScroll(rememberScrollState()).padding(horizontal=20.dp),
                verticalArrangement=Arrangement.spacedBy(16.dp)) {
                if(s.stage==ExportStage.READY) {
                    ExportFormatChoice(true, !model.exportGate.active) {
                        controller.dismiss(); model.exports.open(editor.title.ifBlank { untitled },editor.composition)
                    }
                    Eyebrow(stringResource(R.string.video_badge))
                }
                if(s.stage in listOf(ExportStage.RENDERING,ExportStage.SAVING,ExportStage.PICKING,ExportStage.SUCCESS)) {
                    ExportStatusPill(stringResource(if(s.stage==ExportStage.SUCCESS) R.string.video_success
                        else if(s.stage==ExportStage.SAVING) R.string.export_saving else R.string.export_rendering))
                    ExportMotionHero(s.stage==ExportStage.SUCCESS,
                        Modifier.fillMaxWidth().height(if(s.stage==ExportStage.SUCCESS) 180.dp else 220.dp))
                }
                Text(stringResource(when(s.stage) {
                    ExportStage.SUCCESS -> R.string.video_success
                    ExportStage.CANCELLED -> R.string.export_cancelled
                    ExportStage.ERROR -> R.string.export_error
                    ExportStage.RENDERING -> R.string.export_loading_headline
                    ExportStage.SAVING -> R.string.export_saving
                    else -> R.string.video_intro
                }), color=White,fontSize=23.sp, lineHeight=28.sp, fontWeight=FontWeight.Bold)
                if (s.stage == ExportStage.READY) {
                    val composition = editor.composition
                    PremiumPanel(Modifier.fillMaxWidth()) {
                        Row(Modifier.padding(16.dp),verticalAlignment=Alignment.CenterVertically) {
                            KineticPreview(composition,Modifier.size(68.dp))
                            Column(Modifier.weight(1f).padding(start=12.dp)) {
                                Text(editor.title.ifBlank { untitled },color=White,fontWeight=FontWeight.SemiBold)
                                Text(stringResource(R.string.export_summary,composition.balls,composition.bpm,
                                    stringResource(programName(composition.timbre))),color=Secondary,fontSize=12.sp)
                            }
                        }
                    }
                    OutlinedTextField(value=s.name,onValueChange=controller::name,modifier=Modifier.fillMaxWidth(),
                        label={ Text(stringResource(R.string.export_filename)) },singleLine=true,
                        suffix={ Text(stringResource(R.string.video_extension)) },
                        isError=!ExportNames.valid(s.name),supportingText={ if (!ExportNames.valid(s.name)) Text(stringResource(R.string.export_name_hint)) },
                        colors=OutlinedTextFieldDefaults.colors(focusedTextColor=White,unfocusedTextColor=White,
                            focusedBorderColor=Accent,unfocusedBorderColor=QuietBorder,cursorColor=Accent,
                            focusedLabelColor=Secondary,unfocusedLabelColor=Secondary),shape=RoundedCornerShape(12.dp))
                    Text(stringResource(R.string.export_duration),color=Secondary)
                    Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(6.dp)) {
                        WavFormat.durations.forEach { seconds ->
                            StudioFilterChip(selected=s.seconds==seconds,onClick={ controller.duration(seconds) },
                                modifier=Modifier.weight(1f).heightIn(min=48.dp),
                                colors=FilterChipDefaults.filterChipColors(containerColor=ControlInk,labelColor=Secondary,
                                    selectedContainerColor=Accent.copy(alpha=.30f),selectedLabelColor=White),
                                label={ Text(stringResource(R.string.export_seconds,seconds),fontSize=12.sp,maxLines=1,softWrap=false) })
                        }
                    }
                    PremiumPanel(Modifier.fillMaxWidth()) {
                        Column(Modifier.padding(12.dp),verticalArrangement=Arrangement.spacedBy(8.dp)) {
                            Text(stringResource(R.string.video_profile),color=Secondary,fontWeight=FontWeight.SemiBold)
                            Text(stringResource(R.string.video_audio),fontSize=12.sp,color=Secondary)
                            Text(stringResource(R.string.video_estimate,NumberFormat.getNumberInstance().apply { maximumFractionDigits=1 }.format((com.kineticmusic.pendulum.music.VideoTimeline.BITRATE+192000)*s.seconds/8_000_000.0)),color=White,fontSize=12.sp)
                            Text(stringResource(R.string.video_location),fontSize=12.sp,color=Secondary)
                        }
                    }
                    Text(stringResource(R.string.export_foreground_policy),color=Secondary,fontSize=12.sp)
                    Text(stringResource(R.string.export_playback_policy),color=Secondary,fontSize=12.sp)
                    Text(stringResource(R.string.export_snapshot_note),color=Secondary,fontSize=12.sp)
                } else if (s.stage in listOf(ExportStage.RENDERING,ExportStage.SAVING,ExportStage.PICKING)) {
                    val p=s.progress
                    val ratio=((p.videoFrames.toDouble()/(s.seconds*30)+p.audioFrames.toDouble()/(s.seconds*48000L))/2).coerceIn(0.0,.99)
                    Text(stringResource(if(s.stage==ExportStage.SAVING) R.string.export_saving else if(p.finalizing) R.string.video_finalizing else R.string.video_rendering),color=Secondary)
                    Text(stringResource(R.string.video_progress,(ratio*100).toInt(),p.videoFrames,s.seconds*30,p.audioFrames),color=White,fontSize=15.sp)
                    LinearProgressIndicator(progress={ratio.toFloat()},modifier=Modifier.fillMaxWidth(),color=Accent,trackColor=QuietBorder)
                    Text(stringResource(R.string.export_foreground_policy),color=Secondary,fontSize=12.sp,lineHeight=18.sp)
                    Text(stringResource(R.string.export_playback_policy),color=Secondary,fontSize=12.sp,lineHeight=18.sp)
                } else if (s.stage == ExportStage.SUCCESS) {
                    PremiumPanel(Modifier.fillMaxWidth()) {
                        Column(Modifier.padding(14.dp),verticalArrangement=Arrangement.spacedBy(12.dp)) {
                            Text(s.name,color=White,fontSize=17.sp,lineHeight=24.sp,fontWeight=FontWeight.SemiBold)
                            Text(stringResource(R.string.export_seconds,s.seconds),color=Secondary)
                            Text(stringResource(R.string.video_actual_duration,NumberFormat.getNumberInstance().apply { maximumFractionDigits=3 }.format((s.result?.optLong("measuredDurationUs") ?: 0)/1_000_000.0)),color=Secondary)
                            Text(stringResource(R.string.video_actual_size,NumberFormat.getNumberInstance().apply { maximumFractionDigits=2 }.format((s.result?.optLong("bytes") ?: 0)/1_000_000.0)),color=Secondary)
                            Text(stringResource(R.string.video_rate,(s.result?.optInt("bitrate") ?: 3500000)/1000),color=Secondary)
                            Text(s.location ?: stringResource(R.string.export_chosen_location),color=Secondary)
                            Text(stringResource(R.string.video_profile),color=Secondary,fontSize=12.sp,lineHeight=18.sp)
                        }
                    }
                    Row(Modifier.fillMaxWidth().height(IntrinsicSize.Min),horizontalArrangement=Arrangement.spacedBy(10.dp)) {
                        ExportAction(stringResource(R.string.export_play),{ external(false) },Modifier.weight(1f).fillMaxHeight(),primary=true)
                        ExportAction(stringResource(R.string.export_share),{ external(true) },Modifier.weight(1f).fillMaxHeight())
                    }
                    Text(stringResource(R.string.export_saved_note),color=Secondary,fontSize=12.sp,lineHeight=18.sp)
                    StudioTextButton(onClick={
                        controller.open(editor.title.ifBlank { untitled },editor.composition)
                    },modifier=Modifier.align(Alignment.CenterHorizontally)) {
                        Text(stringResource(R.string.export_another),color=Secondary,fontSize=12.sp)
                    }
                } else {
                    Text(stringResource(if (s.backgroundCancelled) R.string.export_background_cancelled
                        else if (s.stage==ExportStage.CANCELLED) R.string.export_cancelled_body else s.error ?: R.string.video_write_error),color=Secondary)
                    if (s.cleanupIncomplete) Text(stringResource(R.string.export_cleanup_error),color=Danger)
                    DialogAction(stringResource(R.string.export_retry),controller::retry,primary=true)
                }
                Spacer(Modifier.height(8.dp))
            }
            Column(Modifier.fillMaxWidth().padding(horizontal=20.dp,vertical=12.dp),verticalArrangement=Arrangement.spacedBy(8.dp)) {
                when(s.stage) {
                    ExportStage.READY -> {
                        ExportAction(stringResource(R.string.video_start),model::exportMp4,primary=true,
                            enabled=ExportNames.valid(s.name) && !s.recovering)

                    }
                    ExportStage.PICKING -> Unit
                    ExportStage.RENDERING,ExportStage.SAVING -> ExportAction(stringResource(R.string.cancel),{ controller.cancel() })
                    else -> ExportAction(stringResource(R.string.export_done),controller::dismiss)
                }
            }
        }
        }
    }
}

