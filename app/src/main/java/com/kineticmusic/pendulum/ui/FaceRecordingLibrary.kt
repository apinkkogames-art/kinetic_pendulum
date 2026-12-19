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
import com.kineticmusic.pendulum.face.*
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import kotlin.math.min

@OptIn(ExperimentalMaterial3Api::class)
@Composable internal fun FaceRecordingsSheet(entries: List<FaceRecording>,dismiss: ()->Unit,
    play: (FaceRecording)->Unit,remove: (FaceRecording)->Unit,error: ()->Unit) {
    val context=LocalContext.current
    val actionsLabel=stringResource(R.string.hand_gallery_actions)
    ModalBottomSheet(onDismissRequest=dismiss,containerColor=Ink,contentColor=White,
        sheetState=rememberModalBottomSheetState(skipPartiallyExpanded=true)) {
        Column(Modifier.fillMaxWidth().fillMaxHeight(.88f).padding(horizontal=16.dp)) {
            Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically) {
                Text(stringResource(R.string.face_my_recordings),Modifier.weight(1f),fontSize=20.sp,fontWeight=FontWeight.SemiBold)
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
                                else StudioIcon("face_camera",FaceLight,Modifier.size(28.dp))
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
                    if (com.kineticmusic.pendulum.ads.AdOpportunities.nativeAfter(entries.indexOf(entry), entries.size)) NativeAdSlot("FACE_RECORDINGS_NATIVE")
                }
            }
        }
    }
}

@Composable private fun FaceRecordingResult(entry: FaceRecording,autoPlay: Boolean=false,error: ()->Unit) {
    val context=LocalContext.current;val scope=rememberCoroutineScope();var playing by remember(entry.uri) { mutableStateOf(autoPlay) }
    val save=rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("video/mp4")) { target -> if(target!=null) scope.launch {
        try { withContext(Dispatchers.IO) { checkNotNull(context.contentResolver.openInputStream(entry.uri)).use { input ->
            checkNotNull(context.contentResolver.openOutputStream(target)).use { input.copyTo(it) }
        } } } catch(failure: Exception) {
            withContext(kotlinx.coroutines.NonCancellable+Dispatchers.IO) { runCatching { FaceRecordingStore(context).deleteCreatedUri(target) } }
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
        Text(stringResource(R.string.face_privacy),color=Secondary,fontSize=11.sp,lineHeight=17.sp)
    }
}

@Composable internal fun FaceRecordingPreview(entry: FaceRecording,dismiss: ()->Unit,error: ()->Unit) {
    androidx.compose.ui.window.Dialog(onDismissRequest=dismiss) {
        PremiumPanel(Modifier.fillMaxWidth().verticalScroll(rememberScrollState())) {
            FaceRecordingResult(entry,true,error)
            StudioTextButton(onClick=dismiss) { Text(stringResource(R.string.dismiss)) }
        }
    }
}
