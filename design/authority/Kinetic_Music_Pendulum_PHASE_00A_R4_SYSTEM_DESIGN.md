# PHASE 00A-R4 — HYPER MAGENTA DRIVE / TRUE BLACK
## Visual Design Authority Candidate + Android System Design (Owner Review)

**Project:** Pendulum Music Maker / brand **Kinetic Music: Pendulum**  
**Revision:** R4, 12 November 2026  
**Status:** `DRAFT_OWNER_REVIEW`, **NOT APPROVED / NOT LOCKED**  
**Design direction:** Owner memilih **Hyper Magenta Drive** (menggantikan palet teal–lime, Nocturne Sapphire dan opsi lain).  
**Authority:** keputusan owner dalam chat > SRD locked > UI/UX locked > arsitektur > competitor audit.  
**Primary HTML:** `Kinetic_Music_Pendulum_PHASE_00A_R4_True_Black_Prototype.html` (single-file, offline, concept visualization).  
**Production implementation:** Belum dimulai, tidak membuat project Kotlin, tidak menjalankan Codex, tidak mengubah Git.

---

## R4 OWNER OVERRIDES — authoritative for every later section

- Listing name final: **Kinetic Music: Pendulum** (23 characters). Do not reuse the working name Aureloop in new deliverables.
- App background, viewport underlay, status area, navigation root and empty spaces are **true solid black** `#000000`, no ambient gradients, space textures, starfield wallpaper, or colored vignette on the global app shell.
- All R3 magenta/cyan/violet/gold accent colors, hero/card gradients, note glow, CTA gradient, and feature layouts **remain intact**. Local glow around artwork and motion paths is retained; do not replace panels with flat black.
- Required future design assets and production rules live in `Kinetic_Music_Pendulum_PHASE_00B_ASSET_PRODUCTION_SPEC.md`. Its P0/P1/P2 asset matrix and owner gates supersede earlier teal-lime asset draft.
- **No Android code/Codex run authorized at this step.** Asset handover prompt only; owner decides when to run.

## 1. Product scope & interpretation

Aplikasi native Kotlin/Compose untuk membuat musik melalui pendulum dan animasi yang berinteraksi. Pengguna harus dapat memulai komposisi dengan cepat, mengatur suara + gerak di satu editor, menyimpan komposisi offline, lalu menghasilkan WAV dan MP4 vertikal 9:16 yang konsisten. Hand Music berbasis kamera dirancang sebagai **P2 parity**, bukan kewajiban dalam alpha dua minggu.

**Parity tidak sama dengan menyalin APK.** Layout, kategori dan kedalaman fungsi dijadikan acuan; source code, identitas, sampel suara, SVG, dan tekstur wajib orisinal/legal. Source audit APK 1.0.9 bersifat **static**; perilaku detil perlu runtime UAT. APK menunjukkan indikasi 19 instrumen/160 OGG, 15 pola melalui resource, artwork onboarding/home, GL renderer, dan Hand Landmarker. Tidak boleh menjadikan indikasi class/resource sebagai bukti kualitas fitur runtime.

**Milestone:** 14 hari target **alpha MVP** (12–25 November 2026), bukan full parity/Play release. Hal ini sangat agresif dan tergantung hasil technical spike; tidak menjanjikan semua fase selesai tanpa pengujian. Tidak ada deadline untuk Hand Music parity yang disepakati owner pada revisi ini.

## 2. Visual identity — locked selection pending owner visual UAT

### 2.1 Arah brand

- Signature: **Hyper Magenta Drive** — *hard neon cyberfunk*, bukan soft, pastel, glassmorphism yang terlalu tipis, atau rainbow acak.
- Kesan: music-first, kinetic, club-energy, neon plasma, creator-premium; tetap memiliki hierarchy dan ruang kosong yang cukup.
- Pembeda: visual energy berada di orbit/bola/trails, hero artwork, dan CTA prioritas; input form serta body text tidak semua glowing.
- Working brand dalam HTML: `Kinetic Music: Pendulum`; **nama dan logo final belum disetujui**.
- Gambar Home dan onboarding dalam HTML adalah **procedural concept visuals**. Final SVG/WebP belum diproduksi/disetujui. Jangan langsung mengekspor gambar konsep sebagai aset final Android.

### 2.2 Color tokens (canonical proposed)

| Token | Hex | Use |
|---|---|---|
| `ink-950` | `#000000` | Main application root/background/status bar |
| `ink-900` | `#000000` | Fullscreen canvas underlay (no gradient) |
| `surface-800` | `#151329` | Cards and form surfaces |
| `surface-700` | `#201839` | Elevated panels / bottom sheets |
| `stroke-muted` | `#443361` | Default strokes, dividers |
| `magenta-500` | `#FF2BB5` | Primary neon, hero light, CTA |
| `magenta-300` | `#FB5DD3` | Highlight text and light core |
| `cyan-400` | `#19F1FF` | Secondary light / particle contrast |
| `violet-500` | `#8854FF` | Gradient bridge, support lights |
| `gold-400` | `#FFCF58` | Rare rhythmic accent (do not overuse) |
| `text-primary` | `#FCFAFF` | Titles, controls |
| `text-secondary` | `#ADABD1` | Body / metadata |
| `error` | `#FF647E` | Error, destructive actions |

**Primary gradient:** `linear-gradient(118deg, #FF2BB5 4%, #9C49FF 52%, #19F1FF 100%)`. **CTA gradient:** `#FF2BB5 → #AF47FF` (more legible white button text). These are design references, not Android CSS: translated to Brush/Shader equivalents by Codex only after approval.

### 2.3 Glow system / rendering rules

| Layer | Effect | Constraint |
|---|---|---|
| L0 Ambient | Glow local inside hero/card/orbit art only | Global app background remains exact #000000 |
| L1 Art geometry | Outlined paths, rings, gradient strokes | Sharp base edge readable without bloom |
| L2 Halo bloom | Additive glow behind pendulum and rare selected controls | Default `medium`; device quality fallback |
| L3 Particle core | Hot, small, bright circles with white inner highlight | Not too many particles at once |
| L4 Accent impact | Flash / pulse timed to note event | Time-aligned; motion reduced if user requests |

**Do not:** put glow behind every label; use three saturated hues at equal strength in every card; use noisy AI-style fantasy illustrations; let blur reduce legibility or frame rate. Use fine strokes, negative space, clear type hierarchy, and selective light.

### 2.4 Typography / spacing / accessibility

- Typography: system sans as offline fallback, with an optional **licensed font** to be selected in asset phase; avoid unlicensed APK font copying. Header 28–32sp semibold/bold; card titles 14–18sp; body 12–14sp minimum context-dependent, final Android should meet accessibility and user font-scaling requirements.
- Numeric settings use tabular figures; never rely only on color to indicate state.
- Spacing scale: 4/8/12/16/20/24/32dp. Surfaces radius 12/16/24/28dp; CTA target ≥48dp.
- Device safe areas, keyboard overlap and back navigation documented in screen state contracts.
- `Reduce Motion`: reduce ambient motion, remove decorative pulsing and particles while preserving meaningful feedback and audible music; `Glow quality`: high/medium/low/off for performance.
- Dark is the approved **direction**; complete Light Mode is **not included in two-week alpha unless owner explicitly requires it**.

## 3. Complete screen map & parity coverage

Legend: **I** interactive HTML state; **V** visual simulation only; **N** native behavior pending.

| SRD screen | UX target | HTML R3 | Production milestone | Notes |
|---|---|---|---|---|
| UX-00 Splash | branded startup, non-blocking | Not represented as timed splash | P1 | Must avoid waiting for ads |
| UX-01 Language | single selection, English first | I (Settings → Language) | P1 | Other locales P2 preview only |
| UX-02 Onboarding | 3 cards, Skip/Continue | I | P1 | Final artwork pending |
| UX-03 Home | immersive hero, Create + feature tiles | I | P1 | Songs and Hand Music shown as **P2 concept** in HTML; hidden in release until available |
| UX-04 Templates | filter, thumbnail, Start | I | P1 | Original sample compositions only |
| UX-05 Composer | live canvas, music controls, tabs | I (simulated WebAudio + canvas) | P1 | Not deterministic reference engine |
| UX-06 Fullscreen Player | immersive canvas + transport | V via Fullscreen API | P1 | Proper controls, safe insets not complete in HTML |
| UX-07 My Creations | empty, list, open, more | I (browser localStorage) | P1 | Not Room or Android file save |
| UX-08 Save | validation/submit | I (dialog) | P1 | Dirty back/undo requires native implementation |
| UX-09 Export Sheet | Audio/Video, duration/quality | I (dialog) | P1 | Output path conceptual |
| UX-10 Export Progress | percentage and cancel | V (timed progress simulation) | P1 | Real progress must come from engine |
| UX-11 Export Result | success/error, retry | V (modal state) | P1 | No real media files produced |
| UX-12 Settings | glow, reduce motion, quality, language | I (settings and visual state) | P1 | Consent UI enters later integration |
| UX-13 Help | tutorial/parameter guide | I | P1 | Content to be music-reviewed |
| UX-14 Songs | catalog preview | V (sample rows and synthetic note) | P2 | No licensed tracks yet |
| UX-15 Hand Hub | one/two-hand options, privacy cue | I for concept route | P2 | No active camera |
| UX-16 Camera Music | permission/tracking view | V (illustration overlay) | P2 | No CameraX or ML tracking |
| UX-17 Hand Result | recording result and share | Not yet represented | P2 | Requires explicit P2 UX pass |
| UX-18 Pro/Remove Ads | optional settings/billing | Not yet represented | Owner decision / P2 | No fake prices/entitlements |

**Navigation:** Home → Create → Composer; Home → Templates → Use Template → Composer; Composer → Save → Creations; Composer → Export Sheet → Progress → Success/Fail; Settings → Language/Onboarding/Help; Hand Hub → permission concept. Browser Back behavior is not Android Back. Confirm before abandoning dirty editor is a P1 requirement, not yet simulated.

## 4. Screen layout rules (native handover)

### Home
- 393dp portrait baseline. Status at top; original logo left, settings right.
- Hero contains a non-interactive cinematic motion preview (must not auto-play loud audio), short line, visible primary Create CTA.
- Four feature tiles: Templates, My Creations, Songs P2, Hand Music P2. **Never ship disabled P2 buttons as normal working cards**; hide or explicitly segregate from production navigation.
- Bottom nav: Home, Explore, central Create, Saved. Icons and labels both present.
- CTA is above the fold. No full-screen interstitial on startup.

### Composer
- Top bar: back, current title/unsaved status, Save, Export.
- Large canvas with animated pendulum (max available height), overlay Play/Pause, Reset and Fullscreen.
- Bottom editor tabs `Compose`, `Advanced`, `Visual` with persistent user settings.
- Compose: balls, BPM, instrument, scale; Advanced: tempo delta, root/scale; Visual: pattern, palette and preview. Settings touch targets ≥48dp in native.
- Slider edits must update immutable state with debouncing as required by engine, without re-creating render loop on every touch.
- Hide bottom navigation if it reduces canvas too much on native editor; user-approved final must choose permanent vs contextual bottom nav based on 360/393dp UAT.

### Templates & Creations
- Templates: filter chips, thumbnail using **same renderer** (not separate screenshot pack), metadata BPM/ball count/category, Use action.
- Creations: empty-state artwork, create CTA; filled state open, more (duplicate, rename, delete), confirm destructive actions, preserve data schema.

### Export
- Format Video 9:16 MP4 H.264/AAC vs Audio PCM WAV; durations 10/30/60s; user choice 1080p or 720p fallback based on capability.
- States: validation, export stage, cancel requested, cancelled, codec failure, low storage, publish failure, result verified.
- No real file/share behavior in HTML. Production outputs only appear after successful verification; incomplete media never published.

### Hand Music P2
- Opt-in camera permission, tracking health indicator, one-hand/two-hand mode, gesture confidence and out-of-frame, explicit Record and Stop, recording result and privacy info.
- Local model/processing by default; no background camera capture. Explicit camera stop releases all resources.

## 5. Android System Architecture — target, not implemented

```mermaid
flowchart TB
  UI[Compose UI + Navigation] --> VM[ViewModels / StateFlow]
  VM --> USE[Use Cases / Domain]
  USE --> COMP[Immutable Composition + validation]
  COMP --> CLOCK[Sample-aligned Music Clock]
  CLOCK --> EVENT[Deterministic Event Stream]
  EVENT --> PLAY[Realtime AudioTrack Mixer]
  EVENT --> VIS[Visual Renderer: OpenGL ES/EGL candidate]
  VIS --> SCREEN[Live Canvas]
  COMP --> LOCAL[Room + DataStore]
  COMP --> EX[Export Snapshot + Orchestrator]
  EX --> OA[Offline PCM Renderer]
  EX --> OV[Offscreen Frame Renderer]
  OA --> MUX[MediaCodec + MediaMuxer]
  OV --> MUX
  MUX --> VERIFY[Verify PTS, duration, track integrity]
  VERIFY --> MEDIA[MediaStore + Share Intent]
  VM --> P2[Hand Music CameraX + on-device model P2]
  P2 --> EVENT
  UI --> ADS[AdMob + Consent: later gate]
```

### 5.1 Module policy

Start lean: `:app`, `:core:music-domain`, `:core:music-clock`, `:core:audio`, `:core:visual`, `:data:local`, `:feature:composer`, `:feature:export`. Split feature modules for templates, library, settings, and Hand Music only when justified by the codebase; avoid 14 Gradle modules on day one unless spike shows value. The domain must be pure Kotlin and own **no Android framework imports**. No backend or paid AI API for core.

### 5.2 Data contracts

`Composition` (proposed): `id`, `schemaVersion`, `name`, `balls`, `baseBpm`, `deltaDenominator`, `rootMidi`, `scaleId`, `instrumentId`, `patternId`, `paletteId`, `backgroundId`, `seed/phase`, `createdAt`, `updatedAt`. Separate `EditorState` (ephemeral, dirty/undo), `PlaybackState` and `ExportSnapshot` (immutable frozen settings). `ExportRecord`: mediaUri, profile, duration, createdAt, verification status; never store mutable private file paths as the only reference.

### 5.3 Audio clock / visual synchronization

- The *master* is an audio sample-aligned event timeline. Use a monotonic audio position for live visual sample time, with buffered display correction; export reads the identical composition/event sequence on its offline timeline.
- **IMPORTANT UNRESOLVED:** BPM/tempo delta/crossing event semantics were inferred from APK labels, not runtime-verified. Proposed model in `05_AUDIO_ANIMATION_EXPORT_DESIGN.md` is a hypothesis; must be validated before coding it as canonical behavior.
- Audio callback cannot block on DB, UI, network, logging, or allocations. Instruments use legal recorded samples or synthesized tones; 6 high-quality voices before targeting 19.
- Must measure audible latency, missed note events, note ordering, 10-minute stability, and pause/resume timeline continuity.
- **HTML WebAudio is NOT the reference native audio engine**. Its timers and simple oscillators are purely interaction demonstration.

### 5.4 Rendering / glow pipeline

- Proposed native renderer OpenGL ES with frame-local composition and offline reuse. Evaluate Canvas vs GL in PHASE 01 technical spike; choose based on frame time and quality, not animation screenshots.
- Visual model: curve geometry → thin luminous core → localized layered bloom → particles → background atmosphere; gradient cyan used for complementary edge contrast, magenta dominant.
- Draw trails at actual simulation times from the master event source. Hit flashes are tied to note events, not independent decorative timers.
- Budgets to test: 8/16/32 balls, capped glow passes and particles, 60fps target; thermal throttling → downgrade trails/particles first, 30fps fallback; do not mute or corrupt audio to preserve glow.
- `Reduce Motion` and `Glow Quality`: independent controls. Avoid huge dynamically blurred bitmaps in Compose; render light in GPU-compatible fashion with fallback.
- **HTML Canvas is approximation only**, and in its current demonstration the animation loop is not sample locked to preview audio.

### 5.5 Video/audio export

1. Validate settings/device encoder/available storage.
2. Freeze immutable composition snapshot and export profile.
3. Produce PCM WAV or PCM+offscreen frames with matching timestamps.
4. Encode H.264/AAC MP4, starting at 9:16 (1080x1920 30fps, fallback 720x1280).
5. Verify media structure/timing, then publish via MediaStore and persist history.
6. Cancellation/failure must delete pending output and release codec resources; no partial files in gallery.

*Do not claim that Media3 Transformer alone can procedurally generate our GL frames.* MediaCodec/EGL/MediaMuxer is a feasible candidate subject to spike and device tests. Lifecycle policies for background/foreground export remain open and require latest Android SDK guidance at the coding phase.

### 5.6 Local-first and state ownership

- Room for Creations, versioned migrations; DataStore for UI settings; MediaStore for published media, separate temp staging in app-private storage.
- No login, network calls, or AI APIs required to create/play/save/export.
- One **active export globally**: no silent queue/cancel; duplicate action disabled with status and View active export.
- UI states `IDLE/READY/PLAYING/PAUSED/DIRTY/ERROR`; export states `VALIDATING/STAGING/RENDERING/ENCODING/PUBLISHING/SUCCESS/FAILED/CANCELLED`.
- Ads/UMP may be network-bound but must not block core. Ad displays prohibited during edit/play/record/export; only safe placements on Home/Templates/Creations after explicit owner monetization decision.

## 6. Asset production plan AFTER owner approves R3 visuals

Do not start final asset production on an unapproved prototype. All graphics/sounds should carry their own source provenance and license record.

| Priority | Asset group | Quantity / variants | Native format | Notes |
|---|---|---|---|---|
| P0 | Brand symbol & logotype | 1 system + variants | editable SVG → VectorDrawable / raster as needed | Final name not locked |
| P0 | Android adaptive icon | foreground, background, monochrome | XML/vector + PNG preview | No copied competitor emblem |
| P0 | 3 onboarding illustrations | 3 final designs | SVG master + optimized WebP | 1080×1270 class, content area tuned for small phones |
| P0 | Home feature artwork | 4 distinct compositions | SVG/WebP | Templates, Creations, Songs, Hand Music; avoid generic 3D art |
| P0 | Hero/scene atmospheres | 2 background families | original shader/gradient or WebP | Magenta nebula, laser tunnel; not flattened fake animations |
| P0 | UI icon set | approx. 25–35 | VectorDrawable | playback, tempo, notes, color, export, storage, share, settings, camera |
| P0 | Pattern thumbnails | 5 MVP states × 4 palettes | generated by native renderer | No image-per-variation maintenance |
| P0 | Instrument soundbank | 6 MVP instruments | legal samples WAV/OGG | License proof mandatory, synth alternative |
| P0 | Template data | 8–12 original loops | structured JSON/Room seed | original melodies; no copyrighted song imitation |
| P0 | Empty/error/result art | library empty, export fail/success, unsupported | SVG/Compose motion | Reusable system states |
| P1 | Additional instrument bank | to 19+ | compressed samples + manifest | P2 parity |
| P1 | More motion styles | ≥15 or behaviorally equivalent | renderer algorithms | Require visual pattern spec + golden tests |
| P1 | Hand Music gesture graphics | landmarks, 1/2-hand hints, recovery, tutorial | SVG/animation | P2 only after camera UX & privacy lock |
| P1 | Google Play store media | launcher, feature graphic, portrait screenshots | PNG/WebP | After native alpha passes |

Every delivered asset must have: stable ID, purpose, exact px/dp usage, source master, export sizes, license/ownership, light/dark applicability, performance budget, and preview screenshot.

## 7. Required native component inventory

- `KineticHero`, `NeonBrandMark`, `FeatureArtworkCard`, `TemplateTile`, `CreationTile`, `MotionCanvasHost`, `TransportBar`, `ParameterStepper`, `ParameterSlider`, `ValueChip`, `InstrumentPicker`, `ScalePicker`, `PaletteSelector`, `VisualPatternSelector`, `ComposerControlSheet`, `SaveCreationSheet`, `ExportSetupSheet`, `ExportProgressSheet`, `ExportResultSheet`, `PermissionExplainer`, `EmptyState`, `ErrorState`, `BottomNavigation`.
- Components should use approved design tokens and shared state models. No duplicate button implementations for Home vs export; no hardcoded per-screen gradients where tokens or artwork roles suffice.
- Icons, labels, and semantic actions must be accessible to TalkBack. Document focus order and 48dp targets.

## 8. Product QA and owner UAT

### Visual acceptance (Phase 00A, before Codex)

- [ ] Owner approves Hyper Magenta palette and glow intensity across **Home + Composer + Templates + Export**, not just swatches.
- [ ] Images/video are original; no resource copied from APK.
- [ ] 360×800 and 393×852 smartphone layouts show CTA, bottom nav, editor controls without overlap/clipping.
- [ ] Native placement plan for editor bottom-nav approved.
- [ ] Complete state review: empty, dirty, playing, paused, saving, exporting, cancelled, failed, success, permission denied, offline, reduce motion.
- [ ] High-fidelity screens for remaining UX-00/06/17/18 provided before corresponding features develop.
- [ ] App/brand name, font license and asset ownership approved.

### Functional acceptance for future Codex (not fulfilled by HTML)

- [ ] Same settings produce deterministic note sequence in repeat tests.
- [ ] Audio stays continuous 10 minutes on midrange target device.
- [ ] Renderer frame pacing target 60fps, fallback 30fps in thermal constraint.
- [ ] All saved records reopen correctly after app process death.
- [ ] Valid WAV and 9:16 MP4 30s with A/V offset ≤1 frame at 30fps.
- [ ] Cancelled export leaves no published partial media; unsupported codec falls back safely.
- [ ] All core use works with network off.
- [ ] No ads interrupt playback/edit/record/export.

## 9. 14-day phase sequence and gate

| Date | Intended checkpoint | Gate |
|---|---|---|
| Nov 12 | Owner feedback R3 Home/Composer + color/glow lock | Visual sign-off only |
| Nov 13 | Final UI asset specifications / icon inventory / screen-state comps | All critical screen contracts |
| Nov 14 | SRD/Architecture/Engine conflict resolution | Requirements freeze candidate |
| Nov 15 | Design Lock for P1 & first Codex prompt | **Explicit owner authorization required** |
| Nov 16 | Phase 01A music clock + note tests | Deterministic events |
| Nov 17 | 01B/01C audio and renderer spike | Sound/visual live demo |
| Nov 18 | Compose shell, Home, navigation | Visual parity UAT |
| Nov 19 | Composer controls and playback | End-to-end live controls |
| Nov 20 | Room saves + offline templates | Data round-trip |
| Nov 21 | WAV export + validation | File verified |
| Nov 22 | H.264/AAC MP4 export | Synchronization verified |
| Nov 23 | Export UX, cancel/retry, visual polish | State UAT |
| Nov 24 | Regression/device QA, crash/thermal | Test report |
| Nov 25 | Alpha owner UAT + issue fix | CONDITIONAL alpha acceptance |

**Risk note:** schedule assumes uninterrupted progress and scope discipline, and leaves little buffer. Failed audio/renderer/export spike pushes out secondary polish; never simulate a feature and call it complete. Full Hand Music, 19 instruments, 15 styles, and production Play launch are **not** promised by this date.

## 10. Outstanding owner approvals & architecture decision log

| ID | Decision | Proposed | Status |
|---|---|---|---|
| V-01 | Main color direction | Hyper Magenta Drive | **Owner selected**; screen-level UAT pending |
| V-02 | Working brand | Aureloop | Not approved |
| V-03 | Glow layers | Strong selective bloom + laser contrast | Owner review |
| V-04 | Hero/card illustrations | Produce originals after visual lock | Pending assets |
| V-05 | Native editor bottom navigation | Contextual on editor to protect viewport | Open |
| V-06 | Theme scope | Dark-only alpha; light mode post-MVP | Open |
| T-01 | Native renderer | OpenGL ES/EGL first candidate | Spike required |
| T-02 | Audio engine | AudioTrack with deterministic scheduler | Spike required |
| T-03 | Tempo delta semantics | Confirm via runtime and tests | **Critical open** |
| T-04 | Video export profile | MP4 9:16 1080p/720p fallback | Spike required |
| T-05 | Hand Music | P2 after alpha | Planned / owner review |
| B-01 | Monetization launch | AdMob safe placements, time TBD | Owner decision |

## 11. Codex execution guardrail

When owner explicitly authorizes implementation, Codex MUST read: `03_SRD_PRODUCT_REQUIREMENTS.md`, `04_SYSTEM_ARCHITECTURE.md`, `05_AUDIO_ANIMATION_EXPORT_DESIGN.md`, `06_UI_UX_DESIGN_SYSTEM_AND_SCREENS.md`, this R3 design specification and approved HTML. A CSS/WebAudio prototype is **not production source code**; Codex translates visual tokens and state contract to Compose, keeps music-domain logic independent, and must not port browser timer code as audio timing truth.

Per phase return: changed files, rationale, tests actually run (counts and results), lint/build logs, before/after screenshots or videos, owner UAT checklist, critical known issues, Git status and commit intent. **No Git push without approval**. Local commit only upon owner approval. Do not silently redesign previously approved visual states.

---

### Review outcome

**R3 is a full-screen-design reference candidate, not yet the locked production baseline.** The next action is owner visual approval of the HTML. Only after that do we create the finalized SVG/visual/audio asset pack and close design/system requirements before writing Android code.

---

## R4 appendix — new title + true-black validation

- App name for Google Play: `Kinetic Music: Pendulum` (23 chars, max 30 under current Play rules).
- Screens and controls do not change from R3; only global background and brand identity labels change.
- HTML localStorage has a new R4 key and a one-way read fallback to the old R3 demo key; this does not define any native storage migration.
- All project design assets should be written to versioned SVG masters and exported on approval.
- P0 asset approval must precede native Compose implementation; P1 Lottie must not block engine feasibility spike.
- Do not claim Play listing name availability, trademark clearance, or launch readiness without a separate verification.
