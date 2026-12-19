from pathlib import Path
B=Path('app/src/main/java/com/kineticmusic/pendulum/ui')
s=(B/'HandMusicScreen.kt').read_text(encoding='utf-8-sig')
imports=s[:s.index('@OptIn(ExperimentalMaterial3Api::class)')]
imports=imports.replace('com.kineticmusic.pendulum.hand.*','com.kineticmusic.pendulum.face.*')
body=s[s.index('@OptIn(ExperimentalMaterial3Api::class)',s.index('@Composable private fun HandExportHero')):]
body=body.replace('private fun HandRecordingsSheet','internal fun FaceRecordingsSheet').replace('HandRecording','FaceRecording').replace('private fun RecordingResult','private fun FaceRecordingResult')
body=body.replace('R.string.hand_gallery_open','R.string.face_my_recordings').replace('R.string.hand_record_notice','R.string.face_privacy').replace('StudioIcon("hand_camera",Accent','StudioIcon("face_camera",FaceLight').replace('Text("â‹®"','Text("⋮"')
body+='''
@Composable internal fun FaceRecordingPreview(entry: FaceRecording,dismiss: ()->Unit,error: ()->Unit) {
    androidx.compose.ui.window.Dialog(onDismissRequest=dismiss) {
        PremiumPanel(Modifier.fillMaxWidth().verticalScroll(rememberScrollState())) {
            FaceRecordingResult(entry,true,error)
            StudioTextButton(onClick=dismiss) { Text(stringResource(R.string.dismiss)) }
        }
    }
}
'''
(B/'FaceRecordingLibrary.kt').write_text(imports+body,encoding='utf-8')
p=B/'PendulumApp.kt';s=p.read_text(encoding='utf-8-sig')
s=s.replace('"hand" -> HandMusicScreen(model) { model.navigate("home") }','"hand" -> HandMusicScreen(model) { model.navigate("home") }\n                    "face" -> FaceMusicScreen(model) { model.navigate("home") }')
s=s.replace('R.string.home_face_camera_body,Modifier.weight(1f).fillMaxHeight())','R.string.home_face_camera_body,Modifier.weight(1f).fillMaxHeight()) { navigate("face") }')
# The existing Hand label is specific to triads; the Face route has its own truthful title.
s=s.replace('Text(stringResource(if(action==null) R.string.home_planned else R.string.hand_chord_first)', 'Text(stringResource(if(action==null) R.string.home_planned else if(image=="face_camera") R.string.face_expression_dj else R.string.hand_chord_first)') if 'image: String' in s else s
p.write_text(s,encoding='utf-8')
p=Path('app/build.gradle.kts');s=p.read_text();s=s.replace('versionCode = 1','versionCode = 2').replace('0.1.0-06R3','0.1.0-07');p.write_text(s,encoding='utf-8')
