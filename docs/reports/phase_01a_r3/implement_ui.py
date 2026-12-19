"""One-time bounded R3 source transformation; retained for review, not a runtime dependency."""
from pathlib import Path
p=Path('app/src/main/java/com/kineticmusic/pendulum/ui/PendulumApp.kt')
s=p.read_text(encoding='utf-8')
start=s.index('private val Magenta=');end=s.index('private val scheme=')
s=s[:start]+s[end:]
s=s.replace('    var exitAfterSave by remember { mutableStateOf(false) }','    var exitAfterSave by remember { mutableStateOf(false) }\n    var expanded by rememberSaveable { mutableStateOf(false) }')
s=s.replace('"composer" -> if(state.dirty) leaving=true else model.leaveEditor()','"composer" -> if(expanded) expanded=false else if(state.dirty) leaving=true else model.leaveEditor()')
start=s.index('                NavigationBar(containerColor=');end=s.index('\n            }\n        })',start)
s=s[:start]+'                PremiumNavigation(state.route,model::navigate)'+s[end:]
s=s.replace('"composer" -> Composer(model,state,goBack,{ saving=true },{ model.navigate("settings") })','"composer" -> Composer(model,state,expanded,{ expanded=!expanded },goBack,{ saving=true },{ model.navigate("settings") })')
s=s.replace('"settings" -> Settings(goBack,onLanguage,model::replayOnboarding)','"settings" -> SettingsScreen(model,goBack,onLanguage,model::replayOnboarding)')
s=s.replace('if(state.route in listOf("home","templates","creations"))','if(state.route in listOf("home","templates","creations"))')
start=s.index('@Composable private fun Glyph(');end=s.index('@Composable private fun CogButton',start)
s=s[:start]+s[end:]
s=s.replace('@Composable private fun Primary(', '@Composable internal fun Primary(')
s=s.replace('RoundedCornerShape(20.dp)).background(Brush.horizontalGradient(listOf(Magenta,Violet)))','RoundedCornerShape(18.dp)).background(Brush.horizontalGradient(listOf(Magenta,Color(0xFFAF47FF))))')
s=s.replace('Text(text,color=Color.Black,fontWeight=FontWeight.Bold)','Text(text,color=Color.Black,fontWeight=FontWeight.Bold,textAlign=androidx.compose.ui.text.style.TextAlign.Center)')
start=s.index('        Box(Modifier.fillMaxWidth().heightIn(min=248.dp))');end=s.index('\n        Primary(stringResource(R.string.create_melody)',start)
s=s[:start]+'''        PremiumPanel(Modifier.fillMaxWidth().padding(top=20.dp,bottom=16.dp)) {
            Box(Modifier.fillMaxWidth().heightIn(min=250.dp)) {
                Image(painterResource(R.drawable.r3_home_hero),null,Modifier.matchParentSize(),contentScale=ContentScale.Crop)
                Column(Modifier.fillMaxWidth(.83f).padding(20.dp)) {
                    Eyebrow(stringResource(R.string.motion_sound_light))
                    Text(stringResource(R.string.home_heading),Modifier.padding(top=14.dp),fontSize=32.sp,lineHeight=38.sp,fontWeight=FontWeight.Bold)
                    Text(stringResource(R.string.home_hero_note),Modifier.padding(top=14.dp).fillMaxWidth(.7f),color=Secondary,fontSize=13.sp,lineHeight=19.sp)
                }
            }
        }'''+s[end:]
start=s.index('@Composable private fun HomeCard');end=s.index('\n@Composable private fun Onboarding',start)
s=s[:start]+'''@Composable private fun HomeCard(image: Int,title: Int,body: Int,modifier: Modifier,action: ()->Unit) {
    PremiumPanel(modifier.clip(PanelShape).clickable(role=Role.Button,onClick=action)) {
        Image(painterResource(image),null,Modifier.fillMaxWidth().aspectRatio(1.5f),contentScale=ContentScale.Fit)
        Column(Modifier.padding(horizontal=14.dp).padding(bottom=16.dp)) {
            Text(stringResource(title),fontWeight=FontWeight.SemiBold,fontSize=15.sp)
            Text(stringResource(body),Modifier.padding(top=6.dp),color=Secondary,fontSize=12.sp,lineHeight=17.sp)
            Text("\\u2197",Modifier.padding(top=12.dp),color=Cyan,fontSize=20.sp)
        }
    }
}
'''+s[end:]
s=s.replace('@Composable private fun Header(', '@Composable internal fun Header(')
s=s.replace('@Composable private fun Composer(model: PendulumViewModel,s: EditorState,back:', '@Composable private fun Composer(model: PendulumViewModel,s: EditorState,expanded: Boolean,toggleExpanded: ()->Unit,back:')
s=s.replace('''        Header(s.title.ifBlank { stringResource(R.string.untitled) },back) {
            TextButton(onClick=save) { Text(stringResource(R.string.save)) }; CogButton(settings)
        }
        Text(stringResource(R.string.composition_summary,s.composition.balls,s.composition.bpm,s.composition.delta),Modifier.padding(horizontal=18.dp),color=Secondary,fontSize=12.sp)
        if(s.dirty) Text(stringResource(R.string.unsaved),Modifier.padding(horizontal=18.dp),color=Magenta,fontSize=11.sp)''','''        Header(s.title.ifBlank { stringResource(R.string.untitled) },back) {
            FilledTonalButton(onClick=save,shape=RoundedCornerShape(14.dp),contentPadding=PaddingValues(horizontal=14.dp),
                colors=ButtonDefaults.filledTonalButtonColors(containerColor=Magenta.copy(alpha=.17f),contentColor=White)) {
                Text(stringResource(R.string.save),fontWeight=FontWeight.SemiBold)
            }
            if(!expanded) CogButton(settings)
        }
        Row(Modifier.fillMaxWidth().padding(start=18.dp,end=8.dp),verticalAlignment=Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Eyebrow(stringResource(if(expanded) R.string.expanded_player else R.string.composer))
                Text(stringResource(R.string.composition_summary,s.composition.balls,s.composition.bpm,s.composition.delta),Modifier.padding(top=6.dp),color=Secondary,fontSize=12.sp)
                if(s.dirty) Text(stringResource(R.string.unsaved),Modifier.padding(top=4.dp),color=Magenta,fontSize=11.sp)
            }
            TextButton(onClick=toggleExpanded) {
                Text(stringResource(if(expanded) R.string.show_controls else R.string.expand_canvas),fontSize=12.sp)
            }
        }''')
start=s.index('        Row(Modifier.fillMaxWidth().padding(horizontal=20.dp),horizontalArrangement=Arrangement.spacedBy(12.dp)',s.index('@Composable private fun Composer'))
end=s.index('            listOf(R.string.simple',start)
s=s[:start]+'''        PremiumPanel(Modifier.fillMaxWidth().padding(horizontal=12.dp).padding(bottom=8.dp)) {
        Row(Modifier.fillMaxWidth().padding(12.dp),horizontalArrangement=Arrangement.spacedBy(10.dp),verticalAlignment=Alignment.CenterVertically) {
            Primary(stringResource(if(audio.playing) R.string.pause else if(model.engine.positionNanos()>0) R.string.resume else R.string.play),
                { if(audio.playing) model.engine.pause() else model.engine.play() },Modifier.weight(1f))
            SecondaryAction(stringResource(R.string.reset)) { model.engine.reset() }
        }
        if(!expanded) {
        Row(Modifier.fillMaxWidth().padding(horizontal=12.dp).padding(bottom=8.dp)
            .clip(RoundedCornerShape(16.dp)).background(Color.Black).padding(4.dp)) {
'''+s[end:]
s=s.replace('Text(stringResource(label),color=if(s.tab==i) White else Secondary,fontWeight=FontWeight.SemiBold,fontSize=13.sp)','''Column(horizontalAlignment=Alignment.CenterHorizontally) {
                        Text(stringResource(label),color=if(s.tab==i) White else Secondary,fontWeight=FontWeight.SemiBold,fontSize=13.sp)
                        Spacer(Modifier.height(6.dp))
                        Box(Modifier.width(18.dp).height(2.dp).background(if(s.tab==i) Cyan else Color.Transparent,RoundedCornerShape(2.dp)))
                    }''')
s=s.replace('            .background(Color.Black).verticalScroll(rememberScrollState()).padding(horizontal=20.dp,vertical=4.dp)) {','            .verticalScroll(rememberScrollState()).padding(horizontal=18.dp,vertical=8.dp)) {')
end=s.index('\n@OptIn(ExperimentalMaterial3Api::class)\n@Composable private fun IntControl')
s=s[:end].rstrip().removesuffix('    }\n}')+'        } // Collapsible controls\n        } // Unified transport panel\n    }\n}\n'+s[end:]
s=s.replace('@Composable private fun IntControl','@Composable internal fun IntControl')
# Replace dialog layout without changing its save/dismiss semantics.
start=s.index('@Composable private fun PremiumDialog');end=s.index('\n@Composable private fun Preview',start)
s=s[:start]+'''@Composable private fun PremiumDialog(onDismissRequest: ()->Unit,title: (@Composable ()->Unit)?=null,
    text: (@Composable ()->Unit)?=null,confirmButton: @Composable ()->Unit,dismissButton: (@Composable ()->Unit)?=null) {
    Dialog(onDismissRequest=onDismissRequest) {
        Column(Modifier.fillMaxWidth().clip(RoundedCornerShape(28.dp)).background(ControlInk)
            .border(1.dp,Brush.linearGradient(listOf(Violet.copy(alpha=.7f),QuietBorder)),RoundedCornerShape(28.dp))
            .heightIn(max=(LocalConfiguration.current.screenHeightDp*.85f).dp).verticalScroll(rememberScrollState()).padding(24.dp)) {
            Eyebrow(stringResource(R.string.brand_top))
            Spacer(Modifier.height(20.dp))
            title?.let { ProvideTextStyle(MaterialTheme.typography.headlineSmall.copy(fontWeight=FontWeight.SemiBold)) { it() }; Spacer(Modifier.height(14.dp)) }
            ProvideTextStyle(MaterialTheme.typography.bodyMedium.copy(color=Secondary,lineHeight=22.sp)) { text?.invoke() }
            HorizontalDivider(Modifier.padding(vertical=20.dp),color=QuietBorder)
            Column(Modifier.fillMaxWidth(),verticalArrangement=Arrangement.spacedBy(8.dp)) { confirmButton(); dismissButton?.invoke() }
        }
    }
}
'''+s[end:]
start=s.index('@Composable private fun Templates');end=s.index('@Composable private fun NameDialog',start)
s=s[:start]+'''@Composable private fun Templates(open: (Composition,String)->Unit) {
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(horizontal=22.dp).padding(bottom=16.dp)) {
        ArtHeader(stringResource(R.string.templates),stringResource(R.string.bundled_note),R.drawable.r3_settings_atmosphere,stringResource(R.string.start_something))
        templates.forEachIndexed { index,t ->
            val title=stringResource(t.name)
            PremiumPanel(Modifier.fillMaxWidth().padding(bottom=16.dp).clip(PanelShape).clickable(role=Role.Button) { open(t.composition,title) }) {
                Box(Modifier.fillMaxWidth().height(130.dp).background(Color.Black)) {
                    Preview(t.composition,Modifier.fillMaxSize())
                    Text(NumberFormat.getIntegerInstance().format(index+1).padStart(2,'0'),Modifier.align(Alignment.TopStart).padding(16.dp),color=Secondary,fontSize=11.sp)
                    Text("\\u2197",Modifier.align(Alignment.BottomEnd).padding(16.dp),color=Cyan,fontSize=22.sp)
                }
                Column(Modifier.padding(18.dp)) {
                    Text(title,fontWeight=FontWeight.SemiBold,fontSize=19.sp)
                    Text(stringResource(t.description),Modifier.padding(top=8.dp),color=Secondary,fontSize=13.sp,lineHeight=19.sp)
                    Text(stringResource(R.string.composition_summary,t.composition.balls,t.composition.bpm,t.composition.delta),Modifier.padding(top=14.dp),color=Cyan,fontSize=12.sp)
                }
            }
        }
    }
}
@Composable private fun Creations(model: PendulumViewModel) {
    val creations by model.creations.collectAsStateWithLifecycle()
    var rename by remember { mutableStateOf<SavedCreation?>(null) }
    var delete by remember { mutableStateOf<SavedCreation?>(null) }
    androidx.compose.foundation.lazy.LazyColumn(Modifier.fillMaxSize().padding(horizontal=22.dp),
        contentPadding=PaddingValues(bottom=20.dp),verticalArrangement=Arrangement.spacedBy(16.dp)) {
        item {
            ArtHeader(stringResource(R.string.creations),pluralStringResource(R.plurals.creation_count,creations.size,creations.size),R.drawable.r3_library_atmosphere,stringResource(R.string.your_collection))
        }
        if(creations.isEmpty()) item {
            PremiumPanel(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(22.dp)) {
                    Eyebrow(stringResource(R.string.local_note))
                    Text(stringResource(R.string.empty_title),Modifier.padding(top=16.dp),fontSize=24.sp,lineHeight=30.sp,fontWeight=FontWeight.SemiBold)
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
                    Box(Modifier.size(70.dp).clip(RoundedCornerShape(18.dp)).background(Color.Black).border(1.dp,QuietBorder,RoundedCornerShape(18.dp))) {
                        if(c!=null) Preview(c,Modifier.fillMaxSize()) else LineIcon(2,Secondary,Modifier.align(Alignment.Center))
                    }
                    Column(Modifier.weight(1f),verticalArrangement=Arrangement.spacedBy(6.dp)) {
                        Text(item.title,fontWeight=FontWeight.SemiBold,fontSize=18.sp)
                        Text(DateFormat.getDateTimeInstance(DateFormat.MEDIUM,DateFormat.SHORT).format(Date(item.updatedAt)),color=Secondary,fontSize=11.sp)
                        c?.let { Text(stringResource(R.string.composition_summary,it.balls,it.bpm,it.delta),color=Cyan,fontSize=11.sp) }
                    }
                }
                PanelDivider()
                FlowRow(Modifier.fillMaxWidth().padding(horizontal=12.dp,vertical=8.dp),horizontalArrangement=Arrangement.spacedBy(4.dp)) {
                    FilledTonalButton(onClick={ model.reopen(item) },shape=RoundedCornerShape(14.dp),modifier=Modifier.heightIn(min=48.dp),
                        colors=ButtonDefaults.filledTonalButtonColors(containerColor=Magenta.copy(alpha=.16f),contentColor=White)) { Text(stringResource(R.string.open)) }
                    TextButton(onClick={ rename=item },modifier=Modifier.heightIn(min=48.dp)) { Text(stringResource(R.string.rename),color=Secondary) }
                    TextButton(onClick={ delete=item },modifier=Modifier.heightIn(min=48.dp)) { Text(stringResource(R.string.delete_action),color=Danger) }
                }
            }
        }
    }
    rename?.let { item -> NameDialog(item.title,R.string.rename,false,false,{ rename=null }) { name,_ -> model.rename(item,name) { rename=null } } }
    delete?.let { item -> PremiumDialog(onDismissRequest={ delete=null },title={ Text(stringResource(R.string.delete_title)) },
        text={ Text(stringResource(R.string.delete_body,item.title)) },confirmButton={ DialogAction(stringResource(R.string.delete_action),{ model.delete(item); delete=null },primary=true,destructive=true) },
        dismissButton={ DialogAction(stringResource(R.string.cancel),{ delete=null }) }) }
}
'''+s[end:]
start=s.index('@Composable private fun Settings(')
s=s[:start] # Settings is now a dedicated component.
s=s.replace('confirmButton={ TextButton(onClick={ leaving=false; exitAfterSave=true; saving=true }) { Text(stringResource(R.string.save)) } }','confirmButton={ DialogAction(stringResource(R.string.save),{ leaving=false; exitAfterSave=true; saving=true },primary=true) }')
s=s.replace('TextButton(onClick={ leaving=false; model.leaveEditor() }) { Text(stringResource(R.string.discard)) }','DialogAction(stringResource(R.string.discard),{ leaving=false; model.leaveEditor() })')
s=s.replace('TextButton(onClick={ leaving=false }) { Text(stringResource(R.string.keep_editing)) }','DialogAction(stringResource(R.string.keep_editing),{ leaving=false })')
s=s.replace('confirmButton={ TextButton(onClick={ save(name.trim(),copy) },enabled=!busy && name.isNotBlank()) { Text(stringResource(R.string.save)) } },','confirmButton={ DialogAction(stringResource(R.string.save),{ save(name.trim(),copy) },primary=true,enabled=!busy && name.isNotBlank()) },')
s=s.replace('dismissButton={ TextButton(onClick=dismiss,enabled=!busy) { Text(stringResource(R.string.cancel)) } })','dismissButton={ DialogAction(stringResource(R.string.cancel),dismiss,enabled=!busy) })')
s=s.replace('label={ Text(stringResource(R.string.name_label)) },singleLine=false,enabled=!busy)','label={ Text(stringResource(R.string.name_label)) },singleLine=false,enabled=!busy,modifier=Modifier.fillMaxWidth(),shape=RoundedCornerShape(16.dp))')
p.write_text(s,encoding='utf-8')
q=Path('app/src/main/java/com/kineticmusic/pendulum/ui/SettingsScreen.kt')
t=q.read_text(encoding='utf-8').replace('import androidx.compose.ui.Alignment','import androidx.compose.ui.draw.clip\nimport androidx.compose.ui.Alignment');q.write_text(t,encoding='utf-8')
q=Path('app/build.gradle.kts');q.write_text(q.read_text().replace('0.1.0-01A-R2','0.1.0-01A-R3'),encoding='utf-8')
print('Bounded R3 Compose transformation complete')
