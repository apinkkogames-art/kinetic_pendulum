# PHASE 03C — routing, mixer and DSP architecture

Scope: extend the existing synchronized engine. Kotlin/Compose, dependencies, Room version 1, Composition schemaVersion 1, SongArrangement revision 1, original catalogs, GL formulas and live FPS policy remain in place. See scoped ADR `docs/drafts/v1_1/ADR_03C_MULTI_INSTRUMENT_MIXER.md`.

## Immutable state and compatibility

`Composition.mixer: LayerMixer?` is optional. Null means legacy Single and preserves the old serialized field set. `Composition.timbre` is still the global Single instrument. A mixer has mode SINGLE/LAYERED and exactly three immutable named slots, accessed by indices 0/1/2. Fixed slots prevent a caller mutating a List behind an export snapshot. Each InstrumentLayer accepts one of the 20 canonical programs, integer volume 0–100, Mute and Solo. Legacy aliases remain in the old global field; layer decoding canonicalizes aliases.

First activation of Layered inherits the current global canonical program into all three slots at volume 100. It distributes existing notes; it does not duplicate notes or add three independent performances. Single ignores dormant layer settings and resumes the unchanged global instrument for new events. Returning to Layered restores the stored settings, including after Save/Reopen. Existing tails keep the patch chosen at their strike even across a program/mode change.

Optional JSON key `mixer` contains bounded printable ASCII:

`1|LAYERED|PIANO,100,0,0;FLUTE,77,0,0;WARM_GLASS,65,0,0`

Version 1, at most 256 characters, exactly three rows/four fields, strict 0/1 flags and 0–100 levels. Structural, size, character and numeric errors reject opening through the existing error flow; the saved row remains intact. Unknown layer program uses the global canonical fallback. Unknown version/mode safely selects Single with inherited programs. Reading never persists a replacement. No Room migration, bulk rewrite or catalog score edit is performed. Single can retain a non-null mixer to preserve dormant settings.

## Explicit note routing

`MusicEvent.layerIndex` is appended with a default `ballIndex % 3`. Procedural EventTimeline and PhaseSnapshot events use that stable mapping; ball numbers shown in UI are one-based: (1,4,7,10), (2,5,8,11), (3,6,9,12). Single ignores program routing. No crossing time, phase, pitch contour, pattern or palette formula changes.

SongTimeline explicitly passes `SongNote.layer`. Visual `ballIndex = layer % balls` remains separate: layer 2 can map visually to ball 0 when there are two balls, while still sounding through audio layer 2. Score order, rational sample start/end times, velocity and gates remain intact. Role names Melody/Harmony/Atmosphere describe display slots, not hardwired pitch parts.

## One synth, active tails and gain policy

PcmSynth caches three patch indices and three target gains at bounded configuration updates. Voice retains its program index, frequency and originating layer. New strikes use the newly chosen program, including that program's existing Tabla pitch policy. Active and steal-release tails retain the original patch. The policy remains 48 active voices plus 16 short steal-release slots; four-second maximum lifetime and score gates are unchanged.

If any slot is Solo, only soloed slots can sound. Mute always wins over Solo. Effective gain is zero for excluded/muted slots, otherwise volume/100. Single targets gain 1 for all slots. Three gain ramps advance at one sample per render sample with maximum full-scale travel time 12 ms, independent of PCM block boundaries. Already-active voices follow these gains, so mute/solo neither deletes notes nor restarts transport. Frozen seek reconstructs events with their segment patch configuration and restores the frozen state's gains. Interactive transition history is not exported as automation.

Per-voice contribution → layer ramp → existing summed mix → existing master ramp → unchanged OutputGain. No three-times summing of the same event, per-layer AudioTrack, normalization-to-silence or system Media-volume change. Existing 0.80 linear headroom and smooth guard approaching magnitude 0.92 remain. Guard activation can introduce overload harmonics; full-scale clipped-sample count is not a listening verdict. Dense signal measurements are in report 03.

No string building, codec, storage I/O, bank rebuild or configuration allocation is introduced per sample. The existing scheduler still creates bounded events/voices at block/event boundaries. Existing 50 ms preview mailbox throttling and approximately 200 ms AudioTrack reserve mean audible edits can trail touch by the queued output plus update interval; 12 ms is the DSP gain-ramp duration, not an end-to-end latency claim.

## Shared live, audition and exports

One AudioEngine worker and one active AudioTrack render PcmSynth. Layer instrument audition uses that layer's selected program and effective volume/Mute/Solo; a muted/excluded layer intentionally auditions silently. It replaces the bounded four-note audition queue. A paused audition stops again using the existing timeout; playing audition shares the current transport. It never changes the global Single instrument or substitutes a catalog score.

Song preview/editor audition and Composer pass the full Composition. OfflineWavRenderer and the MP4 AAC encoder both use OfflinePcmRenderer → PcmSynth. Export controllers acquire a complete immutable current draft snapshot at start; later edits cannot change it. Existing export gate/cancellation/publishing remain. Live FPS preference has no effect on the fixed MP4 720×1280/30 FPS profile or music timing.

## Sound UI

Sound has an exclusive Single/Layered radio selector, separate Master Volume, and three scrollable mixer cards in Layered. Cards share the existing premium 20-program sheet, live integer slider, and accessible Mute/Solo selected states. Selecting the already-chosen program does not dirty the mixer. The Layered Sound viewport grows within 220–320dp while keeping the stage and transport present; unrelated tabs retain their prior height policy. No decorative meters are fabricated.

Layer sliders explicitly expose their layer-specific description, range and set-progress accessibility action on the same semantic node. Native tests check actual picker actions, slider changes, selected states, 48dp toggle targets, mode restoration, Master and all-silent notice reachability at 360/393dp and font scales 1.0/1.3. These are not a full manual TalkBack speech or hardware-keyboard audit. Eight locale resource sets are included; seven non-English additions remain UNVERIFIED_TRANSLATION.
