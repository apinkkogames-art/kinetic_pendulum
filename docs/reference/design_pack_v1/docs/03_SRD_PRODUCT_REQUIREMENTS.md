# 03 — System Requirements Document (SRD) v1.0

**Product codename:** Pendulum Music Studio (placeholder; not final brand). **Baseline:** 2026-11-11. **Status:** DRAFT — OWNER REVIEW. **Product:** Android native Kotlin/Compose, US/UK first, English first, offline core, AdMob optional staged. **This is a design specification, not a coding instruction.**

## 1. Business & user objectives
### Goals
G-01 Let novice users hear and see their own first pendulum tune in **≤45 seconds**, no account, no mandatory ad.  
G-02 Generate shareable audio or 9:16 videos **offline** with reliable A/V synchronization.  
G-03 Match relevant reference capabilities before claiming parity; exceed on usability, export, ad restraint, privacy.  
G-04 Improve D1/D7 via saved work and creative presets; measure rather than assume retention.  
G-05 Support AdMob without interrupting sound; no backend for core.

### Non-goals at P1
Online social feed, server sync, AI audio/image generation, importing copyrighted popular songs, livestreaming, remote backend, auto-detecting all instruments, collaborative editing, user account, camera hand gestures (P2), online templates required for play.

### Personas
- **Creator casual (US/UK, mobile first):** wants 15–60 s colorful music videos for Shorts/TikTok/Reels; values effortless export.
- **Music hobbyist:** wants tempo, scales, harmonics, reproducible sound; values accurate controls and saved configs.
- **Relaxation listener:** wants satisfying sustained visual music with zero interruptions; may revisit playlists.
- **Gesture experimenter (P2):** performs live chords using camera; values privacy and responsive audio.

## 2. App information architecture
`Splash (minimal) -> Language (optional first launch) -> Onboarding (skippable) -> Home -> {Create, Templates, My Creations, Songs [P2], Hand Music [P2], Settings}`.  
`Create/Template -> Editor -> Fullscreen Player / Save Dialog / Export -> Export progress -> Export Result -> Share`.  
`My Creations -> Open/Edit/Play/Export/Rename/Duplicate/Delete`.

## 3. User journeys and acceptance
**UJ-01 First sound:** cold start, skip onboarding, Home tap Create, preview tune audible within 45 sec, no forced permissions or ads.  
**UJ-02 Template-to-video:** choose template, edit BPM/instrument, preview, export 9:16 30sec, verify gallery and external playback; no login.  
**UJ-03 Save and resume:** create/edit/save, kill/restart app, reopen same configuration and replay equivalent notes/colors.  
**UJ-04 Offline:** airplane mode cold start, open template, play, save, export & share via local Files app. No failure modal for ads network.  
**UJ-05 Device constraints:** low battery / display rotation / background / audio focus / call / thermal event produce graceful pause or quality drop without corrupting audio files.  
**UJ-06 P2 Hand Music:** opt-in camera, guide, gesture notes, record stop, view in collection; camera permission denied displays safe alternative; no camera use outside session.

## 4. Functional Requirements — P1 Core (all MUST unless otherwise marked)
| ID | Requirement | Verification / done |
|---|---|---|
| FR-001 | English as first locale, optional skip onboarding; language choice persisted | First-run and restart tests |
| FR-002 | Home shows Create, Templates, My Creations, Settings; P2 entries labelled only when implemented | Nav smoke test; no fake buttons |
| FR-003 | Composer playable immediately with a working starter scene | 2 taps from home |
| FR-004 | Ball count is editable and validated to approved bounds (proposed 1–32 P1) | Boundary tests 1/32, reject invalid |
| FR-005 | BPM editable; bounds proposed 30–240 and fine step control | Round trip persisted; playback correct |
| FR-006 | Tempo delta as 1/X and display effective frequencies | Formula verified against spec & tests |
| FR-007 | Root key and at least 7 scales with deterministic pitch mapping | Per-scale snapshots |
| FR-008 | At least 6 properly licensed sound sets P1; no samples from competitor | License inventory; audition tests |
| FR-009 | At least 5 polished patterns P1: Pendulum, Wave, Orbit, Spiral, Heart (or owner-approved equivalents) | reference screenshot and frame tests |
| FR-010 | Color picker/presets plus high-contrast option | Save & restore all color params |
| FR-011 | Preview controls play, pause, restart, volume, fullscreen | Audio and visual always consistent |
| FR-012 | Physics/timeline is deterministic for given preset+time | Golden event-list tests |
| FR-013 | Template library is bundled offline, categorized, usable from Home | Airplane-mode test |
| FR-014 | Preview template before editing; start from it without modifying source template | Template immutable; copy-on-open |
| FR-015 | Save named composition in Room as versioned config | Kill/relaunch load equality |
| FR-016 | Duplicate, rename, delete with undo/confirmation for destructive action | Transaction and UI tests |
| FR-017 | My Creations lists items with thumbnail, date, latest edit | Pagination/lazy list if scale |
| FR-018 | Export WAV/PCM audio at 48kHz or device-safe sample rate | Parse file; play independent reader |
| FR-019 | Export video H.264/AAC in MP4, 9:16 portrait at 720p minimum | External media player validity |
| FR-020 | Export deterministic duration options (proposed 10s/30s/60s), progress, cancel | No partial published output after cancel |
| FR-021 | Export to MediaStore for gallery, app-private staging and cleanup; share FileProvider URI | Gallery and ShareSheet tests |
| FR-022 | Export may be cancelled safely; retry after failure, show actionable reason | Storage full, codec fail tests |
| FR-023 | Editor shows unsaved changes and save/discard on exit | Process death/Back tests |
| FR-024 | Undo/redo for last 20 editor actions P1 nice-to-have, not blocker | Interaction regression |
| FR-025 | Offline core works without INTERNET, login, remote API, or ad initialization | Airplane mode all core flows |
| FR-026 | Data stays on device; no auto cloud upload of creations | Network observation & privacy tests |
| FR-027 | Animation has pause/reduced-motion support | System reduce motion test |
| FR-028 | Text/inputs are accessible with semantics, ≥48dp hit targets where practical | TalkBack & contrast audit |
| FR-029 | Error, empty, loading, permission, exporting, success states are production quality | State matrix completion |
| FR-030 | UI doesn't advertise unfinished Hand Music/Songs as working features | Owner screenshot review |
| FR-031 | App supports audio focus changes (phone call, another player, headphone disconnect) | Android AudioFocus tests |
| FR-032 | Export metadata (filename, size, duration, MIME, URI) persisted correctly | MediaStore + DB tests |
| FR-033 | App offers Help/Tutorial, Terms/Privacy links from Settings | Navigation/UAT |
| FR-034 | Valid configuration has stable schema version and migration path | Old preset fixture tests |

## 5. Functional Requirements — P2 Parity (must pass before FULL PARITY claim)
| ID | Requirement | Verification |
|---|---|---|
| FR-101 | Bring original/legally sourced library to at least 19 functional instruments | 19 audited samples, no licensing gaps |
| FR-102 | Cover the 15 animation/pattern types evidenced in competitor or equivalent owner-approved variety | Full per-pattern renderer tests |
| FR-103 | Songs/demo music library (only original or public-domain content) | Playback & attribution where required |
| FR-104 | 12 locale coverage when owner approves languages; QA required for each | Layout and translation QA |
| FR-105 | Hand Music on-device hand tracking using front camera with explicit permission | Good/low light, 1/2 hands |
| FR-106 | Hand Music maps gestures to chord and tone settings; instrument can be changed | Gesture-to-note state table |
| FR-107 | Record Hand Music session only after explicit start; output gallery video | Microphone/camera privacy verification |
| FR-108 | Hand Music tutorial, preview/template list and result screen | Full UAT walkthrough |
| FR-109 | Optional non-consumable Remove Ads / PRO purchase only after owner approves business | Billing lab + purchase restore |
| FR-110 | AdMob banner/native/rewarded only at owner-approved safe placements | No audio interruption or accidental clicks |
| FR-111 | UMP / privacy options for eligible regions | GDPR/UK tests, consent state |
| FR-112 | Export additional aspect ratios 1:1/16:9 and 1080p where hardware supports | Codec fallback & tests |

## 6. NFRs (targets, not claims about APK competitor)
| ID | Type | Proposed measurable gate |
|---|---|---|
| NFR-01 | Smoothness | Median 60fps on representative modern phone, ≤5% frames missed in steady 60s scene; 30fps fallback low end |
| NFR-02 | Sync | Offline exported A/V events within **±1 video frame** at 30fps, no cumulative drift over 60s |
| NFR-03 | Audio | No audible click/dropout in 10-minute session, including repeated tempo changes |
| NFR-04 | Startup | Cold start to Home ≤3s median on reference device under warm storage (benchmark to confirm) |
| NFR-05 | Export | 30s at 720p completes on test device; 1080p conditional, progress non-stalling, no corruption |
| NFR-06 | Offline | 100% of P1 core save/edit/play/export passes airplane mode |
| NFR-07 | Reliability | No crash/ANR in owner acceptance 20 full user journeys; longer pre-release soak test needed |
| NFR-08 | Compatibility | MVP Android 8+ proposed (`minSdk 26`) pending feasibility/Play policy review; test 3 representative API bands |
| NFR-09 | Privacy | No camera permission in P1; P2 camera optional session-only and zero upload by default |
| NFR-10 | Accessibility | Dynamic text, TalkBack labels, contrast review, reduced motion |
| NFR-11 | Maintainability | Modular testable code, ownership boundaries, unit+integration tests, lint 0 errors |
| NFR-12 | Power/thermal | 10-minute continuous play test; degrade visual quality rather than audio when thermal throttles |
| NFR-13 | Ad experience | 0 ads in onboarding, active playback, recording, export; ad failure nonblocking |
| NFR-14 | Cost | No remote server/API dependency for P1; only optional analytics/ad endpoints on connected devices |
| NFR-15 | Data durability | Atomic save/export; app survives process death; never publishes incomplete MP4 |
| NFR-16 | Localization | English core first, no hardcoded text; UX works with long DE text in P2 |

## 7. UI states, screen contracts
Each screen owns: loading, ready, empty, error, offline-optional, save-in-progress, navigation/back, ad-suppression state where relevant. Editor additionally has `idle/playing/paused/unsaved/exporting`. Export uses `idle/preparing/rendering/encoding/publishing/success/cancelled/failed`; **one export active globally**, no automatic queue; user can keep browsing read-only, no second encode.

## 8. Acceptance / deferral / version rules
- Definition of Done for P1: FR-001..034 with documented exceptions, NFR gates on test matrix, owner-signed UI screenshots, real MP4/WAV output, no unsourced assets, clean build.
- Definition of Done for full parity: all P2 FR requirements approved + UAT passed; otherwise call it **P1 Core MVP** only.
- Every FR blocked by Android constraints must have traceable proposal to owner, no hidden reductions.
- Product analytics and monetization cannot block an offline render or first-use.
- Monetization claims require observed DAU, session length, eCPM per geo, fill rate, D1/D7; keyword/third-party installs alone do not qualify.

## 9. Unresolved requirements to decide in project baru
1. Brand name / icon / style sign-off.
2. P1 scope exact instruments (6 sample sets) and pattern boundaries; 19-instrument full parity P2.
3. Export audio format WAV vs AAC first, licensing of sound assets.
4. MVP `minSdk` target: 26 vs 29 based on testing and addressable market.
5. Remove Ads/Premium purchase vs AdMob-only; no forced paywall by default.
6. P2 Hand Music whether required for first store release or later release; *cannot claim parity until delivered*.
7. Sample-based engine vs pure synthesis for P0; proof must decide.
8. Competition rule revisit if PenduGalSon or more direct apps verified live.
