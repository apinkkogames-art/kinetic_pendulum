# PHASE 06-R3 — executed validation and honest gates

Primary device: POCO 24069PC21G, df286ab3, Android 16/API 36, qcom SM8635/pineapple. Named POCO_F5_PRO API 36 emulator was available only at early preflight; no emulator was started or used to substitute physical acceptance after the owner's physical-device directive. Git: NO_GIT_REPO. Existing JDK 17.0.20, Gradle 8.14.3, AGP 8.13.2, Kotlin 2.3.21 and pinned CameraX/MediaPipe/Compose dependencies remain.

## Host execution

Clean validation:

```powershell
.\gradlew.bat :music:clean :app:clean :music:test :app:assembleDebug :app:assembleDebugAndroidTest :app:testDebugUnitTest :app:lintDebug '-Pkotlin.incremental=false' --no-build-cache --console=plain
```

The clean run executed all **115 JVM tests, 0 failures, 0 errors, 0 skipped**, and assembled both APKs. It caught one SuspiciousIndentation lint error in the modified live panel; that was fixed and lint rerun. Latest build `build_final_preserve_backing_presets.log` succeeds; lint **0 errors, 88 warnings**, unsuppressed. App unit task is NO-SOURCE. Initial incremental compiler-cache errors were retained; sequential clean rebuild removed only generated app/music build folders. One earlier command omitted PowerShell quoting around the dotted Gradle property and failed before tasks ran; its corrected command is above.

JVM coverage: 23 intentional-strum/owner-fist tests, eight accompaniment tests, original classifier/track/ledger tests, all legacy catalog/synth/layer/score/song/WAV/video-clock/visual-frame-pacing tests. Synthetic paths cover static counts, changes, down/up/re-arm, repeated holds, entry/loss, stale/future/session input, mirror/rotation, anatomy roles, jitter, touch, open-palm STOP and one-shot closure. Accompaniment checks exact triad pitch/register combinations, all 20 backing programs, three distinct patterns, rational sample timing at four tempos, deterministic block sizes, headroom/release, silent idle, apply-next-strike settings, legacy preference/ledger decode and carried recording phase.

## Native execution on the physical POCO

```powershell
adb -s df286ab3 install -r app\build\outputs\apk\debug\app-debug.apk
adb -s df286ab3 install -r app\build\outputs\apk\androidTest\debug\app-debug-androidTest.apk
adb -s df286ab3 shell am instrument -w -e mode <MODE> com.kineticmusic.pendulum.debug.test/com.kineticmusic.pendulum.<RUNNER>
```

| Runner / mode | Actual result / build boundary |
|---|---|
| Installed R2 HandMusicVerification / pcm | AUTO TEST PASS: 20 legacy PCM hashes and 40 live commands; baseline physical buffer/audio metrics |
| R3 HandMusicVerification / pcm | AUTO TEST PASS: same 20 PCM hashes exact; measured physical queue/render/audio |
| HandR3Verification / touch | AUTO TEST PASS: real camera init, synthetic LEFT/RIGHT READY fed through the real controller; actual touch play/release; interruption cleanup |
| HandR3Verification / exports, initial R3 | AUTO TEST PASS: real front/rear camera, native encoders, synthetic overlay, touch music, idle rejection and three-position signature decode; not optical UAT |
| HandMusicVerification / ui, after ownership fix | AUTO TEST PASS: 360/393 dp × font 1.0/1.3, each five Help/settings/flip cycles; 20 total; original rows exact |
| HandMusicVerification / ui, first fullscreen matrix | AUTO TEST PASS after a test-start fence: all four cases hide/reveal panels with equal PreviewView bounds and unchanged output session. Screenshot review then found an oversized restore control covering the signature; final code bounds it to 164 dp at lower-left |
| LayerMixerVerification / core | AUTO TEST PASS: three song edits/layer undo-redo, no mixer AudioTrack churn, Single/Layered, Room Save/Reopen/Copy and SavedState; four known QA rows removed, all originals exact |
| HandR3Verification / audio before clock correction | AUTO TEST FAIL for latency: p95 ~130.080 ms despite zero underruns; retained as failed performance evidence |
| HandR3Verification / audio after clock correction | AUTO TEST PASS for measured digital checks: 180 attacks, 20 programs, music 60/70/100, ~41 s; p95 21.437 ms, zero underruns/write errors, finite headroom |
| HandR3Verification / owner | Actual real-camera/real-hand session, no fixture. Owner confirmed touch audible; after override owner confirmed downstroke audible and five-open-finger silence. Full owner gate remains pending |
| HandR3Verification / storage, pre-backing | AUTO TEST PASS: controller recording, Android SAF picker, selected destination save, native video/AAC/signature decode, separate Gallery publication, exact QA URI cleanup; external VIEW reached resolver only |
| Final HandR3Verification / backing | BLOCKED WITH EVIDENCE: physical device disappeared before install; not executed |
| Final UI no-overlap/backing controls, enabled-backing Hand export, explicit external player | BLOCKED WITH EVIDENCE: runners compile; physical rerun pending reconnection |

The first physical UI attempt failed because the old runner tried to grant an already-granted camera permission under Xiaomi's restricted shell. The runner now checks the existing app permission and never changes developer-security settings. The new runner initially appeared missing because AGP overrides the first manifest instrumentation entry with its default runner; preserving the default entry first fixed registration. Neither test-infrastructure failure is concealed as a product PASS.

No uninstall, data clear, factory reset, AVD wipe, snapshot rollback, global display/volume/GPU or Windows mutation. Installs used the exact physical serial. Microphone permission is not requested; CameraX recordings remain video-only plus deterministic synthesized AAC. Code fixtures exist only in the separate test APK.

## Evidence interpretation and preservation

Physical initial exports independently decode to actual ~30 fps, not just requested frame rate. Analyzer/result cadence and effect-frame ages are separately reported in raw JSON. Initial front/rear result cadence was ~18.37/~27.85 fps with inference p95 ~53.16/~27.92 ms. Encoded video was ~30 fps despite sparse inference. These physical results do not erase R2's ~2.47 fps AVD limitation or previous Composer visual gates.

Nine camera-trigger timestamps correlate to audio commands: validated→PCM p50/p95 ~16.758/19.860 ms; analyzer-arrival-frame→PCM ~61.553/70.356 ms. These are digital pipeline measurements, not optical exposure→speaker latency. Actual screen-capture AAC silence is not used as speaker evidence.

The physical debug package had zero creations before testing. Every completed runner compared complete original rows; the legacy core generated/deleted only four isolated QA IDs. Three historical protected creations were in the pre-existing emulator baseline; a read-only initial archive exists, but no new emulator acceptance or final reopen proof is invented. Room schemas, storage codecs, song/catalog/program assets and historical authority are protected by baseline hashes. All 21 APK native/model entries match R2, retaining arm64-v8a/armeabi-v7a/x86/x86_64. Final ZIP and baseline integrity are in DELIVERY_INTEGRITY.json.

Large/private evidence remains outside DELTA. Raw older failures stay distinguishable from corrected runs. Current absence evidence: `adb devices -l` empty; attempted update says device not found; no matching present POCO/ADB Windows device. Owner was asked to reconnect. No new accompaniment audio, final fullscreen/right-corner, player playback, long export or full acoustic UAT result is fabricated.
