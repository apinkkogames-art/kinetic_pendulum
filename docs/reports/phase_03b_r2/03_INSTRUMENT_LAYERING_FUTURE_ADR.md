# ADR 03B-R2 — Instrument layering is a future owner decision

13 November 2026 · Kinetic Music: Pendulum · proposal only.

Current behavior is **Single Instrument**: `Composition.timbre` selects one patch.
`SongNote.layer` 0..2 separates notational voices. Several notes can sound together
through PcmSynth's bounded polyphony; a three-note chord does not stack three
different instruments. Existing tails retain their original patch after live edits.

Proposed future modes:

- Single Instrument: default, with the existing composition patch and all legacy semantics.
- Layered Instruments: three optional layer patches, each with a Timbre, volume,
  pan, mute and solo. Route a score event by its existing layer before voice
  allocation; retain stable simultaneous-event ordering. A solo mask takes
  precedence over individual mute state under an explicit documented policy.

A separately approved model revision could introduce optional, explicitly versioned
layer-patch JSON. Absence must fall back to `Composition.timbre`; unknown revisions
must produce recoverable validation errors while preserving the saved payload.
Do not derive a saved composition's patches from a mutable catalog entry. Validate
three unique layer indices, bounded gain/pan and supported timbre aliases. Decide
how procedural crossing compositions enter this mode separately.

Three active patches increase bank/cache pressure and simultaneous tails. Benchmark
worst-case three-layer chords, fast note entries and patch switching before setting
per-layer reservations and a shared voice ceiling. Keep deterministic stealing and
release tails, with the same routing, pan law and master stage in AudioTrack, WAV
and MP4/AAC. This needs stereo live output and an explicitly reviewed migration
from the current mono live mixer/dual-mono export; panning is not present today.

03B-R2 adds **no persisted layer keys, migration, controls, per-layer patches or
stacked-instrument feature**. Status: OWNER-DECISION BACKLOG; not implemented.
