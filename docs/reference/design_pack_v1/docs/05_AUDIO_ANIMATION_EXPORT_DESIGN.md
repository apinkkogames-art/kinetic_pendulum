# 05 — Technical Spec: Audio, Animation and Offline Export

## 1. Governing rule: one musical timeline
The project uses a **sample-aligned master timeline** for music and visual events. Real-time preview and offline export are two renderers of the **same immutable Composition + deterministic event sequence**. A single audio clock yields the presentation timestamp; UI frame rendering derives its position from this time. Wall-clock drift must not accumulate between sound and visuals.

## 2. Composition model (proposed)
`balls: Int`, `baseBpm: Double`, `tempoDeltaDenominator: Double`, `rootMidiNote: Int`, `scaleId: String`, `instrumentId: String`, `visualPatternId: String`, `paletteId: String`, `backgroundId`, `phaseSeed`, `renderConfig`, `schemaVersion`, `id`, `name`, `timestamps`. Store floating parameters in bounded precision and versioned JSON/Room records.

### Interpret the competitor's Tempo Delta carefully
Static tutorial resource says each subsequent ball is faster by `(n−1) * 1/X` relative to first; **proposed first implementation** (to be validated against runtime) uses for ball index `i=0..N−1`:

`f_i = (BPM/60) × (1 + i/X)` events per second, and `period_i = 1 / f_i`.

If swing crossing should fire twice per oscillation, model it through explicit `eventsPerCycle` rather than silently doubling the frequency. **This is a hypothesis, not a claim of competitor's hidden algorithm**. P0 must compare known presets and verify semantics.

### Note mapping
- `scaleSteps` defines ascending semitone offsets within octave, e.g. Major `[0,2,4,5,7,9,11]` (examples independent of competitor data).
- Ball `i` maps to note `root + 12*floor(i/scaleLength) + scaleSteps[i % scaleLength]`; permit mode overrides/scale variations.
- Enforce valid MIDI range and audibly sane pitch. Instrument samples recorded at sparse roots: use playback-rate resampling (low CPU), with transparent limitations; optional higher-quality interpolation when required.
- Ball crossings produce note events `[sampleIndex, pitch, velocity, instrument, color]`, resolved before audio callback when feasible.

## 3. Real-time audio engine options
**Option A P0**: Android `AudioTrack` streaming 48 kHz stereo float or PCM16 through buffered mixer; simpler to prototype, measured latency on POCO F6 and one midrange.  
**Option B**: Oboe/AAudio (JNI) if low-latency click-to-note or high polyphony cannot be achieved with A; more integration complexity.  
**Option C**: synth engine producing sine/square/FM notes to avoid sample licensing/size; low fidelity for instruments, good initial spike.

**Selection gate:** P0 benchmark mix of 16 balls, 6 voices/sampler, tempo change, CPU load, Bluetooth/phone audio focus. Audio callback must not allocate, lock, log, access DB/network, or deserialize large JSON. Pre-decode sample files and bound memory. Mix limiter to prevent clipping. Audio focus gain/loss and output switch are explicit state transitions.

## 4. Visual rendering
- Renderer interface `renderAt(t, immutableScene)`: normalised coordinates, per-ball position, line crossings, optional trails/glow, palette.
- Candidates: **OpenGL ES** SurfaceView or Compose Canvas with draw-only animation for small scenes; choose after 60fps and export reuse spike.
- For renderable movement, use time-based phase and parametric paths: pendulum, wave, orbit, spiral, heart (P1), later advanced variants. Never rely on incremental `position += dt` as sole source of truth, to prevent drift or state-dependent exports.
- Render shape should be independent of sound scheduler: swapping styles never rewrites musical note event timestamps unless feature explicitly says so.
- Contrast/glow and reduce-motion toggles. GPU composition controls: particle cap, trail length, blur quality tiers to avoid thermal issues.

## 5. Export design, file integrity
### Contract
1. Validate composition, profile, available storage and codec capabilities.
2. Freeze immutable `ExportSnapshot` with schema version/hash, duration, fps, resolution, bitrate, sample rate.
3. Stage under app-private temporary path, not MediaStore final visible item.
4. Offline render audio events deterministically to PCM samples at 48 kHz or nearest supported rate.
5. Offline render exactly `fps * duration` frames at presentation time `t = frameIndex/fps` (for constant-fps profiles), using same `renderAt` implementation.
6. Encode video H.264/AVC with Android `MediaCodec` (offscreen EGL input or suitable surface pipeline), audio AAC LC and `MediaMuxer` MP4; or evaluate Media3 Transformer after feasibility spike. **Do not assume Media3 directly renders arbitrary custom procedural GL frames without an adapter.**
7. Verify both tracks, duration, sample counts, monotonic timestamps and playback; only then publish to MediaStore and persist ExportRecord.
8. On cancellation/failure: close encoders/FDs, remove pending/temp entries, show Retry without producing corrupted visible files.

### P1 profiles (proposed)
| Format | Baseline | Fallback |
|---|---|---|
| Video | `1080x1920`, 30fps, H.264 AVC, AAC stereo for capable device | `720x1280`, 30fps; reduce bitrate and visual quality |
| Duration | 10s, 30s, 60s | Clip configurable later |
| Aspect | 9:16 MVP | 1:1/16:9 P2 |
| Audio only | WAV PCM 48kHz stereo | M4A/AAC P2 after test |
| Album output | `Movies/<our-app>` and `Music/<our-app>` via MediaStore | App-private export + share if MediaStore fails |
| Sync | cumulative A/V offset ≤±1 frame at 30fps on 60s export | Fail gate when audible mismatch |

Resolution/bitrate not promises: hardware encoder capability query and test decide. If `MediaMuxer` fails on unfinished track, abort and show truthful error.

### Export edge cases
- app minimized; screen off; incoming call; storage full; low storage; codec not supported; device rotation; thermal throttling; user cancels at 1%, 50%, 99%; process death; repeated export tap; change preset during export; multiple requests concurrently; offline. Handle explicit state and cleanup.
- For long-running export, Android foreground-service requirements depend on selected OS/SDK; do not assume background continuity until owner UAT.

## 6. Objective sample event tests
- `BPM=60`, `X=10`, ball 0 `f=1.0`, ball 1 `f=1.1`, ball 9 `f=1.9` under the proposed convention.
- Event monotonicity: all `sampleIndex ≥0`, nondecreasing, within media duration.
- An exported 30s event list equals the preview event list sampled over the same 30s composition (within rounding tolerance), with no per-frame drift.
- Root + scale mapping and invalid-input handling at min/max balls/BPM/X.
- 1, 8, 16, 32 balls, long 10min playback, rapid pause/resume, repeated pattern switches, sample underflow.

## 7. Licensing and production quality
Competitor's `.ogg` files are not deliverable assets. Obtain/record CC0 or purchased samples with proof and attribution if applicable. Do not include recognizable copyrighted song melodies in demo content. Use original harmonic presets, curated by music testing, without overstating AI.

## 8. Spike success criteria
One preset with ≥8 balls and 1 recorded sample instrument: audible notes on events, audio+visual in sync ≥60s live, WAV audio and MP4 9:16 30s valid, identical note positions on repeated exports, clean handling cancel/retry; no permission except normal app storage method. **Until these pass, do not build 19 instruments or Hand Music.**
