package com.kineticmusic.pendulum.ui

import android.content.res.Configuration
import androidx.activity.compose.BackHandler
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.tween
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.appcompat.app.AppCompatDelegate
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.selection.toggleable
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.layout.boundsInRoot
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.res.*
import androidx.compose.ui.semantics.*
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.*
import androidx.compose.ui.viewinterop.AndroidView
import androidx.compose.ui.window.Dialog
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.*
import com.kineticmusic.pendulum.R
import com.kineticmusic.pendulum.data.SavedCreation
import com.kineticmusic.pendulum.gl.PendulumSurface
import com.kineticmusic.pendulum.music.*
import com.kineticmusic.pendulum.music.Composition
import java.text.DateFormat
import java.text.NumberFormat
import java.util.Date
import kotlin.math.*

private val scheme=darkColorScheme(primary=Highlight,onPrimary=AppBackground,primaryContainer=PrimaryInk,
    onPrimaryContainer=White,secondary=Highlight,onSecondary=AppBackground,
    secondaryContainer=ControlInk,onSecondaryContainer=White,tertiary=Highlight,onTertiary=AppBackground,
    tertiaryContainer=Ink,onTertiaryContainer=White,inversePrimary=PrimaryInk,
    background=AppBackground,surface=AppBackground,surfaceVariant=Ink,onSurface=White,
    onSurfaceVariant=Secondary,onBackground=White,outline=QuietBorder,error=Danger,
    surfaceTint=Accent,surfaceDim=AppBackground,surfaceBright=ControlInk,
    surfaceContainerLowest=AppBackground,surfaceContainerLow=Ink,
    surfaceContainer=Ink,surfaceContainerHigh=ControlInk,surfaceContainerHighest=ControlInk,
    outlineVariant=QuietBorder,inverseSurface=Secondary,inverseOnSurface=AppBackground,
    onError=AppBackground,errorContainer=Color(0xFF421127),onErrorContainer=Danger)

@Composable fun PendulumApp(model: PendulumViewModel,onExit: ()->Unit = {},onLanguage: (String)->Unit) {
    val state by model.state.collectAsStateWithLifecycle()
    val error by model.error.collectAsStateWithLifecycle()
    var leaving by remember { mutableStateOf(false) }
    var saving by rememberSaveable { mutableStateOf(false) }
    var exitAfterSave by remember { mutableStateOf(false) }
    var finishSavedSession by remember { mutableStateOf(false) }
    var expanded by rememberSaveable { mutableStateOf(false) }
    val privacy=(androidx.compose.ui.platform.LocalContext.current.applicationContext as com.kineticmusic.pendulum.PendulumApplication).privacy
    val liveAudio by model.engine.status.collectAsStateWithLifecycle()
    val wavState by model.exports.state.collectAsStateWithLifecycle()
    val mp4State by model.videoExports.state.collectAsStateWithLifecycle()
    // A single mounted route: never retain outgoing CameraX or EGL surfaces for a crossfade.
    val routeMotion = remember(state.route) { Animatable(if(state.route == "loading") 1f else 0f) }
    val moving = routeMotion.value < 1f
    val density = androidx.compose.ui.platform.LocalDensity.current.density
    LaunchedEffect(state.route) {
        if (android.animation.ValueAnimator.areAnimatorsEnabled())
            routeMotion.animateTo(1f, tween(if(state.route == "home") 180 else 210, easing=FastOutSlowInEasing))
        else routeMotion.snapTo(1f)
    }
    SideEffect { privacy.ads.transitioning(moving) }
    val keyboardOpen = WindowInsets.ime.getBottom(androidx.compose.ui.platform.LocalDensity.current) > 0
    SideEffect { privacy.ads.surface(state.route, (state.route in com.kineticmusic.pendulum.ads.AdOpportunities.passiveRoutes || state.route=="onboarding") && !wavState.visible && !mp4State.visible,
        liveAudio.playing, leaving || saving || error != null || keyboardOpen) }
    SideEffect { privacy.uiSafe(state.route in listOf("home","settings","loading","onboarding") && !leaving && !saving && error==null) }
    LaunchedEffect(finishSavedSession) {
        if (finishSavedSession) {
            withFrameNanos { } // Finish dismissing the genuine Save dialog first.
            finishSavedSession = false; model.finishSavedSession()
        }
    }
    LaunchedEffect(state.route) {
        if(state.route=="composer") {
            val trace=privacy.telemetry.trace(com.kineticmusic.pendulum.privacy.TraceName.COMPOSER_OPEN)
            try { withFrameNanos { } } finally { trace.stop() }
        }
    }
    val goBack: ()->Unit = {
        when(state.route) {
            "composer" -> if(expanded) expanded=false else if(state.dirty) leaving=true else model.leaveEditor()
            "arrangement" -> model.arrangementBack()
            "settings" -> model.settingsBack()
            "song" -> model.songBack()
            "onboarding" -> model.completeOnboarding()
            else -> model.backHome()
        }
    }
    MaterialTheme(colorScheme=scheme,typography=StudioTypography) {
        CompositionLocalProvider(LocalContentColor provides White) {
        AudioExportFlow(model)
        VideoExportFlow(model)
        BackHandler(enabled=state.route!="home" && state.route!="loading",onBack=goBack)
        BackHandler(enabled=state.route=="home",onBack=onExit)
        Scaffold(containerColor=AppBackground,bottomBar={
            if(state.route in listOf("home","templates","creations")) {
                Column {
                PremiumNavigation(state.route,model::navigate)
                }
            }
        }) { padding ->
            Box(Modifier.fillMaxSize().padding(padding).graphicsLayer {
                alpha = routeMotion.value; translationY = (1f-routeMotion.value)*10f*density
            }) {
                when(state.route) {
                    "loading" -> Column(Modifier.align(Alignment.Center).widthIn(max=300.dp).padding(24.dp),horizontalAlignment=Alignment.CenterHorizontally) {
                        ExportMotionHero(false,Modifier.fillMaxWidth().height(220.dp))
                        Text(stringResource(R.string.app_name),color=White,fontSize=20.sp,lineHeight=28.sp,fontWeight=FontWeight.SemiBold,
                            textAlign=androidx.compose.ui.text.style.TextAlign.Center)
                        Spacer(Modifier.height(18.dp))
                        LinearProgressIndicator(modifier=Modifier.fillMaxWidth().height(3.dp).clip(RoundedCornerShape(2.dp)),
                            color=Accent,trackColor=Accent.copy(alpha=.14f))
                        Spacer(Modifier.height(10.dp))
                        Text(stringResource(R.string.startup_loading),color=Secondary,fontSize=12.sp,lineHeight=18.sp,
                            textAlign=androidx.compose.ui.text.style.TextAlign.Center)
                    }
                    "onboarding" -> Onboarding(model::completeOnboarding)
                    "home" -> Home({ model.openNew() },{ model.navigate(it) })
                    "arrangement" -> ArrangementScreen(model,state,goBack,{ saving=true })
                    "composer" -> Composer(model,state,expanded,{ expanded=!expanded },goBack,{ saving=true },{ model.navigate("settings") })
                    "templates" -> Templates { c,title -> model.openNew(c,title) }
                    "songs", "song" -> SongsScreen(model,state.route=="song",goBack)
                    "creations" -> Creations(model)
                    "settings" -> SettingsScreen(model,goBack,onLanguage,model::replayOnboarding)
                    "hand" -> HandMusicScreen(model,onBack=model::backHome)
                    "face" -> FaceMusicScreen(model,onBack=model::backHome)
                }
            }
        }
        if(leaving) PremiumDialog(onDismissRequest={ leaving=false },title={ Text(stringResource(R.string.leave_title)) },
            text={ Text(stringResource(R.string.leave_body)) },confirmButton={ DialogAction(stringResource(R.string.save),{ leaving=false; exitAfterSave=true; saving=true },primary=true) },
            dismissButton={ Column {
                DialogAction(stringResource(R.string.discard),{ leaving=false; model.leaveEditor() })
                DialogAction(stringResource(R.string.keep_editing),{ leaving=false })
            } })
        if(saving) NameDialog(state.title.ifBlank { stringResource(R.string.untitled) },R.string.save_title,
            state.id!=null && !exitAfterSave,model.busy.collectAsStateWithLifecycle().value,
            { saving=false; exitAfterSave=false }) { name,copy -> model.save(name,copy) {
                saving=false; if(exitAfterSave) { exitAfterSave=false; finishSavedSession=true }
            } }
        error?.let { message -> PremiumDialog(onDismissRequest=model::clearError,
            text={ Text(stringResource(message)) },confirmButton={ StudioTextButton(onClick=model::clearError) { Text(stringResource(R.string.dismiss)) } }) }
        }
    }
}

@Composable private fun CogButton(action: ()->Unit) {
    StudioIconButton(stringResource(R.string.settings),"settings",action)
}
@Composable private fun Brand() {
    Row(verticalAlignment=Alignment.CenterVertically) {
        Image(painterResource(R.drawable.brand_mark_foreground),null,Modifier.size(28.dp))
        Spacer(Modifier.width(10.dp))
        Column { Text(stringResource(R.string.brand_top),fontWeight=FontWeight.Bold,fontSize=14.sp)
            Text(stringResource(R.string.brand_bottom),color=Secondary,fontSize=9.sp,letterSpacing=2.sp) }
    }
}
@Composable internal fun Primary(text: String,onClick: ()->Unit,modifier: Modifier=Modifier) {
    Box(modifier.clip(RoundedCornerShape(14.dp)).background(StudioPrimaryBrush)
        .border(1.dp,Accent.copy(alpha=.3f),RoundedCornerShape(14.dp))
        .clickable(role=Role.Button,onClick=onClick).heightIn(min=48.dp).padding(horizontal=14.dp,vertical=10.dp),contentAlignment=Alignment.Center) {
        Text(text,color=White,fontSize=13.sp,fontWeight=FontWeight.SemiBold,textAlign=androidx.compose.ui.text.style.TextAlign.Center)
    }
}
@Composable private fun Home(create: ()->Unit,navigate: (String)->Unit) {
    val homeScroll = rememberScrollState()
    Box(Modifier.fillMaxSize()) {
    Image(painterResource(R.drawable.bg_home_cyberfunk_full),null,Modifier.matchParentSize(),contentScale=ContentScale.Crop,colorFilter=StudioArtColorFilter)
    Box(Modifier.matchParentSize().background(Brush.verticalGradient(listOf(Color.Black.copy(alpha=.72f),Color.Black.copy(alpha=.38f),Color.Black.copy(alpha=.86f)))))
    Column(Modifier.fillMaxSize().verticalScroll(homeScroll).padding(horizontal=20.dp)) {
        Row(Modifier.fillMaxWidth().padding(top=10.dp,bottom=16.dp),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.SpaceBetween) { Brand(); CogButton { navigate("settings") } }
        Box(Modifier.fillMaxWidth().heightIn(min=205.dp).clip(RoundedCornerShape(22.dp))) {
            Image(painterResource(R.drawable.bg_home_premium),null,Modifier.matchParentSize(),contentScale=ContentScale.Crop,colorFilter=StudioArtColorFilter)
            Box(Modifier.matchParentSize().background(Brush.horizontalGradient(listOf(Color.Black.copy(alpha=.86f),Color.Black.copy(alpha=.24f)))))
            Column(Modifier.fillMaxWidth(.72f).padding(start=18.dp,top=23.dp,bottom=20.dp),verticalArrangement=Arrangement.spacedBy(12.dp)) {
                Eyebrow(stringResource(R.string.studio_home_kicker))
                Text(stringResource(R.string.studio_home_title),fontSize=28.sp,lineHeight=32.sp,fontWeight=FontWeight.Bold,letterSpacing=(-.7).sp)
                Text(stringResource(R.string.studio_home_body),color=White.copy(alpha=.86f),fontSize=12.sp,lineHeight=18.sp)
            }
        }
        Spacer(Modifier.height(12.dp))
        Primary(stringResource(R.string.create_melody),create,Modifier.fillMaxWidth())
        Row(Modifier.fillMaxWidth().padding(top=22.dp,bottom=10.dp),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.SpaceBetween) {
            Text(stringResource(R.string.studio_explore),fontWeight=FontWeight.Medium,fontSize=16.sp)
        }
        Row(Modifier.fillMaxWidth().clip(PanelShape).background(StudioSurfaceBrush).border(1.dp,StudioBorderBrush,PanelShape)
            .clickable(role=Role.Button) { navigate("songs") }.heightIn(min=78.dp).padding(horizontal=14.dp,vertical=10.dp),verticalAlignment=Alignment.CenterVertically) {
            StudioIcon("songs",Accent,Modifier.size(26.dp));Spacer(Modifier.width(14.dp))
            Column(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(4.dp)) {
                Text(stringResource(R.string.songs),fontSize=16.sp,fontWeight=FontWeight.SemiBold)
                Text(stringResource(R.string.studio_songs_note),color=Secondary,fontSize=11.sp,lineHeight=16.sp)
            }
            StudioIcon("back",Secondary,Modifier.size(16.dp).graphicsLayer { rotationZ=180f })
        }
        Spacer(Modifier.height(10.dp))
        Row(horizontalArrangement=Arrangement.spacedBy(10.dp)) {
            HomeCard(R.drawable.home_templates,R.string.templates,R.string.studio_motion_library,Modifier.weight(1f)) { navigate("templates") }
            HomeCard(R.drawable.home_creations,R.string.creations,R.string.studio_saved_locally,Modifier.weight(1f)) { navigate("creations") }
        }
        Text(stringResource(R.string.home_next_features),Modifier.padding(top=22.dp,bottom=10.dp),fontSize=16.sp,fontWeight=FontWeight.Medium)
        Row(Modifier.height(IntrinsicSize.Min),horizontalArrangement=Arrangement.spacedBy(10.dp)) {
            FutureCameraCard("hand_camera",R.string.hand_title,R.string.hand_home_body,Modifier.weight(1f).fillMaxHeight()) { navigate("hand") }
            FutureCameraCard("face_camera",R.string.home_face_camera,R.string.home_face_camera_body,Modifier.weight(1f).fillMaxHeight()) { navigate("face") }
        }
        Text(stringResource(R.string.local_note),Modifier.padding(vertical=16.dp),color=Secondary,fontSize=11.sp,lineHeight=16.sp)
        NativeAdSlot("HOME_NATIVE")
    }
    }
}
@Composable private fun FutureCameraCard(glyph: String,title: Int,body: Int,modifier: Modifier,action: ()->Unit) {
    val description=stringResource(title)
    Column(modifier.clip(PanelShape).background(StudioSurfaceBrush).border(1.dp,StudioBorderBrush,PanelShape)
        .clickable(role=Role.Button,onClick=action)
        .padding(12.dp).semantics(mergeDescendants=true) { contentDescription=description },verticalArrangement=Arrangement.spacedBy(8.dp)) {
        Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.SpaceBetween) {
            StudioIcon(glyph,Accent,Modifier.size(25.dp))
            Text(stringResource(if(glyph=="face_camera") R.string.face_expression_dj else R.string.hand_chord_first),color=Secondary,fontSize=8.sp,letterSpacing=.6.sp)
        }
        Text(stringResource(title),fontSize=13.sp,lineHeight=18.sp,fontWeight=FontWeight.SemiBold)
        Text(stringResource(body),color=Secondary,fontSize=10.sp,lineHeight=15.sp)
    }
}
@Composable private fun HomeCard(image: Int,title: Int,body: Int,modifier: Modifier,action: ()->Unit) {
    Row(modifier.clip(PanelShape).background(StudioSurfaceBrush).border(1.dp,StudioBorderBrush,PanelShape)
        .clickable(role=Role.Button,onClick=action).heightIn(min=76.dp).padding(10.dp),verticalAlignment=Alignment.CenterVertically,
        horizontalArrangement=Arrangement.spacedBy(8.dp)) {
        StudioIcon(if(image==R.drawable.home_templates) "templates" else "creations",White,Modifier.size(22.dp))
        Column(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(4.dp)) {
            Text(stringResource(title),fontWeight=FontWeight.Medium,fontSize=13.sp,lineHeight=17.sp)
            Text(stringResource(body),color=Secondary,fontSize=10.sp,lineHeight=14.sp)
        }
    }
}

@Composable private fun Onboarding(done: ()->Unit) {
    var page by rememberSaveable { mutableIntStateOf(0) }
    val foreground=listOf(R.drawable.onboard_hear,R.drawable.onboard_shape,R.drawable.onboard_share)
    val background=listOf(R.drawable.bg_hear_motion,R.drawable.bg_shape_sound,R.drawable.bg_share_creation)
    val title=listOf(R.string.hear_motion,R.string.shape_sound,R.string.share_creation)
    val body=listOf(R.string.hear_body,R.string.shape_body,R.string.share_body)
    val imageHeight=(LocalConfiguration.current.screenHeightDp*.34f).coerceIn(160f,300f).dp
    val scroll=rememberScrollState()
    LaunchedEffect(page) { scroll.scrollTo(0) }
    Column(Modifier.fillMaxSize().verticalScroll(scroll).padding(horizontal=24.dp),horizontalAlignment=Alignment.CenterHorizontally) {
        Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.SpaceBetween) {
            Image(painterResource(R.drawable.brand_mark),null,Modifier.size(30.dp))
            StudioTextButton(onClick=done) { Text(stringResource(R.string.skip),color=Secondary) }
        }
        Spacer(Modifier.height(12.dp))
        Box(Modifier.fillMaxWidth().height(imageHeight)) {
            key(page) {
                Image(painterResource(background[page]),null,Modifier.fillMaxSize(),contentScale=ContentScale.Fit,colorFilter=StudioArtColorFilter)
                Image(painterResource(foreground[page]),null,Modifier.fillMaxSize(),contentScale=ContentScale.Fit,colorFilter=StudioArtColorFilter)
            }
        }
        Spacer(Modifier.height(20.dp))
        Text(stringResource(title[page]),fontSize=28.sp,fontWeight=FontWeight.Bold)
        Text(stringResource(body[page]),Modifier.padding(top=12.dp,bottom=18.dp),color=Secondary,fontSize=15.sp,
            textAlign=androidx.compose.ui.text.style.TextAlign.Center)
        val step=stringResource(R.string.onboarding_step,page+1,3)
        Row(Modifier.semantics { contentDescription=step },horizontalArrangement=Arrangement.spacedBy(6.dp)) {
            repeat(3) { Box(Modifier.width(if(it==page) 22.dp else 6.dp).height(4.dp).clip(RoundedCornerShape(3.dp)).background(if(it==page) Accent else QuietBorder)) }
        }
        Spacer(Modifier.height(18.dp))
        Primary(stringResource(if(page==2) R.string.get_started else R.string.continue_action),{ if(page==2) done() else page++ },Modifier.fillMaxWidth())
        // Separate keyed ownership per introduction page, below the app CTA.
        // SDK attribution, AdChoices and click registration remain in NativeAdSlot.
        key(page) { NativeAdSlot("ONBOARDING_NATIVE",slotKey="page-${page+1}",layout=NativeAdLayout.COMPACT) }
        Spacer(Modifier.height(24.dp))
    }
}

@Composable internal fun Header(title: String,back: ()->Unit,actions: @Composable RowScope.()->Unit={}) {
    Row(Modifier.fillMaxWidth().heightIn(min=56.dp),verticalAlignment=Alignment.CenterVertically) {
        val label=stringResource(R.string.back)
        IconButton(onClick=back,modifier=Modifier.semantics { contentDescription=label }) {
            StudioIcon("back",White,Modifier.size(22.dp))
        }
        Text(title,Modifier.weight(1f),fontSize=16.sp,lineHeight=20.sp,fontWeight=FontWeight.SemiBold,maxLines=2,
            overflow=androidx.compose.ui.text.style.TextOverflow.Ellipsis)
        actions()
    }
}
@Composable private fun Composer(model: PendulumViewModel,s: EditorState,expanded: Boolean,toggleExpanded: ()->Unit,back: ()->Unit,save: ()->Unit,settings: ()->Unit) {
    val audio by model.engine.status.collectAsStateWithLifecycle()
    val animationFps by model.animationFrameRate.collectAsStateWithLifecycle()
    val visualMetrics by model.visualFrameStatus.collectAsStateWithLifecycle()
    val export by model.exports.state.collectAsStateWithLifecycle()
    val videoExport by model.videoExports.state.collectAsStateWithLifecycle()
    val exportVisible=export.visible || videoExport.visible
    var glFailed by remember { mutableStateOf(false) }
    var createScore by remember { mutableStateOf(false) }
    val lifecycle=LocalLifecycleOwner.current.lifecycle
    var surface by remember { mutableStateOf<PendulumSurface?>(null) }
    DisposableEffect(lifecycle,surface,exportVisible) {
        // The opaque export surface covers the canvas. Suspend only hidden GL work;
        // the live audio transport and its phase remain owned by AudioEngine.
        if (exportVisible) surface?.onPause()
        else if (lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED)) surface?.onResume()
        val observer=LifecycleEventObserver { _,event ->
            if(event==Lifecycle.Event.ON_RESUME && !exportVisible) surface?.onResume()
            if(event==Lifecycle.Event.ON_PAUSE) surface?.onPause()
        }
        lifecycle.addObserver(observer)
        onDispose { lifecycle.removeObserver(observer) }
    }
    BoxWithConstraints(Modifier.fillMaxSize()) {
    val availableHeight=maxHeight.value
    val compactHeader=maxWidth<360.dp || androidx.compose.ui.platform.LocalDensity.current.fontScale>=1.2f
    Column(Modifier.fillMaxSize()) {
        val exportTitle=s.title.ifBlank { stringResource(R.string.untitled) }
        val editorActions: @Composable RowScope.()->Unit = {
            StudioIconButton(stringResource(R.string.export_action),"export",{ model.exports.open(exportTitle,s.composition) },
                enabled=!export.active && !videoExport.active && !export.recovering && !videoExport.recovering)
            Spacer(Modifier.width(6.dp))
            StudioIconButton(stringResource(R.string.save),"save",save,primary=true)
            Spacer(Modifier.width(6.dp))
            if(!expanded) CogButton(settings)
        }
        if(compactHeader) {
            Header(exportTitle,back)
            Row(Modifier.fillMaxWidth().padding(horizontal=12.dp),horizontalArrangement=Arrangement.End,content=editorActions)
        } else Header(exportTitle,back,editorActions)
        Row(Modifier.fillMaxWidth().padding(horizontal=14.dp),verticalAlignment=Alignment.CenterVertically) {
            Column(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(3.dp)) {
                Text(stringResource(if(s.dirty) R.string.unsaved else R.string.composer),color=if(s.dirty) Highlight else Secondary,fontSize=10.sp)
                Text(stringResource(R.string.composition_summary,s.composition.balls,s.composition.bpm,s.composition.delta),color=Secondary,fontSize=11.sp,maxLines=1)
            }
            StudioIconButton(stringResource(if(expanded) R.string.show_controls else R.string.expand_canvas),"visual",toggleExpanded)
        }
        if(!expanded) Row(Modifier.fillMaxWidth().padding(horizontal=14.dp).clip(RoundedCornerShape(10.dp))
            .clickable(enabled=!model.exportGate.active,role=Role.Button) { if(s.composition.arrangement!=null) model.openArrangement() else createScore=true }
            .heightIn(min=48.dp),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(10.dp)) {
            StudioIcon("note",Accent,Modifier.size(18.dp))
            Column(Modifier.weight(1f)) {
                Text(stringResource(R.string.edit_arrangement),fontSize=12.sp,fontWeight=FontWeight.Medium)
                s.composition.arrangement?.let { score -> Text(stringResource(if(score==SongCatalog.find(score.songId)?.score) R.string.studio_source else R.string.studio_edited),color=Secondary,fontSize=10.sp,maxLines=1) }
            }
            StudioIcon("back",Secondary,Modifier.size(14.dp).graphicsLayer { rotationZ=180f })
        }
        Box(Modifier.fillMaxWidth().weight(1f).clipToBounds()) {
            val description=stringResource(R.string.scene_description)
            if(!glFailed && !exportVisible) AndroidView(factory={ context -> PendulumSurface(context,model.engine,model::visualMetrics) { glFailed=true }.also { surface=it } },
                update={ it.updateState(audio.playing,s.composition,animationFps) },
                modifier=Modifier.fillMaxSize().semantics { contentDescription=description },onRelease={ it.releaseScene(); surface=null;model.visualMetrics(com.kineticmusic.pendulum.gl.VisualFrameStatus()) })
            else if(glFailed) Text(stringResource(R.string.gl_error),Modifier.align(Alignment.Center).padding(24.dp),color=Secondary)
        }
        if(audio.error) Text(stringResource(R.string.audio_error),Modifier.padding(horizontal=18.dp),color=Color(0xFFFF647E),fontSize=12.sp)
        if(audio.underruns>0) Text(stringResource(R.string.audio_underruns,audio.underruns),Modifier.padding(horizontal=18.dp),color=Secondary,fontSize=12.sp)
        PremiumPanel(Modifier.fillMaxWidth().padding(horizontal=12.dp).padding(bottom=8.dp)) {
        Row(Modifier.fillMaxWidth().padding(horizontal=10.dp,vertical=4.dp),horizontalArrangement=Arrangement.spacedBy(10.dp),verticalAlignment=Alignment.CenterVertically) {
            TransportButton(stringResource(if(audio.playing) R.string.pause else if(model.engine.positionNanos()>0) R.string.resume else R.string.play),
                { if(audio.playing) model.engine.pause() else model.engine.play() },Modifier.weight(1f))
            SecondaryAction(stringResource(R.string.reset)) { model.engine.reset() }
        }
        if(!expanded) {
        Row(Modifier.fillMaxWidth().padding(horizontal=12.dp).padding(bottom=8.dp)
            .clip(RoundedCornerShape(16.dp)).background(Color.Black).padding(4.dp)) {
            listOf(R.string.simple,R.string.sound,R.string.visual).forEachIndexed { i,label ->
                Box(Modifier.weight(1f).clip(RoundedCornerShape(14.dp))
                    .background(if(s.tab==i) White.copy(alpha=.05f) else Color.Transparent)
                    .clickable(role=Role.Tab) { model.tab(if(s.tab==i) -1 else i) }
                    .heightIn(min=48.dp).semantics { selected=s.tab==i },contentAlignment=Alignment.Center) {
                    Column(horizontalAlignment=Alignment.CenterHorizontally) {
                        Text(stringResource(label),color=if(s.tab==i) White else Secondary,fontWeight=FontWeight.SemiBold,fontSize=13.sp)
                        Spacer(Modifier.height(6.dp))
                        Box(Modifier.width(18.dp).height(2.dp).background(if(s.tab==i) Accent else Color.Transparent,RoundedCornerShape(2.dp)))
                    }
                }
            }
        }
        val layeredSound=s.tab==1 && s.composition.mixer?.mode==MixerMode.LAYERED
        val preferredHeight=if(layeredSound) (availableHeight*.38f).coerceIn(220f,320f)
            else (availableHeight*.22f).coerceIn(148f,190f)
        val controlsHeight=preferredHeight.coerceAtMost((availableHeight*.5f-120f).coerceAtLeast(64f))
        if(s.tab>=0) Column(Modifier.fillMaxWidth().height(controlsHeight.dp)
            .verticalScroll(rememberScrollState()).padding(horizontal=14.dp,vertical=6.dp)) {
            val c=s.composition
            when(s.tab) {
                0 -> {
                    IntControl(R.string.balls,c.balls,2,12,onCommit=model::commitEdit) { model.preview(model.state.value.composition.copy(balls=it)) }
                    IntControl(R.string.bpm,c.bpm,30,180,onCommit=model::commitEdit) { model.preview(model.state.value.composition.copy(bpm=it)) }
                    TapTempoControl(c.bpm) { bpm -> model.edit(model.state.value.composition.copy(bpm=bpm)) }
                    IntControl(R.string.delta,c.delta,4,32,true,onCommit=model::commitEdit) { model.preview(model.state.value.composition.copy(delta=it)) }
                    val keys=listOf(R.string.note_c,R.string.note_cs,R.string.note_d,R.string.note_ds,R.string.note_e,R.string.note_f,R.string.note_fs,R.string.note_g,R.string.note_gs,R.string.note_a,R.string.note_as,R.string.note_b)
                    Choice(R.string.key,keys,c.root) { model.edit(c.copy(root=it)) }
                    if(c.arrangement==null) Choice(R.string.scale,listOf(R.string.minor_pentatonic,R.string.major,R.string.natural_minor),c.scale.ordinal) { model.edit(c.copy(scale=Scale.entries[it])) }
                    else Text(stringResource(R.string.editor_composer_boundary),color=Secondary,fontSize=12.sp,lineHeight=18.sp)
                    Text(stringResource(R.string.edit_policy),color=Secondary,fontSize=12.sp)
                }
                1 -> {
                    Text(stringResource(R.string.r3r1_synthetic_note),color=Secondary)
                    IntControl(R.string.master_volume,c.masterVolume,0,100,onCommit=model::commitEdit) { model.preview(model.state.value.composition.copy(masterVolume=it)) }
                    MixerControl(model,c)
                    val media=model.engine.mediaLevel()
                    Text(stringResource(R.string.r3r1_media_level,media.first,media.second),color=Secondary,fontSize=12.sp)
                    Text(stringResource(R.string.r3r1_media_hint),color=Secondary,fontSize=12.sp)
                    Text(stringResource(R.string.edit_policy),color=Secondary,fontSize=12.sp)
                }
                2 -> {
                    AnimationFrameRateControl(animationFps,visualMetrics,model::animationFrameRate)
                    AnimationControl(c,model::edit)
                    PaletteControl(c,model::edit)
                    Text(stringResource(R.string.r3r1_visual_note),color=Secondary,fontSize=11.sp)
                    IntControl(R.string.intensity,c.intensity,10,100,onCommit=model::commitEdit) { model.preview(model.state.value.composition.copy(intensity=it)) }
                }
            }
        }
        } // Collapsible controls
        } // Unified transport panel
    }
    } // Window constraints keep header and stage separate from scrollable controls.
    if(createScore) PremiumDialog(onDismissRequest={ createScore=false },title={ Text(stringResource(R.string.editor_create)) },
        text={ Text(stringResource(R.string.editor_create_body)) },
        confirmButton={ DialogAction(stringResource(R.string.editor_create),{ createScore=false;model.createArrangement() },primary=true) },
        dismissButton={ DialogAction(stringResource(R.string.cancel),{ createScore=false }) })
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable internal fun IntControl(label: Int,value: Int,min: Int,max: Int,delta: Boolean=false,
                                  onCommit: ()->Unit={},descriptionOverride: String?=null,onChange: (Int)->Unit) {
    val text=if(delta) stringResource(R.string.delta_value,value) else NumberFormat.getIntegerInstance().format(value)
    val description=descriptionOverride ?: stringResource(label)
    val sliderSemantics=if(descriptionOverride==null) Modifier.semantics { contentDescription=description }
        else Modifier.clearAndSetSemantics {
            contentDescription=description
            progressBarRangeInfo=ProgressBarRangeInfo(value.toFloat(),min.toFloat()..max.toFloat(),max-min-1)
            setProgress { next ->
                val step=next.roundToInt().coerceIn(min,max)
                if(step==value) false else { onChange(step);onCommit();true }
            }
        }
    Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(12.dp),verticalAlignment=Alignment.CenterVertically) {
    Column(Modifier.weight(.36f),verticalArrangement=Arrangement.spacedBy(2.dp)) {
        Text(stringResource(label),fontSize=11.sp,lineHeight=14.sp,color=Secondary)
        Text(text,color=White,fontWeight=FontWeight.Medium,fontSize=13.sp)
    }
    Slider(value=value.toFloat(),onValueChange={ next ->
        val step=next.roundToInt().coerceIn(min,max)
        if(step!=value) onChange(step)
    },valueRange=min.toFloat()..max.toFloat(),steps=max-min-1,onValueChangeFinished=onCommit,
        modifier=Modifier.weight(.64f).heightIn(min=48.dp).then(sliderSemantics),
        thumb={ Box(Modifier.size(20.dp).background(Accent.copy(alpha=.12f),RoundedCornerShape(14.dp))
            .border(1.dp,Accent.copy(alpha=.4f),RoundedCornerShape(14.dp)).padding(6.dp)
            .background(White,RoundedCornerShape(8.dp))) },
        track={ slider -> Canvas(Modifier.fillMaxWidth().height(12.dp)) {
            val y=center.y; val progress=(slider.value-min)/(max-min)
            drawLine(QuietBorder,Offset(0f,y),Offset(size.width,y),3.dp.toPx(),androidx.compose.ui.graphics.StrokeCap.Round)
            drawLine(Accent,Offset(0f,y),Offset(size.width*progress,y),3.dp.toPx(),androidx.compose.ui.graphics.StrokeCap.Round)
        } })
    }
}
@OptIn(ExperimentalMaterial3Api::class)
@Composable private fun Choice(label: Int,values: List<Int>,selected: Int,onChange: (Int)->Unit) {
    var expanded by rememberSaveable { mutableStateOf(false) }
    Row(Modifier.padding(vertical=4.dp).fillMaxWidth().clip(RoundedCornerShape(16.dp))
        .background(StudioControlBrush).border(1.dp,QuietBorder,RoundedCornerShape(16.dp))
        .clickable(role=Role.Button) { expanded=true }.heightIn(min=56.dp).padding(horizontal=14.dp,vertical=10.dp),
        verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(12.dp)) {
        Column(Modifier.weight(1f)) {
            Text(stringResource(label),color=Secondary,fontSize=11.sp)
            Text(stringResource(values[selected]),color=White,fontWeight=FontWeight.SemiBold)
        }
        Text("\u2304",color=Secondary,fontSize=22.sp)
    }
    if(expanded) ModalBottomSheet(onDismissRequest={ expanded=false },containerColor=ControlInk,
        contentColor=White,tonalElevation=0.dp,sheetState=rememberModalBottomSheetState(skipPartiallyExpanded=true)) {
        Column(Modifier.fillMaxWidth().heightIn(max=(LocalConfiguration.current.screenHeightDp*.65f).dp)
            .verticalScroll(rememberScrollState()).padding(horizontal=20.dp).padding(bottom=24.dp)) {
            Text(stringResource(label),fontSize=24.sp,fontWeight=FontWeight.Bold,modifier=Modifier.padding(bottom=16.dp))
            values.forEachIndexed { index,res ->
                Row(Modifier.fillMaxWidth().padding(bottom=8.dp).clip(RoundedCornerShape(16.dp))
                    .background(if(index==selected) Accent.copy(alpha=.14f) else Color.Black)
                    .border(1.dp,if(index==selected) Accent else QuietBorder,RoundedCornerShape(16.dp))
                    .clickable(role=Role.RadioButton) { expanded=false; onChange(index) }
                    .semantics { this.selected=index==selected }.heightIn(min=56.dp).padding(16.dp),verticalAlignment=Alignment.CenterVertically) {
                    Text(stringResource(res),Modifier.weight(1f),fontWeight=FontWeight.Medium)
                    if(index==selected) Text("\u2713",color=Secondary,fontSize=20.sp)
                }
            }
        }
    }
}
@Composable private fun SecondaryAction(text: String,action: ()->Unit) {
    StudioOutlineButton(onClick=action,modifier=Modifier.width(84.dp)) {
        StudioIcon("reset",Secondary,Modifier.size(14.dp));Spacer(Modifier.width(6.dp));Text(text,fontSize=12.sp)
    }
}
@Composable internal fun PremiumDialog(onDismissRequest: ()->Unit,title: (@Composable ()->Unit)?=null,
    text: (@Composable ()->Unit)?=null,confirmButton: @Composable ()->Unit,dismissButton: (@Composable ()->Unit)?=null) {
    Dialog(onDismissRequest=onDismissRequest) {
        Column(Modifier.fillMaxWidth().clip(RoundedCornerShape(28.dp)).background(StudioControlBrush)
            .border(1.dp,Brush.linearGradient(listOf(QuietBorder,QuietBorder)),RoundedCornerShape(28.dp))
            .heightIn(max=(LocalConfiguration.current.screenHeightDp*.85f).dp).verticalScroll(rememberScrollState()).padding(24.dp)) {
            Eyebrow(stringResource(R.string.brand_top))
            Spacer(Modifier.height(12.dp))
            title?.let { ProvideTextStyle(MaterialTheme.typography.headlineSmall.copy(color=White,fontWeight=FontWeight.SemiBold)) { it() }; Spacer(Modifier.height(14.dp)) }
            ProvideTextStyle(MaterialTheme.typography.bodyMedium.copy(color=Secondary,lineHeight=22.sp)) { text?.invoke() }
            HorizontalDivider(Modifier.padding(vertical=20.dp),color=QuietBorder)
            Column(Modifier.fillMaxWidth(),verticalArrangement=Arrangement.spacedBy(8.dp)) { confirmButton(); dismissButton?.invoke() }
        }
    }
}

@Composable private fun Preview(c: Composition,modifier: Modifier=Modifier) { KineticPreview(c,modifier) }
@Composable private fun Templates(open: (Composition,String)->Unit) {
    var category by rememberSaveable { mutableStateOf("all") }
    val filtered=TemplateCatalog.entries.withIndex().filter { category=="all" || it.value.category==category }
    androidx.compose.foundation.lazy.LazyColumn(Modifier.fillMaxSize().padding(horizontal=16.dp),
        contentPadding=PaddingValues(bottom=16.dp),verticalArrangement=Arrangement.spacedBy(16.dp)) {
        item {
            ArtHeader(stringResource(R.string.templates),stringResource(R.string.r3r1_library_note),R.drawable.bg_composer_premium,stringResource(R.string.start_something))
            Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                listOf("all","relax","groove","hypnotic","classic").forEach { id ->
                    StudioFilterChip(selected=category==id,onClick={ category=id },label={ Text(stringResource(if(id=="all") R.string.r3r1_all else categoryName(id))) })
                }
            }
        }
        items(filtered.size,key={ filtered[it].value.id }) { row ->
            val index=filtered[row].index;val t=filtered[row].value
            val title=stringResource(presetNames[index])
            PremiumPanel(Modifier.fillMaxWidth().clip(PanelShape).clickable(role=Role.Button) { open(t.composition,title) }) {
                Box(Modifier.fillMaxWidth().height(108.dp).background(Color.Black)) {
                    Preview(t.composition,Modifier.fillMaxSize())
                    Text(NumberFormat.getIntegerInstance().format(index+1).padStart(2,'0'),Modifier.align(Alignment.TopStart).padding(16.dp),color=Secondary,fontSize=11.sp)
                    Text("\u2197",Modifier.align(Alignment.BottomEnd).padding(16.dp),color=Secondary,fontSize=22.sp)
                }
                Column(Modifier.padding(12.dp)) {
                    Text(title,fontWeight=FontWeight.SemiBold,fontSize=17.sp)
                    Text(stringResource(presetDescriptions[index]),Modifier.padding(top=8.dp),color=Secondary,fontSize=13.sp,lineHeight=19.sp)
                    Text(stringResource(categoryName(t.category))+" · "+stringResource(patternName(AnimationPattern.resolve(t.composition.pattern))),Modifier.padding(top=10.dp),color=Highlight,fontSize=12.sp)
                    Text(stringResource(R.string.composition_summary,t.composition.balls,t.composition.bpm,t.composition.delta),Modifier.padding(top=8.dp),color=Secondary,fontSize=12.sp)
                }
            }
            if(com.kineticmusic.pendulum.ads.AdOpportunities.nativeEveryFourth(row, filtered.size))
                NativeAdSlot("TEMPLATES_NATIVE", slotKey=t.id, layout=NativeAdLayout.COMPACT)
        }
    }
}
@Composable private fun Creations(model: PendulumViewModel) {
    val creations by model.creations.collectAsStateWithLifecycle()
    var rename by remember { mutableStateOf<SavedCreation?>(null) }
    var delete by remember { mutableStateOf<SavedCreation?>(null) }
    androidx.compose.foundation.lazy.LazyColumn(Modifier.fillMaxSize().padding(horizontal=16.dp),
        contentPadding=PaddingValues(bottom=20.dp),verticalArrangement=Arrangement.spacedBy(16.dp)) {
        item {
            ArtHeader(stringResource(R.string.creations),pluralStringResource(R.plurals.creation_count,creations.size,creations.size),R.drawable.bg_songs_premium,stringResource(R.string.studio_library))
        }
        if(creations.isEmpty()) item {
            PremiumPanel(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(16.dp)) {
                    Eyebrow(stringResource(R.string.local_note))
                    Text(stringResource(R.string.empty_title),Modifier.padding(top=16.dp),fontSize=21.sp,lineHeight=26.sp,fontWeight=FontWeight.SemiBold)
                    Text(stringResource(R.string.empty_body),Modifier.padding(vertical=18.dp),color=Secondary,lineHeight=22.sp)
                    Primary(stringResource(R.string.create_melody),{ model.openNew() },Modifier.fillMaxWidth())
                }
            }
        }
        items(creations.size,key={ creations[it].id }) { index ->
            val item=creations[index]
            val c=remember(item.compositionJson) { runCatching { com.kineticmusic.pendulum.data.CompositionCodec.decode(item.compositionJson) }.getOrNull() }
            PremiumPanel(Modifier.fillMaxWidth()) {
                Row(Modifier.fillMaxWidth().clickable(role=Role.Button) { model.reopen(item) }.padding(18.dp),
                    verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(14.dp)) {
                    Box(Modifier.size(48.dp).clip(RoundedCornerShape(12.dp)).background(Color.Black).border(1.dp,QuietBorder,RoundedCornerShape(12.dp))) {
                        if(c!=null) Preview(c,Modifier.fillMaxSize()) else LineIcon(2,Secondary,Modifier.align(Alignment.Center))
                    }
                    Column(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(6.dp)) {
                        Text(item.title,fontWeight=FontWeight.SemiBold,fontSize=15.sp)
                        Text(DateFormat.getDateTimeInstance(DateFormat.MEDIUM,DateFormat.SHORT).format(Date(item.updatedAt)),color=Secondary,fontSize=11.sp)
                        c?.let { Text(stringResource(R.string.composition_summary,it.balls,it.bpm,it.delta),color=Secondary,fontSize=11.sp) }
                    }
                }
                PanelDivider()
                FlowRow(Modifier.fillMaxWidth().padding(horizontal=12.dp,vertical=8.dp),horizontalArrangement=Arrangement.spacedBy(4.dp)) {
                    FilledTonalButton(onClick={ model.reopen(item) },shape=RoundedCornerShape(14.dp),modifier=Modifier.heightIn(min=48.dp),
                        colors=ButtonDefaults.filledTonalButtonColors(containerColor=Accent.copy(alpha=.16f),contentColor=White)) { Text(stringResource(R.string.open)) }
                    StudioTextButton(onClick={ rename=item },modifier=Modifier.heightIn(min=48.dp)) { Text(stringResource(R.string.rename),color=Secondary) }
                    StudioTextButton(onClick={ delete=item },modifier=Modifier.heightIn(min=48.dp)) { Text(stringResource(R.string.delete_action),color=Danger) }
                }
            }
            if(com.kineticmusic.pendulum.ads.AdOpportunities.nativeAfter(index, creations.size)) NativeAdSlot("CREATIONS_NATIVE")
        }
    }
    rename?.let { item -> NameDialog(item.title,R.string.rename,false,false,{ rename=null }) { name,_ -> model.rename(item,name) { rename=null } } }
    delete?.let { item -> PremiumDialog(onDismissRequest={ delete=null },title={ Text(stringResource(R.string.delete_title)) },
        text={ Text(stringResource(R.string.delete_body,item.title)) },confirmButton={ DialogAction(stringResource(R.string.delete_action),{ model.delete(item); delete=null },primary=true,destructive=true) },
        dismissButton={ DialogAction(stringResource(R.string.cancel),{ delete=null }) }) }
}
@Composable private fun NameDialog(initial: String,title: Int,allowCopy: Boolean,busy: Boolean,dismiss: ()->Unit,save: (String,Boolean)->Unit) {
    var name by rememberSaveable { mutableStateOf(initial) }
    var copy by rememberSaveable { mutableStateOf(false) }
    PremiumDialog(onDismissRequest={ if(!busy) dismiss() },title={ Text(stringResource(title)) },text={ Column {
        OutlinedTextField(value=name,onValueChange={ if(it.length<=80) name=it },label={ Text(stringResource(R.string.name_label)) },singleLine=false,enabled=!busy,modifier=Modifier.fillMaxWidth(),shape=RoundedCornerShape(16.dp))
        Text(stringResource(R.string.name_policy),Modifier.padding(top=12.dp),color=Secondary,fontSize=12.sp)
        if(busy) LinearProgressIndicator(modifier=Modifier.fillMaxWidth().padding(top=12.dp),color=Accent)
        if(allowCopy) Row(Modifier.fillMaxWidth().heightIn(min=48.dp).toggleable(value=copy,enabled=!busy,role=Role.Checkbox,onValueChange={ copy=it }),verticalAlignment=Alignment.CenterVertically) {
            Checkbox(checked=copy,onCheckedChange=null)
            Text(stringResource(R.string.save_copy),Modifier.weight(1f))
        }
    } },confirmButton={ DialogAction(stringResource(R.string.save),{ save(name.trim(),copy) },primary=true,enabled=!busy && name.isNotBlank()) },
        dismissButton={ DialogAction(stringResource(R.string.cancel),dismiss,enabled=!busy) })
}
