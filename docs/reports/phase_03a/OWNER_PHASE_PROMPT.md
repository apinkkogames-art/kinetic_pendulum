# KINETIC MUSIC: PENDULUM — CODEX MASTER EXECUTION PROMPT
## PHASE 03A — ORIGINAL SONGS LIBRARY & REAL MUSICAL ARRANGEMENTS

**OWNER AUTHORIZATION:** Implement **PHASE 03A ONLY** in the actual Android project.  
**WORKSPACE:** `D:\PROJECT\KINETIC_PENDULUM`  
**WORKFLOW:** VS Code + Codex, Windows, native Kotlin / Compose / OpenGL ES / AudioTrack / Room, entirely offline.  
**TARGET:** Functional alpha toward **25 November 2026**. Do the implementation now; this is **not** a design-only or research-only phase.  
**DELIVERY:** One working debug APK, source changes, native evidence, detailed Markdown reports, and one **changed-files-only DELTA ZIP**.  
**GIT POLICY:** No `git init`, commit, push, reset, clean, or deletion of owner files. Report `NO_GIT_REPO` if appropriate.  
**STOP:** After 03A. Do not start 03B, cameras, monetization, or release without owner approval.

> **LOCKED OWNER BASELINE**  
> PHASE 01A-R3R1 delivered 19 original animated OpenGL modes, 19 genuine Templates, 20 synthesized instrument programs, 8 animation color palettes, and a premium Hyper Magenta interface; owner accepted core playback, controls, saving, and the four initial distinct patterns, while some individual-pattern aesthetic reviews remain open.  
> PHASE 02A WAV Export has **OWNER UAT 6/6 PASS**. PHASE 02B implements real 9:16 H.264/AAC MP4 Export; source/delivery passed technical audit and the owner confirmed a 3-second MP4 sample plays correctly. **Do not falsely mark all 15/30/60/120-second 02B owner UAT complete**; keep that outstanding test gate.  
> **Song Library is NOT a rename of the existing 19 animation Templates.** This phase must deliver newly composed, musically recognizable multi-section scores and an end-to-end Song → Composer → Save → WAV/MP4 workflow.

---

## 1. MANDATORY PREFLIGHT / ACTUAL SOURCE AUDIT

Before changing source, read and inspect the REAL current workspace and document findings:

- `AGENTS.md`, README, protected authority/SRD/system architecture, original R4 Hyper Magenta visual identity and existing design references.
- `docs/reports/phase_01a_r3r1/` (19-pattern/20-instrument catalog, saved-data compatibility, template provenance).
- `docs/reports/phase_02a/` (WAV PCM offline renderer, global export gate, cancellation, MediaStore/SAF acceptance).
- `docs/reports/phase_02b/` (EGL/AVC/AAC/MediaMuxer timeline, MP4 controller, native QA, remaining owner gates).
- `music/src/main/kotlin/com/kineticmusic/pendulum/music/Music.kt`: `Composition`, `MusicEvent`, `EventTimeline`, `PhaseSnapshot`, `PcmSynth` or their **current** equivalents.
- `music/src/main/kotlin/com/kineticmusic/pendulum/music/InstrumentPrograms.kt`, `KineticCatalog.kt`, `OfflineWavRenderer.kt`, `VideoTimeline.kt`.
- `app/src/main/java/com/kineticmusic/pendulum/audio/AudioEngine.kt`, `WavExportController.kt`.
- `app/src/main/java/com/kineticmusic/pendulum/video/NativeMp4Renderer.kt`, `Mp4ExportController.kt`.
- `app/src/main/java/com/kineticmusic/pendulum/data/Storage.kt`, `ui/PendulumViewModel.kt`, `ui/PendulumApp.kt`, `ui/PremiumComponents.kt` and present UI export flows.
- Existing `app/src/main/res/values*/` string catalogs, manifest, Gradle config and emulator runner script.

**Actual architectural facts from the prior handover (confirm they still hold):**

- Legacy `Composition` is an immutable Kotlin data class, with balls/BPM/delta/root/scale/timbre/pattern/palette/register/motif and `schemaVersion=1`.
- Existing default melody is generated from ball center-crossings and a short motif contour (`melodicMidi`). That is suitable for **Templates**, but **not** a sufficiently structured full Song Library.
- `PcmSynth` schedules and mixes event voices; offline WAV and MP4 share the PCM renderer; MP4 renders animated OpenGL at exact video-frame timestamps.
- Room stores `SavedCreation` with composition JSON; the schema must remain backward-readable and existing owner creations must be preserved.
- Home/Settings/My Creations/Templates already have custom premium UI; adding Songs must integrate rather than replace those flows.

Before modifying, record relative path, size and SHA-256 for the entire non-generated baseline; current Git state; current working audio and export entry points; any actual code differences. Do not silently overwrite R3R1, 02A or 02B work. **No fabricated class names or test claims.**

---

## 2. PHASE 03A PRODUCT GOAL AND SCOPE

Deliver a **real offline Songs Library** containing **12 original and audibly different musical compositions**. Each Song must have a musically specified arrangement with at least:

1. **Intro** — identifiable opening phrase/texture.
2. **Main / A** — a recurring recognizable principal motif.
3. **Variation / B** — different note order/rhythm/harmony from A, not a mere transposition or BPM change.
4. **Ending / Outro** — intentional closing phrase/cadence with defined tail.

For each Song, specify **explicit note/rest and rhythm data**, not just `{bpm, scale, motif}`. Support varied register, accent, duration/gate and where musically appropriate independent low/upper harmony lines or chord events. Songs should sound intentionally composed and distinct. No prerecorded/copyrighted existing song, famous melody, artist likeness, third-party audio/lyrics, or competitor sample. Create original first-party scores.

**Required user flow:**

`Home → Songs → Search / Category / Favorites → Song Detail → Preview / Play / Pause → Use This Song → Native Composer → Adjust instrument/animation/palette/BPM → Save / Save as New → Reopen → WAV or MP4 Export`.

The 19 existing animation **Templates** remain intact, discoverable and unchanged in purpose. A Song is a **musical arrangement**; its selected animation/visual theme is editable separately. All 19 animation modes, 20 instruments and 8 palettes must remain compatible.

**No fake controls:** Search must filter actual catalog entries, Favorite must persist, Preview must play real audio, and Use This Song must load a genuinely distinct score. Don't implement 12 copies of the current looping eight-note contour with only titles, tempo, or instrument changed.

---

## 3. TWELVE ORIGINAL SONGS — MINIMUM CONTENT

Implement at least the following **working titles** (names may be improved for professional English branding; record final stable IDs). Every score is original and individually authored; choose non-overlapping melodic contours and strong category identity.

| Song (working title) | Category | Suggested lead / mood | Musical distinction required |
|---|---|---|---|
| Neon Nocturne | Ambient | Warm Glass / mellow | Spacious repeating motif, held-note contrast, resolved ending |
| Glass Horizon | Relax | Music Box | Gentle ascending phrase, varied rhythmic answers |
| Electric Bloom | Groove | Synth | Syncopated phrase, varied bass/upper accents |
| Moonlit Clock | Classic | Tubular Bells | Clock-like motif with syncopation/call-and-response |
| Solar Waltz | Classic | Piano | **3/4** waltz meter, recognizable A/B distinction |
| Rain Ribbon | Relax | Kalimba | Falling contour, rests and delayed answer phrases |
| Violet Drift | Ambient | Flute | Legato/breath-like pacing, longer rests, contrasted B |
| Golden Tide | Relax | Harp | Arpeggiated harmony, changing chord roots |
| Orbit Runner | Groove | Marimba | Propulsive short motifs and contrasting ostinato |
| Midnight Arcade | Groove | Electric Piano | Rhythmic hooks and higher-register variation |
| Lumen Garden | Ambient | Celesta | Sparse bell phrases, clear call-and-response |
| Paper Comet | Classic | Pizzicato Strings | Short articulated motifs and strong rhythmic ending |

Requirements for all 12:

- Stable, nonlocalized machine-readable `songId`; display title/description/category via localized resources (English canonical, seven current translation catalogs draft/`UNVERIFIED_TRANSLATION`).
- Real authored note data using stable beat/tick positions and note lengths or rests; explicit motif A/B and meaningful section boundaries. A simple deterministic transposition utility may be reused but **must not replace composing distinct notes and rhythms**.
- A valid total arrangement duration (e.g., 24–80 seconds, depending on tempo/meter); describe how preview and export duration operate if the arrangement repeats or cuts off.
- At least 2 distinct rhythmic phrase shapes and an intentional harmonic/pitch/range change between A and B. Validate in code rather than trusting titles.
- Appropriate root/scale/timbre/pattern/palette defaults; choose variety. Default visuals may differ, but Song identity must be **audible without needing visuals**.
- No cloud connection, song download, account, permissions, paid packs or backend.
- No third-party music or audio asset copying.

If actual realistic authorship of 12 excellent scores is too large for one reliable iteration, **do not substitute fake songs**: deliver a functional and genuinely composed subset with honest `PARTIAL`, exact missing count and the next action. But 12 is the requested PASS gate.

---

## 4. ENGINE ARCHITECTURE — SHARED SONG / LIVE / OFFLINE CONTRACT

This is the highest-risk implementation area. Design a small, deterministic, reusable score layer instead of a separate song player that breaks exports.

### 4.1 Suggested pure Kotlin domain (adapt to actual source)

Possible names (do not create empty facades):

- `SongId`, `SongCatalog`, `SongDefinition`
- `SongArrangement` and `SongSection` with stable duration in musical ticks/beats, time signature, lead note pattern, optional harmony/bass events, rests and velocities
- `SongNoteEvent` containing tick/beat, MIDI pitch or scale degree, velocity, gated note length, optional instrument/layer and stable ordering ID
- `SongTimeline` / `ArrangementEventSource` mapping song ticks to **precise sample times** (48 kHz) without frame-accumulation drift
- `SongPlaybackState` / preview state, or reuse `AudioEngine` transport with an explicit arrangement mode

Use **integer musical ticks** (e.g. fixed PPQ) or rational beat timing; convert to sample frames with documented rounding and overflow-safe arithmetic. Avoid scheduling via UI timers, animation frame loops, or Compose side effects. Ensure stable order for simultaneous notes and half-open `[from, to)` boundaries; no duplicate or dropped triggers at block edges. Bounded voice count and predictable stealing/release remain valid. Attack/decay/sustain/gate must not create clicks when changing sections or stopping.

### 4.2 Actual playback integration

- Composer MUST play the **selected Song's authored arrangement**, not the old `melodicMidi` contour disguised by a Song title.
- Existing non-song `Composition` playback MUST remain unchanged for legacy creations and the 19 animation Templates.
- Reuse the existing 20 instrument synthesis recipes and PCM mixing path. Only add necessary capabilities for song note duration/velocity/harmony. Do not duplicate/replace AudioTrack with an unrelated player or preload/render all tracks into memory.
- If adding a `SongArrangement` to `Composition`, keep a backward-compatible default `null`/none. Avoid destructive Room migration or invalidating `schemaVersion=1` unless a tested compatible upgrade is **strictly required**.
- Prefer freezing an immutable, **self-contained arrangement snapshot** in a user-created saved Song project (versioned score schema + notes/sections), so future catalog upgrades cannot silently change the user's saved melody. Merely persisting a catalog ID is **not sufficient** for durable custom creations. The bundled Song catalog itself remains read-only.
- If the app resumes a saved Song, the actual selected arrangement and any owner edits must be preserved. `Save as New` creates a distinct ID; existing older creations remain byte-for-byte equivalent after re-save/reopen regression where applicable.
- Avoid storing huge song payloads in `SavedStateHandle`; use compact schema with documented payload bounds, stable serialization, and safe restoration. Invalid/unrecognized Song payload should fail safely with a recoverable message, **not** silently erase user content or convert it to an unrelated preset.

### 4.3 Sound/visual synchronization

- Visual geometry/ball movement still derives from the approved `PatternGeometry` and exact timeline. Song playback and export use one coherent transport origin.
- Distinguish **pendulum motion** from **authored musical note events**: do not claim every non-crossing song note coincides with a center crossing. If notes follow a beat-grid song score, implement a legitimate music-trigger visual cue/accent driven by those same note timestamps where feasible, while keeping 19 geometry patterns unchanged.
- Do not introduce a separate visual-only fake song animation. Opening the Song in Composer must display its selected pattern/palette/glow and reflect state changes.
- Preview and Composer transport must not start two parallel audio sessions. Stop/fade old preview before starting another Song or entering Composer; respect focus/background/pause, and avoid lingering voices.

### 4.4 Duration and export policy

- Explicitly define one deterministic policy when the Song is shorter than the selected 15/30/60/120-second WAV/MP4 export duration: e.g., repeat a complete phrase or approved loop region (not a partial accidental replay), with a musically intentional ending/fade when the export ends. The policy must be identical in **live Composer, WAV, and MP4** for the same snapshot/start/duration.
- For shorter exports, prevent abrupt cut of a sustained note where practical; do not silently change required exact WAV duration. Document fade/tail boundaries and selected effective duration.
- The WAV offline renderer and MP4 AAC pipeline MUST render the same score-driven PCM (modulo codec) as live audio. **No export fallback to old procedural melody** when a Song is active.
- Offline determinism: block size changes, process restarts and seeking/segment boundaries must not alter the rendered WAV PCM samples for an identical frozen song snapshot. Existing non-song deterministic tests must stay green.
- Preserve MP4 frame count, output profile, synchronization, global WAV/MP4 export gate, cancellation/rollback, pending MediaStore cleanup, rotation/background policy, WAV SAF selection, Share/Play/Done and existing premium Lottie. Do **not** regress accepted 02A/02B implementations.

---

## 5. SONGS LIBRARY — REAL KOTLIN/COMPOSE UI

Keep visual identity locked to **Hyper Magenta Drive**:

- True black foundation `#000000`
- Hyper Magenta `#FF2BB5`
- Laser Cyan `#19F1FF`
- Violet `#8854FF`
- Restrained gold `#FFCF58` only when meaningful
- Original project-authored premium atmosphere (no generic light Material components)

### 5.1 Entry and navigation

Add a discoverable **Songs** entry from Home and/or an intentional Explore/Library route without making the existing Home, Templates and My Creations navigation confusing. Preserve Settings and Back behavior, 360/393dp reachability, font 1.0/1.3, no oversized footer. Do not replace or rename the 19 animation Templates as Songs.

### 5.2 Library list and content discovery

Implement real:

1. Category navigation such as `All`, `Ambient`, `Relax`, `Groove`, `Classic`.
2. Search by title and description (case-insensitive, trims whitespace); no dead search control.
3. Favorites toggle with clear selected state and a `Favorites` filter/view. Favorites must survive restart using DataStore or suitably versioned local storage. Favorited IDs must be stable; missing/delisted catalog IDs are ignored safely.
4. Premium Song cards: readable name, category, distinct pattern-derived original thumbnail/visual, lead instrument, BPM, estimated runtime, and real Preview / Open affordances. No 12 identical cards; do not bundle competitor imagery.
5. Proper zero-result, empty-favorite and loading/error states (without network spinner for static local content).
6. Detail screen / compact bottom sheet, showing Song identity, intro/main/variation/outro concept and actionable **Preview**, **Use This Song**, and **Favorite**.
7. Preview/Play/Pause/Stop, current playback time/progress and a clear stop when leaving the screen. Do not leave audio playing over another Song or live Composer unexpectedly.

### 5.3 Use This Song and editing boundary

- `Use This Song` opens the existing **real Composer** with a frozen copy of the score, not just a screenshot or generated title.
- Composer still permits global editable settings (instrument, BPM, pattern, palette, balls/root/scale/glow where meaningful) and updates both play and export consistently.
- If a setting cannot transform a composed Song meaningfully, explain the limitation transparently in UI rather than exposing a slider that appears to work but has no effect.
- Full phrase-by-phrase sequencer/note-grid editing is **PHASE 03B**, not a mandatory 03A feature. However, a saved Song must preserve its score so that 03B can add safe editing later.
- Save from a Song must create a user creation without modifying the immutable bundled original. Rename, Save as New, delete of a user-owned copy and restore must behave correctly.

### 5.4 Localization/accessibility

- All new visible strings externalized in English and the seven existing draft locale catalogs; use supported Android qualifiers. Preserve `UNVERIFIED_TRANSLATION` labeling where necessary, no fake native-proofreading signoff.
- Content descriptions for Song artwork/buttons, focus order, 48dp touch targets where practical, readable dynamic type and CJK glyph behavior. Avoid illegible metadata or text baked into generated artwork.
- UI remains offline and local-first. Do not add permissions for networking/storage/audio recording/camera.

**Image/Lottie policy:** Existing approved first-party assets and parameter-derived thumbnails should be reused. New original artwork/Lottie is permitted only for a clearly identified missing Song empty/loading/success state, with direct runtime integration and provenance; **do not spend this phase on decorative asset generation instead of functional Songs**. Do not copy reference screenshots.

---

## 6. SCORE AUTHORING / MUSICAL QUALITY GATE

Each original Song must have a deliberate, inspectable arrangement specification—human-readable score tables/JSON/Kotlin DSL are all acceptable as long as the **actual audio engine consumes them**.

For each of 12 Songs record:

- Stable ID, English title, category, instrument, meter, BPM, root/scale, recommended visual mode and palette.
- Sections with explicit bar or tick boundaries and measures; Intro, Main A, Variation B, Outro all present.
- Lead note sequence with per-note start and duration/velocity and explicit rests.
- Meaningful differences in rhythm, melodic direction, phrase length and register between A and B; include harmony/bass events in songs where appropriate.
- Deterministic loop policy and how end-of-clip/tail/fade is handled across live/WAV/MP4.
- QA result: actual audio output has non-silent pitched content, identifiable section changes, safe polyphony, no clipping, no stale tones after stop, and recognizable difference from the other Songs.

Write a score catalog/report such as `03_12_ORIGINAL_SONGS_AND_SCORE_CATALOG.md`, explaining why each is **musically** distinct. Use reproducible musical fingerprints built from normalized note start/duration/pitch structure, not just `Composition.hashCode()`. **Fail the gate if 12 songs share the same underlying note/beat sequence with merely transposed pitches, new timbre, BPM or palette.**

Do not claim 12 famous tracks, commercial licensed music, piano recording realism, human-curated third-party arrangements or native-listener approval.

---

## 7. COMPATIBILITY AND NONDESTRUCTIVE DATA REQUIREMENTS

Absolute regression gates:

- 19 original geometric animation formulas and their render mappings remain intact.
- 19 previous animation Templates remain usable and unchanged in meaning; the new 12 Songs are **in addition**, not a replacement.
- 20 original instrument choices and all eight palettes remain available.
- WAV 15/30/60/120; MP4 9:16 720×1280/30 H.264/AAC 15/30/60/120; Cancel/Retry, Play/Open, Share, MediaStore and WAV chosen location remain functional.
- Existing unsaved-composition export works exactly as before when no Song is selected.
- Room user data retained: stable creation IDs, titles, timestamps and all old fields; do not clear, reinstall without `-r`, destructively migrate or silently convert legacy creations.
- Prior QA creations must not be deleted except separately created disposable Song test records after identified isolation.
- App ID, debug signing, Gradle/JDK/SDK versions and existing repository structure should remain unchanged unless a clearly justified, compatible change is necessary.
- Lifecycle/audio focus/one active global export job, no duplicate preview/live playback, bounded RAM/CPU; do not introduce `INTERNET`, camera or microphone permissions.

**Particular storage rule:** previously saved non-song compositions must decode to the same playable content. `StoredComposition` and `CompositionCodec` must handle missing optional arrangement fields as old data, while preserving newly saved arrangement metadata. If format schema upgrades are unavoidable, migrate with explicit tests and no owner-data deletion. Prefer forward-compatible optional serialized data over unnecessary Room table migrations.

---

## 8. IMPLEMENTATION ORDER (PRODUCTION CODE, NO SEPARATE SPIKE)

1. Inspect real code and establish protected hashes/source baseline; identify precise `PcmSynth` / `PhaseSnapshot` / offline PCM / Composer integration seams.
2. Implement and test **one fully authored four-section Song end-to-end** first: Song data → real playback → Composer → Save/Reopen → WAV → MP4. Treat it as part of actual production work, not a throwaway prototype.
3. Generalize into a deterministic, documented song arrangement engine without disturbing non-song scheduling. Add fixed-size notes and bounded voices; ensure PCM event timing matches across render blocks.
4. Compose the remaining **11 original scores** and score catalog; compare musical/rhythmic fingerprints, deliberately repair near-duplicates.
5. Implement real Songs Library UI, categories, search, favorites, detail, Preview and Use This Song. Preserve existing Home/Templates/My Creations UX.
6. Integrate serialization/Room, ViewModel restoration, preview transport and export snapshot with current and saved Song state. Keep exact WAV/MP4 behavior for legacy compositions.
7. Run focused JVM/native tests, obtain actual audio evidence from at least several contrasting songs, inspect a real WAV + MP4 from Song mode on the POCO emulator, fix regressions.
8. Generate updated debug APK, truthful reports and changed-only DELTA ZIP; stop for owner UAT.

**Avoid architecture astronautics:** use the existing `:music`/`:app` modules, no cloud/backend or massive third-party dependency. Production-reliable subset with `PARTIAL` status is preferable to 12 decorative but fake songs.

---

## 9. MANDATORY TESTING AND EVIDENCE

### 9.1 JVM and deterministic music tests

Execute all existing tests without disabling/rewriting accepted assertions. Add:

- 12 score catalogs decode, section ordering/length and instrument/meter invariants.
- Song A/B sections differ in actual note timing/pitch/velocity and musical fingerprint; 12 score fingerprints are unique beyond simple transposition/tempo changes.
- Stable event ordering for simultaneous note layers and `[from,to)` boundaries; no double triggers.
- 44.1/48k only if supported; P0 existing export sample rate remains 48k.
- Render at block sizes e.g. 128, 512 and 4096 frames; for a fixed song snapshot PCM output must match exact intended sample sequence and be deterministic (allow only a documented tiny float tolerance where justified).
- Pause/resume/seek/cross-section timing, instrument and BPM change behavior, no unbounded voice growth.
- New score serialization → decode equality; missing Song optional fields → legacy Composition equality; invalid score/schema → non-destructive error handling.
- Favorites state persistence and safe fallback when an ID no longer exists.

### 9.2 Native / emulator validation (required, not only a build)

Target `POCO_F5_PRO` AVD/API36, choosing correct ADB serial. Do not wipe data, cold-reset user AVD or silently roll back a Quick Boot snapshot. If observed baseline record count changes after emulator boot, pause/descriptively report state before destructive operations.

Verify and document:

- All 12 Songs are discoverable through actual Songs UI; category filters, search and favorites work (including restart).
- Preview plays **real score** with distinct Intro/Main/Variation/Outro and stops on navigation/background/audio focus loss.
- Use This Song opens the Composer with the *same* melody; edited audio/pattern/palette and saved snapshot stay consistent.
- Save/Reopen/Save as New for Song copies; legacy R1/02A/02B creations unaffected.
- A **real** Song WAV export (e.g. 30 sec) with decoded frame count and audible section changes; compare PCM from offline render against intended score, not merely file presence.
- A **real** Song MP4 export (e.g. 15 sec), actual video motion + AAC music from the Song, correct 720×1280/30 and synchronized timestamps; external Play/Open works. Existing non-song MP4 still exports as before.
- Long-duration song clip behavior documented; if 60/120 not executed in this phase, mark NOT RUN (do not report owner 02B long-clip UAT PASS).
- Two contrasting Song examples should have genuinely different decoded audio/perceptual contours, and show a clear section transition in waveform/event diagnostics.
- Layout 360/393dp, font 1.0/1.3, clean Home navigation, search keyboard, no clipped CTA, and English + representative German/Japanese UI. Report untranslated/long labels honestly.
- Existing WAV & MP4 global job gate and cancellation still work; neither exporter mutates a Song composition or Room row.

Collect authentic log excerpts, machine validation summaries, screenshots and short original WAV/MP4 evidence only. If unavailable, state which tests were NOT RUN; don't generate synthetic screenshots presented as emulator output. No need to duplicate all old 19-pattern video proof or ship giant re-encoded 120-second exports in the DELTA.

### 9.3 Build acceptance

Use the installed real Gradle wrapper, e.g. `:music:test :app:assembleDebug :app:lintDebug` and instrumented tests when available. Record actual executed commands, exit codes, counts/warnings. **Lint must have zero errors**, no new critical security/accessibility regressions. A PASS requires an actual installable APK and core Song UI/score/audio/storage/export flows on emulator, not just compilation.

---

## 10. DELIVERY CONTRACT

Create phase handover with consistent project-relative paths:

`docs/reports/phase_03a/`

1. `01_PHASE_03A_SONGS_IMPLEMENTATION_REPORT.md` — feature matrix, actual architecture, PASS/PARTIAL/FAIL, what is done and what isn't.
2. `02_SONG_ARRANGEMENT_AUDIO_TIMELINE_ADR.md` — exact score schema, note scheduling, beat/time signatures, swing/loop/end policy, audio/visual synchronization, immutable export behavior.
3. `03_12_ORIGINAL_SONGS_AND_SCORE_CATALOG.md` — per-song stable ID, form, sections, note/rhythm/harmony distinction and provenance.
4. `04_BUILD_TEST_NATIVE_EVIDENCE.md` — actual Gradle outputs, emulator results, audio fingerprints, export inspection, known limits.
5. `05_LEGACY_STORAGE_AND_EXPORT_REGRESSION.md` — exact old-format compatibility, owner record preservation, WAV/MP4 regressions.
6. `06_OWNER_POCO_UAT_CHECKLIST_ID.md` — concise actionable Indonesian UAT: 12 Songs, preview, section contrast, favorite, search, Use Song, Save/Reopen, WAV/MP4 and no data loss.
7. `07_NEXT_PHASE_03B_HANDOFF.md` — specific deferred note/phrase editing and current open gates; retain full mandatory backlog (Hand Music, Face Music, AdMob, Lottie polish, release, accessibility, localization).
8. `DELTA_MANIFEST.csv` — exact per-file relative path, action ADD/MODIFY/DELETE, byte size, SHA-256 and rationale, without recursive self-hash.
9. `evidence/` — bounded authentic emulator screenshots, music score/audio verification, sample WAV/MP4 or short clips and logs if actual files generated.

**APK** (separate from DELTA):

`handover/phase_03a/Kinetic_Music_Pendulum_03A_Songs_debug.apk`

**Changed-files-only DELTA ZIP:**

`handover/phase_03a/PHASE_03A_SONGS_LIBRARY_DELTA.zip`

**Closed-container integrity:**

`handover/phase_03a/DELIVERY_INTEGRITY.json`

Record APK and ZIP SHA-256, exact bytes, installation package, debug certificate, Git state, counts by action, CRC, safe relative paths, manifest membership and no duplicate ZIP members. Exclude old unchanged source, giant caches, local.properties, private DB and user data, competitor media, secrets, unrelated historical packs and APK itself from the DELTA. Include new original score source/compact tests and provenance. Never claim the ZIP alone is a full standalone Android project.

---

## 11. PASS / PARTIAL / FAIL GATES

`PASS` requires **all** of the following to be demonstrated with real implementation and evidence:

1. **12/12 original Song scores** with actual, audibly distinct Intro/Main/Variation/Outro note/beat data, not just parameter presets.
2. Library search/categories/Favorites persist and work offline.
3. Native Preview/Play and Use This Song work; no dual/overlapping audio sessions.
4. Song's explicit arrangement is what the Composer actually plays and what WAV and MP4 exports render. **No hidden fallback** to the old procedural contour in Song mode.
5. Save, Reopen and Save as New preserve complete Song score identity and exact parameters; legacy creations remain intact.
6. Existing 19 animated Templates, 20 modeled instruments, eight palettes, 02A WAV and 02B MP4 functionality remain usable.
7. Real `assembleDebug` and tests pass; lint zero errors; native emulator verification and APK delivered.
8. Manifest-verified changed-only DELTA ZIP delivered; no Git mutation.

If 12 score files exist but are mere copies or are not audible in the Composer/exported WAV/MP4, **report PARTIAL/FAIL**. If audio and export are incomplete, do not report full PASS. Owner visual/listening UAT is **PENDING** regardless of automated PASS until explicitly approved by the owner.

---

## 12. FINAL RESPONSE REQUIRED FROM CODEX

Return exactly a concise truthful handover headed:

`PHASE 03A — TECHNICAL PASS / PARTIAL / FAIL · OWNER UAT PENDING`

Include: (1) implemented Song count and arrangement sections, (2) actual old/new engine integration, (3) Songs UI screens/actions, (4) tests/emulator/audio/WAV/MP4 evidence, (5) owner-data preservation, (6) warnings and limitations, (7) APK exact path/bytes/SHA, (8) DELTA exact path/bytes/SHA and changed files, (9) Git state, (10) UAT checklist path, (11) what remains for 03B, (12) explicit STOP.

**START PHASE 03A IMPLEMENTATION NOW. STOP AT PHASE 03A GATE.**
