# PHASE 01A-R2 — live controls and audio design

12 November 2026, Asia/Jakarta. Implementation contract, not acoustic/listening certification.

## Preview, commit and persistence

Compose sliders use the actual integer Composition value for label, thumb and accessibility progress. Balls 2–12, BPM 30–180, delta denominator 4–32, Glow 10–100; master volume 0–100. Native Slider gestures retain horizontal-drag/vertical-scroll arbitration and at least 48dp interaction height. A custom continuous track hides misleading dense tick dots while keeping discrete integer semantics.

`PendulumViewModel.preview` updates StateFlow immediately and stores one immutable Composition in an AtomicReference. No DB access, resynthesis, AudioTrack operation or JSON serialization runs inside onValueChange. SavedStateHandle receives a small draft checkpoint at most once per 150 ms while dragging. Gesture completion writes final saved state and one commit log; Room is written only by Save. Tabs, collapse and locale recreation use the ViewModel draft. Process saved-state recovery can lag by up to that checkpoint interval; force-stop does not promise unsaved-draft recovery.

One audio owner thread polls the latest-value slot at most every 50 ms; newer values overwrite stale ones. Paused polling is 25 ms. Playback renders 512-frame blocks at native rate (tested 48 kHz), with a fully primed buffer of at least Android minimum or 200 ms. Blocking AudioTrack writes stay on that worker. Typical scheduling bound on a responsive tested device is approximately 50 ms coalescing + one block + queued buffer (~261 ms at 48 kHz), plus unmeasured output latency. Host stalls can exceed this; this is not a hard real-time deadline. UI readout and ball-count geometry are immediate; velocity changes follow the consumed audio boundary.

The attempted 100 ms buffer produced underruns under emulator UI automation. Final code restores 200 ms and reduces GL trail draw calls. `configure` is reserved for explicit document loads. Preview and commit do not stop/reset/recreate a track; Play after Pause still creates one track as in R1. Reset stops and returns to zero. Focus loss, lifecycle pause and becoming-noisy behavior remain in place; playback never auto-resumes in background. A 10 ms startup PCM ramp reduces resume attacks.

## Shared timeline and phase continuity

Crossing rate remains `BPM/60 × (1+i/delta)`. Full swing frequency is half that. Fixed compositions start at the left extremum, with phase zero and first crossing at phase 0.5. Both center-crossing directions trigger notes. Event windows are half-open with stable `(time, ball)` order; sample indices use integer ceiling.

A PhaseSnapshot holds the composition, anchor nanoseconds and twelve crossing phases. At a live boundary (next unwritten sample frame), the old snapshot calculates all twelve phases; new rates begin from those exact phases. Hidden balls also retain phase, so reappearing balls join coherently. A tempo edit changes angular velocity without teleporting position or resetting crossing ordinal. New crossings use the new pitch/program/count; notes already ringing keep their original pitch/program/gain and finish naturally. Removed balls cease new triggers at the boundary but their existing tails finish. Glow/master changes preserve the same phase policy. Musical selection applies promptly during playback; paused selection does not auto-play a surprise audition.

GL chooses the snapshot corresponding to the consumed AudioTrack sample clock, including analytic historical trail times. It never schedules notes. An 800 ms segment window plus predecessor covers the queued buffer and 256 ms trail. PCM keeps five seconds of segments plus predecessor to reconstruct four-second tails when rewinding from rendered-ahead frames on Pause. Equal-time paused updates replace their prior segment rather than accumulating history. Resume rebuilds voices at the exact consumed frame and applies the current draft there. Fixed-composition PCM remains block-size invariant and exact on resume in the retained R1 test. A recorded live performance would need its edit history for identical future offline rendering; saved Composition stores final settings, not a performance automation track.

## Original musical arrangement and instruments

The original repeating eight-strike degree contour is `[0,2,4,2,0,-1,2,1]`. Each ball starts at `(2*i) mod scaleSize`; every fourth ball supplies a lower register. Floor division/modulo handle negative degrees correctly. Any note below MIDI 36 is lifted one octave. All roots, all three scales, twelve balls and the full contour are tested for scale membership and MIDI 36–78 (C2–F♯5). This avoids shrill high-count passages. It is an independent arrangement, not an inferred competitor melody. Four templates intentionally vary count, root/scale, rate and program.

| Visible program | Original synthesis | Envelope/character |
|---|---|---|
| Piano | Harmonic body + rapidly decaying bright partials | 5 ms attack, ~1.65/s body decay, four-second bounded tail |
| Music Box | Fundamental/third plus independent 2.756-ratio overtone | 5 ms attack, longer 1.3/s decay, metallic upper tine |
| Kalimba | Fundamental/second/fourth body, 3.99-ratio transient | 5 ms attack, 2.3/s decay, plucked tine character |
| Warm Glass | Softer harmonic body, 1.003-ratio beating layer | 35 ms attack, 0.95/s decay, sustained warm layer |

Program wave tables use 4096 points with linear interpolation; envelopes/transient tables are prepared once per synth/sample rate on the worker. No per-sample trigonometric/exponential resynthesis or iterator allocation. Voices use absolute sample age. Four-second envelopes have a final 120 ms release. Polyphony: 48 active voices plus at most 16 short steal fades; the quietest active voice fades over 6 ms. A hard 64-object ceiling remains for pathological event bursts. Event/voice collections and preview logging still allocate small worker-side objects: this is not an allocation-free callback claim.

Gain scales by `0.38/sqrt(balls/4)` and quieter inner voices; original timbre/envelope/arrangement changes are substantial, not just a gain increase. Default master is 80%, with a 12 ms ramp on live volume changes. `0.92*tanh(mix*master)` bounds peak headroom below about −0.72 dBFS. Device-wide volume is never changed. Ringing voices supply continuity; there is no fake backing track, dedicated harmony toggle, convolution/reverb dependency or backing audio asset.

Before accepting measurements, the focused JVM renderer sets a 12-second template RMS target of **−26 to −8 dBFS**, peak below **−0.7 dBFS**, finite samples and zero full-scale samples. This is a grounded RMS proxy, not LUFS, loudness normalization or listening certification. See [offline measurements](evidence/OFFLINE_PCM_MEASUREMENTS.csv) and individual `native_*.json` for captured levels/hashes.

## Provenance, compatibility and remaining limits

Every new instrument table, envelope and melodic rule is first-party source in Music.kt. No downloaded samples, soundbank, codec, model, paid API or runtime network dependency. No third-party sample license/attribution URL is applicable because no external audio asset is used. Existing dependency licenses remain upstream. The local competitor APKS was inspected only in memory/read-only for ZIP metadata: 19 instrument directories and 160 OGG entries, matching the supplied observations. No OGG was written to disk, copied into APK or shipped. See [reference metadata](evidence/COMPETITOR_REFERENCE_CHECK.json). The reference archive itself is excluded.

These are four procedural modeled programs, not 19 sampled acoustic instruments or certified sound parity. Samples, richer physical/acoustic modeling and human listening refinement remain future gates. Emulator gRPC captures only the isolated emulator output; no microphone/host recording. Purpose-built WAVs are test evidence, not a user-facing WAV Export feature. Stereo capture contains the system's rendering of the mono app stream. Human headphone/speaker quality, hardware/Bluetooth latency, physical-device CPU/thermals, headset/focus interruption and long-session rollover remain unverified.

Room schema stays version 1. Stored enum names NEON_PLUCK/CRYSTAL_BELL decode unchanged and select improved Kalimba/Warm Glass. Optional masterVolume defaults to 80. No DB/DataStore wipe or migration occurs. Final R2 program saves need R2+ to decode those new enum names; R1 downgrade compatibility is not promised.
