# Executed build/native regression and explicit gaps

Final Gradle command: `.\gradlew.bat :music:test :app:assembleDebug :app:assembleDebugAndroidTest :app:lintDebug '-PkineticTestRunner=com.kineticmusic.pendulum.AdaptiveFpsVerification' --console=plain`.
BUILD_FINAL.log: BUILD SUCCESSFUL. JVM **48 executed**,0 failures/errors/
skips, including6 pacing tests. Lint **0 errors /
69 warnings**, unchanged warning total69. No dependency upgrade
or lint suppression. Native harness compiler warnings are recorded in logs;
Android Instrumentation programs below are custom assertion runners, not an
invented AndroidJUnit test count. Test APK compilation alone is not counted as execution.

- AdaptiveFpsVerification:9 clean final performance windows;4 native Compose
  density/font cases; actual radio actions/checked state/48dp bounds and Glow
  scrolling; no OS wm/settings edits. Layout screenshots are optional evidence.
- Live FPS mode switches preserve AudioTrack start count, composition and advancing
  consumed clock.2/8/12-ball Sitar stress, expanded/normal, surface pause/resume,
  actual background/no-autoresume and two activity rotations/new GL surface pass.
- Persist write → force-stop → fresh process read retains30; test restores Auto.
- Synthetic slow GL fallback/recovery executes natively;0 audio underruns in that
  run. It is labelled injected pressure, separate from natural performance evidence.
- Live20 full-master program cases cover19 patterns and8 palettes while switching
  FPS; all12 Songs previews keep advancing through mode changes. These are bounded
  smoke windows, not full-song human listening or ten-minute stress certification.
-20 native3.008-second float PCM probes match installed R2 exactly. Shared DSP and
  audio architecture source hashes are unchanged. GLES27 readbacks cover19
  patterns/8 palettes, black corners, no GL errors and recreation; R2 equality:
  **True**.19 templates and all catalog definitions are unchanged.
- Existing EditorVerification executes40 exact Undo/Redo operations, branching,
  invalid edit/paste, actual audition, Save/Reopen/Save as New and SavedStateHandle;
  removes only its two created UUIDs. Three original owner rows remain exactly equal.
- Edited30-second WAV and15-second MP4 execute through production controllers;
  MP4 remains720×1280/30 FPS,450 video frames plus48k AAC. Existing procedural
  LegacyVerification WAV/MP4 and source/decoder sync assertions pass. Export source
  never reads interactive preference. WAV whole-file identity matches R2. Ordered
  AVC/AAC sample bytes and per-track timing tables also match R2 exactly. Whole
  MP4 bytes differ due to container interleaving/metadata, so the strict whole-file
  byte-identity criterion is PARTIAL; no export code was changed to conceal it.
  All hashes and sample counts are in EXPORT_R2_IDENTITY.json.

Native host commands: `py -3 -X utf8 handover\phase_03b_r3\run_native.py <mode>`,
`capture_presentation.py`, `run_regression.py`, `second_avd.py`. Runner selection is
set with `-PkineticTestRunner=com.kineticmusic.pendulum.<Runner>`, installing only
test APK with install-r-t. Product install uses install-r after certificate match.
Exact command arguments, durations and exits are in optional native_commands.json.

Earlier harness attempts are retained outside DELTA: stale accessibility cache/
radio checked semantics, and carried scroll position between layout cases.
They were fixed in test code without disabling assertions. The candidate app
refresh-override feedback problem was measured and corrected separately. Final
reports contain final runs only, with candidate attempts indexed as historical.

NOT RUN: physical Android/route/thermal, runtimeAPI29, native high-refresh devices,
  human TalkBack/gesture reachability acceptance, all-locale proofing, full-volume
speaker/headphone listening and long60/120s owner exports. Draft translations and
owner visual/audio gates remain PENDING. Technical checks passing is not owner UAT.
