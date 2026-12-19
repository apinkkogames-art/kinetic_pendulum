# PHASE 01A-R1 — architecture and timeline ADR

12 November 2026, Asia/Jakarta. Scope authorization: [new owner ADR](../../drafts/v1_1/ADR_01A_R1_OWNER_AUTHORIZATION.md). Status: implementation choices PROVISIONAL for debug alpha; no competitor engine parity or Play-release approval.

## Structure and immutable state

Two working modules: `:music` is pure Kotlin/JVM (model, timeline, transport contract, analytic PCM synth); `:app` contains Compose UI/ViewModel, Android AudioTrack adapter, GLSurfaceView and Room/DataStore adapters. Manual constructor DI uses an Application container. No empty feature modules, Hilt, WebView, backend, camera, ads or export dependencies.

`Composition` has schemaVersion=1, balls 2–12, BPM 30–180, tempo delta denominator 4–32, chromatic root 0–11, three scales, two timbres, glow intensity 10–100. Pattern/palette are fixed to the one implemented luminous pendulum pattern and Hyper Magenta palette. The same immutable value is persisted and supplied to audio/graphics. Scale intervals and ball-to-MIDI mapping are canonical numeric data, independent of locale. The default is eight balls, 84 BPM, delta 16, A minor pentatonic, Neon Pluck, intensity 70.

Editor StateFlow owns title/ID/composition/dirty flag/route/return destination/tab. SavedStateHandle serializes those small fields for activity/process saved-state recreation. Framework locale switching pauses audio and preserves the edited model. Room save-new uses UUID; update-existing retains ID and creation time. Matching names are explicitly allowed. No silent duplicate-name overwrite. Pending dialog text uses Compose saved state. Playback does not automatically resume after backgrounding or process restart.

## ENG-01 — original provisional crossing convention

For zero-based ball i, **center crossings per second** are `r_i = BPM/60 × (1+i/X)`. This is a deliberately chosen alpha convention, not a verified competitor formula. Full oscillation frequency is `r_i/2`. Start at the left extremum, angle `-0.82 × cos(π × r_i × t)` radians. Both directions through the center produce a note. First crossing is at `0.5/r_i`; ordinal n is `(n+0.5)/r_i`. Absolute event nanoseconds are rounded once; there is no cumulative frame integration.

Event queries are half-open `[fromInclusive,toExclusive)` with stable ties `(timeNanos,ballIndex)`. MIDI = `48+root+12×floor(i/scaleSize)+scaleSteps[i % scaleSize]`. Scales: minor pentatonic `[0,3,5,7,10]`, major `[0,2,4,5,7,9,11]`, natural minor `[0,2,3,5,7,8,10]`.

Every committed parameter edit clears queued future audio at a worker command boundary, resets transport to sample zero and resumes only if previously playing. This is visible in the UI. Visual-only intensity also uses that simple reset policy for a single coherent snapshot. Reset stops and returns to zero; pause discards queued future frames and freezes at consumed sample time; resume rebuilds the prior two seconds of still-ringing voices without retriggering past notes. Stable ordering survives event-to-sample ties.

## ENG-02 — real audio and synchronization

`Transport` is separate from Android. Pure `MonotonicTransport` uses an injected monotonic clock, defaulting to System.nanoTime, and has executed pause/resume/reset checks. The production adapter implements Transport using AudioTrack's **monotonic consumed sample counter**, rather than wall time or frame count. Time is `(resumeBaseFrame+unsignedPlaybackHead)×1e9/sampleRate`. Each resume creates a fresh track; this also bounds the unsigned-head session rollover (about 24.9 hours at 48 kHz), which is not handled for a single uninterrupted day-long session in this alpha.

One dedicated THREAD_PRIORITY_AUDIO worker owns MODE_STREAM float mono AudioTrack and mixing. Native output sample rate is selected, with 48 kHz fallback; the tested emulator uses 48 kHz. Note sample index is integer ceiling `(eventNs×sampleRate+999999999)/1e9`. Render blocks use absolute sample indices, not render callbacks. Maximum polyphony is 24, oldest voice stolen deterministically. Both original analytic timbres have a 6 ms attack, bounded two-second tail, release fade, conservative gain and tanh limiting. They are synthetic patches, not sampled piano/bell recordings or a 19-instrument library.

The buffer is at least Android's minimum or approximately 200 ms, whichever is greater. An earlier 100 ms version showed underruns during emulator UI checks, prompting this scoped robustness fix and indexed voice traversal to avoid per-sample iterator allocations. The complete initial buffer is synthesized and written before play; subsequent blocks have 256 mono frames. Blocking writes and DSP stay off the main/GL threads. Errors stop/release output and expose actionable retry copy; underruns are counted and surfaced. Audio focus loss, becoming-noisy and activity pause stop playback; gain never unexpectedly auto-resumes. Background music is intentionally unsupported. Device/output latency and Bluetooth offsets remain unmeasured; no sub-frame physical synchronization claim.

GL samples that same AudioTrack position and analytic phase. It never schedules notes. Pause stores the exact consumed frame and sample rate, avoiding a lossy sample→nanosecond→sample round trip on resume. A hardware sample-rate change rescales the saved frame with integer nearest rounding. A reference sample clock is more faithful than an independent System.nanoTime animation clock when output stalls. Sample head tracks AudioTrack consumption rather than acoustic speaker arrival; hardware latency remains a physical-device gate. The pure synth currently allocates small event/voice collections on its worker, so this is a practical alpha engine, not a proven allocation-free hard-realtime backend.

## RENDER-01 — actual GL scene

Compose AndroidView hosts an EGL/OpenGL ES 2 GLSurfaceView. Lifecycle observers pause/resume the surface and disposal queues program deletion. Surface resize changes aspect normalization. GLSL draws colored rods/arcs, eight bounded analytical trail samples per ball and layered additive discs for glow on literal black. A fixed reusable direct vertex buffer avoids per-frame bitmap/texture allocation. Surface/shader initialization errors have a visible fallback; no successful scene is fabricated. EGL failures before renderer initialization are not comprehensively recoverable yet. No full-screen blur, wallpaper, benchmark certification or native export pipeline.

## Storage and locale policy

Room database version 1 exports its schema under `app/schemas/`. Rows carry UUID, title, schemaVersion, createdAt, updatedAt and exact Composition JSON. Suspend DAO/Flow keep database work off main. No destructive migration fallback. Future schema changes require explicit migrations and tests before release. Corrupt/unknown compositions fail to open with preserved rows. No backup/restore or import feature is claimed.

DataStore persists onboarding and app locale preference. API 33+: framework per-app locales are authoritative, AppCompatDelegate bridges the picker and system UI, and DataStore mirrors that value during startup. API 29–32: custom DataStore is authoritative and the AppCompatActivity host restores the override; autoStoreLocales is deliberately not enabled to avoid competing stores. English fallback is complete. Seven complete candidate catalogs are UNVERIFIED_TRANSLATION; the picker discloses draft quality. Brand, original preset/timbre names, music-note symbols and language autonyms are intentionally invariant. No translation API or network is used. Older-API runtime and native-speaker review remain separate gates.

## Toolchain / APP-01 / TECH-01

Pinned: JDK 17.0.20+8 (Microsoft), Gradle 8.14.3 authentic generated wrapper, AGP 8.13.2, Kotlin and Compose compiler plugin 2.3.21, KSP 2.3.10, Compose BOM 2026.06.01, Activity Compose 1.12.4, AppCompat 1.7.1, Lifecycle 2.10.0, Room 2.8.5, DataStore 1.2.1. Compile/target SDK 36, build tools 36.0.0, minSdk 29. Exact dependencies are stable and compatible, chosen from installed caches to reduce bootstrap downloads, not claimed newest.

[Official AGP compatibility](https://developer.android.com/build/releases/agp-8-13-0-release-notes) confirms AGP 8.13.2 Kotlin 2.3 support, Gradle minimum 8.13 and JDK 17. [Kotlin compatibility](https://kotlinlang.org/docs/gradle-configure-project.html) covers 2.3.21 with these Gradle/AGP ranges. [Compose compiler setup](https://developer.android.com/develop/ui/compose/setup-compose-dependencies-and-compiler) uses the Kotlin-matching plugin; [BOM mapping](https://developer.android.com/develop/ui/compose/bom/bom-mapping) governs UI library alignment. [Room release](https://developer.android.com/jetpack/androidx/releases/room) supplies stable 2.8.5. [Per-app languages](https://developer.android.com/guide/topics/resources/app-languages) documents the API bands and AppCompatActivity context. Links consulted during this task, 12 November 2026.

Wrapper JAR SHA-256 `7d3a4ac4de1c32b59bc6a4eb8ecb8e612ccd0cf1ae1e99f66902da64df296172` matches the [official wrapper checksum](https://services.gradle.org/distributions/gradle-8.14.3-wrapper.jar.sha256). Distribution checksum is pinned in wrapper properties and matches the [official distribution checksum](https://services.gradle.org/distributions/gradle-8.14.3-all.zip.sha256).

Provisional namespace/applicationId `com.kineticmusic.pendulum`, installable debug ID `com.kineticmusic.pendulum.debug`. Release applicationId and release target SDK remain OWNER_REVIEW. This build uses the standard local Android debug signer, with no release key creation or release signing. No local.properties, credentials or signing materials belong in DELTA.

## Asset provenance

[Runtime asset map](RUNTIME_ASSET_MAP.json) records actual existing source paths. Home uses 512px foreground/cards/atmosphere; onboarding only the current 720px foreground/background. The transparent Hear cinematic candidate is the same one displayed in the accepted R1 review. Separate resource text overlays the art. PNG brand is an actual project export, not SVG filter translation. All original SVGs and historical assets are preserved. No QA sheet, competitor image/audio/code/model, external font or remote runtime dependency enters the APK. System font fallback is used. Third-party Gradle/AndroidX dependencies retain upstream licenses; no new ownership claim over those libraries.
