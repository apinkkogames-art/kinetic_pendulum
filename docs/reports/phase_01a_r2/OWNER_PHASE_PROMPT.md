# KINETIC MUSIC: PENDULUM
# CODEX EXECUTION — PHASE 01A-R2
# OWNER UAT REMEDIATION: LIVE CONTROLS + MUSICAL AUDIO + PREMIUM NATIVE UX

**Mode:** implement and fix actual Android production code, not an exploratory design-only pass.  
**Workspace:** `D:\PROJECT\KINETIC_PENDULUM`  
**Owner decision:** Phase 01A-R1 is **TECHNICAL DELIVERY PASS / OWNER UAT PARTIAL**. The owner has explicitly authorized remediation of the three issues below. This prompt authorizes **01A-R2 only**, not 01B, MP4/WAV export, AdMob, or a new feature phase.

## A. READ THIS FIRST — OWNER'S EXACT UAT FINDINGS

The owner installed and ran the real R1 APK in Android Emulator `Kinetic_Phase_01A_API36` on 12 November 2026. The primary functional flows work: pendulums move; built-in templates, navigation, saving and reopening, Simple/Sound/Visual tabs and controls are accessible. However:

1. **P0 — controls feel non-live:** Balls, BPM, and Tempo Delta only affect the *actual composition/pendulum/audio* when finger/slider is released. The user demands responsive, real-time behavior while dragging, not waiting for finger release. Displayed numbers must remain immediate, and corresponding pendulum/music behavior must update promptly and smoothly.
2. **P0 — not musical and too quiet:** There are only small, short, weak sound effects as pendulums move, rather than clear, pleasant, musical notes/instrument timbres. The owner expects credible pendulum music: distinguishable notes, harmonically pleasant patterns and sufficiently audible output at normal media volume.
3. **P1 — visual UI not premium:** Functional but too much stock Material appearance, especially dropdown menus, choice fields, dialogs, sliders, control area and navigation/details. R1 native UI must be enriched to match the approved **R4 Hyper Magenta Drive / 00B-02R1 Premium Plasma** visual system, with better hierarchy and luminous custom controls while preserving readability.
4. **P1 — pendulum scene is undersized/empty:** Improve composition framing, ball size/visible glow, trails and contrast, without turning the canvas into a busy wallpaper or compromising deterministic movement.

**Work on code immediately. No additional design proposal or artificial technical spike.** The goal is a real corrected APK for owner emulator UAT.

## B. SOURCE-AUDIT FINDINGS FROM R1 — DO NOT IGNORE

These points were independently observed by inspecting the R1 source in the approved DELTA ZIP. Verify against live workspace; line numbers may have shifted.

- `app/src/main/java/com/kineticmusic/pendulum/ui/PendulumApp.kt` — `IntControl(...)` presently does `Slider(onValueChange = { pending = it }, onValueChangeFinished = { onChange(pending.roundToInt()) })`. Thus draft label may change while dragging, but `ViewModel.edit()` and actual engine are only called at gesture end. Fix the true owner issue, **do not merely animate text**.
- `app/src/main/java/com/kineticmusic/pendulum/ui/PendulumViewModel.kt` — `edit(c)` currently saves entire composition immediately and invokes `engine.configure(c)`.
- `app/src/main/java/com/kineticmusic/pendulum/audio/AudioEngine.kt` — `configure()` currently calls `stopTrack()`, resets `frozenNanos/frozenFrame`, swaps composition, then `startTrack()`; calling this per slider tick would cause restarting, dropouts and excessive AudioTrack recreation. **Do not implement live sliders by blindly calling the current `configure()` 30–60 times/sec.**
- `music/src/main/kotlin/com/kineticmusic/pendulum/music/Music.kt` — `PcmSynth` presently offers only `NEON_PLUCK`/`CRYSTAL_BELL`, uses exponential damping (`exp(-5.5*t)` or `exp(-2.7*t)`), note mix gain ~`0.075`, 24 voices, and one provisional crossing-to-note mapping. This explains why the user perceives brief low-volume effects rather than an appealing instrumental passage. Preserve clock invariants but improve tone, mix and musical arrangement.
- `app/src/main/java/com/kineticmusic/pendulum/gl/PendulumSurface.kt` — GL currently draws simple point/line/tiny layered-disc glow and may underuse the physical viewport.
- Native owner UAT screenshots reveal default-looking dark `DropdownMenu`, basic `AlertDialog`, stark purple editor panels, thin dotted sliders and cramped Simple controls. Refer to R1 native evidence under `docs/reports/phase_01a_r1/evidence/` and the approved reference designs in `design/`.

## C. AUTHORITY & PRE-FLIGHT (SHORT, BOUNDED)

1. Inspect `AGENTS.md`, `README.md`, locked `docs/authority/`, current active visual/technical authority, R4 prototype, accepted 00B-02R1 visual assets, R1 phase report and architecture ADR, R1 native screenshots and R1 source. Follow these specifications. Owner's new UAT feedback controls this **R2 correction scope** when earlier historical documents still say other phases.
2. Capture baseline inventory and hash of existing files before editing. Preserve unrelated authority/reference/history/competitor files. Alter only the necessary source/resources and new phase reports.
3. Verify Android SDK and JDK/Gradle currently used. **Do not unnecessarily upgrade toolchains or rebuild the architecture.** Keep the working Kotlin 2.3.21 / AGP 8.13.2 / Gradle 8.14.3 baseline unless a real build blocker requires documented change.
4. Keep current applicationId (debug), Room database, DataStore preferences, translation resources and all saved user creations compatible. No destructive migration and no wipe of app data during UAT.
5. **NO Git init/commit/push/reset/clean** without owner authorization.

## D. COMPETITOR AUDIO REFERENCE — VERIFIED STRUCTURE & RIGHTS BOUNDARY

The owner supplied competitor package `Kinetic-Melody-Pendulum_1.0.9_apkcube.apks` to ChatGPT. A read-only inspection established:

- The package contains a `base.apk` and split APKs.
- Within `base.apk`, `assets/instruments/` contains **19 named instrument directories and 160 `.ogg` note samples**, not merely two algorithmic sine/pluck sounds.
- Names observed: `celesta`, `electric_piano`, `flute`, `glockenspiel`, `guitar`, `harp`, `jal_tarang`, `kalimba`, `koto`, `marimba`, `music_box`, `piano`, `sitar`, `steel_drum`, `synth`, `tabla`, `tubular_bells`, `violin`, `xylophone`.
- Example reference OGG metadata: `piano/65.ogg` ≈ **2.4s**; `music_box/72.ogg` ≈ **2.0s**; `harp/72.ogg` ≈ **2.4s**; `kalimba/72.ogg` ≈ **1.8s**; `synth/72.ogg` ≈ **1.2s**. Selected samples are mono Vorbis at 32 kHz. **These are metadata observations, not an assessment of the runtime mix or exact note/event algorithm.**

This tells us the competitor offers **sample-based instrument character**. It does **not** prove its exact triggering, gain, melody, scale, reverb or timing. **Do not claim precise sound parity without auditioning/recording comparable settings.**

If the competitor APKS is available on Windows in the owner's authorized reference area, inspect it **read-only and only for metadata/signal/reference study**. If unavailable, use the validated observations above and continue implementation; don't block work. You may document brief analysis of sample envelopes/spectral structure, but **do not extract/copy/bundle its OGG samples, reverse-engineered copyrighted melody, brand media or licensed assets into the product or DELTA**. Never assume competitor audio is CC0 just because it appears inside an APK. Maintain independent original playable instruments, using commercially authorized samples only where rights are verifiable, or improved first-party sound synthesis. Preserve rights provenance of any new audio resources.

## E. P0 — LIVE SLIDERS AND LIVE MUSIC PREVIEW

Implement a **two-tier editing contract** with UI draft state and coherent engine application:

1. During each slider drag, immediate visual readout and thumb position must reflect the actual current integer step, both for touch and accessibility adjustments. Cover Balls **2–12**, BPM **30–180**, Tempo Delta denominator **4–32**, and Glow **10–100**. Keep a reasonable touch area (48dp+), smooth drag, no scroll hijack, no coarse fake dots that mislead input.
2. While finger is moving, preview composition changes should be visible in the pendulum scene **without requiring gesture release**. Update ball-count geometry immediately; BPM and Delta should visibly change swing speed promptly.
3. Audible playback should respond to changing BPM/Delta/Balls during dragging **without stutter and without creating/tearing down an AudioTrack for every tick**. Implement a bounded latest-value-wins command path, atomic/double-buffered parameter snapshot, or a carefully documented real-time-safe alternative. Prefer applying tempo changes at a smooth musical boundary / crossfade rather than resetting the transport every drag event. If a rapid drag needs coalescing (e.g. ~50–100ms), retain responsive readout/visuals and apply the latest engine value within a short bounded delay; avoid queued stale changes.
4. No heavy computation, allocation-heavy resynthesis, DB write, blocking audio call or engine restart in Compose's `onValueChange` path. `onValueChangeFinished` finalizes one coherent edit and dirty state; **it must not be the first moment engine behavior changes**.
5. Ensure timing policy and transport remain deterministic for a fixed composition; preserve monotonic audio–visual clock and correct triggering at changed parameter boundaries. Explicitly document how live edits affect scheduling and event reset/phase continuity.
6. UI retains draft during recomposition, process recreation as appropriate, tab changes and sheet collapse. No snapping back or desynchronizing display from saved final composition. Check dragging during Play and Pause, including simultaneous scrolling.
7. Any sound/root/scale selection should apply clearly and promptly without glitch. Provide a lightweight audible preview on selection if useful.

**Acceptance evidence:** short native screen recording or a sequence of native captures demonstrating Balls/BPM/Delta value and pendulum changing *while finger is still down*, plus runtime log/trace of preview vs commit; demonstrate no AudioTrack recreation storm and no crash/dropout when dragging rapidly.

## F. P0 — REBUILD THE INSTRUMENT SOUND, MUSICALITY AND LEVEL

Do **not** merely increase current `0.075` gain. The owner expects **recognizable tonal instruments and a pleasant musical result**, not brief random pings. Preserve the shared deterministic event timeline, Room composition semantics and offline-future-export capability.

### F1. Real instruments

- Implement **at least four high-quality, visibly selectable sounds** in this R2: prioritize **Piano, Music Box, Kalimba and a warm Synth/Glass Bell** (names can be adapted to actual quality). Preserve backward compatibility for stored `NEON_PLUCK` and `CRYSTAL_BELL` enum/serialization; migrate or alias carefully. More than four is optional only after the core quality is proven.
- Preferred approach: **original or verifiably licensed instrument samples** with note interpolation and proper envelope/voice management, when a demonstrably reusable/commercially permitted source is available; provide license URLs, attribution/provenance and rights audit. Fallback: first-party procedural additive/FM/physical-model-like synthesis with enough harmonics, transients, timbral variation and tails to sound credible. No unlicensed competitor OGG in APK.
- Maintain tonal accuracy across root/scale and note octave boundaries. Multi-voice polyphony should handle overlapping musical notes with bounded voice count and sensible voice stealing.
- Instrument choices must be sonically distinguishable by ear, not merely enum labels.

### F2. Musical melody and harmony

- Pendulum events must produce **musically coherent notes**. Improve note register, scale mapping, octave distribution and per-pendulum relationship so each four-template example yields an identifiable repeating **melodic contour**, not only random beeps.
- Create a gentle **harmonic bed or sustained/harmony voices** for better continuous musical character if it can be synchronized to the same deterministic timeline; it must not drown out pendulum-triggered notes. This can be enabled/disabled or controlled via a compact Sound panel, but do not add a fake backing-track button.
- Vary envelope and instrument by preset intentionally (e.g. bright, calm, cascading, crystalline). Provide at least **4 musically distinct, original template results**. No copyrighted songs or imitation melodies.
- Add a restrained short ambience / reverb / delay tail only where it improves musicality; bound CPU and amplitude, avoid washing out timing. Treat each note's attack/sustain/release as musical rather than a tiny click.
- Preserve exact note-event association with pendulum positions; visual strikes should correspond to audible changes (output latency documented where applicable).

### F3. Loudness and stability

- Output should be clearly audible at normal Android **media volume** and sound pleasant through emulator speaker, phone speaker and headphones. Add a controlled **Master Volume** in Sound settings if required, with a useful default. Never modify the device-wide volume behind the user's back.
- Implement polyphony-aware summing, soft limiting/headroom, anti-click ramps and output gain staging; avoid hard clipping and excessively conservative near-silence. Measure actual rendered 8–15s PCM output for all four templates: non-silent, RMS/LUFS or grounded proxy, peak, clipping count, and distinguishable tone; define justifiable target levels before accepting them. Numbers alone are not listening certification.
- Preserve functioning AudioTrack focus, pause/resume/reset and background handling; remove audible clicks, obvious dropouts and stuck notes. Avoid blocking UI thread and audio-thread object churn. If streaming OGG, preload only necessary small note assets and manage decoded memory deterministically.
- Do not accidentally package huge duplicate samples or unsafe codec/network dependencies. Offline first.
- Document the remaining gap vs competitor's **19 sampled instruments**. R2 is a quality correction of core musicality, **not a false claim of 19 fully implemented programs**.

### F4. Audio demonstration evidence

Generate a reproducible **actual native-emulator audio recording** or directly captured PCM/WAV **evidence only**, for at least:

1. Default New Composition — 10–15 seconds.
2. A Piano or Music Box template — 10–15 seconds.
3. An alternate timbre — 5–10 seconds.

Name records with instrument, BPM, scale and balls, include SHA-256 and measured peak/RMS. **Evidence WAV is not user-facing WAV Export**. Include links/paths in phase report and have owner listen through headphones. If emulator capture unavailable, state NOT RUN rather than fabricate. Do not create a separately requested full WAV Export feature in this remediation.

## G. P1 — PREMIUM NATIVE UX POLISH (REAL COMPONENTS, NO PROTOTYPE)

Align with approved R4/R1 design, existing first-party WebP and system theme:

- True Black foundation `#000000`; neon Magenta `#FF2BB5`, Cyan `#19F1FF`, Violet `#8854FF`, restrained Gold `#FFCF58`.
- Build **reusable first-party Compose controls**: luminous stepped/discrete slider with readable thumb and track, premium selection control, dark themed bottom sheet/anchored selector, coherent modal dialogs, compact tabs and gradient primary button. No default gray/purple popup floating arbitrarily over canvas. Avoid gratuitous extra glow on every component.
- Replace visibly stock `DropdownMenu`, `OutlinedButton` choice, and unstyled `AlertDialog` variants when they harm theme consistency. Root/Scale/Sound selectors should be touch-friendly, constrained to screen height, use correct z-order and avoid obscuring unrelated controls. Native Compose only, not HTML.
- Improve compact Composer layout for **360dp and 393dp**, 1.0x and 1.3x font scale: reduce dead spacing, maintain generous pendulum canvas, prevent slider label clipping, preserve natural scroll with bottom insets. Play/Pause/Reset remain discoverable; save and settings remain accessible. Ensure 48dp+ touch targets.
- Visual hierarchy: title + compact metadata + actual animated canvas + primary transport + sophisticated tab control + compact editable panel. Keep a black canvas so neon pendulum is focal.
- Home and onboarding should stay close to approved 00B-02R1; **do not redesign or darken them again**. Polish minor inconsistencies only. My Creations/Templates/Settings should be less empty/stock: clean card structure, spacing, meaningful iconography and themed actions without unnecessary illustrations or fake features.
- Prefer project-owned icons/vectors already in assets. If additional art is truly needed, use licensed/original lightweight SVG/WebP; no competitor material. No off-task Lottie production.
- Use localized string resources for all new labels; update all 8 locale catalogs as candidate translations, mark seven translations UNVERIFIED_TRANSLATION. Keep CJK and long European labels legible.
- Preserve Room save/copy/rename/delete, Template navigation, onboarding persistence and Android lifecycle behavior; no new decorative action that doesn't work.

## H. P1 — OPENGL COMPOSER VISUAL ENRICHMENT

Preserve OpenGL ES as actual drawing. Use an original multi-layer neon presentation inspired by the approved Composer prototype, not copied competitor art:

1. Enlarge/reframe pendulum assembly appropriately for the available canvas. Let multiple balls swing across a meaningful proportion of width without cropping at extrema, varying counts 2 and 12 included.
2. Improve ball shape with crisp bright core, controlled bloom falloff, brighter rods as necessary and elegantly fading trails/arc guides. Use additive glow carefully and avoid large expensive full-screen blur in GL ES 2.0.
3. Motion stays physically/analytically tied to the **same music timeline** and remains smooth when BPM/Delta/Balls change during interaction.
4. Ensure crisp rendering on software GL emulator and typical Android GPUs. No sprite-based fake playback.
5. Do not cover the Home with Composer visuals or add full-screen busy atmospheric backgrounds to Composer.

## I. CONSTRAINTS / DELIBERATE NON-SCOPE

- **Do not** implement full 19-instrument parity, all 15 animation patterns, Hand Music, Face Music, camera permissions, Songs library, AdMob, WAV Export, MP4 Export, or Google Play release in this patch. They remain mandatory future roadmap modules.
- Do not create a new app or replace working R1 architecture. Prefer focused edits with small supporting components.
- Do not remove or rewrite baseline UX/SRD authority; add a bounded R2 decision record when needed.
- Never delete/clear user Room DB or DataStore; do not silently break existing saved R1 projects. Plan forward-compatible schema/timbre mapping.
- Do not use competitors' copyrighted sound files or images in deliverables; competitor reference archives stay read-only and excluded.
- No unnecessary paid API, server, ads, runtime network requirement, or Google Play production release.
- No Git init/commit/push/clean/reset.

## J. EXECUTE + BUILD, FIX ISSUES IN SAME RUN

Prioritize in this order:

1. Implement **live slider preview/engine update**, stabilize transport, preserve save semantics. Verify on running Composer.
2. Make **actual sound musical and clearly audible** using improved/authorized instrument timbres, gain staging, harmonic note design and sample evidence.
3. Polish **premium Compose controls and dialogs**, layout and brand parity.
4. Enrich **real OpenGL scene** while preserving fidelity and performance.
5. Build, install and smoke test on emulator API 36; correct discovered code/build/runtime errors. Test at least one live drag during playback, Root/Scale/Sound menu, Save/Reopen, two different templates, pause/resume, background, languages. Keep build stable.

Execute at least these build checks using the actual wrapper:

```powershell
.\gradlew.bat :music:test :app:assembleDebug :app:lintDebug
```

**Testing is embedded in implementation**, not a separate phase. Minimum focused JVM tests should cover timeline/deterministic event windows, live-parameter transition policy, audio buffer finite/non-clipping output and legacy composition decoding. The R1 three tests must remain green. Build and startup smoke must be real; label NOT RUN where equipment is unavailable. **No need for a broad test campaign** or fictitious 100% parity claims.

## K. R2 HANDOVER — EXACT OUTPUT CONTRACT

Create new phase directory:

`docs\reports\phase_01a_r2\`

Files:

- `01_PHASE_01A_R2_OWNER_UAT_REMEDIATION_REPORT.md` — specific root causes, exact implementations, before/after behavior, changed files.
- `02_LIVE_CONTROLS_AND_AUDIO_DESIGN.md` — event scheduling and live-update contract, musical mapping, instruments/provenance, mix/headroom levels and limits.
- `03_BUILD_AND_NATIVE_SMOKE_RESULTS.md` — executed Gradle/ADB commands, test results, logs, emulator/device details; no fabricated PASS.
- `04_OWNER_EMULATOR_UAT_CHECKLIST.md` — short Indonesian checklist focused on live Balls/BPM/Delta, audible music, 4 timbres, sound level, visual/menus, Save/Reopen, baseline regressions.
- `05_NEXT_PHASE_GATE.md` — clearly distinguish repaired vs still missing, protect future mandatory backlog (WAV, 9:16 MP4, 19 instruments, 15 visual patterns, Hand Music, Face Music, Songs, AdMob, Lottie, localization QA, release).
- `DELTA_MANIFEST.csv` with path/action/SHA256/size.
- `evidence/` native screenshots for 360dp/393dp, including Composer control, Sound selector, Root/Scale selector, current Home, and short real captured audio examples. Short screen capture for live drag strongly preferred.

Provide actual debug APK **separately**:

`handover\phase_01a_r2\Kinetic_Music_Pendulum_01A_R2_debug.apk`

Provide changed/new-files-only DELTA ZIP:

`handover\phase_01a_r2\PHASE_01A_R2_LIVE_AUDIO_PREMIUM_UX_DELTA.zip`

- Include only phase-changed sources/resources/test/report files, preserve project-relative paths.
- Exclude old baseline files, competitor samples/media, AVD contents, `.gradle`, `build/`, temp decoded WAV, and APK. Small purpose-built demonstration audio WAVs may be included only under `evidence/` with documented provenance; avoid huge ZIP.
- Validate closed ZIP CRC, safe unique paths, exact manifest/disk/hash correspondence and APK SHA-256.
- Report original protected baseline intact outside explicitly modified files. No Git operations.

**Codex final response:**

`PHASE 01A-R2 — PASS / PARTIAL / FAIL`

Summarize: live drag behavior, engine reset strategy, audio instruments actually delivered, measured/captured sound evidence, exact UX/native changes, build and JVM/emulator results, APK path/bytes/SHA256, DELTA path/bytes/SHA256, files ADD/MODIFY/DELETE, Git state, known limits and owner UAT checklist. **Do not label OWNER UAT PASS** until owner listens/sees it.

**STOP after R2 handover. No authorization for the next phase.**

---

### Owner acceptance — mandatory practical criteria

1. With Composer **playing**, drag Balls, BPM and Delta slowly and rapidly. Values update during touch, pendulum motion reacts while still dragging, and music responds without obvious restarting/dropouts. Finger-release should not be the first visible/audible change.
2. The same controls remain usable in paused state and after changing tabs. No lost drag state, scrolling conflict, crash or excessive AudioTrack recreation.
3. Through ordinary emulator/phone media volume, each of four sounds produces clearly audible **musical pitched notes**, with distinct attack/sustain and coherent repeating melody; no uncomfortable clipping or nearly silent pings.
4. Native UI visibly feels more premium than R1, especially sliders/selectors/dialogs/cards, consistent with Hyper Magenta; no clipped popups or sprawling empty editor.
5. Pendulum canvas is more visually prominent, with attractive but controlled neon and stable motion synchronized with sound.
6. Saving and reopening R1 projects, Templates, onboarding, settings/locales and lifecycle continue to work.

BEGIN IMPLEMENTATION NOW.
