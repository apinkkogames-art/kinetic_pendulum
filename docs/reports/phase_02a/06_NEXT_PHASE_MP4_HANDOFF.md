# MP4 handoff — proposal only, no next-phase authorization

02A delivers a reusable platform-independent OfflinePcmRenderer, not MP4 export.
Its synchronous sink receives bounded PCM16 LE interleaved stereo bytes (identical
left/right), total sample frames and actual progress. OfflineWavRenderer adds only
the correct WAV header, stream ownership and SHA-256. Composition is immutable;
one original PcmSynth retains state across blocks from frame0. A future AAC path
can consume the headerless PCM sink with timestamps derived from frame count,
e.g. writtenFrames×1,000,000/48,000; buffers must be consumed/copied synchronously.

Retain one global export gate and exact immutable snapshot/profile ownership for
future video. Decide AAC input format/encoder delay, output end/fade, video frame
timestamps, offscreen GL/context lifetime, muxer track start/finish, duration/sync,
pending cleanup and Android lifecycle by a separately authorized MP4 ADR/tests.
Do not feed RIFF header bytes to AAC or pretend duplicated mono is spatial stereo.

No MediaCodec, EGL video export, MediaMuxer, MP4 format button or captured-frame
pipeline exists in02A. Current player GL render and existing sample-frame DSP were
preserved. Existing 9:16 requirement remains backlog, not an engineering claim.

Before a next phase, review02A PARTIAL limitations and owner UAT, native-volume A/B
permission/case, real hardware throughput/audio, arbitrary SAF providers and full
localization/accessibility. Entire19-mode/music subjective review remains a separate
open R3R1 gate; no automatic sign-off. Songs growth, Hand Music, Face Music, AdMob,
Lottie/motion polish, legal/Play release and signing remain mandatory future backlog.

STOP at owner review. No automatic PHASE02B, Git init/commit/push or release build.
