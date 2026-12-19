# ADR — immutable score studio and exact history

13 November 2026 · Phase 03B-R1 only. Scoped implementation; owner UAT pending.

Keep SongArrangement/SongScoreCodec revision 1 and Room database version 1 unchanged.
No migration, catalog mutation or ID-only lookup of user melodies is introduced.
The editor creates a new SongArrangement and Composition for each accepted operation.
Twelve built-in scores, 19 Templates/animation definitions and 20 instrument recipes
are unchanged files. A legacy procedural composition can explicitly create an
eight-note, four-bar starter score after confirmation; its old Room record is not
written until Save. A new built-in-song draft is owned and labelled My Version.

## Validation and musical policy

480 PPQ, exact integer ticks, onset snap 120 ticks (1/16 note). New events start with
120-tick duration. Existing authored gate/articulation often has fractional-beat
integer durations: preserve it exactly when editing pitch/velocity/layer. Duration
buttons add/subtract 120 ticks relative to that original duration. No quantization,
rounding or silent clipping. Pitch C1–C7 (MIDI24–96), velocity1–127, layer0–2; rests
have MIDI−1/velocity0 and are explicit non-sounding markers, not commands to mute
simultaneous notes in other voices. Zero/negative durations and out-of-section end
times reject atomically. Onsets moved across a boundary belong to their destination
section and must fit that section.

Keep 8–384 unique events and at least one sounding event per section. Four sections
retain names/order/length: Intro, Main A, Variation B, Outro. Section durations and
absolute offsets are shown in beats. No fake section reorder/resize is advertised.
Polyphony/overlap is allowed, including different pitches at the same beat; exact
duplicate events reject. Shared synth retains its pre-existing 48 active voices and
16 steal-release slots; dense passages use that same deterministic voice-stealing
policy in live, WAV and MP4. This is not a separate monophonic tracker.

## Operations and phrase boundaries

Select an event in the roll or accessible event strip; add note/rest, delete, change
semitone/onset/duration/velocity/layer. An insertion cursor and explicit ± controls
avoid drag/scroll ambiguity. A phrase is the complete events whose onsets fall in
the cursor's musical bar. Copy bar, duplicate into next bar, clear bar and transpose
±1 act on real score data. Copy section captures its full note/rest content. Select
another section/cursor and Paste; phrase span and every duration must fit. Partial
event truncation is rejected. Paste permits polyphonic merge, rejects identical
events, and offers explicit Replace range with native confirmation. Replacement
removes events starting in the target range; every operation remains undoable.
Arbitrary drag resizing, free multi-note range handles and section reordering are
not implemented; bar/section ranges are the explicit supported phrase selections.

## History, persistence and lifecycle

ScoreHistory keeps up to 64 exact immutable snapshots per open editor session.
No-op/failed edits do not enter history. Undo/Redo restore complete scores; a new
edit clears redo. Save keeps this in-memory history. Opening a different creation,
Reopen or process recreation starts fresh history; persisted score is retained.
Clipboard and selected event are session UI state, not serialized musical content.
Section/cursor/tab use rememberSaveable; the current score/route/configuration use
existing SavedStateHandle checkpoints. Room Save/Save as New uses existing UUID and
createdAt/update semantics. Malformed records retain prior safe recovery behavior.
Hardware Ctrl+Z, Ctrl+Shift+Z and Ctrl+Y are wired; explicit buttons are primary.

Every score mutation resets/stops audition, avoiding old queued voices. Audition
restarts the current complete score once, with the existing engine/AudioTrack/focus
worker; the UI states this policy. Composer Play retains existing looping behavior.
Back from arrangement returns to Composer with edits intact; leaving the composition
uses the shared Save/Discard/Keep Editing dialog. Existing lifecycle background pause
and foreground-export cancellation remain. One shared export gate blocks score edits
while exporting and each exporter freezes the current immutable Composition.

## Evidence

Six additional JVM tests plus the 32 historical tests cover 40 successive exact
undo/redo, branch invalidation, invalid edits, no-op boundaries, note/rest attributes,
phrase replacement/undo, codec round trip and edited PCM distinct from source with
512/4096-block equality. Native EditorVerification exercises 40 VM edits, exact
history traversal, paste/undo/redo, real AudioTrack, Room save/reopen/copy and restored
SavedStateHandle. Native exports WAV30s and MP415s and decodes AAC against the edited
snapshot. Exact evidence is VALIDATION.json and MACHINE_VALIDATION.json. Human
musical listening, real process-kill restoration beyond SavedStateHandle recreation,
and long physical-device soak remain owner/release QA gates.
