# Executed build / JVM / native evidence

JVM totals: `{'tests': 131, 'failures': 0, 'errors': 0, 'skipped': 0}`. Android lint: `{'Error': 0, 'Warning': 99}`. Debug app/test APK compiled; final build log: `.local/phase_07_private/build_delivery_final.log` (local only). JDK 17.0.20, Gradle 8.14.3, compile/target 36, min 29; pinned dependencies unchanged.

Physical primary only: POCO/Xiaomi 24069PC21G / df286ab3 / Android 16 API 36 / arm64-v8a. No emulator result is substituted. Install uses verified serial and adb install -r.

| Run | Status / actual scope | Video FPS | Inference p50/p95 ms | PCM render p50/p95 ms | Enqueue→PCM p50/p95 ms | Underruns / write errors |
|---|---|---|---|---|---|---|
| core | PASS_EXECUTED_ASSERTIONS_OWNER_PENDING | — | — / — | — / — | — / — | — / — |
| ui | PASS_EXECUTED_ASSERTIONS_OWNER_PENDING | — | — / — | — / — | — / — | — / — |
| pipeline15 | PASS_EXECUTED_ASSERTIONS_OWNER_PENDING | 30.000001336302955 | 8.984062 / 25.934844 | 0.586094 / 1.790938 | 109.266459 / 114.025 | 0 / 0 |
| pipeline30 | PASS_EXECUTED_ASSERTIONS_OWNER_PENDING | 30.000000332963378 | 8.239114 / 16.697448 | 0.787604 / 1.522604 | 151.729895 / 155.368489 | 0 / 0 |
| pipeline60 | PASS_EXECUTED_ASSERTIONS_OWNER_PENDING | 30 | 20.911979 / 31.824271 | 0.701927 / 1.583386 | 119.99474 / 125.115833 | 0 / 0 |
| cycles | PASS_EXECUTED_ASSERTIONS_OWNER_PENDING | — | — / — | — / — | — / — | — / — |
| owner | PASS_EXECUTED_ASSERTIONS_OWNER_PENDING | — | 23.203698 / 34.101146 | 0.630937 / 1.406407 | 142.040365 / 147.573697 | 0 / 0 |

The final 15 s pipeline and core store/model assertions run on the delivered APK after the mouth-contrast correction; their hostBuildApkSha256 identifies that build. The 30 s run validates strengthened Face mastering before the final mouth-contrast curve, and the 60 s / initial 20-cycle runs predate later corrections. Four UI size/font cases validate the illustrated guide; the latest 60 s real-owner session validates final calibration/readiness placement before the final mouth contrast adjustment. No additional long or broad reruns were performed after the owner requested efficient delivery. Owner mode uses real human input; its runner PASS means the harness completed and data protection assertions passed, not that the owner accepted gestures or sound. Initial optical feedback explicitly failed turn continuity/quietness, while confirming smile/brows. Read latest owner feedback and scoped ADR.

Synthetic 15/30/60 s recordings include two neutral→active→neutral cycles, true CameraX/encoder and the real Face score renderer. They are not optical gesture UAT. Real face contours may appear when the model sees a face even though musical input is explicitly synthetic. Contour frame counts and output ages are in native JSON. External FFmpeg checks independently decode complete AVC/AAC, verify actual PTS gaps, initial silence, deterministic WAV/AAC-input hash and first/middle/last-window correlation. HUD/signature pixels were inspected in decoded frames. Pixel placement against physical face landmarks and absolute optical synchronization remain owner gates.

Camera negotiated 576×1280 on the full physical viewport in measured runs; actual PTS are near 33.333 ms / 30 FPS. This is camera video, not the independent Composer export profile or Visual preference. No forced Android Hz, GPU, media-volume or display setting. Thermal-service and memory snapshots are external evidence, not a sustained thermal certification. No 120 s final recording soak is claimed.

Failures retained outside DELTA: interrupted compressed-asset cache repaired only for named generated files; initial UI Help nested scrolling crashed and was fixed/retested; initial pipeline runner requested diagnostics while playing and was corrected to pause; one host PowerShell invocation split the unquoted -P property and failed task selection (corrected quoted invocation succeeded). No owner data was used to make QA pass.

Final broad gaps: complete 03C Single/Layered + all 12 Songs/editor save/undo/reopen + 19 animations/templates/20 instruments/8 palettes + Composer WAV30/MP4 15 + Hand optical/fullscreen/export suite are not all re-exercised on the final candidate. JVM legacy tests and protected source/native/model/schema hashes provide regression evidence, not full native UAT. Owner historical long Composer exports remain open. Lower-API/other-ABI runtime, denied permission/permanent denial, every provider/cancel/storage-full path, TalkBack and landscape remain partial.

## Latest short UAT and closure report

Owner said the revised interactions were appropriate, then reported sudden closure and weak mouth contrast. The real-owner harness completed at 60.803 s; Android crash-buffer inspection contained only historical errors, last at 13:26, with no new fatal exception during this session. Closure is consistent with the intentional short test finish. The normal app has no 60-second session-closing timer. Final mouth energy gain changes 0.78–1.08 to 0.50–1.08 (about 6.7 dB contrast), keeping maximum headroom. One final short pipeline verifies the delivered candidate; final subjective contrast remains listening review.
