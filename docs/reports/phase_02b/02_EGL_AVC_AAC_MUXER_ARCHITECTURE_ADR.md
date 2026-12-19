# ADR 02B — deterministic native portrait MP4

13 November 2026, Asia/Jakarta. Scoped implementation, owner UAT pending.

Use the existing two modules and Kotlin/Compose/MediaCodec/EGL; no new dependency,
capture permission, backend, FFmpeg runtime, camera or screen recording pipeline.
Baseline contract: [authorization ADR](../../drafts/v1_1/ADR_02B_OWNER_AUTHORIZATION.md).

`KineticGlScene` extracts the actual Composer drawing code: PatternGeometry position,
anchor/hasRod, eight palettes, track guides, trails, layered glow, balls/highlights.
The live adapter continues to supply AudioEngine phase/angle/position. Export supplies
a new PhaseSnapshot of the frozen Composition and `floor(frameIndex*1e9/30)`.
Nothing samples the onscreen window or relies on playback/wall time. GL clears true
black; H.264 quantization may produce near-black decoded pixels. The shorter-edge
scaling and safe margins are inherited; no 16:9 stretch, title overlay or letterbox.

The worker owns encoder configuration, input Surface, recordable EGL ES2 context,
scene/shaders, rendering, presentation timestamps, swap and release. EGL/shader/codec
initialization failures unwind each successfully created resource. No Bitmap/raw
full-duration allocation exists in production. The PCM wrapper adds `renderFrames`
for a development-only 3-second test; WAV still validates its original four durations
and calls the same unchanged PCM loop. Production video allows 15/30/60/120 only.

Query MediaCodecList for 720×1280 at 30fps, Surface input, baseline AVC, supported
bitrate range and VBR/CBR. The fixed profile targets 3.5Mb/s and stereo AAC-LC 192kb/s
at 48kHz. Encoders, actual output format/profile and bitrate are recorded, not assumed
universal. 1080p and video SAF are optional P1 and absent from this delivery.

Feed PCM16 blocks from the original OfflinePcmRenderer/PcmSynth, without a RIFF header.
AAC input PTS = first sample frame ×1e6/48000. Video input PTS uses frame index, not
UI time. Feed/drain both encoders on one bounded worker, generating video as audio
sample count advances. Drain before/after swaps and while waiting for AAC input.
Wait for both output formats/CSD before starting the muxer. Staging is capped at
4MiB; overflow/stall fails visibly. Exclude codec-config packets, handle both EOS,
enforce increasing per-track timestamps, and stop the muxer only after both streams
finish. Timeouts use wall time only as failure watchdogs. Cancellation is checked
at each frame/input/drain/readback boundary.

The first native render exposed AAC priming: decoded A/V error 52.6ms, so that run
failed. The measured AOSP `c2.android.aac.encoder` delay is 2048 sample frames.
Prefer platform AOSP AAC, remove its first two priming packets, and subtract the
42666µs delay from output timestamps. PCM sample 0 is still generated and queued at
0; trimming concerns delayed encoded output, not source samples or musical phrases.
Do not apply player trimming twice. Vendor encoders must report a nonnegative,
whole-packet delay ≤4096; unknown/fractional delay fails safely. The OMX AOSP alias
is a compatibility path that has not been exercised on API29 hardware. No universal
vendor-delay/performance claim is made. Final decoded PCM correlation, rather than
the encoder's metadata alone, checks actual alignment.

The existing 200ms fade remains inside the selection. Dual mono remains dual mono;
master 0 still produces an AAC track. No AudioManager/media volume participates in
rendering. Actual AAC packetization leaves about 21.3ms beyond the video duration on
this encoder. Verification accepts at most 80ms metadata error; this is distinct
from the tighter one-frame (33334µs) measured A/V sync gate.

MediaExtractor reopens the completed file, checks exactly one AVC and one AAC track,
resolution, sample rate/channels, frame count/cadence, monotonic timestamps and duration,
then streams SHA/size before publication. QA also uses Android decoders/MediaPlayer
and an independent host ISO-BMFF parser. PCM correlation around PhaseSnapshot
crossings at beginning/middle/end is paired with actual decoded-video pixels at
predicted orb positions. Neighborhood pixel checks establish motion consistency,
not exhaustive perceptual visual or acoustic quality. Physical listening, thermals,
all locale/accessibility review and full 19-mode owner visual sign-off remain open.

References consulted: [MediaCodec](https://developer.android.com/reference/android/media/MediaCodec),
[MediaMuxer](https://developer.android.com/reference/android/media/MediaMuxer),
[EGL presentation timestamps](https://developer.android.com/reference/android/opengl/EGLExt),
[supported formats](https://developer.android.com/media/platform/supported-formats),
[AOSP AAC implementation](https://android.googlesource.com/platform/frameworks/av/+/master/media/codec2/components/aac/C2SoftAacEnc.cpp).
No third-party implementation source was copied.
