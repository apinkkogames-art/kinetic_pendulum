# PHASE 01A-R3R1 — PARTIAL · OWNER UAT PENDING

**Kinetic Music: Pendulum · 12 November 2026 · Asia/Jakarta.** Implemented19 real analytic native animations, eight independent palettes, 19 instrument-family models plus Warm Glass, and19 immutable playable presets. Native catalog verified **19/19**; individual selected-program output verified **20/20**. General audible comfort at Android12/15 was confirmed by owner; full phase acceptance and the subjective quality of all20 families remain pending.

## Authorization and preservation

Owner's “JALANKAN DENGAN PRESISI” adopts the named final prompt as this phase's specification. Attachment self-described approval does not independently authorize other phases or retroactive UAT. Scoped [ADR](../../drafts/v1_1/ADR_01A_R3R1_FULL_MUSIC_ANIMATION.md) records the override of stale00C-only execution wording; historical AGENTS/README/authority/reference documents remain unchanged. Exact prompt retained. Baseline **848 files**, NO_GIT_REPO/no HEAD. Seven existing source/build files plus the runner default APK path are intentionally modified; all other baseline files must remain byte-identical, checked by manifest packager. No deletion, Git mutation, wipe, release or next phase.

## Delivered behavior and verification matrix

| Area | Implemented | Actual verification | Status/limit |
| --- | --- | --- | --- |
| Real geometries | 19/19 | 19/19 native + numerical uniqueness | PASS for native scope; owner visual pending |
| Mandatory starter mapping | 4/4 | four native clips | PASS for native mapping |
| Animation chooser | 19 choices | actual native selector/save checks | see storage evidence |
| Palettes | 8/8 | shared GL/preview + native save/reopen | see storage evidence |
| Instrument patches | 19 + Warm Glass | 20 JVM identities; 20/20 native | subjective quality PARTIAL |
| Playable templates | 19/19 | 19/19 native cards | owner musical acceptance pending |
| Legacy storage | Room1 unchanged | True | no owner data wipe |
| Audio loudness | 5/15 cause; owner comfortable12/15 | calibration / fixed-volume A/B evidence | general audibility confirmed; per-program pending |
| Build/JVM/lint | exit0 / 12 tests | 0 errors / 36 warnings | PASS |
| Locales/accessibility | 8 complete-key catalogs | draft translations + representative layouts | PARTIAL: proofreading/full access/hardware |

Four existing names/resources remain: Magenta Current→Pendulum, Glass Garden→Flower, Violet Cascade→Wave, Cyan Constellation→Orbit. Fifteen other first-party presets give each of19 patterns exactly one default. Template category filters work, Composer can independently edit Animation/Instrument/Color, and matching creation/library/chooser thumbnails derive from the same geometry. Existing Home, Settings, navigation, dialogs, expanded controls and responsive sliders are preserved. New Sound advice exposes Android media level; root shell stays #000000.

Source: two original domain registries/synthesis files + focused model/codec/audio/GL/UI integration, one new native selector/preview file, one focused JVM suite, QA-only Android calibration runner/WAV and eight new resource catalogs. No external sample bank, paid dependency/backend, WebView, exported media feature, competitor reuse, camera, Songs, ads, release signing or toolchain upgrade. Every program is a real separate recipe, but acoustic realism and perceptual differentiation are not certified by labels or hashes; known listening-review candidates are named in [catalog](05_19_INSTRUMENT_AND_PALETTE_CATALOG.md).

## Audio result

Baseline R3 actual POCO output was approximately−45.08dBFS RMS at media5/15. Windows/FxSound endpoint and emulator session scalars were1.0/unmuted. Android media later changed externally to12/15; owner explicitly reported comfortable sound. No system-volume setter was called. [Root-cause report](03_POCO_AUDIO_ROOT_CAUSE_AND_AUDIBILITY.md) separates app DSP, Android attenuation, Windows routing and physical listening. Fixed-volume A/B and calibration output are recorded individually; PCM measurements never self-approve heard music quality.

## Validation and delivery

Executed wrapper: `:music:test :app:assembleDebug :app:lintDebug :app:assembleDebugAndroidTest`, exit0, **12 JVM tests**, lint0 errors/36 warnings. [Native/build report](07_BUILD_NATIVE_SMOKE_AND_TESTS.md) distinguishes compiled/executed instrumentation, native smoke and owner UAT. [Compatibility](06_COMPOSITION_SCHEMA_AND_TEMPLATE_MIGRATION.md) documents optional fields, legacy/unknown fallbacks and actual row preservation; IDs/createdAt/previous values survive, no destructive Room migration.

Separate APK: `handover/phase_01a_r3r1/Kinetic_Music_Pendulum_01A_R3R1_debug.apk`, **36816487 bytes**, SHA-256 `46cd9aa9012c8b51f39411c806d09424ee52031c8959a45fd8e32eecf37e1868`. DELTA: `handover/phase_01a_r3r1/PHASE_01A_R3R1_FULL_MUSIC_ANIMATION_DELTA.zip`. Exact changed/new relative paths and per-file hashes: `DELTA_MANIFEST.csv`; closed archive bytes/SHA, ADD/MODIFY/DELETE counts, safe paths, CRC and APK equality: `DELIVERY_INTEGRITY.json` outside ZIP. No APK, competitor media/archive/OGG, private DB, cache, SDK, secrets or keys enters DELTA. QA WAV/MP4 are genuine first-party evidence, not product export.

## Blockers and owner gate

**PARTIAL** covers outstanding full owner visual/music acceptance, perceived distinction/quality of all20 models, physical-route/latency/soak/performance/full accessibility checks and native-speaker review of draft strings. Any missing native step remains explicitly pending in its evidence file; no fabricated PASS. Read [UAT Indonesia](08_OWNER_UAT_CHECKLIST_ID.md), [40-image audit](02_COMPETITOR_FEATURE_AND_CONFIGURATION_AUDIT.md), [geometry](04_19_ANIMATION_GEOMETRY_REGISTRY.md) and [remaining roadmap](09_OPEN_ITEMS_AND_NEXT_PHASE.md).

**STOP after R3R1 delivery. OWNER UAT PENDING.** No automatic next-phase work or Git commit/push.
