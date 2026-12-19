# Executed build and native verification — 03B-R2

Technical assertions below are separate from OWNER UAT PENDING.

## Gradle and JVM

```powershell
.\gradlew.bat :music:test :app:assembleDebug :app:assembleDebugAndroidTest :app:lintDebug '-PkineticTestRunner=com.kineticmusic.pendulum.RealtimeVerification' --console=plain
```

BUILD_VERIFIED.log: BUILD SUCCESSFUL, exit0. **42 JVM tests actually executed**:
38 retained plus four new focused audio tests, zero failures/errors/skips. Current
JUnit timestamps/counts are in MACHINE_VALIDATION.json; exact XML copies are outside
DELTA in optional evidence. Subsequent harness/runner-only builds reuse unchanged
product/JVM outputs; they are not counted as additional executed JVM tests.
Tests include normal-level harmonic suppression, overload continuity/headroom,
dense three-layer block/seek identity and mute/unmute phase, plus all existing
editor/history/catalog/timeline/WAV/video tests. All20 integer-lookup PCM probe
hashes match the preceding R2 implementation; common-stage hashes intentionally
differ from R1.

Lint: **0 errors / 69 warnings**. Categories unchanged
from R1: {"AndroidGradlePluginVersion": 1, "ConfigurationScreenWidthHeight": 6, "DataExtractionRules": 1, "GradleDependency": 6, "IconLauncherShape": 1, "ModifierParameter": 3, "PluralsCandidate": 2, "UnusedAttribute": 1, "UnusedResources": 39, "UseKtx": 8, "ViewConstructor": 1}.
No dependency/toolchain/permission upgrade or lint suppression was added.

## Native execution, beyond compilation

Actual AVD identity is verified before runners. Three custom Instrumentation
classes execute (RealtimeVerification in performance/smoke/GLES/output modes,
EditorVerification, LegacyVerification). They are assertion programs, not a
fabricated AndroidJUnit test count. Reproducible host commands:

```powershell
py -3 -X utf8 handover\phase_03b_r2\run_realtime.py
py -3 -X utf8 handover\phase_03b_r2\capture_output.py post_verified
py -3 -X utf8 handover\phase_03b_r2\run_exports.py
```

The realtime script intentionally installs the historical R1 APK for comparison,
then restores the final R2 APK with `install -r`; it never clears data. The export
script selects each existing runner with `-PkineticTestRunner=...`, installs only
its test APK and verifies that the production APK hash stays identical. Exact
commands/exit codes/elapsed seconds are in optional NATIVE_COMMANDS.json.

- Final realtime: 14 complete stress/control windows; zero underruns. Actual
  worker p95 and all pacing failures are reported in02, not inferred from build.
- Native smoke: **PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING**. Real accessibility slider action, expanded
  player, surface pause/resume, audio-only, Song Preview, editor return and actual
  activity background/no-autoresume; it saves no records.
- Native GLES: 27 readback cases covering19 patterns and8 palettes, lit pixels,
  black corners, GL_NO_ERROR and release/recreate. This verifies rendering
  assertions, not human visual acceptance or historical pixel equality.
- Editor runner: **PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING**. Forty exact Undo/Redo steps, branch and
  invalid-edit checks, phrase replacement, actual AudioTrack audition, Room
  Save/Reopen/Save as New and SavedStateHandle restoration. It cleans only the two
  UUIDs it creates; original owner rows are compared separately.
- Edited production WAV30s equals the independent 4096-block render exactly;
  MP415s has450 frames at720×1280/30fps plus48k AAC, with actual decoder/source
  comparison. Exact hashes, decoded correlation/lag and timestamps are in
  NATIVE_EDITOR_VALIDATION.json. No test WAV/MP4 is in DELTA.
- Procedural WAV30s/MP415s regression: **PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING**. Same-build exact
  WAV and decoded MP4 assertions are in NATIVE_LEGACY_VALIDATION.json.
- Shared export gate rejection in both directions and120s-request cancellation
  execute in the editor runner. A cancelled120s request is not a completed120s export.

## Preservation, missing coverage and delivery

BASELINE_PRESERVATION.json checks all2,632 original files and permits only the five
specified product/build edits. OWNER_DATA_PRESERVATION.json confirms all three
original full-row digests and unchanged Room version1. Catalog/geometry/Templates/
palettes/arrangements/editor/codec/assets/locales remain preserved.

NOT RUN: physical POCO/vendor/API29,90/120Hz devices, ten-minute thermal soak,
complete60/120s new media exports, comfortable-MEDIA/headphone/Windows endpoint
capture, manual TalkBack/translation and human musical/visual acceptance. Existing
long02B owner gates remain open. Overall PARTIAL:60Hz pacing still fails; audible
quality cannot be self-approved. No APK is described as a release build.

API references used for implementation boundaries:
[GLSurfaceView](https://developer.android.com/reference/android/opengl/GLSurfaceView),
[AudioTrack](https://developer.android.com/reference/android/media/AudioTrack),
[Choreographer](https://developer.android.com/reference/android/view/Choreographer).
