package com.kineticmusic.pendulum.ui

import android.Manifest
import android.content.Intent
import android.content.ClipData
import android.content.pm.PackageManager
import android.net.Uri
import android.provider.Settings
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.camera.view.PreviewView
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.*
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.*
import androidx.compose.ui.viewinterop.AndroidView
import androidx.core.content.ContextCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.*
import com.kineticmusic.pendulum.R
import com.kineticmusic.pendulum.face.*
import com.kineticmusic.pendulum.music.Timbre
import kotlin.math.*
import kotlinx.coroutines.flow.map
import com.kineticmusic.pendulum.privacy.*
import com.kineticmusic.pendulum.PendulumApplication

internal val FaceAccent=Accent
internal val FaceLight=Highlight

@OptIn(ExperimentalMaterial3Api::class)
@Composable internal fun FaceMusicScreen(model: PendulumViewModel,controllerOverride: FaceStudioController?=null,onBack: ()->Unit) {
    val context=LocalContext.current;val owner=LocalLifecycleOwner.current
    val controller=remember(model,controllerOverride) { controllerOverride ?: FaceStudioController(context.applicationContext,model.engine) }
    val state by controller.state.collectAsStateWithLifecycle()
    CameraTelemetryEffects(controller, Feature.FACE, remember(controller) { controller.state.map { it.stage.name to it.cameraReady } })
    val telemetry=(context.applicationContext as PendulumApplication).privacy
    var camera by remember { mutableStateOf(false) };var preview by remember { mutableStateOf<PreviewView?>(null) }
    var full by rememberSaveable { mutableStateOf(false) };var help by rememberSaveable { mutableStateOf(false) }
    var customs by remember { mutableStateOf(false) };var customize by remember { mutableStateOf<FaceMix?>(null) }
    var editId by remember { mutableStateOf<String?>(null) };var deletePreset by remember { mutableStateOf<String?>(null) }
    var library by rememberSaveable { mutableStateOf(false) };var selected by remember { mutableStateOf<FaceRecording?>(null) }
    var pendingDelete by remember { mutableStateOf<FaceRecording?>(null) };var denied by rememberSaveable { mutableStateOf(false) }
    var mediaError by remember { mutableStateOf(false) }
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

    var permissionPending by remember { mutableStateOf(false) }
    SideEffect { telemetry.ads.featureSurface("face", state.stage == FaceStage.HUB && !camera && !full && !help &&
        !customs && customize == null && deletePreset == null && selected == null && pendingDelete == null && !denied && !mediaError && !permissionPending) }
    DisposableEffect(telemetry) { onDispose { telemetry.ads.featureSurface("face", false) } }
    LaunchedEffect(selected) { if(selected!=null) telemetry.telemetry.event(SafeEvent(ProductEvent.RECORDING_OPEN,Feature.FACE)) }
    val permission=rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted->permissionPending=false;camera=granted;denied=!granted }
    val destination=rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("video/mp4")) { if(it!=null) controller.saveRecording(it) }
    val wav=rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("audio/wav")) { if(it!=null) controller.exportWav(it) }
    fun start() {
        telemetry.ads.featureSurface("face", false)
        if(ContextCompat.checkSelfPermission(context,Manifest.permission.CAMERA)==PackageManager.PERMISSION_GRANTED) camera=true
        else { permissionPending=true; permission.launch(Manifest.permission.CAMERA) }
    }
    val back: ()->Unit={ if(full) full=false else if(camera || state.stage!=FaceStage.HUB) { camera=false;controller.hub() } else controller.finishSession(onBack) }
    BackHandler(onBack=back)
    DisposableEffect(controller,owner) {
        val observer=LifecycleEventObserver { _,event->if(event==Lifecycle.Event.ON_STOP && !telemetry.ads.fullscreen) { camera=false;help=false;controller.interrupt() } }
        owner.lifecycle.addObserver(observer)
        onDispose { owner.lifecycle.removeObserver(observer);controller.close() }
    }
    LaunchedEffect(state.stage) { if(state.stage !in listOf(FaceStage.HUB,FaceStage.LOADING,FaceStage.LIVE,FaceStage.RECORDING,FaceStage.STOPPING)) { camera=false;full=false } }
    val preset=FacePresetScoreCatalog.find(state.mix.factoryId)
    val record: @Composable ()->Unit={
        StudioOutlineButton(onClick={ if(state.stage==FaceStage.RECORDING) controller.stopRecording() else controller.startRecording() },
            enabled=state.stage==FaceStage.RECORDING || state.stage==FaceStage.LIVE && state.recordingAvailable,primary=true) {
            Text(stringResource(if(state.stage==FaceStage.RECORDING) R.string.hand_stop_record else R.string.hand_record)+if(state.stage==FaceStage.RECORDING) " · ${state.elapsedSeconds}s" else "")
        }
    }
    Column(Modifier.fillMaxSize().background(AppBackground)) {
        if(!camera) Row(Modifier.fillMaxWidth().padding(horizontal=8.dp),verticalAlignment=Alignment.CenterVertically) {
            StudioIconButton(stringResource(R.string.back),"back",back)
            Column(Modifier.weight(1f)) {
                Text(stringResource(R.string.face_title),fontSize=18.sp,lineHeight=22.sp,fontWeight=FontWeight.SemiBold,maxLines=2,
                    overflow=androidx.compose.ui.text.style.TextOverflow.Ellipsis)
                Text(stringResource(R.string.face_tagline),color=FaceLight,fontSize=11.sp,maxLines=2)
            }
            StudioTextButton(onClick={ help=true },modifier=Modifier.widthIn(max=88.dp)) {
                Text(stringResource(R.string.hand_help),fontSize=12.sp,maxLines=2,overflow=androidx.compose.ui.text.style.TextOverflow.Ellipsis)
            }
        }
        if(camera) Box(Modifier.fillMaxSize()) {
            AndroidView(factory={ ctx->PreviewView(ctx).apply {
                implementationMode=PreviewView.ImplementationMode.COMPATIBLE;scaleType=PreviewView.ScaleType.FILL_CENTER
                preview=this;post { controller.start(owner,this) }
            } },modifier=Modifier.fillMaxSize(),onRelease={ if(preview===it) preview=null })
            if(state.stage==FaceStage.LOADING) CircularProgressIndicator(Modifier.align(Alignment.Center),color=FaceLight)
            if(!full) {
                Row(Modifier.align(Alignment.TopCenter).fillMaxWidth().background(Color.Black.copy(alpha=.82f)),verticalAlignment=Alignment.CenterVertically) {
                    StudioIconButton(stringResource(R.string.back),"back",back)
                    Column(Modifier.weight(1f)) {
                        Text(state.mix.name.ifBlank { preset.name },fontSize=15.sp)
                    }
                    StudioTextButton(onClick={ full=true }) { Text(stringResource(R.string.hand_full_stage)) }
                }
                Column(Modifier.align(Alignment.BottomCenter).fillMaxWidth().heightIn(max=290.dp).background(Color.Black.copy(alpha=.88f))
                    .verticalScroll(rememberScrollState()).padding(start=12.dp,end=12.dp,bottom=12.dp)) {
                    FaceCameraReadiness(state.performanceReady,state.cameraReady,state.status)
                    if(state.decision?.state==FaceMusicState.CALIBRATING) LinearProgressIndicator(
                        progress={ state.decision?.calibrationProgress ?: 0f },modifier=Modifier.fillMaxWidth().padding(vertical=6.dp),color=FaceLight)
                    if(state.performanceReady) Text(stringResource(state.status),color=FaceLight,fontSize=13.sp,modifier=Modifier.semantics { liveRegion=LiveRegionMode.Polite })
                    state.decision?.let { d->val center=stringResource(R.string.face_center_branch);Text("${listOf("A",center,"B")[d.branch+1]} · ${(d.energy*100).toInt()}% ${if(d.lift) "↑" else ""}",fontSize=12.sp) }
                    Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                        Box(Modifier.weight(1f)) { record() }
                        StudioOutlineButton(onClick=controller::stopMusic,modifier=Modifier.weight(1f)) { Text(stringResource(R.string.face_stop_music)) }
                    }
                    Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween) {
                        StudioTextButton(onClick=controller::transition) { Text(stringResource(R.string.face_fill)) }
                        StudioTextButton(onClick={ help=true }) { Text(stringResource(R.string.hand_help)) }
                        StudioTextButton(onClick={ preview?.let { controller.switchCamera(owner,it) } },enabled=state.stage==FaceStage.LIVE) { Text(stringResource(R.string.hand_flip)) }
                    }
                    FaceVolume(state.mix.volume,controller::volume)
                }
            } else Column(Modifier.align(Alignment.BottomStart).padding(start=12.dp,bottom=12.dp).widthIn(max=170.dp)) {
                StudioOutlineButton(onClick={ full=false }) { Text(stringResource(R.string.hand_show_controls)) }
                FaceCameraReadiness(state.performanceReady,state.cameraReady,state.status)
                record()
                StudioOutlineButton(onClick=controller::stopMusic) { Text(stringResource(R.string.face_stop_music)) }
            }
        } else if(state.stage==FaceStage.HUB) {
            LazyColumn(Modifier.weight(1f).fillMaxWidth(),contentPadding=PaddingValues(16.dp),verticalArrangement=Arrangement.spacedBy(10.dp)) {
                item {
                    FaceGestureStrip { help=true }
                    FaceVolume(state.mix.volume,controller::volume)
                    Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                        StudioTextButton(onClick={ customize=state.mix;editId=null },modifier=Modifier.weight(1f)) { Text(stringResource(R.string.face_customize)) }
                        StudioTextButton(onClick={ customs=true },modifier=Modifier.weight(1f)) { Text(stringResource(R.string.face_my_presets)) }
                    }
                }
                items(FacePresetScoreCatalog.entries.chunked(2)) { pair->
                    Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(10.dp)) { pair.forEach { p->
                        val active=p.id==state.mix.factoryId && state.mix.name.isEmpty()
                        Column(Modifier.weight(1f).clip(PanelShape).background(StudioSurfaceBrush)
                            .border(if(active) 2.dp else 1.dp,if(active) FaceLight else QuietBorder,PanelShape)
                            .clickable(role=Role.RadioButton) {
                                controller.configure(FaceMix(factoryId=p.id,volume=state.mix.volume))
                                telemetry.telemetry.event(SafeEvent(ProductEvent.FACE_PRESET_SELECTED,Feature.FACE))
                            }
                            .semantics { this.selected=active;contentDescription="${p.name}, ${p.bpm} BPM, ${p.meter}/4" }.padding(12.dp)) {
                            FacePresetGlyph(FacePresetScoreCatalog.entries.indexOf(p))
                            Text(p.name,fontSize=14.sp,fontWeight=FontWeight.SemiBold,modifier=Modifier.padding(top=6.dp))
                            Text("${p.genre} · ${p.bpm} BPM · ${p.meter}/4",fontSize=10.sp,color=Secondary)
                            Text(stringResource(listOf(R.string.face_theme_0,R.string.face_theme_1,R.string.face_theme_2,R.string.face_theme_3,R.string.face_theme_4,R.string.face_theme_5,R.string.face_theme_6,R.string.face_theme_7,R.string.face_theme_8,R.string.face_theme_9)[FacePresetScoreCatalog.entries.indexOf(p)]),fontSize=11.sp,color=FaceLight,lineHeight=15.sp,modifier=Modifier.padding(top=4.dp))
                        }
                    } }
                    if (!library && com.kineticmusic.pendulum.ads.AdOpportunities.nativeAfter(FacePresetScoreCatalog.entries.indexOf(pair.last()), FacePresetScoreCatalog.entries.size)) NativeAdSlot("FACE_CATALOG_NATIVE")
                }
                item { StudioOutlineButton(onClick={ controller.refreshGallery();library=true }) { Text(stringResource(R.string.face_my_recordings)) } }
                item { Text(stringResource(R.string.face_privacy),color=Secondary,fontSize=11.sp,lineHeight=16.sp) }
            }
            Column(Modifier.fillMaxWidth().padding(horizontal=16.dp,vertical=8.dp)) {
                Text(state.mix.name.ifBlank { preset.name },fontSize=12.sp,color=FaceLight)
                StudioOutlineButton(onClick={ start() },modifier=Modifier.fillMaxWidth(),primary=true) { Text(stringResource(R.string.hand_start_camera)) }
            }
        } else Column(Modifier.weight(1f).fillMaxWidth().verticalScroll(rememberScrollState()).padding(20.dp),verticalArrangement=Arrangement.spacedBy(12.dp)) {
            Text(stringResource(state.status),fontSize=16.sp,color=FaceLight)
            if(state.stage in listOf(FaceStage.FINALIZING,FaceStage.SAVING,FaceStage.RESULT)) ExportMotionHero(state.stage==FaceStage.RESULT,Modifier.fillMaxWidth().height(160.dp))
            if(state.stage in listOf(FaceStage.FINALIZING,FaceStage.SAVING)) LinearProgressIndicator(progress={ state.progress },color=FaceLight)
            if(state.stage==FaceStage.DESTINATION) {
                StudioOutlineButton(onClick={ controller.saveRecording() },primary=true) { Text(stringResource(R.string.hand_save_gallery)) }
                StudioOutlineButton(onClick={ shareReady() }) { Text(stringResource(R.string.hand_share)) }
                StudioOutlineButton(onClick={ destination.launch("Kinetic_Face_${System.currentTimeMillis()}.mp4") }) { Text(stringResource(R.string.hand_choose_location)) }
            }
            if(state.stage in listOf(FaceStage.DESTINATION,FaceStage.RESULT)) StudioOutlineButton(onClick={ wav.launch("Kinetic_Face_${System.currentTimeMillis()}.wav") }) { Text(stringResource(R.string.face_export_wav)) }
            state.result?.let { row->
                StudioOutlineButton(onClick={ selected=row }) { Text(stringResource(R.string.hand_play)) }
                StudioOutlineButton(onClick={ runCatching { context.startActivity(Intent.createChooser(Intent(Intent.ACTION_SEND).setType("video/mp4").putExtra(Intent.EXTRA_STREAM,row.uri).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION),null)) }.onFailure { mediaError=true } }) { Text(stringResource(R.string.hand_share)) }
            }
            StudioOutlineButton(onClick={ controller.hub() }) { Text(stringResource(R.string.back)) }
            StudioTextButton(onClick={ controller.refreshGallery();library=true }) { Text(stringResource(R.string.face_my_recordings)) }
        }
    }
    if(help) FaceHowToSheet { help=false }
    if(denied) PremiumDialog(onDismissRequest={ denied=false },text={ Text(stringResource(R.string.face_permission)) },
        confirmButton={ DialogAction(stringResource(R.string.hand_start_camera),{ denied=false;permission.launch(Manifest.permission.CAMERA) }) },
        dismissButton={ DialogAction(stringResource(R.string.settings),{ denied=false;context.startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS,Uri.parse("package:${context.packageName}"))) }) })
    if(customs) ModalBottomSheet(onDismissRequest={ customs=false },containerColor=Ink) {
        LazyColumn(Modifier.fillMaxWidth().heightIn(max=500.dp).padding(16.dp)) {
            item { Text(stringResource(R.string.face_my_presets),fontSize=20.sp) }
            if(state.custom.isEmpty()) item { Text(stringResource(R.string.face_custom_empty),Modifier.padding(vertical=24.dp),color=Secondary) }
            items(state.custom,key={ it.id }) { row->
                PremiumPanel(Modifier.fillMaxWidth().padding(vertical=6.dp)) {
                    Text(row.mix.name,Modifier.padding(12.dp),fontWeight=FontWeight.SemiBold)
                    Row {
                        StudioTextButton(onClick={ controller.configure(row.mix);customs=false }) { Text(stringResource(R.string.face_select)) }
                        StudioTextButton(onClick={ customize=row.mix;editId=row.id;customs=false }) { Text(stringResource(R.string.face_edit)) }
                        StudioTextButton(onClick={ deletePreset=row.id }) { Text(stringResource(R.string.delete_action)) }
                    }
                }
            }
        }
    }
    customize?.let { initial->FaceCustomize(initial,{ customize=null },{ mix,copy->controller.saveCustom(mix,if(copy) null else editId);customize=null },editId!=null) }
    deletePreset?.let { id->PremiumDialog(onDismissRequest={ deletePreset=null },text={ Text(stringResource(R.string.face_delete_custom)) },
        confirmButton={ DialogAction(stringResource(R.string.delete_action),{ controller.deleteCustom(id);deletePreset=null }) },dismissButton={ DialogAction(stringResource(R.string.cancel),{ deletePreset=null }) }) }
    if(library) FaceRecordingsSheet(state.gallery,{ library=false },{ selected=it },{ pendingDelete=it },{ mediaError=true })
    selected?.let { entry->FaceRecordingPreview(entry,{ selected=null },{ mediaError=true }) }
    pendingDelete?.let { entry->PremiumDialog(onDismissRequest={ pendingDelete=null },text={ Text(stringResource(R.string.face_delete_recording)) },
        confirmButton={ DialogAction(stringResource(R.string.delete_action),{ controller.deleteRecording(entry) { if(!it) mediaError=true };pendingDelete=null }) },dismissButton={ DialogAction(stringResource(R.string.cancel),{ pendingDelete=null }) }) }
    if(mediaError) PremiumDialog(onDismissRequest={ mediaError=false },text={ Text(stringResource(R.string.hand_media_failed)) },confirmButton={ DialogAction(stringResource(R.string.dismiss),{ mediaError=false }) })
}

@Composable private fun FaceVolume(value: Int,choose: (Int)->Unit) {
    val label=stringResource(R.string.hand_volume)
    Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically) {
        Text("$label $value%",color=Secondary,fontSize=11.sp,modifier=Modifier.widthIn(min=92.dp))
        Slider(value.toFloat(),{ choose(it.roundToInt()) },Modifier.weight(1f).semantics { contentDescription=label },valueRange=0f..100f,colors=SliderDefaults.colors(thumbColor=White,activeTrackColor=FaceLight))
    }
}

/** Original small vector studies; no borrowed imagery or bitmap dependency. */
@Composable private fun FacePresetGlyph(index: Int) {
    Canvas(Modifier.fillMaxWidth().height(44.dp)) {
        val w=size.width;val h=size.height;val stroke=2.dp.toPx()
        when(index) {
            0->{for(i in 0..2) drawOval(FaceLight.copy(alpha=.8f-i*.2f),Offset(w*.1f+i*8,h*.12f+i*4),androidx.compose.ui.geometry.Size(w*.7f-i*16,h*.6f),style=Stroke(stroke))}
            1->{for(i in 0..11) { val high=h*(.25f+(i%4)*.16f);drawLine(FaceLight,Offset(i*w/12,h),Offset(i*w/12,h-high),stroke*2) }}
            2->{val center=Offset(w*.5f,h*.5f);drawCircle(FaceLight,h*.18f,center);for(i in 0..7) { val a=i*PI/4;drawLine(FaceLight,center+Offset(cos(a).toFloat(),sin(a).toFloat())*h*.29f,center+Offset(cos(a).toFloat(),sin(a).toFloat())*h*.45f,stroke) }}
            3->{for(i in 0..8) drawLine(FaceLight.copy(alpha=.4f+i*.06f),Offset(i*w/9,h*.1f),Offset(i*w/9-8,h*.75f),stroke)}
            4->{val path=Path();for(i in 0..60) { val x=i*w/60;val y=h*.5f+sin(i*.25f)*h*.3f;if(i==0) path.moveTo(x,y) else path.lineTo(x,y) };drawPath(path,FaceLight,style=Stroke(stroke))}
            5->{for(i in 0..5) drawLine(FaceLight,Offset(w*.1f+i*w*.13f,h*.9f),Offset(w*.1f+i*w*.13f,h*(.8f-i*.13f)),stroke)}
            6->{drawRoundRect(FaceLight,Offset(w*.16f,h*.15f),androidx.compose.ui.geometry.Size(w*.65f,h*.6f),androidx.compose.ui.geometry.CornerRadius(8f),style=Stroke(stroke));drawCircle(White,h*.12f,Offset(w*.36f,h*.45f),style=Stroke(stroke));drawCircle(White,h*.12f,Offset(w*.62f,h*.45f),style=Stroke(stroke))}
            7->{for(i in 0..11) drawRect(if(i%3==0) White else FaceLight,Offset(i*w/12,h*(if(i%2==0) .2f else .55f)),androidx.compose.ui.geometry.Size(w/16,h*.25f))}
            8->{val path=Path();path.moveTo(w*.5f,h*.92f);path.cubicTo(0f,h*.4f,w*.25f,-h*.2f,w*.5f,h*.3f);path.cubicTo(w*.75f,-h*.2f,w,h*.4f,w*.5f,h*.92f);drawPath(path,FaceLight,style=Stroke(stroke))}
            else->{drawCircle(FaceLight,h*.4f,Offset(w*.5f,h*.5f),style=Stroke(stroke));drawCircle(White,h*.07f,Offset(w*.5f+h*.4f,h*.5f));drawLine(FaceLight,Offset(w*.25f,h*.5f),Offset(w*.75f,h*.5f),stroke)}
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable private fun FaceCustomize(initial: FaceMix,dismiss: ()->Unit,save: (FaceMix,Boolean)->Unit,editing: Boolean) {
    var mix by remember(initial) { mutableStateOf(initial) }
    ModalBottomSheet(onDismissRequest=dismiss,containerColor=Ink,sheetState=rememberModalBottomSheetState(skipPartiallyExpanded=true)) {
        Column(Modifier.fillMaxWidth().fillMaxHeight(.9f).verticalScroll(rememberScrollState()).padding(20.dp),verticalArrangement=Arrangement.spacedBy(10.dp)) {
            Text(stringResource(R.string.face_customize),fontSize=22.sp)
            OutlinedTextField(mix.name,{ if(it.length<=60) mix=mix.copy(name=it) },label={ Text(stringResource(R.string.face_name)) },modifier=Modifier.fillMaxWidth())
            FaceSettingSlider("${stringResource(R.string.face_tempo)} ${mix.bpm}",mix.bpm.toFloat(),30f..180f) { mix=mix.copy(bpm=it.toInt()) }
            FaceSettingSlider("${stringResource(R.string.face_key)} ${mix.transpose}",mix.transpose.toFloat(),-11f..11f) { mix=mix.copy(transpose=it.toInt()) }
            Row { listOf(-12,0,12).forEach { n->StudioFilterChip(mix.register==n,{ mix=mix.copy(register=n) },{ Text(stringResource(when(n) {-12->R.string.face_low;0->R.string.face_normal;else->R.string.face_high})) },Modifier.weight(1f)) } }
            (0..2).forEach { stem->
                Text(stringResource(listOf(R.string.face_melody,R.string.face_harmony,R.string.face_bass)[stem]),color=FaceLight)
                StudioOutlineButton(onClick={ val next=Timbre.programs[(Timbre.programs.indexOf(mix.programs[stem])+1)%20];mix=mix.copy(programs=mix.programs.toMutableList().also { it[stem]=next }) }) { Text(stringResource(programName(mix.programs[stem]))) }
                FaceSettingSlider(stringResource(R.string.hand_volume),mix.gains[stem].toFloat(),0f..100f) { value->mix=mix.copy(gains=mix.gains.toMutableList().also { it[stem]=value.toInt() }) }
                Row(verticalAlignment=Alignment.CenterVertically) { Checkbox(mix.muted[stem],{ value->mix=mix.copy(muted=mix.muted.toMutableList().also { it[stem]=value }) });Text(stringResource(R.string.face_mute)) }
            }
            FaceSettingSlider(stringResource(R.string.face_max_energy),mix.maxEnergy.toFloat(),0f..100f) { mix=mix.copy(maxEnergy=it.toInt()) }
            FaceSettingSlider(stringResource(R.string.face_variation),mix.variation.toFloat(),0f..100f) { mix=mix.copy(variation=it.toInt()) }
            Row { listOf(R.string.face_easy,R.string.face_standard,R.string.face_precise).forEachIndexed { i,label->StudioFilterChip(mix.sensitivity==i,{ mix=mix.copy(sensitivity=i) },{ Text(stringResource(label)) },Modifier.weight(1f)) } }
            listOf(R.string.face_head,R.string.face_brows,R.string.face_mouth,R.string.face_eyes).forEachIndexed { i,label->
                Row(verticalAlignment=Alignment.CenterVertically) { Checkbox(mix.gestures and (1 shl i)!=0,{ enabled->mix=mix.copy(gestures=if(enabled) mix.gestures or (1 shl i) else mix.gestures and (1 shl i).inv()) });Text(stringResource(label)) }
            }
            StudioOutlineButton(onClick={ save(mix,true) },enabled=mix.name.isNotBlank(),primary=true) { Text(stringResource(R.string.face_save_custom)) }
            if(editing) StudioOutlineButton(onClick={ save(mix,false) },enabled=mix.name.isNotBlank()) { Text(stringResource(R.string.face_update_custom)) }
            StudioTextButton(onClick=dismiss) { Text(stringResource(R.string.cancel)) }
            Spacer(Modifier.height(20.dp))
        }
    }
}
@Composable private fun FaceSettingSlider(label: String,value: Float,range: ClosedFloatingPointRange<Float>,change: (Float)->Unit) {
    Text(label,color=Secondary,fontSize=12.sp)
    Slider(value,change,Modifier.semantics { contentDescription=label },valueRange=range,colors=SliderDefaults.colors(thumbColor=White,activeTrackColor=FaceLight))
}
