# PHASE 03A — TECHNICAL PASS · OWNER UAT PENDING

Kinetic Music: Pendulum · 13 November 2026 · Asia/Jakarta.

12/12 original four-section scores are implemented, additional to the 19 animation
Templates. Home→Songs exposes actual search, four categories, persistent Favorites,
detail, Preview/Pause/Stop/progress and Use This Song. Each copy opens the actual
Composer with its complete frozen score. Instrument/BPM/root, animation/palette,
ball/delta/glow and volume edits remain available; authored scale is fixed and the
UI explains that boundary. Phrase/note editing is deferred to 03B.

The owner's “jalankan dengan presisi” adopts the supplied 03A prompt; embedded
attachment instructions are the specification, not independent authorization.
[Scoped authorization ADR](../../drafts/v1_1/ADR_03A_OWNER_AUTHORIZATION.md) records
the conflict with historical 00C-only documents. Baseline: 1,845 non-generated files,
three protected POCO records, NO_GIT_REPO. No Git mutation or subsequent phase.

## Implementation and measured acceptance

| Capability | Actual evidence / result |
|---|---|
| Original scores |12 complete Intro/Main A/Variation B/Outro arrangements; stable IDs; explicit notes/rests/dynamics/lengths/layers |
| Song/legacy routing |Optional Composition.arrangement selects shared score scheduler; null retains original crossing melody |
| Shared audio |Same20 synthesis recipes/PcmSynth for AudioTrack/WAV/MP4; score velocity/gate added; no fallback player |
| Determinism |128/512/4096-frame exact float equality; restart/seek/section/tempo tests;32 JVM tests, zero failures/skips |
| Native Song flow |Neon Nocturne + Electric Bloom: actual AudioTrack, edited Composer snapshot, Save/Reopen/Save as New, restoration,30s WAV/15s MP4, gate/cancel |
| Library UI |PASS_EXECUTED_UI_ASSERTIONS_OWNER_UAT_PENDING; details in UI_FULL_RESULTS.json |
| Legacy inventory |19 patterns/19 Templates/20 programs/8 palettes retained; KineticCatalog byte-identical |
| Data |Room v1 unchanged; three original rows retain exact ID/title/timestamps/JSON digests; only isolated run-created QA rows removed |
| Build |Actual assembleDebug, test APK and lintDebug;0 lint errors/46 existing warnings; no new warning categories |
| Native non-Song MP4 |15s actual AVC/AAC export and decoded PCM/visual synchronization measured |

Score and timeline details: [ADR](02_SONG_ARRANGEMENT_AUDIO_TIMELINE_ADR.md).
Musical source, form and diagnostics: [score catalog](03_12_ORIGINAL_SONGS_AND_SCORE_CATALOG.md).
[Executed tests/native evidence](04_BUILD_TEST_NATIVE_EVIDENCE.md) distinguishes
native controllers/ViewModel checks from UI automation and owner listening approval.

## Delivery and boundaries

APK: `handover/phase_03a/Kinetic_Music_Pendulum_03A_Songs_debug.apk`.
Changed-only ZIP: `handover/phase_03a/PHASE_03A_SONGS_LIBRARY_DELTA.zip`.
Exact hashes/bytes, certificate, safe paths, manifest membership, CRC and counts
are in `handover/phase_03a/DELIVERY_INTEGRITY.json`. APK is outside the ZIP; the ZIP
is a delta for this existing workspace, not a complete standalone project. Full
native export examples and selected full original score renders are alongside the
handover; bounded screenshots/audio diagnostics are in report evidence.

Owner musical/visual acceptance remains pending for all 12 Songs; objective unique
notes/PCM do not establish human listening quality. Synth instrument realism is
unchanged. POCO evidence is an API36 emulator, not a physical device. Physical
latency/thermals, vendor/API29 codecs, long-session soak, TalkBack/full accessibility
and native-speaker proofreading remain NOT RUN. Seven translations are draft /
UNVERIFIED_TRANSLATION. New Song60/120s full exports are NOT RUN (cancellation uses
120s requests); full02B15/30/60/120 owner UAT remains open. WAV02A owner6/6 acceptance
and a playing02B3s sample are the supplied owner baseline, not new claims.

Use [Indonesian UAT](06_OWNER_POCO_UAT_CHECKLIST_ID.md). **STOP after 03A.**
