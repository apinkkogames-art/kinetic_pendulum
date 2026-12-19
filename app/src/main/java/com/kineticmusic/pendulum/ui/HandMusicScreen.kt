package com.kineticmusic.pendulum.ui

import android.Manifest
import android.app.Activity
import android.content.ContextWrapper
import android.content.*
import android.content.pm.PackageManager
import android.net.Uri
import android.provider.Settings
import android.widget.VideoView
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.camera.view.PreviewView
import androidx.compose.foundation.*
import androidx.compose.ui.res.painterResource
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.nativeCanvas
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.draw.clip
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.*
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.*
import androidx.compose.ui.viewinterop.AndroidView
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.*
import com.kineticmusic.pendulum.R
import com.kineticmusic.pendulum.hand.*
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import kotlin.math.min
import kotlinx.coroutines.flow.map
import com.kineticmusic.pendulum.privacy.*
import com.kineticmusic.pendulum.PendulumApplication

@OptIn(ExperimentalMaterial3Api::class)
@Composable internal fun HandMusicScreen(model: PendulumViewModel,controllerOverride: HandStudioController?=null,onBack: ()->Unit) {
    val context=LocalContext.current;val owner=LocalLifecycleOwner.current
    val controller=remember(model,controllerOverride) { controllerOverride ?: HandStudioController(context.applicationContext,model.engine) }
    val state by controller.state.collectAsStateWithLifecycle()
    CameraTelemetryEffects(controller, Feature.HAND, remember(controller) { controller.state.map { it.stage.name to (it.stage.name=="LIVE") } })
    var previewVisible by remember { mutableStateOf(false) };var preview by remember { mutableStateOf<PreviewView?>(null) }
    var help by rememberSaveable { mutableStateOf(false) };var controls by rememberSaveable { mutableStateOf(false) }
    var denied by rememberSaveable { mutableStateOf(false) };var permanent by rememberSaveable { mutableStateOf(false) }
    var mediaError by remember { mutableStateOf(false) }
    var permissionPending by remember { mutableStateOf(false) }
    fun shareReady() {
        controller.shareRecording { uri ->
            if(uri==null) mediaError=true else runCatching {
                context.startActivity(Intent.createChooser(Intent(Intent.ACTION_SEND).setType("video/mp4")
                    .putExtra(Intent.EXTRA_STREAM,uri).apply {
                        clipData=ClipData.newRawUri("",uri);addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                    },null))
            }.onFailure { mediaError=true }
        }
    }

    var fullStage by rememberSaveable { mutableStateOf(false) }
    var galleryOpen by rememberSaveable { mutableStateOf(false) }
    var selectedRecording by remember { mutableStateOf<HandRecording?>(null) }
    val privacy=(context.applicationContext as PendulumApplication).privacy
    val audition: (Int)->Unit = { count ->
        // Release native creative before requesting audio focus, not after the first audio frame.
        privacy.ads.featureSurface("hand",false)
        controller.audition(count)
    }
    LaunchedEffect(selectedRecording) { if(selectedRecording!=null) privacy.telemetry.event(SafeEvent(ProductEvent.RECORDING_OPEN,Feature.HAND)) }
    var pendingDelete by remember { mutableStateOf<HandRecording?>(null) }
    var deleteBusy by remember { mutableStateOf(false) };var deleteError by remember { mutableStateOf(false) }
    SideEffect { privacy.ads.featureSurface("hand", !previewVisible && !permissionPending && state.stage == HandStage.HUB && state.chord==null &&
        selectedRecording == null && pendingDelete == null && !help && !controls && !mediaError && !deleteBusy && !deleteError) }
    DisposableEffect(privacy) { onDispose { privacy.ads.featureSurface("hand", false) } }
    val permission=rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        permissionPending=false
        if(granted) { denied=false;permanent=false;previewVisible=true }
        else { denied=true;permanent=!ActivityCompat.shouldShowRequestPermissionRationale(context.findActivity() ?: return@rememberLauncherForActivityResult,Manifest.permission.CAMERA) }
    }
    val destination=rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("video/mp4")) { target ->
        if(target!=null) controller.saveRecording(target)
    }
    val startCamera: ()->Unit = {
        privacy.ads.featureSurface("hand",false)
        if(ContextCompat.checkSelfPermission(context,Manifest.permission.CAMERA)==PackageManager.PERMISSION_GRANTED) previewVisible=true
        else { permissionPending=true;permission.launch(Manifest.permission.CAMERA) }
    }
    DisposableEffect(controller,owner) {
        val observer=LifecycleEventObserver { _,event -> if(event==Lifecycle.Event.ON_STOP && !privacy.ads.fullscreen) { help=false;controls=false;controller.interrupt();previewVisible=false } }
        owner.lifecycle.addObserver(observer)
        onDispose { owner.lifecycle.removeObserver(observer);controller.close() }
    }
    LaunchedEffect(state.stage) {
        if(state.stage in listOf(HandStage.RESULT,HandStage.ERROR,HandStage.INTERRUPTED,HandStage.FINALIZING,HandStage.DESTINATION,HandStage.SAVING,HandStage.HUB) && state.stage!=HandStage.HUB) previewVisible=false
    }
    val back: ()->Unit = { help=false;controls=false;if(fullStage) fullStage=false else if(previewVisible || state.stage!=HandStage.HUB) { controller.hub();previewVisible=false } else controller.finishSession(onBack) }
    LaunchedEffect(previewVisible) { if(!previewVisible) fullStage=false }
    BackHandler(onBack=back)
    val header: @Composable ()->Unit = {
        Row(Modifier.fillMaxWidth().padding(horizontal=12.dp),verticalAlignment=Alignment.CenterVertically) {
            StudioIconButton(stringResource(R.string.back),"back",back)
            Column(Modifier.weight(1f)) {
                Text(stringResource(R.string.hand_title),fontSize=18.sp,lineHeight=22.sp,fontWeight=FontWeight.SemiBold,maxLines=2,
                    overflow=androidx.compose.ui.text.style.TextOverflow.Ellipsis)
                Text(stringResource(if(state.settings.mode==HandMode.ONE) R.string.hand_one else R.string.hand_two)+" · "+Chords.noteNames[state.settings.root]+" · "+stringResource(if(state.settings.scale==ChordScale.MAJOR) R.string.hand_major else R.string.hand_minor),color=Secondary,fontSize=11.sp)
            }
            StudioTextButton(onClick={ help=true },modifier=Modifier.widthIn(max=88.dp)) {
                Text(stringResource(R.string.hand_help),fontSize=12.sp,maxLines=2,overflow=androidx.compose.ui.text.style.TextOverflow.Ellipsis)
            }
        }
    }
    Column(Modifier.fillMaxSize().background(AppBackground)) {
        if(!previewVisible) header()
        if(previewVisible) {
            // The camera viewport stays full-size in both modes. Panels cover it rather than
            // resizing/rebinding CameraX, so tracking, recording crop and signature stay stable.
            Box(Modifier.fillMaxSize()) {
                AndroidView(factory={ ctx -> PreviewView(ctx).apply {
                    implementationMode=PreviewView.ImplementationMode.COMPATIBLE;scaleType=PreviewView.ScaleType.FILL_CENTER
                    preview=this;post { controller.start(owner,this) }
                } },modifier=Modifier.fillMaxSize(),onRelease={ view -> if(preview===view) preview=null })
                state.sample?.takeIf {it.compatibilityOverlay}?.let { sample ->
                    HandFallbackOverlay(sample,preview,Modifier.fillMaxSize())
                }
                if(state.stage==HandStage.LOADING) CircularProgressIndicator(Modifier.align(Alignment.Center),color=Accent)
                if(!fullStage) {
                    Box(Modifier.align(Alignment.TopCenter).fillMaxWidth().background(Color.Black.copy(alpha=.84f))) { header() }
                    Column(Modifier.align(Alignment.BottomCenter).fillMaxWidth()
                        .heightIn(max=(androidx.compose.ui.platform.LocalConfiguration.current.screenHeightDp*.56f).dp)
                        .background(Color.Black.copy(alpha=.88f)).verticalScroll(rememberScrollState()).padding(horizontal=12.dp),
                        verticalArrangement=Arrangement.spacedBy(2.dp)) {
                    Text(stringResource(state.status),fontSize=12.sp,color=White,modifier=Modifier.semantics { liveRegion=LiveRegionMode.Polite })
                    ChordText(state.chord ?: state.readyChord)
                    Text(stringResource(if(state.settings.mode==HandMode.ONE) R.string.hand_one_role_r3 else R.string.hand_two_roles_r3),fontSize=11.sp,color=Secondary)
                    state.sample?.let { sample -> Text(stringResource(R.string.hand_tracking,sample.frame.hands.size,
                        ((sample.frame.hands.minOfOrNull { it.confidence } ?: 0f)*100).toInt()),fontSize=10.sp,color=Secondary) }
                    if(state.settings.mode==HandMode.TWO) Text(stringResource(R.string.hand_expression,
                        (state.expression.volume*100).toInt(),(state.expression.brightness*100).toInt()),color=Highlight,fontSize=11.sp)
                    Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween,verticalAlignment=Alignment.CenterVertically) {
                            StudioTextButton(onClick={ controls=true }) { Text(stringResource(R.string.hand_controls)) }
                            StudioTextButton(onClick={ fullStage=true },modifier=Modifier.heightIn(min=48.dp)) { Text(stringResource(R.string.hand_full_stage)) }
                            StudioTextButton(onClick={ preview?.let { controller.switchCamera(owner,it) } },enabled=state.stage==HandStage.LIVE) { Text(stringResource(R.string.hand_flip)) }
                        }
                Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                    StudioOutlineButton(onClick=controller::playReadyChord,modifier=Modifier.weight(1f).heightIn(min=48.dp),primary=true,
                        enabled=state.readyChord!=null && state.stage in listOf(HandStage.LIVE,HandStage.RECORDING)) { Text(stringResource(R.string.hand_play_chord)) }
                    StudioOutlineButton(onClick=controller::releaseChord,modifier=Modifier.weight(1f).heightIn(min=48.dp),
                        enabled=state.chord!=null) { Text(stringResource(R.string.hand_release_chord)) }
                }
                BankControl(state.settings,controller::configure)
                Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                    StudioOutlineButton(onClick={ if(state.stage==HandStage.RECORDING) controller.stopRecording() else controller.startRecording() },
                        modifier=Modifier.weight(1f),primary=true,enabled=state.stage==HandStage.RECORDING || (state.stage==HandStage.LIVE && state.recordingAvailable)) {
                        Text(stringResource(if(state.stage==HandStage.RECORDING) R.string.hand_stop_record else R.string.hand_record))
                        if(state.stage==HandStage.RECORDING) Text(" · "+stringResource(R.string.hand_duration,state.elapsedSeconds.toLong()))
                    }
                    if(state.stage in listOf(HandStage.RECORDING,HandStage.STOPPING)) StudioTextButton(onClick={ controller.hub();previewVisible=false }) { Text(stringResource(R.string.cancel)) }
                }
                VolumeControl(state.settings,controller::configure,compact=true)
                    }
                } else {
                    Column(Modifier.align(Alignment.BottomStart).padding(start=12.dp,bottom=12.dp).widthIn(max=164.dp),verticalArrangement=Arrangement.spacedBy(4.dp)) {
                        StudioOutlineButton(onClick={ fullStage=false },modifier=Modifier.heightIn(min=48.dp)) { Text(stringResource(R.string.hand_show_controls)) }
                        if(state.stage in listOf(HandStage.LIVE,HandStage.RECORDING)) StudioOutlineButton(
                            onClick={ if(state.stage==HandStage.RECORDING) controller.stopRecording() else controller.startRecording() },
                            enabled=state.stage==HandStage.RECORDING || state.recordingAvailable,
                            modifier=Modifier.heightIn(min=48.dp),primary=true) {
                            Text(stringResource(if(state.stage==HandStage.RECORDING) R.string.hand_stop_record else R.string.hand_record))
                        }
                    }
                }
            }
        } else {
            Column(Modifier.weight(1f).fillMaxWidth().verticalScroll(rememberScrollState()).padding(horizontal=16.dp),verticalArrangement=Arrangement.spacedBy(14.dp)) {
                if(state.stage in listOf(HandStage.STOPPING,HandStage.FINALIZING,HandStage.SAVING)) {
                    PremiumPanel(Modifier.fillMaxWidth()) {
                        HandExportHero(false,Modifier.fillMaxWidth().height(190.dp))
                        ExportStatusPill(stringResource(state.status))
                        Text(stringResource(state.status),Modifier.padding(16.dp))
                        LinearProgressIndicator(progress={ state.progress },modifier=Modifier.fillMaxWidth().padding(horizontal=16.dp),color=Accent)
                        StudioTextButton(onClick=controller::cancelRecording) { Text(stringResource(R.string.cancel)) }
                    }
                } else if(state.stage==HandStage.DESTINATION) {
                    HandExportHero(true,Modifier.fillMaxWidth().height(180.dp))
                    Text(stringResource(state.status),fontWeight=FontWeight.SemiBold,fontSize=20.sp)
                    Text(stringResource(R.string.hand_destination_body),color=Secondary,fontSize=13.sp)
                    ExportAction(stringResource(R.string.hand_save_gallery),{ controller.saveRecording() },primary=true)
                    ExportAction(stringResource(R.string.hand_share),{ shareReady() })
                    ExportAction(stringResource(R.string.hand_choose_location),{ destination.launch(HandRecordingStore.PREFIX+System.currentTimeMillis()+".mp4") })
                    StudioTextButton(onClick=controller::hub) { Text(stringResource(R.string.cancel)) }
                } else {
                    if(state.stage in listOf(HandStage.ERROR,HandStage.INTERRUPTED)) {
                        Text(stringResource(state.status),color=Danger)
                        StudioTextButton(onClick=controller::retry) { Text(stringResource(R.string.hand_retry)) }
                    }
                    if(state.stage==HandStage.RESULT) {
                        HandExportHero(true,Modifier.fillMaxWidth().height(160.dp))
                        Text(stringResource(R.string.hand_saved),color=Highlight,fontWeight=FontWeight.Bold)
                        state.result?.let { RecordingResult(it) { mediaError=true } }
                        Primary(stringResource(R.string.hand_gallery_open),{ galleryOpen=true;controller.refreshGallery() },Modifier.fillMaxWidth())
                    }
                    HandHero()
                    StrumGuide()
                    Text(stringResource(R.string.hand_guide_r3),color=Secondary,fontSize=13.sp,lineHeight=20.sp)
                    ModeControl(state.settings,controller::configure)
                    HandPresets.entries.forEach { preset ->
                        val name=listOf(R.string.hand_magenta,R.string.hand_glass,R.string.hand_neon)[preset.id]
                        val body=listOf(R.string.hand_magenta_body,R.string.hand_glass_body,R.string.hand_neon_body)[preset.id]
                        PremiumPanel(Modifier.fillMaxWidth().clickable(role=Role.Button) { controller.configure(preset.settings.copy(mode=state.settings.mode,accompaniment=state.settings.accompaniment)) }) {
                            Row(Modifier.padding(14.dp),verticalAlignment=Alignment.CenterVertically) {
                                StudioIcon("hand_camera",if(preset.id==1) Highlight else Accent,Modifier.size(28.dp))
                                Column(Modifier.padding(start=14.dp)) { Text(stringResource(name),fontWeight=FontWeight.SemiBold);Text(stringResource(body),fontSize=11.sp,color=Secondary) }
                            }
                        }
                    }
                    HandControls(state.settings,controller::configure,nativeAccompaniment=state.stage==HandStage.HUB && !galleryOpen) { audition(1) }
                    Text(stringResource(R.string.hand_touch_hint),color=Secondary,fontSize=11.sp)
                    Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(4.dp)) { (1..5).forEach { count ->
                        StudioOutlineButton(onClick={ audition(count) },modifier=Modifier.weight(1f)) { Text(count.toString()) }
                    } }
                    Text(stringResource(R.string.hand_privacy),color=Secondary,fontSize=12.sp,lineHeight=19.sp)
                    if(denied) {
                        Text(stringResource(if(permanent) R.string.hand_permission_permanent else R.string.hand_permission_denied),color=Danger,fontSize=12.sp)
                        if(permanent) StudioTextButton(onClick={ context.startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS,Uri.parse("package:${context.packageName}"))) }) { Text(stringResource(R.string.hand_open_settings)) }
                    }
                    Primary(stringResource(R.string.hand_start_camera),startCamera,Modifier.fillMaxWidth())
                    Text(stringResource(R.string.hand_record_notice),color=Secondary,fontSize=11.sp,lineHeight=17.sp)
                    StudioOutlineButton(onClick={ galleryOpen=true;controller.refreshGallery() },modifier=Modifier.fillMaxWidth().heightIn(min=48.dp)) {
                        Text(stringResource(R.string.hand_gallery_open))
                    }
                    Spacer(Modifier.height(20.dp))
                }
            }
        }
    }
    if(galleryOpen) HandRecordingsSheet(state.gallery,{ galleryOpen=false },
        play={ galleryOpen=false;selectedRecording=it },remove={ if(!deleteBusy) pendingDelete=it },error={ mediaError=true })
    selectedRecording?.let { entry -> HandLiveSheet(stringResource(R.string.hand_gallery_open),{ selectedRecording=null;galleryOpen=true }) {
        RecordingResult(entry,autoPlay=true) { mediaError=true }
    } }
    pendingDelete?.let { entry -> PremiumDialog(onDismissRequest={ pendingDelete=null },
        title={ Text(stringResource(R.string.hand_delete_title)) },text={ Text(stringResource(R.string.hand_delete_body,entry.name)) },
        confirmButton={ DialogAction(stringResource(R.string.delete_action),{
            pendingDelete=null;deleteBusy=true
            controller.deleteRecording(entry) { ok -> deleteBusy=false;if(!ok) deleteError=true }
        },primary=true,destructive=true) },dismissButton={ DialogAction(stringResource(R.string.cancel),{ pendingDelete=null }) }) }
    if(deleteError) PremiumDialog(onDismissRequest={ deleteError=false },text={ Text(stringResource(R.string.hand_delete_failed)) },
        confirmButton={ DialogAction(stringResource(R.string.dismiss),{ deleteError=false }) })
    if(help) HandLiveSheet(stringResource(R.string.hand_help),{ help=false }) {
        HandHero()
        StrumGuide()
        Text(stringResource(R.string.hand_guide_r3),fontSize=13.sp,lineHeight=21.sp)
        FingerGuide()
        ChordLegend(state.settings)
    }
    if(controls) HandLiveSheet(stringResource(R.string.hand_controls),{ controls=false }) {
        ModeControl(state.settings,controller::configure)
        Text(stringResource(if(state.settings.mode==HandMode.ONE) R.string.hand_one_role_r3 else R.string.hand_two_roles_r3),color=Secondary,fontSize=12.sp,lineHeight=18.sp)
        HandControls(state.settings,controller::configure) { audition(1) }
        ChordLegend(state.settings)
    }
    if(mediaError) PremiumDialog(onDismissRequest={ mediaError=false },text={ Text(stringResource(R.string.hand_media_failed)) },
        confirmButton={ DialogAction(stringResource(R.string.dismiss),{ mediaError=false }) })
}

@Composable private fun StrumGuide() {
    // Stable finger poses follow a connected musical phrase; no mandatory stroke arrows.
    Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(10.dp),verticalAlignment=Alignment.CenterVertically) {
        Canvas(Modifier.size(74.dp).clearAndSetSemantics { }) {
            for(i in 0..3) {
                val x=size.width*(.18f+i*.21f);val y=size.height*(.65f-i*.10f)
                if(i>0) drawLine(Accent.copy(alpha=.65f),Offset(x-size.width*.21f,y+size.height*.10f),Offset(x,y),2.dp.toPx())
                drawCircle(if(i%2==0) Accent else Highlight,5.dp.toPx(),Offset(x,y))
                drawLine(White.copy(alpha=.8f),Offset(x+4.dp.toPx(),y),Offset(x+4.dp.toPx(),y-20.dp.toPx()),2.dp.toPx())
            }
        }
        Text(stringResource(R.string.hand_motion_hint),Modifier.weight(1f),fontSize=14.sp,lineHeight=21.sp,color=White)
    }
}

@Composable private fun HandHero() {
    val label=stringResource(R.string.hand_title)
    Row(Modifier.fillMaxWidth().heightIn(min=108.dp),verticalAlignment=Alignment.CenterVertically) {
        Canvas(Modifier.size(108.dp).semantics { contentDescription=label }) {
            val wrist=Offset(size.width*.5f,size.height*.88f)
            for(i in 0..4) {
                val end=Offset(size.width*(.12f+i*.18f),size.height*(if(i==0) .46f else .16f+ kotlin.math.abs(i-2)*.06f))
                drawLine(Accent.copy(alpha=.12f),wrist,end,12.dp.toPx(),cap=androidx.compose.ui.graphics.StrokeCap.Round)
                drawLine(if(i==0) Highlight else Accent,wrist,end,1.8.dp.toPx(),cap=androidx.compose.ui.graphics.StrokeCap.Round)
                drawCircle(White,3.dp.toPx(),end)
            }
        }
        Column(Modifier.weight(1f).padding(start=14.dp)) {
            Eyebrow(stringResource(R.string.hand_chord_first))
            Text(stringResource(R.string.hand_hero),fontSize=23.sp,lineHeight=28.sp,fontWeight=FontWeight.Bold)
        }
    }
}
@Composable private fun ModeControl(s: HandSettings,choose: (HandSettings)->Unit) {
    Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(8.dp)) {
        HandMode.entries.forEach { mode ->
            StudioFilterChip(s.mode==mode,{ choose(s.copy(mode=mode)) },{ Text(stringResource(if(mode==HandMode.ONE) R.string.hand_one else R.string.hand_two)) },Modifier.weight(1f))
        }
    }
}
@Composable private fun BankControl(s: HandSettings,choose: (HandSettings)->Unit) {
    Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(8.dp)) {
        ChordBank.entries.forEach { bank -> StudioFilterChip(s.bank==bank,{ choose(s.copy(bank=bank)) },
            { Text(stringResource(if(bank==ChordBank.A) R.string.hand_bank_a else R.string.hand_bank_b)) },Modifier.weight(1f)) }
    }
}
@Composable private fun HandControls(s: HandSettings,choose: (HandSettings)->Unit,nativeAccompaniment: Boolean=false,audition: ()->Unit) {
    Text(stringResource(R.string.hand_key),color=Secondary,fontSize=12.sp)
    Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(6.dp)) {
        Chords.noteNames.forEachIndexed { i,name -> StudioFilterChip(s.root==i,{ choose(s.copy(root=i)) },{ Text(name) }) }
    }
    Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(8.dp)) {
        ChordScale.entries.forEach { scale -> StudioFilterChip(s.scale==scale,{ choose(s.copy(scale=scale)) },
            { Text(stringResource(if(scale==ChordScale.MAJOR) R.string.hand_major else R.string.hand_minor)) },Modifier.weight(1f)) }
    }
    InstrumentProgramControl(s.program,{ choose(s.copy(program=it)) },audition)
    BankControl(s,choose);VolumeControl(s,choose)
    AccompanimentControls(s,choose,audition)
    if(nativeAccompaniment) {
        // A separate ad surface after the feature panel: no toggle/control inside the ad card.
        Spacer(Modifier.height(16.dp))
        NativeAdSlot("HAND_ACCOMPANIMENT_NATIVE",layout=NativeAdLayout.COMPACT)
        Spacer(Modifier.height(16.dp))
    }
}
@Composable private fun AccompanimentControls(s: HandSettings,choose: (HandSettings)->Unit,audition: ()->Unit) {
    val a=s.accompaniment
    fun update(value: AccompanimentSettings)=choose(s.copy(accompaniment=value))
    PremiumPanel(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(12.dp),verticalArrangement=Arrangement.spacedBy(8.dp)) {
            Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically) {
                Text(stringResource(R.string.hand_backing_title),Modifier.weight(1f),fontWeight=FontWeight.SemiBold,fontSize=16.sp)
                val label=stringResource(R.string.hand_backing_title)
                Switch(a.enabled,{ update(a.copy(enabled=it)) },Modifier.semantics { contentDescription=label },
                    colors=SwitchDefaults.colors(checkedThumbColor=White,checkedTrackColor=Accent,uncheckedTrackColor=ControlInk,uncheckedThumbColor=Secondary))
            }
            Text(stringResource(R.string.hand_backing_hint),fontSize=11.sp,lineHeight=16.sp,color=Secondary)
            if(a.enabled) {
                Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(6.dp)) {
                    AccompanimentStyle.entries.forEach { style -> StudioFilterChip(a.style==style,{ update(a.copy(style=style)) },
                        { Text(stringResource(when(style) { AccompanimentStyle.PAD->R.string.hand_backing_pad;AccompanimentStyle.PULSE->R.string.hand_backing_pulse;AccompanimentStyle.ARPEGGIO->R.string.hand_backing_arp })) }) }
                }
                InstrumentProgramControl(a.program,{ update(a.copy(program=it)) },audition,description=stringResource(R.string.hand_backing_instrument))
                Text(stringResource(R.string.hand_backing_level,a.volume),fontSize=12.sp,color=Secondary)
                val volumeLabel=stringResource(R.string.hand_backing_volume)
                Slider(a.volume.toFloat(),{ update(a.copy(volume=it.toInt())) },Modifier.semantics { contentDescription=volumeLabel },valueRange=0f..100f,
                    colors=SliderDefaults.colors(thumbColor=White,activeTrackColor=Accent))
                Text(stringResource(R.string.hand_backing_bpm,a.bpm),fontSize=12.sp,color=Secondary)
                val tempoLabel=stringResource(R.string.hand_backing_tempo)
                Slider(a.bpm.toFloat(),{ update(a.copy(bpm=it.toInt())) },Modifier.semantics { contentDescription=tempoLabel },valueRange=60f..160f,
                    colors=SliderDefaults.colors(thumbColor=White,activeTrackColor=Accent))
                Text(stringResource(R.string.hand_backing_register),fontSize=12.sp,color=Secondary)
                Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(6.dp)) {
                    listOf(-24,-12,0).forEach { octave -> StudioFilterChip(a.octave==octave,{ update(a.copy(octave=octave)) },
                        { Text(stringResource(when(octave) { -24->R.string.hand_backing_low;-12->R.string.hand_backing_warm;else->R.string.hand_backing_same })) },Modifier.weight(1f)) }
                }
                val brightnessLabel=stringResource(R.string.hand_backing_brightness)
                Text(brightnessLabel,fontSize=12.sp,color=Secondary)
                Slider(a.brightness,{ update(a.copy(brightness=it)) },Modifier.semantics { contentDescription=brightnessLabel },valueRange=0f..1f,
                    colors=SliderDefaults.colors(thumbColor=White,activeTrackColor=Accent))
            }
        }
    }
}
@Composable private fun VolumeControl(s: HandSettings,choose: (HandSettings)->Unit,compact: Boolean=false) {
    val label=stringResource(R.string.hand_volume)
    Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically) {
        Text("$label ${s.volume}%",Modifier.widthIn(min=88.dp),color=Secondary,fontSize=11.sp)
        Slider(s.volume.toFloat(),{ choose(s.copy(volume=it.toInt())) },Modifier.weight(1f).semantics { contentDescription=label },valueRange=0f..100f,
            colors=SliderDefaults.colors(thumbColor=White,activeTrackColor=Accent))
    }
}
@Composable private fun ChordText(chord: Triad?) {
    val text=if(chord==null) stringResource(R.string.hand_silence) else {
        val quality=stringResource(when(chord.quality) { ChordQuality.MAJOR->R.string.hand_major;ChordQuality.MINOR->R.string.hand_minor_quality;ChordQuality.DIMINISHED->R.string.hand_diminished })
        "${Chords.noteNames[chord.a%12]} $quality · ${chord.roman} — ${chord.pitches.joinToString(" · ") { Chords.noteNames[it%12] }}"
    }
    Text(text,Modifier.semantics { liveRegion=LiveRegionMode.Polite },fontSize=16.sp,lineHeight=22.sp,fontWeight=FontWeight.SemiBold)
}
private tailrec fun Context.findActivity(): Activity?=when(this) {
    is Activity -> this
    is ContextWrapper -> baseContext.findActivity()
    else -> null
}
@OptIn(ExperimentalMaterial3Api::class)
@Composable private fun HandLiveSheet(title: String,dismiss: ()->Unit,content: @Composable ColumnScope.()->Unit) {
    ModalBottomSheet(onDismissRequest=dismiss,containerColor=Ink,contentColor=White,
        sheetState=rememberModalBottomSheetState(skipPartiallyExpanded=true)) {
        Column(Modifier.fillMaxWidth().fillMaxHeight(.88f).padding(horizontal=20.dp)) {
            Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically) {
                Text(title,Modifier.weight(1f),fontSize=20.sp,fontWeight=FontWeight.SemiBold)
                StudioTextButton(onClick=dismiss,modifier=Modifier.heightIn(min=48.dp)) { Text(stringResource(R.string.dismiss)) }
            }
            Column(Modifier.weight(1f).fillMaxWidth().verticalScroll(rememberScrollState()).padding(bottom=24.dp),
                verticalArrangement=Arrangement.spacedBy(12.dp),content=content)
        }
    }
}
@Composable private fun ChordLegend(settings: HandSettings) {
    Text(stringResource(R.string.hand_chord_legend),fontSize=12.sp,color=Secondary)
    (1..5).forEach { n ->
        val chord=Chords.triad(n,settings)!!
        Text(stringResource(R.string.hand_chord_row,if(n==5) stringResource(R.string.hand_fist_five) else n.toString(),
            chord.roman,chord.pitches.joinToString(" / ") { Chords.noteNames[it%12] }),fontSize=13.sp)
    }
}
@Composable private fun FingerGuide() {
    Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(8.dp)) {
        (1..5).forEach { count ->
            Column(horizontalAlignment=Alignment.CenterHorizontally) {
                Canvas(Modifier.size(60.dp)) {
                    val wrist=Offset(size.width*.5f,size.height*.9f)
                    for(i in 0..4) {
                        val extended=count<5 && i<count
                        val end=Offset(size.width*(.12f+i*.18f),size.height*(if(extended) .15f else .65f))
                        drawLine(if(extended) Accent else Secondary,wrist,end,2.dp.toPx())
                        drawCircle(White,2.dp.toPx(),end)
                    }
                }
                Text(if(count==5) stringResource(R.string.hand_fist_five) else count.toString(),fontSize=12.sp)
            }
        }
    }
}
@Composable private fun HandExportHero(success: Boolean,modifier: Modifier=Modifier) {
    if(android.animation.ValueAnimator.areAnimatorsEnabled()) ExportMotionHero(success,modifier)
    else Image(painterResource(if(success) R.drawable.export_success_art else R.drawable.export_loading_art),null,modifier,colorFilter=StudioArtColorFilter)
}
@OptIn(ExperimentalMaterial3Api::class)
@Composable private fun HandRecordingsSheet(entries: List<HandRecording>,dismiss: ()->Unit,
    play: (HandRecording)->Unit,remove: (HandRecording)->Unit,error: ()->Unit) {
    val context=LocalContext.current
    val actionsLabel=stringResource(R.string.hand_gallery_actions)
    ModalBottomSheet(onDismissRequest=dismiss,containerColor=Ink,contentColor=White,
        sheetState=rememberModalBottomSheetState(skipPartiallyExpanded=true)) {
        Column(Modifier.fillMaxWidth().fillMaxHeight(.88f).padding(horizontal=16.dp)) {
            Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically) {
                Text(stringResource(R.string.hand_gallery_open),Modifier.weight(1f),fontSize=20.sp,fontWeight=FontWeight.SemiBold)
                StudioTextButton(onClick=dismiss,modifier=Modifier.heightIn(min=48.dp)) { Text(stringResource(R.string.dismiss)) }
            }
            if(entries.isEmpty()) Text(stringResource(R.string.hand_gallery_empty),Modifier.padding(vertical=24.dp),color=Secondary)
            LazyColumn(Modifier.weight(1f).fillMaxWidth(),contentPadding=PaddingValues(bottom=24.dp),verticalArrangement=Arrangement.spacedBy(10.dp)) {
                items(entries,key={ it.uri.toString() }) { entry ->
                    var menu by remember(entry.uri) { mutableStateOf(false) }
                    AdOverlayBlocker(menu)
                    val thumbnail by produceState<android.graphics.Bitmap?>(null,entry.uri) {
                        value=withContext(Dispatchers.IO) {
                            val retriever=android.media.MediaMetadataRetriever()
                            try {
                                retriever.setDataSource(context,entry.uri)
                                retriever.getScaledFrameAtTime(0,android.media.MediaMetadataRetriever.OPTION_CLOSEST_SYNC,144,192)
                            } catch(_: Exception) { null } finally { retriever.release() }
                        }
                    }
                    PremiumPanel(Modifier.fillMaxWidth()) {
                        Row(Modifier.fillMaxWidth().padding(10.dp),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(12.dp)) {
                            Box(Modifier.size(66.dp,88.dp).clip(RoundedCornerShape(10.dp)).background(ControlInk)
                                .clickable(role=Role.Button) { play(entry) },contentAlignment=Alignment.Center) {
                                val bitmap=thumbnail
                                if(bitmap!=null) Image(bitmap.asImageBitmap(),stringResource(R.string.hand_play),Modifier.fillMaxSize(),contentScale=ContentScale.Crop)
                                else StudioIcon("hand_camera",Accent,Modifier.size(28.dp))
                            }
                            Column(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(6.dp)) {
                                Text(entry.name,fontSize=12.sp,lineHeight=17.sp,maxLines=2,overflow=TextOverflow.Ellipsis)
                                Text(stringResource(R.string.hand_duration,entry.durationMs/1000),color=Secondary,fontSize=11.sp)
                                StudioTextButton(onClick={ play(entry) },modifier=Modifier.heightIn(min=48.dp)) { Text(stringResource(R.string.hand_play)) }
                            }
                            Box {
                                StudioTextButton(onClick={ menu=true },modifier=Modifier.widthIn(min=48.dp).heightIn(min=48.dp)
                                    .semantics { contentDescription=actionsLabel }) { Text("⋮",fontSize=24.sp) }
                                DropdownMenu(expanded=menu,onDismissRequest={ menu=false },containerColor=ControlInk) {
                                    DropdownMenuItem(text={ Text(stringResource(R.string.hand_share)) },onClick={
                                        menu=false
                                        try { context.startActivity(Intent.createChooser(Intent(Intent.ACTION_SEND).setType("video/mp4")
                                            .putExtra(Intent.EXTRA_STREAM,entry.uri).apply { clipData=ClipData.newRawUri("",entry.uri);addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION) },null)) }
                                        catch(_: Exception) { error() }
                                    })
                                    DropdownMenuItem(text={ Text(stringResource(R.string.delete_action),color=Danger) },onClick={ menu=false;remove(entry) })
                                }
                            }
                        }
                    }
                    if (com.kineticmusic.pendulum.ads.AdOpportunities.nativeAfter(entries.indexOf(entry), entries.size)) NativeAdSlot("HAND_RECORDINGS_NATIVE")
                }
            }
        }
    }
}

@Composable private fun RecordingResult(entry: HandRecording,autoPlay: Boolean=false,error: ()->Unit) {
    val context=LocalContext.current;val scope=rememberCoroutineScope();var playing by remember(entry.uri) { mutableStateOf(autoPlay) }
    val save=rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("video/mp4")) { target -> if(target!=null) scope.launch {
        try { withContext(Dispatchers.IO) { checkNotNull(context.contentResolver.openInputStream(entry.uri)).use { input ->
            checkNotNull(context.contentResolver.openOutputStream(target)).use { input.copyTo(it) }
        } } } catch(failure: Exception) {
            withContext(kotlinx.coroutines.NonCancellable+Dispatchers.IO) { runCatching { HandRecordingStore(context).deleteCreatedUri(target) } }
            if(failure is kotlinx.coroutines.CancellationException) throw failure
            error()
        }
    } }
    Column(Modifier.fillMaxWidth().padding(12.dp),verticalArrangement=Arrangement.spacedBy(8.dp)) {
        Text(entry.name,fontSize=12.sp,lineHeight=18.sp);Text(stringResource(R.string.hand_duration,entry.durationMs/1000),color=Secondary,fontSize=11.sp)
        if(playing) AndroidView(factory={ VideoView(it).apply { setVideoURI(entry.uri);setOnErrorListener { _,_,_->error();true };setOnPreparedListener { start() } } },
            modifier=Modifier.fillMaxWidth().height(280.dp),onRelease={ it.stopPlayback() })
        Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(8.dp)) {
            StudioTextButton(onClick={ playing=!playing }) { Text(stringResource(if(playing) R.string.hand_close_player else R.string.hand_play)) }
            StudioTextButton(onClick={ try { context.startActivity(Intent(Intent.ACTION_VIEW).setDataAndType(entry.uri,"video/mp4").addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)) } catch(_: Exception) { error() } }) { Text(stringResource(R.string.hand_open)) }
            StudioTextButton(onClick={ try { context.startActivity(Intent.createChooser(Intent(Intent.ACTION_SEND).setType("video/mp4")
                .putExtra(Intent.EXTRA_STREAM,entry.uri).apply { clipData=ClipData.newRawUri("",entry.uri);addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION) },null)) } catch(_: Exception) { error() } }) { Text(stringResource(R.string.hand_share)) }
            StudioTextButton(onClick={ save.launch(entry.name) }) { Text(stringResource(R.string.hand_save_copy)) }
        }
        Text(stringResource(R.string.hand_record_notice),color=Secondary,fontSize=11.sp,lineHeight=17.sp)
    }
}
