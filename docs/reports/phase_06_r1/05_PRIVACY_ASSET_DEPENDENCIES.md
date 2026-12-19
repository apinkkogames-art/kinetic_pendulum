# PHASE 06-R1 — privacy, model, dependencies and native compatibility

Prepared 2026-11-14T00:50:41+07:00. Factual Phase 08 handoff only; no ads, UMP, legal release certification or publishing.

## Permissions and data

Final merged manifest has CAMERA as the only user-facing runtime capability added by this phase. `android.hardware.camera.any` and front feature are optional, so camera-less devices retain Composer. AndroidX's signature-scoped dynamic-receiver permission remains internal. CAMERA is requested by explicit Start Camera; no cold-boot request. INTERNET, ACCESS_NETWORK_STATE and RECORD_AUDIO are explicitly removed from merge. No microphone permission/capture, backend, account, upload or runtime model download is implemented. Merged permission absence is inspected, not a fabricated packet-capture audit.

MediaPipe tasks-core transitively includes Android DataTransport telemetry infrastructure. Runtime logs show scheduling attempts denied by the absent network-state permission. No network permission is granted to this APK; do not incorrectly call this dependency telemetry-free. The app does not serialize raw images, landmark histories or identity profiles. Transient camera bitmaps, current overlay landmarks and confidence exist only during the active session. The bounded immutable ledger contains musical commands/configuration only. Hand mode/key/bank/program/volume/brightness use a separate DataStore key; existing Room v1 and encoded Composer records are unchanged.

Only explicit Record saves camera footage and generated music. CameraX recording is video-only; `withAudioEnabled()` is not used. Private known temporary camera/mux files are cleaned on cancel/failure/background and stale private Hand temps at initialization. Only verified final files are published with MediaStore IS_PENDING. Gallery queries the app's owner package and Hand Music directory; no broad media/storage permission is requested. Open/Share grants read URI access; Save copy uses SAF chosen by the user. User-created video can of course contain people in the camera scene; there is no automatic recording or cloud sync.

Known private database snapshots used for QA remain in `.local/phase_06_r1_private/` and are not delivered. Only count/digests are in evidence. The three complete preexisting owner rows match exactly; digest `8febe3e8fe591216e96120a73c31b88a3ac16a4a5331cfed9b47ada2493bf2d3`.

## Bundled production model and original assets

Official unmodified `hand_landmarker.task`, full float16 version1, **7819105 bytes**, SHA-256 `fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1`.

Source: https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task . It contains hand_detector.tflite and hand_landmarks_detector.tflite. Official [Hand Landmarker documentation](https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker) links the [Hand Tracking model card](https://storage.googleapis.com/mediapipe-assets/Model%20Card%20Hand%20Tracking%20(Lite_Full)%20with%20Fairness%20Oct%202021.pdf), whose license section identifies Apache License 2.0. The [MediaPipe repository license](https://github.com/google-ai-edge/mediapipe/blob/master/LICENSE) was retrieved from its official repository. The unmodified license and model notice are shipped in `app/src/main/assets/licenses/`. No separate GHUM model/mesh or competitor asset was imported. This is a model/provenance check, not legal approval of a future Play release.

Tutorial/hero and live skeleton are original Compose/Canvas geometry using existing approved tokens/icons/fonts. No stock/competitor screenshot, OGG, camera demo video or other third-party graphics are production assets. The .task model is a required production asset and correctly belongs in DELTA; raw QA media do not.

## Pinned related dependencies, actually resolved AARs

| Coordinate | Bytes | SHA-256 |
|---|---:|---|
| `androidx.camera:camera-core:1.6.2` | 1213194 | `ebd66f090414f4c12f23a55b5023aeee1b096da8a06c02a0b6fb3520c4ddadf6` |
| `androidx.camera:camera-camera2:1.6.2` | 1184080 | `5a55014ed96feda81a37799faf9f96150025a4434699d55caa1cdebf2ae07e20` |
| `androidx.camera:camera-lifecycle:1.6.2` | 54987 | `b7b701a3c6838bc7c4acd1372140e889fdf9681bf833ebfc638fdbe28ed5fa32` |
| `androidx.camera:camera-view:1.6.2` | 115157 | `2f258b88422b925717d2d1d1714d5572e48e2194336be227b35fc60000f6e166` |
| `androidx.camera:camera-video:1.6.2` | 536805 | `dee568da7d1ce009506a538b2916cce6f23473a835b0aeb4e8193483ff1174d0` |
| `com.google.mediapipe:tasks-core:1.2.3` | 32552186 | `39dafa4a851b520839cea7cf1a80e873082bd2eb3a136990dfd89061569638d7` |
| `com.google.mediapipe:tasks-vision:1.2.3` | 486255 | `96b81edc82867ee3c09d0e662324cabc8b99dc0c0fccabf0c73b5562c63dfe01` |

CameraX 1.6.2, MediaPipe Tasks Vision/Core 1.2.3; no latest.release. Existing explicit Gradle/AGP/Kotlin/Compose/Room/DataStore pins, compile/target36 and minSdk29 remain. Related transitive resolution is retained in the Gradle dependency log. Model uses LIVE_STREAM/2 hands/CPU. CPU was deliberately selected as the portable path, not claimed as a tested GPU speedup or GPU fallback measurement.

## Native ABI and 16KB structural inspection

All 20 final APK native libraries have ELF LOAD alignment ≥16KB in the inspected headers. `zipalign -c -P 16 4 app/build/outputs/apk/debug/app-debug.apk` exits0. This is structural verification, **not** a 16KB-device runtime/Play certification. API36 x86_64 AVD executes MediaPipe; physical arm64/API29/vendor/16KB-kernel coverage is still pending. Package includes the following exact libraries:

| APK member | Bytes | SHA-256 | ELF alignment |
|---|---:|---|---|
| `lib/arm64-v8a/libandroidx.graphics.path.so` | 10096 | `41e9a793c43a0f4fddb19e33f346bace464f30f888ba7b9eaf96294ea115bfb6` | PASS |
| `lib/arm64-v8a/libdatastore_shared_counter.so` | 10360 | `deed4546c8dafad0e68ea2c25e4c0a62ca97343614ae386b7ed2af6abb7fa999` | PASS |
| `lib/arm64-v8a/libimage_processing_util_jni.so` | 32528 | `0292b063fafccf734472cbb59588e756c2dbca907c72021ba6fbf126385508a2` | PASS |
| `lib/arm64-v8a/libmediapipe_tasks_jni.so` | 15971160 | `85f5d87056a62230db461f66327a71d0bc1c671d3003ebd639486176d8f0ba65` | PASS |
| `lib/arm64-v8a/libsurface_util_jni.so` | 4896 | `a5c9d1928ea92ec7a94dff8cf666e7739cd734198b9f0ae1d4e28ea3c86516ba` | PASS |
| `lib/armeabi-v7a/libandroidx.graphics.path.so` | 7252 | `41399eba6fc2a60f6f14642375c1824f3cf25eb8fec7397d753730a3ceda3e2b` | PASS |
| `lib/armeabi-v7a/libdatastore_shared_counter.so` | 8432 | `f51d0b6801896a20be66bd389a024f30be3284b757ac02377833d20e70b9c628` | PASS |
| `lib/armeabi-v7a/libimage_processing_util_jni.so` | 24448 | `05973c0cf8e8dd281c8ec505c41814b78b740461056925bb41120594d7c35dcd` | PASS |
| `lib/armeabi-v7a/libmediapipe_tasks_jni.so` | 11436276 | `c1fee382f0144b28f9c66e5277d9925d0fa1729ecd8fc6aaf3092f48299a65c3` | PASS |
| `lib/armeabi-v7a/libsurface_util_jni.so` | 3460 | `78eb0b10e91b819be97cb7daa8c97fb757fa6d07cb80ccb7e92c113b45bda9be` | PASS |
| `lib/x86/libandroidx.graphics.path.so` | 9284 | `eb0570b41fd3bff25d8204a967c03bd7550719e768b791f680cc40cbe35f29af` | PASS |
| `lib/x86/libdatastore_shared_counter.so` | 7976 | `c38104bd173ef2e405d32e90ef753725c54aaeca08f2e9a57820df8782f4d790` | PASS |
| `lib/x86/libimage_processing_util_jni.so` | 41276 | `b52f93b57d408b2306071f9de1a4b0b5684c1b86563e34a8711d80a1e6c03f94` | PASS |
| `lib/x86/libmediapipe_tasks_jni.so` | 22750140 | `d7ab1c857b13ce9af8f0d65f4ab1108c824bfae1bb3e5d45deb22bcd990616d1` | PASS |
| `lib/x86/libsurface_util_jni.so` | 3812 | `3048a535d701579c87c4ad91283cd1246d2c85399a164ee4720642037ea31727` | PASS |
| `lib/x86_64/libandroidx.graphics.path.so` | 10760 | `4e56c996f13670e70082658de7880c4020eabf4f25e43387f88ed78a713fc9f0` | PASS |
| `lib/x86_64/libdatastore_shared_counter.so` | 9424 | `c3973140a0e6144a83e7dd7ee3c4e161f42181591feda254e12c8395d3bbacd0` | PASS |
| `lib/x86_64/libimage_processing_util_jni.so` | 49416 | `112703727717651e69e91f3ea2c3c2311737ee5809a909c9d342a811b6c7c069` | PASS |
| `lib/x86_64/libmediapipe_tasks_jni.so` | 19803544 | `d2f8a1daa3805ddd5a002e16ed0373c29e5b810b4382e5d0d8b9ff0be8120108` | PASS |
| `lib/x86_64/libsurface_util_jni.so` | 4912 | `e5311942b4fce0f7f2505d41150cf9921e558a6368929cb73127450f74dd4fe4` | PASS |

APK signer certificate SHA-256 `3fccc7d6cdf548cb3338f66d8b637438da565cb9e256fd002be91e9c61af3ba7`, exactly equal to the baseline 03C debug signer. Application ID `com.kineticmusic.pendulum.debug`, namespace `com.kineticmusic.pendulum`, version `0.1.0-06R1`; no rename/uninstall/data migration. Baseline APK SHA `33c6651bdcf5997a70faf14fb10e50b3b5231fd9b8ecdf732fed232470d3a32f` equals the prior 03C handover APK.

Seven non-English locales are UNVERIFIED_TRANSLATION. Physical permissions/lifecycle/listening, optical synchronization, actual share/save interaction and production Data Safety/legal/accessibility wording remain owner/later gates. No biometric identity inference or true-emotion claim is made. STOP — AWAIT OWNER REVIEW.
