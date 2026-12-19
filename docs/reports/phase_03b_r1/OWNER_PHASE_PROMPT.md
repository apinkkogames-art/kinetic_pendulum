# KINETIC MUSIC: PENDULUM
# CODEX MASTER EXECUTION PROMPT — PHASE 03B-R1
## Advanced Creation Experience + Premium UI/UX Enhancement

**Execution workspace:** `D:\PROJECT\KINETIC_PENDULUM`  
**Executor:** Codex in VS Code, Windows / Android Kotlin  
**Authorization:** Implement **PHASE 03B-R1 only**. This document **supersedes** the older PHASE 03B prompt that did not include a substantial UI/UX enhancement pass.  
**Owner status:** PHASE 03A Songs Library & Musical Arrangements **OWNER UAT PASS (6/6)**. Preserve that accepted baseline.

---

## 0. ROLE AND MISSION

Act as Senior Android Architect, Kotlin/Jetpack Compose Engineer, Audio/Music Systems Engineer, Senior Product UI/UX Designer, Visual Identity Designer, and QA Lead.

This is **real native Android production implementation**, not HTML-only mockups, presentation slides, UI research only, or a throwaway technical spike.

The owner explicitly requests **two mandatory outcomes in one phase**:

1. **Advanced Creation Experience:** a genuine editable note/phrase/section experience with reliable history and actual integration into Composer, live playback, Room save/reopen, WAV, and MP4.
2. **Premium visual redesign:** elevate the existing native app beyond default Compose / generic dark cards / obvious AI-generated gradients. Maintain the **Hyper Magenta** identity while creating a disciplined, coherent, professional, memorable design system with original assets and high-quality Android interactions.

Both outcomes are acceptance-critical. Do **not** mark PASS if only the editor works and the visual overhaul is cosmetic or incomplete.

**Hard constraint:** Do not damage previously accepted functionality, data, or artwork. Stop at PHASE 03B-R1 and await owner review.

---

## 1. PREFLIGHT — READ ACTUAL PROJECT BEFORE CHANGING FILES

Inspect actual paths and contents; do not assume filenames not present.

Required review:

- `AGENTS.md`, `README.md`, project/build documentation.
- `docs/authority/`, `docs/drafts/v1_1/`, `design/authority/` and current design inventory.
- PHASE 01A R3/R3R1 reports and visuals, PHASE 02A WAV reports, PHASE 02B MP4 reports, and PHASE 03A Songs reports.
- PHASE 03A `SongArrangement`, `SongCatalog`, `Composition`, scheduler, `PcmSynth`, audio engine, playback ViewModel, Room storage/codec, WAV renderer, and EGL/MP4 renderer.
- Native Home, Songs Library, Song Detail, Composer, My Creations, Templates, Settings, Export flows, modal/dialog/selection UI, existing `PremiumComponents` and theme.
- Existing assets: SVG/WebP, Lottie, backgrounds, icons; their sizes, licenses, provenance and placement.
- **Competitor visual references**, read-only: `D:\PROJECT\KINETIC_PENDULUM\design\reference\competitor`. Audit screenshots for UI structure/polish and creative-tool affordances; do not copy source assets, branding, distinctive layout 1:1, or media into deliverables.
- Latest `handover/phase_03a` delivery and baseline inventories; preserve protected artifacts/hashes.

First create an honest **BEFORE UI/UX AUDIT** on existing implemented screens. Examine the screenshots actually produced by current native code, not conceptual mockups. Call out failures such as repeated generic gradients, coarse shape hierarchy, excessive empty black space, unrefined nav/dialogs, oversized UI, weak contrast, inconsistent radii, icon inconsistency, and a Composer that feels like a form rather than an instrument.

Resolve any source/authority conflict through a scoped phase ADR and document it; do not silently rewrite historical authority files.

Record Git state. If `NO_GIT_REPO`, do not initialize it. **No Git init/commit/push/reset/clean.** No SDK/toolchain upgrade unless necessary and justified.

---

## 2. PROTECTED PRODUCT BASELINE — NO REGRESSION

Keep working:

- 19 genuinely distinct OpenGL animation modes and the full 19 Templates catalog.
- 20 instrument patches (19 families + Warm Glass), root/scale/BPM/delta/balls, 8 independent palettes, glow/volume, responsive live controls.
- Original 12 Songs with their 4 authored sections and own notes/rests/dynamics/lengths; Songs search, category filters, Favorites, preview, detail and Use This Song.
- Home, Onboarding, Settings/language, My Creations; all existing create/open/save/rename/delete flows.
- Deterministic timeline, AudioTrack, offline PCM, accepted 02A WAV export and 02B 9:16 MP4 export; native playback and sharing.
- The existing 8-language resource infrastructure (draft translations may remain marked `UNVERIFIED_TRANSLATION`).
- Exact historical Room user data and compatibility for pre-Song/legacy compositions and any unchanged Song snapshots.
- Existing approved original plasma artwork and useful loading/success Lottie assets.

The 12 built-in authored songs must remain **immutable originals**. Editing a song creates an owned mutable copy/draft, never modifies the built-in registry. Export and playback must use edited data when an edit exists, not stale original catalog data. Full 02B long-export owner UAT remains separately open: do not claim it is newly passed merely because short clips render.

---

## 3. MANDATORY FUNCTIONAL DELIVERABLE — ADVANCED MUSIC EDITOR

### 3.1 Editor entry and user journey

Provide an obvious, functional entry from **Song Detail / Use This Song / Composer** to **Edit Arrangement**. Native user journey:

`Songs → select Song → Use This Song → Composer → Edit Arrangement → edit note/phrase/section → Audition → Undo/Redo → Save/Save as New → Reopen → Export WAV/MP4`.

No decorative or dead-end buttons. If editing a built-in song, clearly show that changes apply to **My Version** and leave the built-in song intact.

### 3.2 Note editing — genuine data mutations

Implement a practical touch-friendly Note Editor with:

- Select a section, then view a readable timeline/step/piano-roll or equally effective music-note representation.
- Add note and add rest where allowed.
- Delete note/rest with confirmation only when needed.
- Change pitch (including intuitive semitone movement), onset/position, duration, velocity/dynamics when supported by the actual model.
- Reorder/move notes within valid boundaries; avoid gesture conflict with scrolling, allow accessible explicit controls as an alternative.
- Musical grid/snap and clear selection/active-edit feedback; display meaningful musical values.
- Validate sections, total duration, overlap rules/allowed polyphony, rests, number of notes, bounds, precision and negative/zero duration cases. Define and document policies, not silent clipping.
- Long-press or selection actions should not corrupt audio or trigger false edits; controls must be comfortably touchable.

### 3.3 Phrase editing

Implement actual phrase operations on structured score data:

- Select/create a phrase or a clearly defined note range.
- Duplicate/copy, paste/insert at a valid time or section, and delete/clear.
- Reposition/transpose a phrase if feasible and consistent with the data model.
- Safe validation and an explicit action for replacing existing events if collision rules require it.
- Phrase operations must participate in Undo/Redo, actual playback, persistence and export.

### 3.4 Song section editing

Four baseline labels must remain clear and navigable:

`Intro`, `Main A`, `Variation B`, `Outro`.

- Edit note content of each section, not merely rename headings.
- Display section duration/time offsets and allow a user to move/duplicate notes/phrases between sections.
- Support section arrangement/edit flow within existing immutable score architecture. If section order or duration must remain constrained for compatibility, provide clear user-facing rules and document them honestly; do not simulate reorder if data does not change.
- Maintain meaningful playback boundaries and loop/export behavior across section transitions.
- Prevent accidental loss when leaving with unsaved edits; native premium Save/Discard/Keep Editing dialog.

### 3.5 Undo / Redo

- Minimum **30 successive reversible changes** per editor session with deterministic behavior.
- Track note, phrase, and section changes; include modifications to durations/velocity where implemented.
- Undo and Redo restore the exact score state, not only visible controls.
- New edits clear redo after a branch.
- No stale history leaking into a different song; explicit behavior after Save/Restore/reopen documented.
- Keyboard shortcuts where sensible (hardware keyboard) and accessible explicit buttons.
- Tests for 30+ steps, undo-after-paste, redo branching, invalid edits, navigation and process recreation boundaries.

### 3.6 Live Preview and timeline integrity

- Preview the current in-memory edited score via **the same 20-instrument synth and deterministic scheduling system** used elsewhere.
- On edit, do not spawn multiple AudioTracks or leave overlapping voices; manage transport pause/resume/stop, lifecycle, and audio focus.
- Playback, offline WAV and offline MP4 must agree on notes, timing, articulation, tempo, arrangement boundaries and end conditions.
- Use one frozen immutable snapshot per export; editing during an active export must follow the existing global export gate/lifecycle policy.
- If musical arrangement format needs evolution, use versioned serialization, safe fallback, and non-destructive migration. Existing owner data must remain intact.

### 3.7 Save / Reopen / Save as New / Export

- Save edited owned arrangement to Room safely without changing built-in catalog IDs or existing legacy records.
- Save as New must generate unique ID and preserve original source creation.
- Reopen after application restart must restore all note/phrase/section edits and related animation/instrument/palette/tempo settings.
- WAV and MP4 export must render the **edited version** (not the original Song score), at the approved supported durations.
- Verify at least one edited score produces observably different PCM than the unedited source, with matching WAV and MP4 scheduling.
- Keep export destination, sharing, progress/cancel/retry and media publication behavior from 02A/02B.

---

## 4. MANDATORY PREMIUM VISUAL REDESIGN — NOT OPTIONAL POLISH

### 4.1 Desired visual character

**Visual identity:** `Hyper Magenta Drive — Premium Editorial / Futuristic Music Instrument`.

Retain locked accent foundations:

- True Black `#000000` as deep foundation, not the only background everywhere.
- Magenta `#FF2BB5` (primary signature).
- Ultraviolet `#8854FF` (depth/secondary).
- Cyan `#19F1FF` (sparse interactive/technical accent).
- Gold `#FFCF58` (rare decorative highlight).

Add carefully selected **near-black graphite/indigo/plum surfaces**, off-white text and subdued secondary text; document final token choices. Do not blindly apply an exact 80/15/5 formula—use visual hierarchy and verified contrast. The result must feel like a refined creative instrument: restrained, distinctive, sophisticated, not a collection of AI-looking gradient cards.

Unacceptable outcomes:

- Replacing every rectangle with the same plum gradient and bigger radius.
- Neon color used equally on every button, icon, heading, divider and card.
- Random particle backgrounds, full-screen stock galaxies, inconsistent glows or 3D artwork without purpose.
- Tiny controls hidden under a visually attractive but unusable Composer.
- Generic Material dialogs/text fields/selectors left unstyled alongside custom hero cards.

### 4.2 Required UI audit and comparison

Audit at least **Home, Songs Library, Song Detail, Templates, My Creations, Settings, Composer, Expanded Player, Export WAV/MP4 states, all dialogs/popups/selectors, and new editor**. For each, record:

- Actual before screenshot or native screen state.
- Problem / severity / intended improvement.
- Exact reusable component or asset changed.
- After screenshot captured from native app, matched screen and viewport.
- Readability, contrast and touch-target result.

**Owner requirement:** visibly stronger visual execution than 03A. Do not present a pure token rename as a visual overhaul.

### 4.3 Design tokens and component foundations

Create or rationalize one reusable Compose visual system:

- Background and tiered surface tokens; text, disabled/error, accent, outline/stroke roles.
- Typography hierarchy with editorial confidence, readable body copy, consistent sentence/title casing.
- Spacing rhythm, touch targets, card radius variants, strokes, elevation/glow rules.
- Gradient usage rules: **CTA/rare featured accent only** rather than as every card fill.
- Press, focused, selected, loading and disabled states, and Compose semantics for accessible navigation.
- Premium button, segmented control, text field, slider, chip, icon button, bottom dock, modal/sheet, toast/status, song card and editor panel styles.

Do not remove native semantics, contrast, scroll, font-size flexibility or dynamic insets to achieve the look.

### 4.4 Card and navigation redesign

Create role-specific rather than identical cards:

- **Home hero**: dramatic but focused visual, clean message and CTA.
- **Song card**: rhythm/editorial metadata, compact artwork preview, preview state, favorite and Open CTA.
- **My Creation**: artwork thumbnail, timestamp, status, direct actions with useful hierarchy.
- **Templates**: actual representative motion geometry; not fake card art.
- **Settings groups**: refined low-contrast structure, functional submenu affordance.
- **Composer controls**: compact instrument-panel styling; visual canvas remains the primary focus.
- **Editor**: high-legibility timeline and contextual controls, not generic form cards.
- **Dialogs/sheets/menus**: custom layered surface, focus control, padding and real safe-area support.
- **Bottom navigation**: cohesive premium dock, clear active state, no giant glow pill or visually noisy border.

Text should look deliberate and readable at 360/393dp and 1.0/1.3 font scales.

### 4.5 Background art and original asset creation

The owner dislikes extensive flat-black emptiness, but still wants dramatic depth. Build a **screen-specific atmosphere system** that preserves legibility and is restrained. Produce and integrate original optimized assets where justified:

- `bg_home_premium.webp`
- `bg_songs_premium.webp`
- `bg_composer_premium.webp`
- `bg_settings_premium.webp`

These are semantic requested export names; organize alongside SVG/editable masters and the actual resource conventions. May add tailored library/editor/sheet variants when they materially improve quality. Keep gradients/artwork away from key body-text and tap targets; do not repeat one giant image stretched across all screens. Consider multiple densities, transparency and decoding/memory costs. The Composer visualization region should remain **predominantly dark and clean**.

**Asset production guidance:** When a legitimate in-project image generator is available, create first-party assets with original prompts/provenance. If it is unavailable, create polished original SVG/vector/Compose drawables and render WebP locally using available tools. Never pretend an image generator was run. No direct competitor media, third-party watermarked art, purchased font redistribution, or non-authorized copyrighted imagery.

### 4.6 Iconography, illustration and useful Lottie

Build a **coherent functional icon family**, not random icons with mixed stroke weights. Prioritize an original/restyled vector icon set for:

Songs, Favorites, Search, Export, Audio, Visual, Instrument, Palette, Save, Share, Settings, Privacy, Terms, About, Edit Note, Phrase, Duplicate, Undo, Redo, Section, Close, Back, Play/Pause.

SVG/vector sources should be editable, consistent in viewport/stroke/corner treatments, with Compose resource integration and stable semantic labels. Reuse suitable accessible icons where necessary; do not produce many irrelevant decorative icons simply to hit a count.

Optional **1–2 meaningful Lottie microinteractions** (e.g. editor preview action or successful arrangement save) only if they improve experience and can be rendered smoothly offline. Existing export Lottie should stay intact. Do not use animation as a replacement for real progress/logic.

### 4.7 Composer and full-screen player

Improve controls to resemble a creative music studio:

- Compact, readable transport and mode controls; distinct Play/Pause, Reset, Save, Export hierarchy.
- Discoverable entry to the Note/Phrase/Section editor, with clear state (original song vs edited own copy).
- Quality native sliders, segmented modes, instrument/animation/palette selectors; do not regress live input during drag.
- Premium canvas framing without shrinking ball trajectories or clipping controls.
- Expanded player remains immersive, with clear show-controls/exit behavior and safe system insets.
- No loss of preview or music when irrelevant UI recompositions occur.

### 4.8 Research-grounded visual reasoning

Consult actual project references and credible design guidelines about dark-theme contrast, color-role hierarchy, component states, mobile touch targets, and motion restraint. Record links/references and how each materially influenced your design. These are principles, **not permission to copy a UI**. Design changes should be evaluated against before/after native evidence and owner feedback, rather than a subjective “looks premium” claim alone.

---

## 5. PERFORMANCE, DEVICE AND ACCESSIBILITY GATES

- Preserve current Kotlin/Compose architecture; no WebView substitute.
- Screen tests at **360dp/393dp × 1.0x/1.3x fonts** for major redesigned screens, dialogs and the editor. Also test landscape and keyboard opening where practical.
- Avoid overdraw, excessive compositing layers, expensive full-resolution artwork decoding, runaway Lottie or frame-rate drops in the GL Composer.
- Buttons and menu states need accessible labels, color contrast and tap affordance. Validate TalkBack on principal editor actions if available; report NOT RUN otherwise.
- UI remains usable offline. No API/key/cloud/backend dependency introduced.
- Preserve import/export/lifecycle/global gate policies including Cancel and no overlapping exports.
- UI must not hide important tools below bottom navigation or system bars; verify scroll behavior in 360dp.
- Ensure Home, Songs, Composer, Room, WAV, MP4 remain stable after theme changes.

---

## 6. EXECUTION ORDER — SHIP ACTUAL CODE

1. Inspect baseline and record fingerprints/hashes, current tests, screenshot before-states; audit UI and derive implementation plan.
2. Implement immutable edit model, validation, note/phrase/section operations, undo/redo, serialization compatibility.
3. Implement actual editing UI and route; wire audition, save/reopen, lifecycle and unsaved-changes flows.
4. Prove edited score differs from source in live output and deterministically exports WAV/MP4.
5. Implement token/component architecture and native premium redesign across named screens; create/integrate optimized original artwork/icons and useful micro-motions.
6. Capture **matched before/after screenshot evidence** and verify visual improvements, not simply asset presence.
7. Fix build/runtime errors, run tests and native smoke/regressions, build real installable APK, package changed-only DELTA ZIP.
8. Report remaining limitations honestly and **STOP** for owner review.

Prioritize complete working flows and correctness over huge speculative visual asset libraries. If some work is incomplete, deliver highest quality actual implementation and mark **PARTIAL**, with an explicit list of shortcomings; do not fabricate PASS.

---

## 7. ACCEPTANCE GATES

### Functional must-pass

- Real add/edit/delete/move note, with clear pitch, duration and rhythm effect.
- Real copy/duplicate/paste phrase and editing across valid sections.
- Four-section editor actually mutates score data; documented reorder/boundary constraints.
- 30 consecutive Undo/Redo actions restore exact states; branching correctly clears redo.
- Live audition works with no overlapping stuck audio.
- Save, reopen, save-as-new survive app restart and preserve original 12 catalog songs and user records.
- Export edited song WAV 30s and MP4 15s, verify note changes propagate into both; regression on unedited 02A/02B flows.
- All prior 19 animations, 20 instruments, 8 palettes, 19 templates and 12 songs still work.

### Visual must-pass

- Matched native BEFORE/AFTER evidence for at least Home, Songs, Song Detail, My Creations, Settings, Composer, dialog and advanced editor.
- Updated distinct card design; menus/dialogs/selectors no longer look like accidental stock defaults.
- Better controlled color hierarchy, subdued non-CTA glow, cohesive professional brand iconography.
- Original background asset treatment implemented and documented; not just files generated and unused.
- New editor is genuinely premium **and usable**, not merely decorative.
- 360/393dp and 1.0x/1.3x font QA; no clipping, overlaps or invisible controls.

### Engineering must-pass

- `:music:test` / app build and `assembleDebug`, `lintDebug` exit 0; report actual test counts and warnings.
- Real native emulator smoke on `POCO_F5_PRO` if available; report serial/Android API and tested scenarios.
- Owner data preservation checked non-destructively. No uninstall/clear-data/wipe.
- APK file is real, installable, signed as existing debug variant, and hashed.
- DELTA ZIP is changed-only (ADD/MODIFY/DELETE explicit), project-relative safe paths, CRC, SHA-256 manifest validation, no competitor data or secrets.
- No Git operations.

The term PASS only applies when **all applicable required phase outcomes** are demonstrated. Otherwise PARTIAL, with owner UAT always pending until owner tests the delivered APK.

---

## 8. REQUIRED HANDOVER

Use:

- `docs/reports/phase_03b_r1/`
- `handover/phase_03b_r1/`

Provide:

1. `01_PHASE_03B_R1_IMPLEMENTATION_AND_UI_REPORT.md` — executive summary, audit, real features.
2. `02_MUSIC_EDITOR_MODEL_AND_HISTORY_ADR.md` — event model, validations, Undo/Redo, schema compatibility.
3. `03_PREMIUM_UI_SYSTEM_AND_BEFORE_AFTER_AUDIT.md` — color token table, visual decisions, reference links, before/after mapping.
4. `04_BUILD_TEST_NATIVE_REGRESSION.md` — exact commands, test counts, representative actual logs/results.
5. `05_OWNER_POCO_UAT_CHECKLIST_ID.md` — Indonesian manual UAT; editor, 12 songs, visual, WAV/MP4.
6. `06_ASSET_PROVENANCE_AND_INVENTORY.md` — generator/tool used (or manual SVG), original masters, formats, alpha/pixel quality, file sizes/licenses.
7. `07_NEXT_PHASE_HANDOFF_AND_OPEN_ITEMS.md` — readiness, known issues, future backlog, no unsupported PASS.
8. Before/after PNG/WebP native evidence plus editor interaction screenshots, contact sheet; optional first-party audio/video proof.
9. Real debug APK under `handover/phase_03b_r1/`, with exact bytes/hash and original debug package/certificate compatibility.
10. `DELTA_MANIFEST.csv`, `DELIVERY_INTEGRITY.json`, and `PHASE_03B_R1_ADVANCED_EDITOR_PREMIUM_UI_DELTA.zip` containing only genuinely new/changed first-party source/assets/docs (no APK inside ZIP unless explicitly justified; report exception).

Protect existing files not related to 03B; do not bundle private owner database, competitor archives/JPEG/OGG, Gradle/IDE caches, emulator snapshots, keystores, credentials or paid assets.

Final Codex response (Indonesian preferred):

- `PHASE 03B-R1 — PASS / PARTIAL / FAIL`
- Actual functionality delivered and evidence.
- UI changes plus before/after references and asset provenance.
- Audio/export/storage regression status.
- Test/build/lint and native emulator status.
- APK path, bytes and SHA-256; DELTA ZIP path, bytes and SHA-256.
- ADD/MODIFY/DELETE counts and preservation result.
- Current Git state.
- Owner UAT still pending; known limitations and next-phase suggestion.
- **STOP at PHASE 03B-R1; wait for owner UAT/approval.**

---

## 9. FUTURE BACKLOG — DOCUMENT, DO NOT IMPLEMENT NOW

Do not silently drop mandatory future modules: Hand Music Camera, Face Music Camera (on-device expression-based music control, not emotion diagnosis), AdMob, 8-language proofreading, legal and Play Store release, 1080p MP4 improvement, accessibility/device compatibility and complete long-duration MP4 QA. No camera, monetization or release-signing work is authorized in this phase.

## BEGIN

Inspect the actual workspace and **execute PHASE 03B-R1 in full**. Preserve the accepted 03A baseline. Stop after handover, no Git mutation and no automatic next phase.
