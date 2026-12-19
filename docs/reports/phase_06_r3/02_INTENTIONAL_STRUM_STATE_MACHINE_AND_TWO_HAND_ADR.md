# PHASE 06-R3 — intentional strum and two-hand ADR

14 November 2026, Asia/Jakarta. Owner explicitly invoked the supplied 06-R3 execution prompt, then authorized physical POCO device-in-the-loop debugging. This authorizes 06-R3 only and supersedes historical 00C execution locks without modifying archived evidence or protected authority. No successor phase, release or Git mutation is authorized.

## Decision and harmonic contract

**Latest direct owner override, during physical debugging:** owner selected “5 jari terbuka selalu senyap/stop; kepal memainkan chord kelima”. This supersedes the attached prompt's five-finger strum and zero-finger release contract, for this phase only. It is a product decision, not a relabelling of failed tests. Original authority and R1/R2 evidence remain untouched.

Counts 1–4 choose READY chords silently and require downstroke or explicit Play Chord. Five OPEN fingers always stop sound and disable live Play Chord, including after touch sustain. A stable open hand followed by a deliberate fist closure plays chord index 5 once. Holding that fist sustains; opening stops. A fist already closed on entering/re-entering remains silent until fresh open-to-close evidence, or an explicit touch audition. In C major, Bank A remains 1=C major, 2=D minor, 3=E minor, 4=F major, chord 5=G major. Raw zero fingers maps to musical command count 5 only on validated closure. The ledger still stores valid chord indices and the existing triads; no Room, composition codec or music-ledger schema change.

One Hand accepts either anatomical hand for selection and strum. Two Hands assigns anatomical LEFT to selection/strum and RIGHT to continuous expression. RIGHT alone never becomes a chord source. LEFT without RIGHT uses neutral volume 1.0. RIGHT volume is smoothed and bounded to 0.25–1.0, brightness to 0–1. Its absence freezes expression for 300 ms, then returns smoothly to neutral. This prevents expression from becoming an accidental near-mute while retaining a 12 dB range. Physical anatomy still requires owner review; mirror does not exchange roles.

```mermaid
stateDiagram-v2
    SEARCHING --> READY_QUIET: stable count + quiet observations
    READY_QUIET --> STRUM_ATTACK: validated downstroke / explicit touch
    STRUM_ATTACK --> SUSTAIN: same selected chord
    SUSTAIN --> REARM: upward return + cooldown
    REARM --> SUSTAIN: held voice continues, next stroke armed
    SUSTAIN --> STRUM_ATTACK: armed deliberate downstroke
    SUSTAIN --> RELEASED: open palm / stable new count / touch / settings
    RELEASED --> STRUM_ATTACK: stable open-to-fist closure, chord 5
    RELEASED --> READY_QUIET: quiet reacquisition
    READY_QUIET --> TRACK_LOST: stale tracking timeout
    SUSTAIN --> TRACK_LOST: stale tracking timeout
    TRACK_LOST --> READY_QUIET: fresh stable quiet identity
```

## Exact gates in `StrumThresholds`

| Gate | Implementation |
|---|---|
| Confidence | at least 0.72; classifier rejects ambiguous/nonfinite/clipped geometry |
| Selection | at least two observations spanning 120 ms; time-based rather than a fixed camera FPS |
| Quiet acquisition | 120 ms with displacement at most 0.12 palm lengths; concurrent with finger-stability evidence |
| Stroke | at least 0.30 palm lengths down over 60–450 ms, velocity at least 0.9 palms/s |
| Direction | horizontal displacement below 0.35 palms and below 0.8 times downward displacement |
| Origin | most recent top-of-stroke observation within 0.015 palms of minimum y; idle time is excluded |
| Re-arm | at least 0.22 palms upward from strike, at least 220 ms after attack; cooldown alone cannot retrigger |
| Noise/reacquisition | gaps above 160 ms, per-observation movement above 0.65 palms, palm-size ratio outside 0.82–1.22 or roll above 0.28 rad reset motion evidence |
| Stroke consistency | endpoint size ratio 0.85–1.18, endpoint roll below 0.20 rad |
| Result freshness | reject age above 180 ms, future timestamps over 20 ms, other sessions and out-of-order input |
| Loss | after 320 ms without a valid chord hand: release and clear selected identity/chord/motion |
| Fist activation | same tracked anatomical hand; open pose stable for 120 ms, closure stable for at least two observations over 40 ms, last stable open within 700 ms, 220 ms attack cooldown |
| Open palm override | any valid five-open-finger observation releases immediately; no chord selection or motion attack from this pose |
| History | maximum 32 motion observations within 450 ms; no raw trajectory is logged |

Motion uses palm center and wrist-to-middle-MCP length in upright, aspect-correct coordinates. Preview mirror does not change downward direction. In-session transform changes release/reset motion; actual camera switching creates a new session. Stable track/anatomical changes, duplicate roles and lost input cannot bridge a stroke/closure. A different 1–4 count must persist for 120 ms before releasing/reselecting; a brief classification glitch cannot erase valid same-hand motion. No attack is permitted on a mismatching classification. An open palm releases immediately. Key/bank/scale/program/mode changes never issue CHORD. Volume/expression ramp continuously.

Touch, strum and fist closure call the same `attack` method, producing the same command, synth, AudioTrack and recording ledger. Hub patch audition is an explicit touch action; live preview uses the currently READY chord, never an open five-finger STOP pose. Release, open palm, Home/background, focus loss, camera failure and recording shutdown end held sound. Normal Hand session teardown lets a bounded release tail reach the output before closing; focus loss prioritizes immediate stop.

## Limits and tradeoffs

These normalized thresholds are reproducible starting values, not a claim of owner-tuned physical comfort. A single-camera translation of a stationary hand can be observationally indistinguishable from deliberate hand translation. Depth/roll/jump/identity/quiet gates reduce accidental activation; they cannot prove intent under every camera motion. No emotion inference, ten-note keyboard, dual chord part or new sensor permission is introduced. Real jitter, crossings, comfortable stroke size, front/rear anatomy and optical-to-speaker latency remain owner physical interaction gates.

Current official references were read, while dependency pins were retained: [CameraX ImageAnalysis](https://developer.android.com/reference/androidx/camera/core/ImageAnalysis), [MediaPipe Hand Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker?tab=Android+(Kotlin)), [Android low-latency audio](https://developer.android.com/games/sdk/oboe/low-latency-audio). CameraX remains KEEP_ONLY_LATEST, one inference in flight, and ImageProxy closes in `finally`.

## Subsequent direct owner additions within 06-R3

Owner requested Fullscreen with temporarily hidden configuration, a way to reveal it again, and the signature remaining lower-right. Camera now occupies a fixed full-size viewport; configuration panels cover that viewport rather than resizing/rebinding it. Fullscreen hides those panels. Show controls stays in a bounded lower-left column; recording Stop remains reachable there. Back reveals controls first. No system-bar, system-display or phone setting is changed. Encoded signature remains anchored to the negotiated video crop, independent of panel visibility.

Owner also explicitly requested configurable harmonic instrumental accompaniment with a quieter default. This is a bounded Hand Music addition, not a new phase or a change to Composer Single/Layered semantics. Optional accompaniment defaults OFF to preserve saved/previous sessions; its stored level defaults to 30% of the main gesture gain, Warm Glass, register −12 semitones, brightness 0.35, 96 BPM. Sound & mode exposes enable, all 20 original programs, Pad/Pulse/Arpeggio, volume, tempo 60–160 BPM, register −24/−12/0 and brightness.

The exact selected triad supplies all accompaniment pitches, shifted only by whole octaves; key, scale and bank remain shared. Pad holds the triad, Pulse plays quarter-note chord pulses, Arpeggio plays a/b/c/b eighth notes. Onsets use integer rational 48 kHz sample positions from the actual gesture CHORD anchor; no camera-FPS musical clock, downloaded backing track, second AudioTrack, backend or sample asset. Two preallocated groups reserve 12 voice/tail slots each. Backing has its own smooth gain/filter, shares main expression volume, and enters the existing headroom stage with the main part.

Only a real CHORD activation starts accompaniment. Changing selection remains silent; an open palm, Release, loss or lifecycle stop releases both. Enabling or structurally changing backing settings applies at the next played chord; volume/brightness changes ramp on existing sound. The ledger stores musical settings rather than per-beat camera callbacks. Hand preferences use `HS2` and read the original seven-field value; `HAND2` reads/writes accompaniment plus carried note age, while `HAND1` remains readable with backing disabled. Composition/Room schemas are unchanged. Recording carries held-note age and arpeggio phase; a short initial output/filter ramp remains intentional. Starting inside a release overlap can omit a prior voice's short tail, an inherited snapshot-boundary limitation, not a promise of byte-identical speaker capture.
