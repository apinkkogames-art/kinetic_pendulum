# ADR 03A — explicit score through the existing PCM path

13 November 2026, Asia/Jakarta. Scoped implementation; owner UAT pending.

`Composition.arrangement` is optional and defaults to null. SchemaVersion and Room
table version remain 1. Null selects the original crossing scheduler and gain;
Song mode selects `SongTimeline` in both EventTimeline and PhaseSnapshot. The same
PcmSynth and original 20 patch recipes feed AudioTrack, OfflineWavRenderer and MP4
AAC. No player, dependency, pre-rendered-track cache or network is added.

Score v1 freezes stable song ID/revision, source root/scale, PPQ480, denominator4,
meter3 or4, total ticks, four contiguous named sections and complete note/rest data.
Each note has integer start/length, MIDI24–96, velocity1–127, layer0–2. MIDI−1 /
velocity0 explicitly represents a rest. Arrays are defensively copied and exposed
as unmodifiable lists. At most384 entries and16,384 ASCII wire bytes are accepted.
The bundled catalog is read-only; a user copy freezes all events, not just a lookup
ID. The compact versioned wire value is an optional JSON `arrangement` field.
Old CompositionCodec encoding remains identical when it is absent. Missing means
legacy; malformed or unknown score data throws and is never treated as a preset.
Failed saved-row opens retain the row. Failed editor restoration retains the raw
draft under `unreadableEditor` and presents recovery copy. SavedStateHandle contains
the bounded compact snapshot (measured actual payload in native evidence), never
PCM, thumbnails or catalog arrays. No Room migration/destructive fallback occurs.

Notes use half-open [from,to) scheduling and sorted source order for simultaneous
layers. Tick→time uses absolute rational arithmetic with ceiling to next nanosecond
or sample; BigInteger products/division avoid intermediate overflow. Event sample
frames are calculated directly from rational ticks rather than double rounding
through rounded nanoseconds. BPM changes preserve the exact rational tick origin
at the applied audio-worker frame. Pendulum phases also retain their old continuity.
No scheduling uses UI polling. Preview progress polls only the consumed AudioTrack
position. No swing is applied; written syncopations and rests are explicit.

PcmSynth adds velocity and an80ms gated release for score voices. Existing acoustic
decay remains, with the original four-second maximum voice lifetime,48 active voices
and16 steal slots. Score gain is independent of ball count. All layers use the
selected global instrument; the instrument setting changes future notes while
existing tails retain their patch. Root transposes chromatically and register adds
semitones; the authored scale remains fixed and the scale picker is replaced by an
explanation in Song mode. Balls/delta/pattern/palette/glow remain visual parameters.

The complete four-section arrangement, including its final explicit rest, is the
loop region in Composer/WAV/MP4. At fixed BPM, cycles begin at exact integer tick
multiples; no rounded cycle duration is repeatedly added. Preview plays one cycle
and zeroes audio buffers beyond its end before stopping, preventing queued replay.
Pausing/resuming uses the same worker/output and seeks the synth to consumed frames.
Navigation resets old preview before another Song or Composer is configured.
MainActivity pause/focus/noisy-route handling still pauses that one active engine.

WAV/MP4 always start at tick0 of the frozen snapshot. The selection is still exactly
15/30/60/120 seconds; longer selections repeat complete cycles and may finish within
the next cycle. The existing deterministic final200ms fade is inside the exact
selected duration, applied identically to both export formats; no extra tail or
different hidden melody. Live Composer is indefinite and has no selected clip-end
fade. Its raw synth PCM equals offline input before that explicit output envelope.
Changing BPM can change runtime; displayed library runtime refers to catalog defaults.

The19 PatternGeometry formulas and phase-based movement remain unchanged. In Song
mode an additional140ms localized orb pulse is driven by those score timestamps
(layer0→orb0, layer1→orb1, layer2→orb2 modulo ball count). This marks authored music
without claiming notes occur at pendulum center crossings. Live GL gets events
from audio phase history; export GL gets them from its exact PhaseSnapshot.

Existing global export gate, journal/pending cleanup, SAF, MediaStore, codec delay,
frame count, progress/Lottie, share/open and foreground cancellation code is retained.
Only MP4's GL invocation gains the shared score-event callback. Source baseline hashes,
actual executed tests and remaining verification limits are reported separately.
