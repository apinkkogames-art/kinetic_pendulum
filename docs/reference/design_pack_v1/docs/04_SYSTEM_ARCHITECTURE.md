# 04 — Android System Architecture — Draft Design

**Status:** PROPOSED. Modular clean architecture; no competitor source copying. Kotlin native; Compose shell, custom renderer; offline core and deterministic media pipeline. No production code yet.

## System context
```mermaid
flowchart TD
  U[User] --> UI[Compose UI / Navigation]
  UI --> VM[ViewModels + Use Cases]
  VM --> CORE[Music Composition Domain]
  CORE --> SCHED[Deterministic Event Scheduler]
  SCHED --> AUDIO[Realtime Audio Engine]
  SCHED --> RENDER[Visual Renderer]
  CORE --> STORE[Room Presets / DataStore Settings]
  CORE --> EXP[Offline Export Orchestrator]
  EXP --> OFFA[Offline Audio Render]
  EXP --> OFFV[Offscreen Frame Render]
  OFFA --> MUX[MediaCodec + MediaMuxer]
  OFFV --> MUX
  MUX --> MS[MediaStore / Share URI]
  UI --> ADS[Ad Presentation Layer - P2]
  UI --> CONSENT[UMP Consent / Billing - P2]
  UI --> HAND[Opt-in Hand Music - P2]
  HAND --> CAMERA[CameraX + on-device hand detector]
  HAND --> AUDIO
```

## Proposed codebase module map
- `:app` — Application, Dependency Injection, navigation, app lifecycle, permissions, lifecycle-aware state. No signal-processing logic.
- `:core:music-domain` — `Composition`, `Note`, `Scale`, `InstrumentId`, `TempoSettings`, `PatternId`; pure Kotlin deterministic math & validation.
- `:core:music-clock` — monotonic sample/time mapping, event scheduling, pause/resume offsets, timing tests.
- `:core:audio` — audio voices, sample player/synthesis, audio focus, buffer/mixer, thread-safe scheduling (consider Oboe via JNI **only if spike proves required**).
- `:core:visual` — GL/Canvas renderer implementing `renderAt(time, composition)`, interchangeable renderer for live vs export.
- `:feature:composer` — editor and player, state machine, previews, unsaved lifecycle handling.
- `:feature:templates` — bundled template catalog + filter; offline.
- `:feature:library` — My Creations, rename/duplicate/delete, thumbnail and retry handling.
- `:feature:export` — event snapshot, WAV, H.264/AAC+MP4, progress/cancel, MediaStore publish.
- `:data:local` — Room DB migrations and DataStore app preferences.
- `:feature:settings` — language, sound, accessibility, privacy, help.
- `:feature:handmusic` (P2) — opt-in camera/ML tracking, chord gesture mapping, camera recording; optional delivery to reduce P1 footprint.
- `:monetization` (P2) — ad placement, UMP, optional Billing abstraction; unavailable/offline should never block core.
- `:analytics` — small abstraction; optional logging, user consent respecting, stub in P1.

## Module boundaries and dependencies
- Domain has **no Android SDK imports**; UI sees use-cases and immutable state, not raw MediaCodec or Room entities.
- Visual never waits for network/DB/ads. Audio callback never waits for UI and never makes blocking allocations or DB calls.
- Editor makes immutable composition snapshots; playback/export each read one snapshot; a mid-export edit cannot mutate export output.
- Export pipeline owns output and cleanup; no view directly opens/destructs partial file.
- `MediaStore` storage accessed via adapters; no broad storage permission by default.
- Camera/ML only linked/enabled for Hand Music P2; prepare feature flag / dynamic module decision at owner sign-off.

## Primary state machines
`ComposerState: LOADING -> READY <-> PLAYING <-> PAUSED -> EXPORT_REQUESTED; READY <-> DIRTY; ERROR recover READY`.  
`ExportState: IDLE -> VALIDATING -> STAGING -> RENDERING -> ENCODING -> PUBLISHING -> SUCCESS | FAILED | CANCELLED`.  
`HandMusicState(P2): INACTIVE -> PERMISSION -> CAMERA_WARMUP -> TRACKING -> RECORDING -> SAVING -> RESULT | ERROR; STOP always closes camera`.

## Schedulers and concurrency
- One active media export globally. **Never auto-queue** or auto-cancel the active export; repeat tap disabled with inline message and View Export action.
- Realtime audio+visual share timeline, while export uses a separate offline clock and immutable snapshot. Realtime engine may pause or continue preview during export depending on measured performance; default stop/pause preview to protect encode quality.
- Export worker runs bounded concurrency (one heavy encoder at a time). WorkManager for retry/persistence is optional; codec jobs need foreground notification/lifecycle review per latest Android policies. Avoid claiming automatic background survival until tested.
- All operations structured-concurrency scoped to lifecycle; encode uses cancellation checkpoints per frame/buffer, synchronized container finalize.

## Data flow editor
`UI edit -> validate -> immutable Composition -> EditorViewModel -> repository autosave/draft -> PlayerEngine loads snapshot -> AudioEventScheduler -> AudioRenderer + VisualRenderer.`  
`Export action -> freeze snapshot -> export request persisted (if approved) -> deterministic renderer -> verify file -> publish -> recorded Exports metadata -> share URI.`

## Error budget & fallback
- OpenGL ES unsupported/black surface: fallback simple 2D Canvas at 30fps or clearly report unsupported.
- No device H.264 encoder 1080p: fallback 720p H.264 if supported; user informed before export.
- Audio underrun: degrade visual trails/particles before reducing core music fidelity.
- Invalid preset schema: quarantine corrupted record, preserve file, prompt duplicate/recover without data loss.
- Storage almost full: check estimated size; abort before expensive render and never expose incomplete file.
- Consent/ad unavailable: show normal UI, not 'network required'.

## Security/privacy posture
No login, no remote sync, no embedded secrets in APK source. Android Keystore only if app later stores sensitive tokens. No advertising IDs unless ads enabled, and only with compliant consent/declarations. Separate telemetry payload from creative content; do not upload creations or camera frames by default.

## Build / release engineering
Use Gradle Kotlin DSL, version catalogs, Kotlin formatting, unit tests (pure domain), instrumentation tests (DB/MediaStore), Macrobenchmark/Perfetto as needed, static lint. Separate `debug` ad test IDs vs release ad config via Gradle. CI must be deterministic. Do not choose hardcoded dependency versions from research snapshot; resolve and lock approved versions at Phase 0 once owner approves toolchain.
