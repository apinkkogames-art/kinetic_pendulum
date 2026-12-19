"""Bounded R3 edits, with exact markers; does not replace approved screens wholesale."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
ui=ROOT/'app/src/main/java/com/kineticmusic/pendulum/ui'
path=ui/'PendulumViewModel.kt';text=path.read_text(encoding='utf-8')
a=text.index('data class Template(');b=text.index('class PendulumViewModel',a)
text=text[:a]+text[b:];path.write_text(text,encoding='utf-8')
path=ui/'PendulumApp.kt';text=path.read_text(encoding='utf-8')
a=text.index('                    val programs=listOf(Timbre.PIANO');b=text.index('                    IntControl(R.string.master_volume',a)
text=text[:a]+'                    InstrumentControl(c,model::edit,model.engine::audition)\n'+text[b:]
text=text.replace('                    Text(stringResource(R.string.luminous_pattern),fontWeight=FontWeight.SemiBold)',
'''                    AnimationControl(c,model::edit)
                    PaletteControl(c,model::edit)
                    Text(stringResource(R.string.r3r1_visual_note),color=Secondary,fontSize=11.sp)''')
a=text.index('@Composable private fun Preview(');b=text.index('@Composable private fun Creations(',a)
text=text[:a]+'''@Composable private fun Preview(c: Composition,modifier: Modifier=Modifier) { KineticPreview(c,modifier) }
@Composable private fun Templates(open: (Composition,String)->Unit) {
    var category by rememberSaveable { mutableStateOf("all") }
    val filtered=TemplateCatalog.entries.withIndex().filter { category=="all" || it.value.category==category }
    androidx.compose.foundation.lazy.LazyColumn(Modifier.fillMaxSize().padding(horizontal=22.dp),
        contentPadding=PaddingValues(bottom=16.dp),verticalArrangement=Arrangement.spacedBy(16.dp)) {
        item {
            ArtHeader(stringResource(R.string.templates),stringResource(R.string.bundled_note),R.drawable.r3_settings_atmosphere,stringResource(R.string.start_something))
            Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                listOf("all","relax","groove","hypnotic","classic").forEach { id ->
                    FilterChip(selected=category==id,onClick={ category=id },label={ Text(stringResource(if(id=="all") R.string.r3r1_all else categoryName(id))) })
                }
            }
        }
        items(filtered.size,key={ filtered[it].value.id }) { row ->
            val index=filtered[row].index;val t=filtered[row].value
            val title=stringResource(presetNames[index])
            PremiumPanel(Modifier.fillMaxWidth().clip(PanelShape).clickable(role=Role.Button) { open(t.composition,title) }) {
                Box(Modifier.fillMaxWidth().height(150.dp).background(Color.Black)) {
                    Preview(t.composition,Modifier.fillMaxSize())
                    Text(NumberFormat.getIntegerInstance().format(index+1).padStart(2,'0'),Modifier.align(Alignment.TopStart).padding(16.dp),color=Secondary,fontSize=11.sp)
                    Text("\\u2197",Modifier.align(Alignment.BottomEnd).padding(16.dp),color=Cyan,fontSize=22.sp)
                }
                Column(Modifier.padding(18.dp)) {
                    Text(title,fontWeight=FontWeight.SemiBold,fontSize=19.sp)
                    Text(stringResource(presetDescriptions[index]),Modifier.padding(top=8.dp),color=Secondary,fontSize=13.sp,lineHeight=19.sp)
                    Text(stringResource(categoryName(t.category))+" · "+stringResource(patternName(AnimationPattern.resolve(t.composition.pattern))),Modifier.padding(top=10.dp),color=Magenta,fontSize=12.sp)
                    Text(stringResource(R.string.composition_summary,t.composition.balls,t.composition.bpm,t.composition.delta),Modifier.padding(top=8.dp),color=Cyan,fontSize=12.sp)
                }
            }
        }
    }
}
''' +text[b:]
path.write_text(text,encoding='utf-8')
build=ROOT/'app/build.gradle.kts';text=build.read_text();assert '0.1.0-01A-R3' in text
build.write_text(text.replace('0.1.0-01A-R3','0.1.0-01A-R3R1'))
print('Integrated selectors, shared previews and 19 presets; retained approved Home/Settings/dialogs')
