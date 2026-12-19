package com.kineticmusic.pendulum.ui

import android.content.ActivityNotFoundException
import android.content.Intent
import androidx.activity.compose.BackHandler
import androidx.appcompat.app.AppCompatDelegate
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.draw.clip
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.*
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.kineticmusic.pendulum.R

@OptIn(ExperimentalMaterial3Api::class)
@Composable internal fun SettingsScreen(model: PendulumViewModel,back: ()->Unit,select: (String)->Unit,replay: ()->Unit) {
    LocalConfiguration.current // Also refresh summaries after framework per-app language changes.
    val context=LocalContext.current
    val state by model.state.collectAsStateWithLifecycle()
    var page by rememberSaveable { mutableStateOf("") }
    var picking by rememberSaveable { mutableStateOf(false) }
    var shareFailed by remember { mutableStateOf(false) }
    var rateFailed by remember { mutableStateOf(false) }
    val privacy=(context.applicationContext as com.kineticmusic.pendulum.PendulumApplication).privacy
    SideEffect { privacy.settingsSafe(!picking) }
    DisposableEffect(privacy) { onDispose { privacy.settingsSafe(true) } }
    BackHandler(enabled=page.isNotEmpty()) { page="" }
    val current=AppCompatDelegate.getApplicationLocales().toLanguageTags()
    val languages=listOf("" to R.string.system_default,"en" to R.string.language_en,"de-DE" to R.string.language_de,
        "fr-FR" to R.string.language_fr,"es-ES" to R.string.language_es,"ja-JP" to R.string.language_ja,
        "ko-KR" to R.string.language_ko,"pt-BR" to R.string.language_pt,"zh-Hant" to R.string.language_zh)
    val pageTitle=when(page) { "audio" -> R.string.audio_preferences;"privacy" -> R.string.privacy_data
        "terms" -> R.string.terms_service;"licenses" -> R.string.open_source_licenses;"about" -> R.string.about_app;else -> R.string.settings }
    Column(Modifier.fillMaxSize()) {
        Header(stringResource(pageTitle),{ if(page.isNotEmpty()) page="" else back() })
        val scroll=rememberScrollState()
        key(page) {
            Column(Modifier.fillMaxWidth().weight(1f).verticalScroll(if(page.isEmpty()) scroll else rememberScrollState())
                .padding(horizontal=22.dp).padding(bottom=32.dp)) {
                if(page.isEmpty()) {
                    ArtHeader(stringResource(R.string.make_it_yours),stringResource(R.string.settings_intro),R.drawable.bg_settings_premium,stringResource(R.string.personalize))
                    GroupLabel(R.string.preferences_section)
                    PremiumPanel {
                        SettingsRow(stringResource(R.string.language),stringResource(languages.firstOrNull { it.first.equals(current,true) }?.second ?: R.string.system_default),3) { picking=true }
                        PanelDivider()
                        SettingsRow(stringResource(R.string.replay_onboarding),icon=4,action=replay)
                    }
                    GroupLabel(R.string.audio_section)
                    PremiumPanel {
                        SettingsRow(stringResource(R.string.audio_preferences),stringResource(R.string.audio_preferences_summary),5) { page="audio" }
                    }
                    GroupLabel(R.string.support_community)
                    val shareTitle=stringResource(R.string.share_friends)
                    val shareText=stringResource(R.string.share_app_text)
                    PremiumPanel {
                        SettingsRow(stringResource(R.string.share_friends),icon=6) {
                            try { context.startActivity(Intent.createChooser(Intent(Intent.ACTION_SEND).apply {
                                type="text/plain";putExtra(Intent.EXTRA_TEXT,shareText)
                            },shareTitle)) } catch (_: ActivityNotFoundException) { shareFailed=true }
                        }
                        PanelDivider()
                        SettingsRow(stringResource(R.string.rate_app),
                            subtitle=if(com.kineticmusic.pendulum.BuildConfig.ADMOB_DEMO_ONLY) stringResource(R.string.rate_after_publish) else null,
                            icon=7,enabled=!com.kineticmusic.pendulum.BuildConfig.ADMOB_DEMO_ONLY) {
                            rateFailed = !openAppRating(context)
                        }
                    }
                    if(shareFailed) Text(stringResource(R.string.share_unavailable),color=Danger,modifier=Modifier.padding(top=12.dp))
                    if(rateFailed) Text(stringResource(R.string.rate_unavailable),color=Danger,modifier=Modifier.padding(top=12.dp))
                    GroupLabel(R.string.legal_information)
                    PremiumPanel {
                        SettingsRow(stringResource(R.string.privacy_data),icon=2) { page="privacy" };PanelDivider()
                        SettingsRow(stringResource(R.string.open_source_licenses),icon=2) { page="licenses" };PanelDivider()
                        SettingsRow(stringResource(R.string.about_app),icon=8) { page="about" }
                    }
                    Text(stringResource(R.string.offline_note),Modifier.padding(top=24.dp),color=Secondary,fontSize=12.sp,lineHeight=18.sp)
                } else {
                    Spacer(Modifier.height(20.dp))
                    when(page) {
                        "privacy" -> PrivacySettingsContent()
                        "audio" -> {
                            Eyebrow(stringResource(R.string.audio_section))
                            Text(stringResource(R.string.audio_preferences_summary),Modifier.padding(vertical=18.dp),color=Secondary)
                            PremiumPanel(Modifier.fillMaxWidth()) {
                                Column(Modifier.padding(20.dp)) {
                                    if(state.returnRoute=="composer") {
                                        Text(stringResource(R.string.current_melody),fontWeight=FontWeight.SemiBold)
                                        Spacer(Modifier.height(20.dp))
                                        IntControl(R.string.master_volume,state.composition.masterVolume,0,100,onCommit=model::commitEdit) {
                                            model.preview(model.state.value.composition.copy(masterVolume=it))
                                        }
                                        Text(stringResource(R.string.edit_policy),color=Secondary,fontSize=12.sp)
                                    } else Text(stringResource(R.string.audio_open_melody),color=Secondary,lineHeight=22.sp)
                                }
                            }
                        }
                        "about" -> {
                            ArtHeader(stringResource(R.string.app_name),stringResource(R.string.offline_note),R.drawable.bg_settings_premium,stringResource(R.string.about_app))
                            @Suppress("DEPRECATION")
                            val version=remember { context.packageManager.getPackageInfo(context.packageName,0).versionName?.substringBefore('-') ?: "" }
                            PremiumPanel(Modifier.fillMaxWidth()) {
                                Text(stringResource(R.string.app_version,version),Modifier.padding(20.dp),fontWeight=FontWeight.Medium)
                                PanelDivider()
                                Text(stringResource(R.string.alpha_info),Modifier.padding(20.dp),color=Secondary,lineHeight=22.sp)
                                PanelDivider()
                                Text(stringResource(R.string.developer_name)+"\n"+stringResource(R.string.developer_email),Modifier.padding(20.dp),color=Secondary,lineHeight=22.sp)
                            }
                        }
                        else -> {
                            val file="open_source_notices.txt"
                            val body=remember(file) { context.assets.open("information/$file").bufferedReader().use { it.readText() } }
                            PremiumPanel(Modifier.fillMaxWidth()) {
                                SelectionContainerCompat(body)
                            }
                        }
                    }
                }
            }
        }
    }
    if(picking) ModalBottomSheet(onDismissRequest={ picking=false },containerColor=ControlInk,contentColor=White,
        tonalElevation=0.dp,sheetState=rememberModalBottomSheetState(skipPartiallyExpanded=true)) {
        Column(Modifier.fillMaxWidth().heightIn(max=(LocalConfiguration.current.screenHeightDp*.75f).dp)
            .verticalScroll(rememberScrollState()).padding(horizontal=22.dp).padding(bottom=28.dp)) {
            Text(stringResource(R.string.language),fontSize=24.sp,fontWeight=FontWeight.Bold)
            Text(stringResource(R.string.translation_notice),Modifier.padding(vertical=16.dp),color=Secondary,fontSize=13.sp)
            languages.forEach { (tag,label) ->
                val active=current.equals(tag,true)
                Row(Modifier.fillMaxWidth().padding(bottom=8.dp).clip(RoundedCornerShape(12.dp))
                    .background(if(active) Accent.copy(alpha=.13f) else androidx.compose.ui.graphics.Color.Black)
                    .border(1.dp,if(active) Accent else QuietBorder,RoundedCornerShape(12.dp))
                    .selectable(selected=active,role=Role.RadioButton,onClick={ picking=false;select(tag) })
                    .heightIn(min=56.dp).padding(horizontal=14.dp,vertical=8.dp),verticalAlignment=Alignment.CenterVertically) {
                    RadioButton(selected=active,onClick=null)
                    Text(stringResource(label),Modifier.weight(1f).padding(start=12.dp))
                    if(active) Text("\u2713",color=Secondary)
                }
            }
        }
    }
}

@Composable private fun SelectionContainerCompat(body: String) {
    androidx.compose.foundation.text.selection.SelectionContainer {
        Text(body,Modifier.padding(20.dp),fontSize=14.sp,lineHeight=23.sp,color=Secondary)
    }
}
