# ADR 02A — one DSP, sample frames and WAV encoding

Implemented within scoped02A; owner UAT PENDING. Original Music.kt,
InstrumentPrograms.kt and AudioEngine remain unchanged.

`OfflinePcmRenderer.render(composition, seconds, cancellation, progress, sink)`
creates one independent PcmSynth at48kHz and retains it through all blocks. The
existing PhaseSnapshot crossing scheduler, register/motif mapping, voice stealing,
original instrument bank and master-volume behavior are reused. No second scheduler,
instrument implementation, Android dependency, AudioTrack, wall clock or network.
Bank tables are shared read-only; export voice state is private.

Production blocks are1024 mono float frames, converted to reusable interleaved
PCM16 byte buffers. Tests also exercise256/4096/8191 frames; the final partial block
is bounded. Memory does not grow with requested duration. Existing fixed-size
instrument tables/voices remain bounded; no120-second PCM allocation exists in
production. Tests may buffer short outputs to compare them.

`WavFormat` fixes48000Hz, two channels,16 bits, format tag1, blockAlign4 and
byteRate192000. Long arithmetic uses validated15/30/60/120 durations and checked
multiplication, then guards RIFF32-bit sizes. Exact total frames = seconds×48000.

| Seconds | Frames | Data bytes | Total bytes |
| --- | --- | --- | --- |
|15|720000|2880000|2880044|
|30|1440000|5760000|5760044|
|60|2880000|11520000|11520044|
|120|5760000|23040000|23040044|

Standard44-byte header: RIFF size=fileBytes−8, WAVE, fmt size16, PCM tag1,
channels2, sampleRate48000, byteRate192000, align4, bits16, data size=frames×4.
It is correct before the first payload byte; forward-only providers need no seek.

Each finite mono sample is clamped to[−1,1], mapped with32768 for negative values
and32767 for nonnegative values, rounded to signed16 bits and written little endian
twice (left/right). NaN/Infinity or out-of-range synth output fails the export;
it is not silently normalized. No dither. Measurements are over quantized PCM.
The current synth limiter keeps master100 below full scale; master0 is digital
silence. Export never reads Android media volume, route or playback head.

For the last9600 frames (200ms), a deterministic linear factor decreases from1
to0 inclusive; final stereo frame is digital zero. Fade is inside total duration,
not an added tail. Existing voices carry across all block boundaries until that
bounded final fade. First notes retain the original intentional opening interval.

Musical fields: balls/BPM/delta/root/scale/timbre/register/motif/masterVolume.
Pattern/palette/intensity are visual and leave PCM unchanged, verified by tests.
Titles and random collision suffixes are filenames only; WAV contains no variable
metadata. Result includes frames, PCM bytes, rate/channels, peak/RMS, total bytes
and SHA-256. Same snapshot/profile/engine yields identical bytes across block sizes.

`OfflineWavRenderer` owns/closes its OutputStream on success, error and cancellation.
PCM sink consumes buffers synchronously; it must copy if retaining data. Progress
counts frames only after sink.write succeeds; total100% means payload rendered,
while Saving separately verifies persistence/publication. Cooperative token checks
occur between blocks, through provider verification and before publication.

Focused JVM tests verify all20 programs, all scales/extreme controls, exact header/
durations, repeated/block-identical SHA, negative endpoints/nonfinite rejection,
dual mono, master0/non-silence, visual separation, direct live-synth parity from
frame0, fade, closure on cancel/write failure, and the concurrent export gate.
Independent Python wave/struct decoding checks duration/header/PCM separately.

MP4 may consume the same headerless PCM16 sink and frame-derived timestamps.
No MediaCodec/EGL export, video renderer, muxer or MP4 UI is implemented here.
