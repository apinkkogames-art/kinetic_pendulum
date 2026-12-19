# PHASE 02B — TECHNICAL PASS · OWNER UAT PENDING

Kinetic Music: Pendulum · 13 November 2026 · Asia/Jakarta.

Native MP4 export is implemented and executed. Composer Export now offers Audio
(WAV) and Video (MP4); MP4 setup, deterministic offline moving GL plus musical AAC,
real progress, Cancel/Try again, verified MediaStore publication, Play/Open, Share,
Done and Export another work. The fixed P0 quality is portrait 720×1280, 30fps AVC
with 48kHz two-channel AAC-LC. 15/30/60/120-second exports all completed on the AVD.
The accepted WAV journey and chosen-location option remain available.

## Authorization and baseline

The explicit owner request adopts the supplied 02B specification. See
[scoped authorization ADR](../../drafts/v1_1/ADR_02B_OWNER_AUTHORIZATION.md).
Old 00C-only authority/README text is historical; it was preserved, not silently
rewritten. The supplied owner status records accepted 02A 6/6 UAT, superseding the
older report's pending status for that phase only. All 19-mode owner visual review
remains open. Source matches the 02A handoff. Baseline: 1,609 non-generated files,
NO_GIT_REPO, no HEAD, no init/commit/push/reset/clean.

Nine existing files change within the explicit integration scope. Added source is
the shared GL scene, EGL/AVC/AAC/muxer pipeline, video controller/inspection, native
video UI/choice, rational timestamp utility, focused tests and eight 18-key locale
catalogs. Manifest lists exact changed/new files and hashes. Original Music.kt,
InstrumentPrograms, geometry/template/palette catalog, AudioEngine, Room/storage,
schema, manifest/permissions, SDK/build dependencies, original artwork, old reports,
authorities and POCO runner retain baseline hashes. The PCM rendering loop is
unchanged; a frame-count wrapper supports the development render without changing
WAV duration validation or bytes. Live drawing-body comparison passes after timeline
injection and newline normalization.

## Engine and data safety

One frozen current Composition, including unsaved edits, drives PhaseSnapshot and
the existing PCM synth from t=0. EGL renders the same rod/trail/glow/ball geometry
used by Composer, with explicit frame-index PTS. Headerless PCM feeds AAC with
sample-index PTS. Both output formats must exist before MediaMuxer starts. Buffers
and encoder draining are bounded; all GPU/codec/FD resources are owned by the worker.
See [architecture ADR](02_EGL_AVC_AAC_MUXER_ARCHITECTURE_ADR.md).

App-owned WAV and MP4 controllers share one injected gate with no queue. Foreground
only: playback pauses at its position, no automatic resume, recreation retains the
job, background cancels. New pending Video rows are journaled, independently verified
and then published. Cancellation removes only the request's incomplete artifact;
late cancellation preserves committed success. Process restart cleans only owned
pending journal entries. [Storage/cancel details](03_VIDEO_STORAGE_LIFECYCLE_AND_CANCEL.md).

## Executed technical acceptance

- 24 JVM tests: 20 existing plus 4 focused, zero failures/errors/skips. Native custom
  Instrumentation assertions actually executed, beyond compiling the test APK.
- Wrapper assembleDebug, test, lintDebug and test-APK build exit 0. Lint 0 errors,
  46 warnings; pinned tools/dependencies unchanged.
- 22 successful measured engine renders include seven full production exports,
  all 19 patterns, all eight palettes, seven representative programs, digital-zero
  master and post-finalization-cancel retry. Separate final-APK UI export and saved
  composition export also pass. Master-zero AAC decodes to peak PCM16=0.
- Actual MediaExtractor track/frame tables, Android decoder frames, MediaPlayer,
  external Photos/YouTube Music viewers and real sharesheets were checked. The
  independent host ISO-BMFF parser passes seven delivered files. No media was sent
  to another person. [Full evidence](04_BUILD_TEST_NATIVE_MP4_EVIDENCE.md).
- AAC priming initially failed sync (52.6ms); corrected and remeasured. Audio lag
  samples across measured points: [0]. Maximum combined A/V error
  **16.000000ms** against a 33.334ms tolerance; measured lag-range drift
  **0µs**, minimum correlation **0.99918606**. These measurements cover five
  15/30-second profiles plus the final 15-second UI draft. 60/120-second frame,
  duration and playback checks pass; decoded sync correlation for those long clips
  was NOT RUN. No claim of sample-perfect AAC or universal codec delay.
- Final installed APK SHA matches the handover. Actual unsaved BPM125 output
  matches expected decoded PCM; a saved snapshot exports without a DB write.
  WAV full15s SHA matches its deterministic renderer; WAV Cancel/Retry and both
  directions of the global gate pass. UI Play/Share WAV remains working.
- Native setup/progress/success screenshots cover 360dp/393dp × font1.0/1.3,
  long filename, Cancel and reachable result actions. Final header is Video (MP4).
  Actual landscape rotation retains the same pending URI; Home cancels. An owned
  pending row is removed after process stop/restart, and published output survives.
- Active owner baseline **three rows** and schema1 are unchanged by final per-row
  digests. This preserves the current AVD, not an assertion about older snapshots.
  No Room/DataStore wipe, destructive migration or system volume change occurred.

## Measured full exports

All rows: 720×1280, AVC video, AAC-LC 48000Hz/two channels, two tracks.

| Pattern / instrument | Selected s | Video frames | Video duration s | AAC packets | AAC duration s | Bytes |
|---|---:|---:|---:|---:|---:|---:|
| pendulum / PIANO | 15 | 450 | 15.000000 | 704 | 15.021300 | 6816866 |
| flower / MUSIC_BOX | 30 | 900 | 30.000000 | 1407 | 30.021300 | 9343243 |
| wave / KALIMBA | 15 | 450 | 15.000000 | 704 | 15.021300 | 6850720 |
| orbit / WARM_GLASS | 15 | 450 | 15.000000 | 704 | 15.021300 | 3989921 |
| helix_bloom / GUITAR | 15 | 450 | 15.000000 | 704 | 15.021300 | 6766891 |
| heart / FLUTE | 60 | 1800 | 60.000000 | 2813 | 60.021300 | 14517949 |
| infinity / KOTO | 120 | 3600 | 120.000000 | 5625 | 120.000000 | 55328746 |

## Delivery and limits

APK: `handover/phase_02b/Kinetic_Music_Pendulum_02B_MP4_Export_debug.apk`
(38024438 bytes, SHA-256 `b5600fa94996a6fc8313929358891c6b3e3d988e4e484aaf6be719db1f0fe3e6`). Original debug application ID
`com.kineticmusic.pendulum.debug` and certificate retained. DELTA and exact changed
file counts, closed-container SHA/size and separate evidence hashes are recorded in
`handover/phase_02b/DELIVERY_INTEGRITY.json`, outside the ZIP to avoid recursion.
APK is separate from DELTA; six full first-party sample MP4s are separate in the
handover evidence directory. Large60/120 samples remain on the AVD; exact hashes
and native identifiers are in MP4_VALIDATION.json. A small3s reproduction clip,
decoded frames, UI screenshots, reports, source and authentic logs are in DELTA.

Evidence is API36 POCO_F5_PRO **emulator**, not physical POCO hardware. API29/vendor
hardware, physical listening/thermals, full 19-mode owner aesthetics, full TalkBack,
native-speaker localization and long-session soak remain NOT RUN/OWNER PENDING.
1080p and video SAF are optional P1 and absent. Seven draft locales are marked
UNVERIFIED_TRANSLATION. This does not self-approve owner UAT or universal codecs.

Use [Indonesian UAT checklist](05_OWNER_POCO_UAT_CHECKLIST_ID.md).
**STOP after PHASE 02B. No next phase or Git mutation is authorized.**
