# PHASE 03C — executed build, native performance and regression

13 November 2026 · Asia/Jakarta · PARTIAL · OWNER UAT PENDING.

## Build and JVM execution

Pinned Gradle wrapper 8.14.3, AGP 8.13.2, Kotlin 2.3.21, JDK 17.0.20, SDK/build tools 36. Final command: `.\gradlew.bat :music:test :app:assembleDebug :app:assembleDebugAndroidTest :app:lintDebug '-PkineticTestRunner=com.kineticmusic.pendulum.AdaptiveFpsVerification' '-Dorg.gradle.jvmargs=-Xmx1536m -Dfile.encoding=UTF-8' --max-workers=1 --no-daemon --console=plain`.

BUILD_FINAL_POST_DIRTY_GUARD.log: BUILD SUCCESSFUL. **58 JVM tests executed**, 0 failures, 0 errors, 0 skips. Execution is in BUILD_VALIDATED.log/XML; final build reuses unchanged passing JVM results. Ten new mixer tests include independent simultaneous contributions, levels/solo/mute, old aliases/maps, malformed codec, three Songs across meters, 19 templates, explicit two-ball Song routing, four procedural patterns, sample-exact 128/512/4096 blocks, tails, ramps, frozen seeks and long shared offline PCM. Existing output-stage harmonic test remains passing (normal-level sine added harmonics below 0.0001%).

Lint: **0 errors / 69 warnings**, equal to R3's 69 warnings. Eight introduced TypographyFractions warnings were removed by writing grouped ball numbers clearly; a duplicate configuration-read warning was removed by sharing the existing height read. No lint suppression or dependency update. An SDK XML tooling-version warning and prior native harness compiler warnings remain in logs. Truncated Kotlin DSL metadata after disconnect caused EOFException; that cache was archived and regenerated without source/dependency/toolchain changes.

## Actual device and unperturbed comparison

POCO_F5_PRO **AVD**, serial emulator-5554, x86_64/API 36, configured 4 cores/2048 MB/GPU auto. GL reports `Android Emulator OpenGL ES Translator (NVIDIA GeForce RTX 3060/PCIe/SSE2)`. This is not physical POCO hardware. Observed physical display mode about 60 Hz. No system volume, Hz, wm/density, AVD configuration, wipe or snapshot rollback changes.

Original installed APK SHA equals delivered R3; ten affected preexisting source hashes also match their latest applicable prior manifests (BASELINE_SOURCE_PROVENANCE.json). Before and after measurement use 12 balls/BPM180/delta4/glow100/master100; 512 frames at 48 kHz gives a **10.667 ms theoretical block render budget**. Layered uses Piano/Flute/Warm Glass at 100. Dense synthetic score uses 216 authored-timing QA notes in three parts, nine-note chords and overlapping gates, separate from unchanged catalog Songs. Every case has 2.2 s settling plus a 4 s callback observation. Audio diagnostics include the complete playback run, not only that 4 s window. No Gradle build or trace capture runs during these paired performance windows.

| Condition | Cases / GL callbacks / audio blocks | 30 callback FPS | Auto/60 callback FPS | Max case audio render p95 ms | Underruns / write errors |
|---|---:|---:|---:|---:|---:|
| R3 baseline | 9 / 1803 / 5218 | 30.00–30.01 | 59.97–60.05 | 6.426 | 0 / 0 |
| 03C Single | 9 / 1795 / 5219 | 29.99–30.01 | 59.49–60.02 | 5.165 | 0 / 0 |
| 03C Layered | 12 / 2401 / 6982 | 29.99–30.01 | 59.79–60.04 | 5.707 | 0 / 0 |
| 03C Single dense | 9 / 1801 / 5209 | 30.00–30.01 | 59.95–60.05 | 3.895 | 0 / 0 |
| 03C Layered dense | 12 / 2390 / 6974 | 29.99–30.00 | 58.19–60.03 | 3.641 | 0 / 0 |

42 post-change matrix cases, 9 contemporaneous R3 baseline cases. Most callback windows stay close to their selected targets, but **dense Layered Lissajous/Auto has one 138.317 ms callback interval and 58.187 FPS over 4 seconds**. Its draw-work p95 is 4.709 ms (max 7.800 ms), audio render p95 2.079 ms and zero underruns. These observations do not establish the cause of the long interval. The QA diagnostic of every short window within 2% of effective target is false. The strict smoothness/no-regression gate is therefore OPEN and overall verdict PARTIAL; functional, legacy, storage, media and bounded audio headroom checks pass. No original measurement is discarded or replaced by a better rerun. Different timbres have different costs, so Layered-vs-Single is a whole-configuration comparison. p95 headroom does not mean every individual render meets budget: maximum per-case over-budget fractions are in MACHINE_VALIDATION.json. Intentional AudioTrack blocking writes can exceed one block duration while using the unchanged 200–250 ms queue. No partial/write errors, underruns or buffer-growth workaround is hidden.

Additional focused paired and final-APK 20-second dense Lissajous/Auto observations (5 windows), collected without builds/tracing and retained separately:

```json
[
  {
    "label": "03c_focus_final_layered",
    "seconds": 20.001600192,
    "layered": true,
    "glFps": 59.936966531679786,
    "glCallbacks": 1199,
    "maxCallbackGapMs": 42.487562,
    "longGaps": 2,
    "drawP95Ms": 2.834738,
    "audioRenderP95Ms": 1.621531,
    "underruns": 0
  },
  {
    "label": "03c_focus_layered1",
    "seconds": 20.000246585,
    "layered": true,
    "glFps": 60.00262508031698,
    "glCallbacks": 1200,
    "maxCallbackGapMs": 22.601299,
    "longGaps": 0,
    "drawP95Ms": 4.25688,
    "audioRenderP95Ms": 2.009437,
    "underruns": 0
  },
  {
    "label": "03c_focus_layered2",
    "seconds": 20.001236581,
    "layered": true,
    "glFps": 59.70262913327672,
    "glCallbacks": 1194,
    "maxCallbackGapMs": 61.977541,
    "longGaps": 5,
    "drawP95Ms": 2.713743,
    "audioRenderP95Ms": 1.513507,
    "underruns": 0
  },
  {
    "label": "03c_focus_single1",
    "seconds": 20.000412604,
    "layered": false,
    "glFps": 59.69134308078853,
    "glCallbacks": 1194,
    "maxCallbackGapMs": 58.701872,
    "longGaps": 3,
    "drawP95Ms": 3.425776,
    "audioRenderP95Ms": 1.732941,
    "underruns": 0
  },
  {
    "label": "03c_focus_single2",
    "seconds": 20.000662446,
    "layered": false,
    "glFps": 59.998381834134264,
    "glCallbacks": 1200,
    "maxCallbackGapMs": 20.261521,
    "longGaps": 0,
    "drawP95Ms": 3.947045,
    "audioRenderP95Ms": 1.807643,
    "underruns": 0
  }
]
```

The focused observation checks repeatability; it does not erase the original jank or prove physical-device smoothness. No renderer hack, dropped feature or OS setting change is introduced to force a favorable label.

The matrix/traces/export measurements preceded a final UI-only guard preventing a no-change layer-slider release from dirtying a clean creation. DSP/timeline/export/renderer source is identical. Final APK mixer-core and four-case UI checks, plus an additional focused 20 s Layered performance case, execute after that guard; no earlier measurement is mislabeled as a new full final-binary matrix.

## Submission and presentation (separate perturbed profile)

Layered playback with Android atrace and SurfaceFlinger latency histories: 30: 29.76 actual-present FPS, 127 timestamps, interval p95 39.50 ms; 60: 59.58 actual-present FPS, 127 timestamps, interval p95 20.34 ms. Named-layer queries with zero timestamps remain NOT MEASURED. In idle there are zero new actual presents. Queue/dequeue/eglSwapBuffers/onDrawFrame slice counts and p50/p95/p99 are in PRESENTATION_SUMMARY.json. Swap/dequeue waits are wall waits, not GPU execution time or actual music-clock drift. Profile instrumentation itself perturbs pacing; these windows are separate from the clean comparison. Presentation is not photon-level/hardware smoothness certification.

## Signal and media

Host float PCM, 10 s / 480,000 frames per case, master/layers 100:

```csv
case,frames,peak,rms,fullScaleClips,softGuardSamples,pcmSha256
single_dense,480000,0.92,0.23925446604447945,0,7044,95fe237ddcbce8de755a8f46878828fc7c5831991d7c95ebfe65c9e8f2f35582
layered_dense,480000,0.9199961,0.2739556677366156,0,7116,e05e835dc421ac91fed1ea9a606a941636c2f2b2a37f7a6d86487c6c12298c57
layered_procedural,480000,0.91999996,0.4141790035503943,0,29648,f6c10a2025342ad3b3177ee18a35006d1e67e52d093694fc06cc53de5abcbc04
```

Soft-guard samples are measured output magnitude >0.8; overload harmonics remain possible. Useful RMS is retained without arbitrary three-way attenuation. Zero full-scale clipping does not certify absence of audible crackle. Independent pure-Kotlin 60 s dense WAV: 2,880,000 frames / 11,520,044 bytes; PCM matches the shared MP4 audio source at different block sizes exactly. Actual MP4 60/120 s production runs: NOT RUN; existing long-export/device gate stays open.

Executed production controllers: Layered WAV 30 s, SHA exactly equal to independent 4096-block frozen render; Layered MP4 15 s, 720×1280, 450 AVC frames at 30 FPS, 48 kHz stereo AAC. The modal was opened with stale defaults deliberately, then started from the unsaved mixer draft. Editing after acquisition did not change either output. Cross-format gate, cancel and retry pass. Android AAC decode and expected moving-orb pixels pass three time points with zero sample lag/drift and correlations >0.999; independent host FFmpeg decodes the complete AVC/AAC stream and correlates AAC to WAV at 1/7.5/14 s (>0.999, zero-sample lag). HOST_MEDIA_VALIDATION.json records the external decoder and measured 15.019 s AAC padding. QA decoder is temporary host tooling, not an app dependency or DELTA member.

## Other executed native checks

- Mixer core: three Songs (Solar Waltz 3/4, Neon Nocturne 4/4, Paper Comet 4/4); live volume changes, programs, Mute/Solo, Single/Layered and audition preserve advancing transport and AudioTrack start count. Undo/Redo after mixer/mode changes keeps mixer and score layers. Note edits/Undo retain their preexisting intentional transport-reset behavior.
- Room: both modes Save/Reopen/Save as New, JSON codec and SavedStateHandle; four known QA UUIDs removed. Three owner rows remain exact, including IDs/titles/timestamps/raw JSON.
- Four native density/font cases: 360/393dp × 1.0/1.3; 12 program selections and volume actions, 24 Mute/Solo selected-state/48dp checks, separate Master/all-silent notice reachability, global instrument and dormant mixer restoration. Explicit slider actions were added after the first native probe found the description and action split across nodes; final matrix passes. Automated access actions are not a full TalkBack listening/keyboard audit.
- Existing EditorVerification: 40 exact Undo/Redo operations, branch, invalid edit, phrase paste, Single audition, Room/copy, WAV/MP4 and cancellation. Existing LegacyVerification: Single procedural WAV/MP4 and decoded audio/phase checks. Both execute, not just compile.
- Native catalog smoke covers 20 programs, 19 animations, 8 palettes, 19 templates and all 12 Songs. All 27 GLES RGBA readbacks match R3 exactly. FPS Auto/30/60 switches, expanded/normal, surface pause/resume, background/no-autoresume and two rotations pass. Actual force-stop/new-process read preserves 30 and restores Auto.

Missing: physical-device listening/thermals/routes, complete manual TalkBack speech and hardware-keyboard operation, non-English proofreading, sustained ten-minute certification, API29/vendor-codec runtime matrix, full MP4 60/120 s. Owner UAT stays PENDING.

Logs/JSON/media/trace evidence: `handover/phase_03c/evidence_optional/`, outside DELTA. Build runner changes use the existing testInstrumentationRunner property; custom Instrumentation assertion runs are not reported as an invented AndroidJUnit test count.
