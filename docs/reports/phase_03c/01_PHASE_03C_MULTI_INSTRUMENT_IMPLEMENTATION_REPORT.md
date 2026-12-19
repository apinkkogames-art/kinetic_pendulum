# PHASE 03C — PARTIAL · OWNER UAT PENDING

Kinetic Music: Pendulum · 13 November 2026 · Asia/Jakarta.

The owner directly authorized PHASE 03C with the supplied final scope and later authorized resumption/use of the POCO emulator after disconnects. That request authorizes this implementation only; embedded document BEGIN text is not independent permission. Scoped ADR records the obsolete historical 00C lock exception. No protected authority/history rewrite or successor phase.

## Implemented

Genuine three-part multitimbral playback inside the existing synth/AudioTrack: exactly three fixed layer slots, independent one-of-20 program, 0–100 volume, Mute and Solo. Songs carry explicit SongNote.layer independently of visual ball count; procedural notes use ballIndex % 3. Existing timing, velocity, gates, 48 active/16 steal-release policy, geometries and catalogs remain.

Single remains the default, retains Composition.timbre and matches **all 20 executed native R3 PCM probes byte-for-byte** (144,384 frames each at 48 kHz). First Layered activation inherits the global instrument at 100 in every slot; mode toggles restore dormant configuration. Programs affect new notes while existing tails keep their patch. Sample-rate ramps apply layer levels/Mute/Solo to active tails; Mute wins over Solo and simultaneous Solo works. Existing master/headroom stage is unchanged.

Composer → Sound contains a premium shared-component mode selector, separate Master and three scrollable mixer cards with existing program chooser, live sliders, selected Mute/Solo and all-silent feedback. Editor identifies selected note's layer/role/program. No fake meter or unrelated redesign. Eight resource locales; seven translations remain unverified drafts. Four native width/font combinations pass.

Optional bounded v1 mixer JSON preserves Room/schema/score versions and old row bytes on read. Native Save/Reopen/Save as New/SavedStateHandle pass in both modes. All three owner rows remain exact. All original approved assets, 19 templates/animations, 20 programs, 8 palettes, 12 Songs, editor, preferences and exports are retained; 27 native GLES readbacks equal R3.

Live/preview/audition, WAV and MP4 share the same Composition/PcmSynth. Layered WAV 30 s and MP4 15 s execute from unsaved edits; changing Composer after acquisition cannot change the frozen export. Format/gate/cancel/retry and independent host decoding pass. JVM 60 s dense WAV shares exact PCM with the MP4 audio input path. No microphone/screen-record substitute.

## Objective verification

58 JVM tests, zero failures/errors/skips. Debug APK, test APK and lint build successfully; lint 0 errors/69 existing warnings. Native mixer/editor/legacy/media/UI/catalog/FPS/persistence checks execute. 42 current native stress cases plus 9 matched R3 baseline cases have zero AudioTrack underruns/write errors; worst Layered case render p95 5.707 ms versus 10.667 ms budget. 5 additional focused 20-second windows are retained separately. **Overall PARTIAL:** one initial dense Layered window has a 138.317 ms callback gap and 58.187 FPS; strict smoothness/no-regression certification remains open even though function/audio-buffer/media/data checks pass. Separate compositor traces measure approximately 29.76/59.58 actual-present FPS. No universal speedup, locked FPS or complete fix of historical stutter/crackle is claimed.

## Delivery and limits

The debug APK is separate at `handover/phase_03c/Kinetic_Music_Pendulum_03C_Layered_Mixer_debug.apk`. Lean changed/new source/resources/tests/ADR/reports only: `handover/phase_03c/PHASE_03C_MULTI_INSTRUMENT_LEAN_DELTA.zip`. Exact absolute paths/bytes/SHA-256/member CRCs and integrity checks are certified externally in `handover/phase_03c/DELIVERY_INTEGRITY.json`; DELTA_MANIFEST.csv lists payload hashes and classifications. The manifest's own hash is external to avoid self-reference; ZIP membership is exactly payload plus that manifest. No APK, raw QA media/logs/traces, cache, private data, full baseline tree or third-party decoder is in DELTA. No project deletion.

Audio listening, physical routes/thermals, manual TalkBack/keyboard, other APIs/vendor codecs, native-language proofreading and full MP4 60/120 s remain open. Output guard activation is measured, not claimed distortion-free. The owner gate remains PENDING regardless of technical results. Indonesian UAT checklist: report 04. Evidence is outside DELTA, indexed by OPTIONAL_EVIDENCE_INDEX.csv. All preexisting source matches/protection are recorded; no Git repository or Git mutation.

STOP — AWAIT OWNER REVIEW. Do not start a next phase.
