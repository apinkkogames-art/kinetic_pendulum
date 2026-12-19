# Build, deterministic tests and authentic native evidence

32 executed JVM tests:24 unchanged prior tests +8 focused Song tests,0 failures,
0 errors,0 skipped. XML results and MACHINE_VALIDATION.json are delivered. Actual
wrapper commands/exit codes appear in BUILD_*_COMMAND.json and JVM_FINAL.log.
`py docs\reports\phase_03a\run_checks.py build DELIVERY` runs :music:test,
:app:assembleDebug, :app:assembleDebugAndroidTest and :app:lintDebug with the separate
SongVerification runner. The final supplemental :music:test executes the new
cross-section seek/dense-edit case. No accepted assertion is disabled or rewritten.
Lint:0 errors,46 warnings; baseline issue/message/path delta is empty.

Tests cover all 12 scores, schemas and bounds, section/meter invariants, rests and
unique transposition-independent lead timing, A/B distinction, simultaneous stable
ordering/half-open boundaries/loops, exact PCM at128/512/4096 blocks, start/seek and
section seeking, rapid instrument/BPM edits, fixed-snapshot serialization, unknown
payload rejection, legacy defaults, favorites unknown IDs and export/live fade
parity.44.1/48k event mapping is exercised; native/export PCM uses48k. Full scored
audio for all 12 is independently parsed by score_evidence.py; max 18 voices,
zero clipping, finite non-silent output. Temporal/section RMS is measured separately
from subjective listening approval.

## Native runner, beyond compilation

Target:POCO_F5_PRO, API36, verified serial emulator-5554. Existing AVD was already
running; no boot/reset/wipe/snapshot rollback or system audio-volume change.
APK installs use -r; test APK uses -r -t. SongVerification executes actual
PendulumViewModel, AudioEngine/AudioTrack, CompositionCodec, Room repository,
DataStore, export controllers, EGL/AVC/AAC/muxer and Android decoders.

| Song | Actual WAV30s | Actual MP415s | Save/restore/cancel |
|---|---|---|---|
|Neon Nocturne|1,440,000 frames; SHA matches independent 4096-block render|450 AVC frames,720×1280/30; AAC48k stereo|PASS native assertions|
|Electric Bloom|1,440,000 frames; SHA matches independent 4096-block render|450 AVC frames,720×1280/30; AAC48k stereo|PASS native assertions|

Native JSON reports contain exact file bytes, URIs, hashes, PCM RMS/peak, frame/track
PTS and real decoded orb pixels. AAC/source PCM correlations and lag are measured
at beginning/middle/end, not inferred from file presence. No measured lag drift;
one-frame tolerance is33334µs. Legacy non-Song15s MP4 also completes and decodes
with measured shared-timeline sync. Published native full examples are in
handover/phase_03a/evidence; exports retain existing AAC priming/padding behavior.

Both format directions reject a second export via the same global gate. Song
WAV/MP4 cancellation removes only the newly pending artifact; retry state is
checked. A120s request is cancelled, not claimed as a completed120s Song export.
Neither controller writes a creation. Actual fixed48k PCM and exact output fade
are verified in JVM/native paths. No exporter source/storage/profile changes
besides the score-aware GL callback.

## Native UI and output audio

`UI_FIRST_RESULTS.json`: real Home/Songs, title search, zero-result, detail,
Preview/Pause/Use This Song/Composer playback and return. `UI_FULL_RESULTS.json`:
PASS_EXECUTED_UI_ASSERTIONS_OWNER_UAT_PENDING. The automation records12 discoverable titles, category counts,
case/whitespace matching, Favorites removal/restart, empty states, preview stop and
background pause,360/393dp ×font1.0/1.3, and representative German/Japanese flows.
Screenshots are actual screencap files; XML is actual uiautomator output. No
generated/edited screenshot substitutes. Output capture uses the emulator local
gRPC output stream, never microphone/host capture; credentials are not logged.
Full UI results distinguish assertions actually completed from failures/NOT RUN.

Two actual 18-second output captures (Electric Bloom/Solar Waltz) are non-silent with no
full-scale samples. System media volume remains the existing 5/15, so these captures
are quiet; native export PCM has its independent documented level. Capture/source
correlation is a sound-identity diagnostic only, not a live latency/drift measurement.
The first 30-second capture timed out because the preview ends before 26 seconds; the shorter
recording succeeded and the failed attempt remains in UI_FULL_ATTEMPT1.json.
Storage UI separately executes Save/Save as New/Reopen Play/Rename/Delete only on
new named QA copies; UI_STORAGE_RESULTS.json records success after correcting a
capitalization error in the automation selector. UI_EXPORT_RESULTS.json records
actual final-APK WAV/MP4 screens, exact WAV SHA, external Open and share chooser
(no recipient/media send). Settled locale captures supplement early transition
frames. Full output evidence is authentic even where a capture precedes UI idle.

NOT RUN:physical POCO/vendor/API29 hardware;10-minute thermal/soak; human listening
signoff of all 12; TalkBack full navigation; native-speaker translation proofreading;
new complete Song60/120s clips.02B full-length owner acceptance remains pending.
Owner UAT is never self-approved by compilation, instrumentation or waveforms.
