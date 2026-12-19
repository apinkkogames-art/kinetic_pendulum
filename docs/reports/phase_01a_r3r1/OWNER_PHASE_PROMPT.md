# KINETIC MUSIC: PENDULUM — CODEX MASTER EXECUTION PROMPT
## PHASE 01A-R3R1 — FINAL OWNER-LOCKED FULL MUSIC, ANIMATION, PALETTE & TEMPLATE IMPLEMENTATION

**Workspace:** `D:\PROJECT\KINETIC_PENDULUM`

**Execute ONE phase only.** This complete prompt **SUPERSEDES ALL earlier R3R1 prompts**, including `CODEX_PHASE_01A_R3R1_AUDIO_AND_4_DISTINCT_PATTERNS_REMEDIATION.md` and previous versions of `CODEX_PHASE_01A_R3R1_FULL_MUSIC_ANIMATION_PARITY.md`. **Execute only this file as one task.** If prior R3R1 edits already exist, inspect and carry them forward without resetting or overwriting valid owner work.

**Explicit owner authorization / acceptance:** The owner rejected the R3 UAT on product quality, although Home, navigation, Settings, native Composer, real-time sliders, dialogs and persistence passed. Owner now explicitly demands a broader scope than the initial four-pattern remediation: **19 real animation modes, an Animation configuration selector in the Composer for EACH template, a Color Palette system, 19 distinct instrument families, and a richer set of ready-to-play templates/presets**, using the competitor screenshots already stored under `design\reference\competitor` as read-only functional/quality reference. Audio loudness and musicality remain blocking P0. No WebView, dead buttons, fake patterns, or template thumbnails that all resolve to the same central fan.

**Target:** Alpha trajectory toward November 25, 2026. This is a substantial phase; if constraints prevent full implementation, implement as much real functionality as possible and report PARTIAL honestly with an exact per-feature matrix. Never substitute labels, color changes, or promises for actual instrument/pattern functionality. Owner UAT may not be self-approved.


---

## COVERAGE CHECKLIST — OWNER DECISIONS (READ BEFORE ANY CODE)

**This single file is the definitive R3R1 execution specification.** Do not combine it with the superseded four-pattern R3R1 prompt. The owner rejected R3 product acceptance, not the entirety of the R3 premium UI. Preserve the five areas the owner passed: Home/Templates/My Creations navigation and presentation, Settings/submenus, Composer/Expanded Player, responsive drag sliders, and Save/Reopen/dialogs.

| Previous discussion / owner decision | Required deliverable in THIS phase | Gate |
|---|---|---|
| 40 supplied competitor design captures | Examine `design/reference/competitor` files/ZIPs, catalog evidence and compare design breadth; original implementation only | Audit |
| Four existing templates look almost identical | **Fix default real GL geometry**: Magenta Current→Pendulum, Glass Garden→Flower, Violet Cascade→Wave, Cyan Constellation→Orbit | **P0 BLOCKER** |
| Animation control absent | Add selectable **Animation** for every template and saved composition, in Composer; preserve after save/reopen | **P0 BLOCKER** |
| Fifteen competitor animation categories shown | Implement these 15 categories plus 4 new original geometries = **19 real native modes** | **P0 BLOCKER** |
| Four existing presets are too few | **19 built-in, playable, differentiated templates**, including the original four (not replaced) | Required |
| Instrument choice severely limited | **19 distinct instrument families + existing Warm Glass = 20** selectable programs | Required |
| Audio extremely quiet on POCO | Diagnose end-to-end Android/emulator/Windows playback **and** improve musical character, not just RMS/gain | **P0 BLOCKER** |
| Animation color missing | Dedicated **Color / Color Palette** control; >=8 actual palettes incl. gradients/rainbow, applied to GL and preview, saved | **P0 BLOCKER** |
| Complete composer configuration | Working Balls, Root Key, BPM, Delta, Scale, Animation, Instrument, Color; retain Volume and Glow | Required |
| R3 polished UI was accepted | Do not overwrite Home, Settings, My Creations, dialogs, navigation or Expanded mode with default system controls | No regression |
| Old owner creations must survive | Backward-compatible Room + JSON, original IDs/timestamps/values preserved; update and Save as New work | **P0 BLOCKER** |
| Evidence and owner testing | APK, actual native videos/screens, program evidence, report, manifest/DELTA, owner UAT remains pending | Delivery |

**Future mandatory roadmap — NOT authorized for implementation by THIS R3R1 prompt:** WAV audio export, MP4 vertical 9:16 export, complete Songs library, Hand Music Camera, **Face Music Camera** (smile/blink/eyes/head movement → music), AdMob, additional Lottie/motion polish, final legal/store release and full localization proofreading. These must be listed in `09_OPEN_ITEMS_AND_NEXT_PHASE.md` so they are not forgotten, but do not silently expand this phase into export, camera, billing, or release.

**Acceptance discipline:** If Codex cannot build all 19 genuinely distinct geometries or 20 audibly differentiated programs, it must report **PARTIAL**, not quietly shrink the number or rename duplicates. Any UI tile with no actual effect, fake color switch, fake audio or placeholder animation is unacceptable.

---

## 0 — REQUIRED WORKSPACE PREFLIGHT

1. Read `AGENTS.md`, `README.md`, relevant `docs/authority/`, `design/authority/`, the latest R1, R2, R3 ADRs/reports, and existing product SRD/system design. Record a new scoped authorization ADR; do not silently rewrite historical protected documents.
2. Inspect the **actual files** before editing, particularly:
   - `music/src/main/kotlin/com/kineticmusic/pendulum/music/Music.kt`
   - `app/src/main/java/com/kineticmusic/pendulum/audio/AudioEngine.kt`
   - `app/src/main/java/com/kineticmusic/pendulum/gl/PendulumSurface.kt`
   - `app/src/main/java/com/kineticmusic/pendulum/ui/PendulumApp.kt`
   - `app/src/main/java/com/kineticmusic/pendulum/ui/PendulumViewModel.kt`
   - `app/src/main/java/com/kineticmusic/pendulum/data/Storage.kt`
   - `app/src/main/java/com/kineticmusic/pendulum/ui/PremiumComponents.kt`
   - actual settings, theme and resource files. Paths above reflect the R3 handover; verify actual paths rather than inventing missing ones.
3. Inventory baseline SHA-256/bytes and existing Git state. Protect all existing R1/R2/R3 saved Room creations, schema-compatible JSON, app ID, artwork and owner reference files. **Never uninstall, clear app data or wipe records to make smoke tests pass.**
4. **MANDATORY competitor audit:** enumerate and visually inspect the supplied screenshots under `D:\PROJECT\KINETIC_PENDULUM\design\reference\competitor` including subfolders/ZIPs. The owner provided ~40 screenshots; inspect them as sources of UX/functionality requirements, not pixels to copy. Specifically find evidence for:
   - Template cards and different moving geometry families; grouped categories/tags.
   - The **Animation selection/configuration dialog** in Composer (this was missed before).
   - Color swatches, gradient/rainbow palettes, instrument selector.
   - Balls, Root Key, Tempo BPM, Delta, Scale configuration.
   - Play/Reset and saving customized templates.
5. If original competitor `.apks` is present, inspect it **read-only** for evidence of instrument names and sound-design characteristics, but **never bundle, rip, sample, repackage or trace proprietary competitor audio, images, code or logos** in the new app. Do not present sample directory names as proof of legal redistribution rights. Do not copy competitor layout 1:1.
6. Produce `01_COMPETITOR_FEATURE_AND_CONFIGURATION_AUDIT.md` with screenshot filenames and observed/uncertain features. Different screenshots may show the same pattern; do not infer that 40 images = 40 unique modes.

---

## 1 — NON-NEGOTIABLE R3R1 FEATURE TARGETS

| Area | Required target | Strict acceptance |
|---|---|---|
| Audible music | Fix tiny sound on owner POCO_F5_PRO, restore enjoyable harmonic musical phrases | Owner can hear comfortably at ordinary system volume, no clipping, objective A/B evidence |
| Instruments | **19 genuinely differentiated instrument families**, plus preserve already implemented Warm Glass where possible (20 total) | Actually audible, selectable, compatible with all presets/saves; not 19 labels for four waveforms |
| Animation modes | **19 distinct native real-time OpenGL animations** | Recognizably different animated spatial trajectories/geometry, not palette/ball-count swaps |
| Animation configuration | **Chooser in Composer for every preset and custom composition** | Change any preset's pattern live, preview, Save, Reopen, Save as new; persistence backward compatible |
| Color Palette | Full selectable palette, gradients and rainbow/multicolor | Live native GL and thumbnails, saved/reopened, distinct from pattern selection |
| Template Library | **At least 19 built-in usable preset configurations** (four existing preserved) | Different preset-to-pattern/timbre/palette/musical configurations; every card previews real chosen geometry |
| Composer Controls | Balls, Root Key, Tempo BPM, Delta, Scale, **Animation, Instrument, Color**, plus current Glow/Volume | All real, accessible, non-placeholder, preserve R2 live slider behavior |
| UI preservation | Keep owner-approved R3 premium Home, Settings, cards, dialogs, navigation, expanded mode | No broad redesign or functionality/data regression |

**Important conceptual separation:**
- `AnimationPattern` = how balls/trajectories move and are rendered.
- `ColorPalette` = colors assigned to balls, trails and accents; changing it must NOT secretly change the physics or tune.
- `InstrumentProgram` = audio voice/patch triggered by music events; changing it must NOT silently change the pattern.
- `Composition` contains the chosen values; a `Template` supplies defaults, not a locked animation. **Any template can be customized in the Composer.**

---

## 2 — ANIMATION CONFIGURATION: REQUIRED COMPOSER UX

**Specific missing control identified in competitor screenshot:** The competitor shows a modal named `Animation`, with the choices `Pendulum`, `Half Disc`, `Disc`, `Bounding`, `Wave`, `Spiral`, `Roundabout`, `Tunnel`, `Orbit`, `Flower`, `Star`, `Heart`, `Infinity`, `Spoke`, `Fan`. Owner requires equivalent **capability**, with original visuals and modern branded UX, **plus four original additional modes**. The competitor may mark some variants Pro; this phase is not a paywall/monetization phase, so **do not invent a subscription or lock controls**.

### Required UI

- Add **Animation** as a first-class setting under Composer `Visual`, or provide a cohesive configurable section reachable from every template/player; it must be unmistakably visible, not buried behind an unrelated icon.
- The Animation chooser is a branded, scrollable, keyboard/large-font-friendly grid/bottom sheet with **mini animated/representative previews, readable names, and current-selection marker**. At minimum all 19 choices visible by scrolling. Do not reuse a generic default Android long popup.
- A template card opens Composer with that preset's exact animation selected. User can choose another animation without losing Balls/BPM/Delta/Scale/Instrument/Color or the current melody.
- Selected animation updates the **actual OpenGL position/trajectory calculation** and the matching Composer preview and My Creations thumbnails. It must not merely update a string or thumbnail.
- Pattern changes preserve transport continuity where sensible; reset only for explicit Reset/document load, and explain any audio/visual note-crossing coupling. No doubled notes or repeated AudioTrack recreation.
- Every animated mode must support 2–12 balls, normal and Expanded Player, 360/393 dp, and relevant screen lifecycle states. If geometry has circular/orbit modes, implement meaningful time-driven paths with the same authoritative music transport—not static wallpaper animation.
- Persist pattern ID in every `Composition`; backward compatibility default for previous R1/R2/R3 records = current classic fan. Unknown future pattern IDs need a documented safe fallback without destroying the original save payload.

### Nineteen original real animation modes

Names below are functional categories for specification, not demand to replicate the exact competitor implementation:

1. **Pendulum** — shared-pivot classic harmonic fan.
2. **Half Disc** — semicircular locus with distinct alternating radial sweeps.
3. **Disc** — full circular track with phase-spaced orbital markers.
4. **Bounding** — visibly bounded/reflected motion with consistent turning points.
5. **Wave** — horizontally organized propagating pendulum-wave profile.
6. **Spiral** — analytically moving particles along spiral/radial phase paths.
7. **Roundabout** — multi-ring carousel/rotating paths (first-party design).
8. **Tunnel** — perspective depth layers and inward/outward path traversal.
9. **Orbit** — elliptical offset orbital motion with individually timed arcs.
10. **Flower** — petal/rosette parametric trajectories.
11. **Star** — multi-point radial star geometry with phase modulation.
12. **Heart** — smooth heart-shaped parametric path, not a static heart icon.
13. **Infinity** — lemniscate / figure-eight flowing path.
14. **Spoke** — radial spokes with oscillating beads on different axes.
15. **Fan** — dual/alternating spread fan clearly distinguishable from #1.
16. **Aurora Ribbon** *(original additional)* — flowing parallel luminous ribbon arcs with multiple phase-offset nodes.
17. **Lissajous Loom** *(original additional)* — multiple distinct Lissajous crossings / woven paths.
18. **Tidal Interference** *(original additional)* — crossing wavefront geometry with 2D temporal interference.
19. **Helix Bloom** *(original additional)* — layered projected helix/petal bloom, distinct from ordinary Spiral and Flower.

Implement as real distinct geometries, e.g. shared mathematical `patternPosition(mode, index, phase, canvas)` + `patternTrail(mode,...)` families, with per-pattern bounding envelopes and sensible projection. Avoid 19 almost-identical fans or visual effects that make motion unrecognizable. When paths diverge from literal gravity-driven pendulums, describe the visualization as *kinetic music animation*, not a physically exact pendulum simulation. Keep trigger semantics musically well defined; note hits remain timeline-derived.

Require screenshot contact sheet with **19 native actual runtime frames**, plus **short native motion captures for a representative selection** and enough evidence to establish that the modes are animated, not only unique static thumbnails. Provide numeric geometry uniqueness/safety checks; don't claim real-device FPS from an image.

---

## 3 — COLOR PALETTE ANIMATION: FIRST-CLASS CONFIGURATION

The competitor has a dedicated Color selection. Implement an original premium color control inside the Composer (`Visual -> Color Palette`) accessible for **every template and custom melody**, using the approved theme foundation True Black + magenta/cyan/ultraviolet. Default app shell stays branded even if kinetic object colors change.

Required palette variants (minimum):
- **Hyper Magenta Drive** — house color mapping.
- **Laser Cyan** — cyan/electric blue accented.
- **Ultraviolet** — layered purple/magenta.
- **Gold Pulse** — warm gold/amber accent.
- **Aurora Gradient** — cyan → purple → magenta gradient.
- **Rainbow Spectrum** — multi-color per-ball mapping.
- **Pastel Dream** — gentle multi-color soft accents.
- **Monochrome Glow** — white/silver restrained kinetic mode.

For each palette:
- Show actual swatches/gradient preview and selected state.
- Apply to **balls, rods, trail colors, highlights, and miniature previews** with contrast-safe backgrounds; do not only recolor a settings label.
- Support live changes without breaking playback. Save palette ID alongside composition. On reopen, update thumbnails and renderer.
- Implement stable palette-to-index color assignment; make an explicit decision about whether colors are static per ball or time-cycling. If animated palette effects are used, ensure bounded, non-flashing color transitions and a reduced-motion-safe fallback.
- Keep glow intensity control separate from palette identity.
- Existing saved projects without palette field must reopen with a documented legacy-friendly default. No destructive DB migration.

---

## 4 — NINETEEN REAL INSTRUMENT FAMILIES + EXISTING WARM GLASS

**Owner complaint:** Current four procedural timbres are too few and too basic; music remains tiny at master max in `POCO_F5_PRO`. Instrument count and meaningful audible quality both matter.

Benchmark the competitor's observed **19 instrument names** (functional categories; build our own audio assets/algorithms), plus keep existing Warm Glass if feasible:

1. Piano
2. Electric Piano
3. Music Box
4. Celesta
5. Jal Tarang
6. Kalimba
7. Marimba
8. Xylophone
9. Glockenspiel
10. Tubular Bells
11. Steel Drum
12. Harp
13. Guitar
14. Koto
15. Sitar
16. Pizzicato Strings
17. Flute
18. Tabla
19. Synth
20. Warm Glass **(our existing custom additional program)**

**Do not claim sound-identical copies of third-party instrument samples.** Preserve existing legacy enum aliases (`NEON_PLUCK`, `CRYSTAL_BELL`, etc.) for safe historical JSON decoding, and map them to valid modern programs. Expand `InstrumentProgram`/Timbre schema non-destructively.

### Quality + implementation requirements

- Distinct audible character **per instrument**, using carefully designed additive/FM/physical-model-inspired synthesis and/or legally distributable first-party/CC0/public-domain recorded samples with proven provenance. No competitor OGG in source, APK, DELTA, outputs or sample bank. If external license rights cannot be verified, use original synthesis.
- Strong attack/body/tail and meaningful articulation, dynamics, pitched tuning, polyphony and release; allow instrument-specific envelopes and register. Tabla can be a percussion patch with explicit tuned/unpitched behavior and should not be deceptively labeled as pitched piano.
- Build at least one coherent melodic preset for each program; not 19 identical note sequences with renamed voices. A composer can intentionally assign one selected instrument to all balls, as the current model does, but arrangements must still be musically enjoyable.
- Keep note scheduling sample-aligned and independent of OpenGL frames; preserve R2 continuous slider changes and shared consumed-sample audio clock. No audio work on the Compose UI thread, bounded memory/polyphony, no clicky parameter changes.
- Preserve Volume 0=actual silence and keep master control 0–100. Avoid clipping, limiter pumping, excessive gain or forced modification of Android host/system volume.
- With 19+ timbres, support a scrollable, labeled **Instrument** chooser with real instrument audition/preview capability (if preview is safe with active timeline), highlight selected item, and avoid unusable crowded popups.

### Mandatory tiny-audio root cause analysis

**Do not merely increase gain** and call it fixed. Existing R2 PCM capture had roughly -13 to -9 dBFS RMS, but owner listening on POCO AVD remains extremely quiet.

On `POCO_F5_PRO`:
- Confirm correct R3R1 APK, AudioTrack attributes (MUSIC), encoding, channels, buffer, `AudioTrack.setVolume`, mute/duck/audio focus, output route, media stream volume/max, and `dumpsys audio` values.
- Inspect Windows Volume Mixer/output device **without changing system/host volume silently**; if host routing is the bottleneck, report owner-facing exact instructions. Compare against a known local non-competitor calibration WAV through the same endpoint at fixed media volume.
- Compare actual captured emulator PCM before/after instrument DSP changes using a few representative presets. Measure RMS/peak, clipping count, approximate LUFS/spectral balance if feasible. These numbers do not certify heard loudness.
- Confirm **audibility with a real output endpoint** or honestly mark listening pending. Do not claim the app is fixed from PCM metrics alone. Record P0 app-side cause vs external endpoint limitations.
- Musical phrasing must be audible as music, not sparse short sound effects. Use original harmonic contour, arpeggiation, controlled overlapping tails and proper register, all tied to actual timeline events. Avoid a looping prerecorded background song unrelated to motion.
- Test low/high BPM, 2/8/12 balls, Master Volume 0/50/100, start/pause/resume/reset, background/audio focus, switching instruments while running, and absence of sustained stuck voices.

Provide short **genuine emulator output** QA captures covering a representative group plus an inventory table for **all 19 required programs**; every program must have verified distinct patch/sample identity. If full program QA cannot be completed, report actual incomplete scope and **PARTIAL**, rather than presenting four sounds as 19 instruments.

---

## 5 — NINETEEN PLAYABLE BUILT-IN TEMPLATE CONFIGURATIONS

Retain these exact existing four user-facing starter templates and their stable identities where applicable:
- Magenta Current
- Glass Garden
- Violet Cascade
- Cyan Constellation

**MANDATORY RETROFIT OF THE FOUR EXISTING TEMPLATES — BLOCKING P0:** Their current R3 default geometry is nearly the same fan. This is the precise owner-rejected behavior and MUST be replaced in the actual OpenGL animation code and actual per-template preview; changing only the thumbnail, color, balls, tempo, note scale or instrument is NOT sufficient. Preserve their user-facing names and stable preset IDs, but change their built-in **default** `AnimationPattern` as follows:

| Existing built-in template | Mandatory DEFAULT real animation | Required visible motion difference |
|---|---|---|
| **Magenta Current** | **Pendulum** | Classic shared-pivot harmonic fan; preserve its identity as the traditional reference |
| **Glass Garden** | **Flower** | Moving petal/rosette trajectories, recognizably curved and multi-lobed, not a shared-pivot fan |
| **Violet Cascade** | **Wave** | Horizontal propagating wave arrangement with phase-offset movement, not a shared-pivot fan |
| **Cyan Constellation** | **Orbit** | Offset elliptical orbital trajectories with distinct moving nodes, not a shared-pivot fan |

**All four MUST look different at runtime before any new preset work can be judged complete.** They must also have intentionally differentiated *instrument, pitch register, tempo, scale and palette defaults*, while allowing end users to change all these settings independently. These four are not simply four different colors applied to the same fan. On opening each card, the Composer Animation chooser must display the corresponding selected pattern; animation mode must determine actual ball positions/trajectories, and its matching thumbnail must be derived from the same geometry implementation. Verify with **four separate native runtime motion clips**, not a set of four static thumbnails. Once loaded, a user can freely change Animation/Instrument/Color, then save or Save as new. Do not silently rewrite existing owner-saved compositions: legacy saved creations default to the old classic fan when they lack a pattern ID.

Add **at least 15 other original built-in presets**, for at least **19 presets total**. Give each template its own combination of animation pattern, note scale, balls, tempo, delta, root, instrument and color palette. **MANDATORY: assign all 19 different AnimationPattern IDs once each across the 19 built-in presets** (the four mappings above are fixed). This is a hard acceptance requirement, not a suggestion. Each pattern must be independently selectable for any template later. Assign distinct per-template instrument defaults as broadly as available, and ensure varied musical arrangements.

Mandatory template metadata:
- Stable internal preset ID (do not rely on display title as identifier).
- Localizable display title and short descriptive copy.
- `Composition` fields including `pattern`, `palette`, `instrument` and existing legacy fields.
- Category tag(s) such as **Relax / Groove / Hypnotic / Classic**; group filtering actually works if displayed.
- Real geometry preview (Compose thumbnail) consistent with actual OpenGL mode.

Make the library scrollable, performant and consistent with approved premium R3 UI. Do not create 19 screenshots pretending to be 19 playable presets. Tapping a card must open the actual configured Composer, allow modification of Animation / Instrument / Color and save a custom project while leaving built-in templates read-only.

**Save/Reopen contract:** Room and any JSON codec must preserve every field for new compositions. Older R1/R2/R3 creation records missing new fields must still open with meaningful defaults; preserve IDs, original titles, timestamps, previous volume and synth choices. `Save as new` must copy all animation/palette/instrument fields. Do not wipe local storage or invent a destructive migration.

---

## 6 — COMPOSER CONFIGURATION MENU (EXPLICIT MISSING FEATURE)

The competitor shows **eight** high-level controls; preserve or implement equivalent functional coverage in our premium native layout:

1. Balls (existing; live)
2. Root Key (existing)
3. Tempo BPM (existing; live)
4. Delta (existing; live)
5. Scale (existing)
6. **Animation** (NEW, all 19)
7. **Instrument** (EXPANDED, 19 benchmark families + existing Warm Glass)
8. **Color** (NEW palette picker)

Preserve existing Master Volume and Glow Intensity in Sound/Visual settings. Controls should be reachable in both ordinary and expanded editing experience (expanded canvas can initially offer `Show controls`, no need to overlay the entire editor while immersive).

Use premium themed Compose sheets/tiles, optional small accurate interactive previews, obvious current-selection state, descriptive labels, and a compact but accessible hierarchy. Do not overload the main animation canvas with gigantic fixed panel. Do not regress live BPM/Balls/Delta slider responsiveness. A selected template's Animation/Instrument/Color must be shown accurately on opening.

---

## 7 — ARCHITECTURE / PERFORMANCE / ACCESSIBILITY

- Maintain pure-Kotlin composition and timeline domain in `:music`; Android audio adapter in `:app`; OpenGL ES native visual pipeline; Room/DataStore intact.
- Prefer small declarative registries for `AnimationPattern`, `ColorPalette`, `InstrumentProgram`, `TemplateCatalog`, backed by stable string IDs and versioned/default-safe decoding. Do not replicate 19 `when` branches in multiple UI/GL locations if a central registry + shared geometry abstraction can serve both.
- OpenGL renderer positions must be analytic functions of authoritative transport/sample time. Do not create 19 independently running clocks and do not use frame count as the basis for note events.
- A visually distinct kinetic mode may use projected non-pendulum curves; keep the sound trigger model documented and coherent. Every mode actually moves at runtime.
- Tune visual bounding boxes for 360dp, 393dp, tall POCO AVD, font 1.3, and expanded canvas. Prevent clipping, cover-up of Save/Back, and excessive controls consuming animation viewport.
- Stable FPS and safe GPU allocations: no allocating large vertex arrays per frame without bounds, reduce overdraw, avoid texture-heavy wallpapers within Composer.
- Retain localization structure for all existing eight supported locales. New visible labels must exist in English and the other locale catalogs as **UNVERIFIED_TRANSLATION** drafts if generated; ensure no MissingTranslation and correct fallback. No baked labels in animation assets.
- Use meaningful content descriptions, touch targets, reduced-flashing-friendly palette behavior, scrollable selectors and safe keyboard focus.
- Preserve R3 owner-PASS surfaces and data. No broad redesign, AdMob, Hand Music, Face Music, WAV/MP4 product export or release signing in this phase.

---

## 8 — DELIVERY ORDER & HARD GATES

**This is an implementation phase, not an isolated design/mockup phase.** Run it in the following order:

1. Baseline and competitor feature/configuration audit, then audio root cause diagnosis on POCO. Record preliminary cause/evidence.
2. Implement pattern/palette/instrument/domain registries plus backward-compatible storage codec and focused tests.
3. Implement Composer Animation/Instrument/Color settings, actual GL geometry for **all 19**, matching native previews, live colors, and save/reopen.
4. Expand instrument bank to **19 requested families + preserve Warm Glass**, fix audible music and quality, expand template catalog to 19 configured presets.
5. Verify important selected mode/instrument/palette combinations in real Android app; prove no visual identity collapse or regression to R2/R3 controls, save, Settings and navigation.
6. Build APK, capture actual native evidence, package source-only DELTA ZIP with audit and hashes, stop for owner UAT.

**Quality-first rules:**
- **P0** = audible music problem; 19 actual pattern geometries; **mandatory four-template mapping Magenta Current→Pendulum, Glass Garden→Flower, Violet Cascade→Wave, Cyan Constellation→Orbit, each with visibly different real animated movement and four native motion proofs**; template-specific editable Animation choice; palette; persistence; existing data preservation.
- **P1** = complete 19 family instrument quality and 19 accurate presets; polish, all-language draft strings, extensive QA evidence.
- Any incomplete required item must be marked **PARTIAL**, with exact counts (`implemented/19`, `verified/19`) and a recommended corrective follow-up. The owner explicitly requested the full breadth; Codex may not redefine the target down to four, or claim PASS on an incomplete bank.

### Minimum truthful verification

- Run actual Gradle wrapper `:music:test :app:assembleDebug :app:lintDebug` and report exit codes, 0 lint errors, test counts and unresolved warnings.
- JVM checks: deterministic event ordering/time, no duplicate crossings on change, finite/no clipping PCM over representative programs, pattern geometry finite and bounded, uniqueness of all 19 position functions at sampled phases, legacy codec decoding, palette stable mapping, new save round trip.
- ADB install/launch the **correct `POCO_F5_PRO` AVD** when available, detect serial first if multiple AVDs. Use `adb install -r`, no owner-data deletion.
- Preserve/check R1/R2/R3 existing Room records and identity. UAT representative cases: change preset `Animation` to another mode, color/instrument; play, save, reopen; change again, `Save as new`, old template remains unchanged; repeat in Expanded Player.
- Screenshot/contact sheet of **all 19 modes** from native runtime (not mockups), **19 templates**, representative actual animated videos/screens, palette comparison, menu selection, master volume/route diagnostics and distinct audio program evidence.
- Any media labeled as QA evidence is not a WAV/MP4 export feature. Do not fake screenshots, audible output, tests, or owner acceptance.
- No release build/paid dependencies or online service without explicit owner approval.

---

## 9 — REQUIRED HANDOVER FILES

Create under `docs/reports/phase_01a_r3r1/`:

1. `01_PHASE_01A_R3R1_FULL_MUSIC_AND_ANIMATION_REPORT.md`
2. `02_COMPETITOR_FEATURE_AND_CONFIGURATION_AUDIT.md` (include screenshot filename evidence; no competitor media in ZIP)
3. `03_POCO_AUDIO_ROOT_CAUSE_AND_AUDIBILITY.md`
4. `04_19_ANIMATION_GEOMETRY_REGISTRY.md`
5. `05_19_INSTRUMENT_AND_PALETTE_CATALOG.md`
6. `06_COMPOSITION_SCHEMA_AND_TEMPLATE_MIGRATION.md`
7. `07_BUILD_NATIVE_SMOKE_AND_TESTS.md`
8. `08_OWNER_UAT_CHECKLIST_ID.md`
9. `09_OPEN_ITEMS_AND_NEXT_PHASE.md`
10. `DELTA_MANIFEST.csv`
11. `evidence/` real native screenshot grids, measurement logs, permitted original audio QA, output, geometry and template matrices.

Handover artifacts under `handover/phase_01a_r3r1/`:

- `Kinetic_Music_Pendulum_01A_R3R1_debug.apk`
- `PHASE_01A_R3R1_FULL_MUSIC_ANIMATION_DELTA.zip`
- `DELIVERY_INTEGRITY.json` with **closed** archive and APK bytes/SHA-256 (outside ZIP)

The DELTA ZIP must contain **only added/modified first-party source/resources, required phase docs/evidence, and exact manifest** with safe relative paths and verified SHA-256. Exclude APK from ZIP, unchanged historical packs, all competitor reference media/APKS/OGGs, caches, private app databases, system/SDK files, secrets and keys. Maintain ADD/MODIFY/DELETE counts and CRC/manifest validation. No silent baseline changes outside authorized scope.

**Git policy:** NO `git init`, NO commit, NO push, NO reset, NO clean. Preserve owner data and protected original references. Report Git state honestly.

---

## 10 — FINAL STATUS / STOP

Return `PHASE 01A-R3R1 — TECHNICAL PASS / PARTIAL / FAIL`, always **OWNER UAT PENDING** until owner reviews.

In final response provide:
- exact count of **implemented real animation modes / 19**, and **verified / 19**;
- exact count of **audibly distinct instrument families / 19** (and separately Warm Glass), plus actual test/evidence status;
- exact count of **functional built-in presets / 19**;
- Animation selection, Color Palette, Save/Reopen and backward compatibility status;
- explanation of the quiet-audio root cause on POCO including which elements are app code vs Android/emulator/Windows host;
- actual Gradle commands/test results and native emulator status;
- APK and DELTA ZIP paths, bytes, SHA-256, changes, protected files, Git status;
- owner UAT checklist and precise blockers.

**STOP after R3R1 delivery. DO NOT start the next phase automatically.**

**Owner handover note (Indonesian):** State precisely which of the 19 animations and 20 total programs are REAL, individually tested, and audible; explicitly identify remaining weak timbres, emulator/system-volume blockers and any limitations. A numeric PCM volume result is not owner listening acceptance. Do not suggest deleting/reinstalling the application as a shortcut: update with `adb install -r` on `POCO_F5_PRO`, selecting the correct serial if multiple emulators run. Preserve old My Creations data.

**BEGIN PHASE 01A-R3R1 WITH THIS REVISED, FULL-SCOPE PROMPT.**
