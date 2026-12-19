"""Create isolated Face camera/media implementations from inspected first-party pipeline.
Run once during implementation; never rewrites accepted Hand source.
"""
from pathlib import Path
R=Path.cwd(); B=R/'app/src/main/java/com/kineticmusic/pendulum'; F=B/'face'; F.mkdir(exist_ok=True)
s=(B/'hand/HandCameraSession.kt').read_text(encoding='utf-8-sig')
s=s.replace('com.kineticmusic.pendulum.hand','com.kineticmusic.pendulum.face').replace('HandCamera','FaceCamera').replace('CameraSample','FaceCameraSample').replace('HandMusicCamera','FaceMusicCamera').replace('handlandmarker.HandLandmarker','facelandmarker.FaceLandmarker').replace('HandLandmarker','FaceLandmarker').replace('hand_landmarker.task','face_landmarker.task')
a=s.index('data class FaceCameraSample(');b=s.index('/** One inference',a)
s=s[:a]+'''data class FaceCameraSample(val observation: FaceObservation,val width: Int,val height: Int,val inferenceMs: Double,
    val points: List<Pair<Float,Float>> = emptyList(),val cameraTimestampNs: Long=0L,
    val uprightToSensor: Matrix=Matrix(),val frameToResultMs: Double=0.0)
'''+s[b:]
s=s.replace('fun overlayCommands(events: List<MusicCommand>)=overlay.commands(events)','fun overlayCommands(events: List<FaceMusicCommand>)=overlay.commands(events)')
s=s.replace('fun overlayDecision(timeUs: Long,decision: GestureDecision)=overlay.decision(timeUs,decision)','fun overlayMix(mix: FaceMix)=overlay.configure(mix)')
s=s.replace('private val tracks=HandTrackStabilizer()','')
s=s.replace('.setNumHands(2)','.setNumFaces(1).setOutputFaceBlendshapes(true).setOutputFacialTransformationMatrixes(true)')
s=s.replace('setMinHandDetectionConfidence','setMinFaceDetectionConfidence').replace('setMinHandPresenceConfidence','setMinFacePresenceConfidence')
a=s.index('                                val hands=result.landmarks()');b=s.index('                                main.post',a)
s=s[:a]+'''                                val landmarks=result.faceLandmarks().firstOrNull()
                                val scores=result.faceBlendshapes().orElse(emptyList()).firstOrNull()?.associate { it.categoryName() to it.score() } ?: emptyMap()
                                fun score(name: String)=scores[name] ?: 0f
                                val transform=result.facialTransformationMatrixes().orElse(emptyList()).firstOrNull()
                                // Matrix is column-major; subject yaw is independent of front preview mirroring.
                                val yaw=transform?.let { Math.toDegrees(kotlin.math.atan2(it[8].toDouble(),it[10].toDouble())).toFloat() } ?: 0f
                                val observation=FaceObservation(stamp,landmarks!=null,
                                    (score("mouthSmileLeft")+score("mouthSmileRight"))*.5f,score("jawOpen"),
                                    maxOf(score("browInnerUp"),(score("browOuterUpLeft")+score("browOuterUpRight"))*.5f),
                                    score("eyeBlinkLeft"),score("eyeBlinkRight"),yaw)
                                val bitmap=upright
                                val sample=FaceCameraSample(observation,bitmap?.width ?: 1,bitmap?.height ?: 1,latency,
                                    landmarks?.map { it.x() to it.y() } ?: emptyList(),cameraTimestampNs,
                                    Matrix(uprightToSensor),(SystemClock.elapsedRealtimeNanos()-captureArrivalNs)/1e6)
'''+s[b:]
# Keep the sensor image unmirrored and analysis modest; video never waits for inference.
s=s.replace('Size(640,480)','Size(480,360)')
(F/'FaceCameraSession.kt').write_text(s,encoding='utf-8')

# Own namespace, temp paths and library only. No change to Hand media behavior.
s=(B/'hand/HandRecordingMux.kt').read_text(encoding='utf-8-sig')
s=s.replace('com.kineticmusic.pendulum.hand','com.kineticmusic.pendulum.face').replace('import com.kineticmusic.pendulum.music.HandPcmRenderer','import com.kineticmusic.pendulum.music.FaceArrangementRenderer\nimport com.kineticmusic.pendulum.music.FaceTime')
s=s.replace('HandMediaProof','FaceMediaProof').replace('HandRecording','FaceRecording').replace('NoRecordedMusicException','NoFaceMusicException').replace('List<MusicCommand>','List<FaceMusicCommand>').replace('HandTimebase','FaceTime')
s=s.replace('commands: List<FaceMusicCommand>,recordStartUs: Long','commands: List<FaceMusicCommand>,recordStartUs: Long,mix: FaceMix')
s=s.replace('val schedule=FaceTime.recording(commands,recordStartUs,duration)\n            val renderer=HandPcmRenderer(schedule)','val renderer=FaceArrangementRenderer(mix,commands)\n            renderer.skipTo(FaceTime.frame(recordStartUs))')
s=s.replace('FaceTime.timeUs','FaceTime.us').replace('61_000_000','121_000_000').replace('60_000_000)','120_000_000)')
s=s.replace('Movies/Kinetic Music/Hand Music/','Movies/Kinetic Music/Face Music/').replace('Kinetic_Hand_','Kinetic_Face_').replace('hand_result_documents','face_result_documents')
# Preview known original EOF behavior retained; AAC decoded before publication.
(F/'FaceRecordingMux.kt').write_text(s,encoding='utf-8')
print('Created isolated CameraX + Face Landmarker and Face media pipeline')
