# 09 — QA, UAT & Release Gates (Owner + Codex)

## Testing strategy
Unit (`music-domain`, `music-clock`), renderer snapshot/golden files, instrumentation (Room, export/MediaStore/permissions), real-device UAT, audio perception and long-run soak, nonfunctional privacy/ads acceptance. Codex's green JVM tests **cannot substitute** for owner native UAT.

## Device matrix
| Profile | Example | Required check |
|---|---|---|
| Owner primary | POCO F6 Android 16 | P0/P1 all + export 1080p where supported |
| Midrange Android 12–14 | representative hardware | audio underruns, thermal, 720p fallback |
| Minimum API candidate | emulator/device Android 8 (API 26) or approved min API | storage permissions, codec query, font layout |
| Small display | 360dp width | editor controls, no overflow |
| Tier-1 locale | en-US, en-GB, de-DE in P2 | consent and UI localization |
| Offline | airplane mode + cold launch | 100% core flows without ad/remote calls |

## Critical native UAT cases
| Test ID | Scenario | Expected result | FR/NFR |
|---|---|---|---|
| UAT-001 | install/open fresh app | direct language/onboarding, no forced ad/login | FR-001/002, NFR-13 |
| UAT-002 | create first tune | notes audible and animated within 45s | FR-003, NFR-03 |
| UAT-003 | change ball count/BPM/delta while playing | smooth deterministic note sequence, UI value correct | FR-004..006 |
| UAT-004 | root/scales/instrument switching | pitch matches selected scale and no clipping/clicks | FR-007..008 |
| UAT-005 | five visuals + custom palette | no obvious jank or state loss | FR-009..010, NFR-01 |
| UAT-006 | fullscreen play then back | stays same beat and config | FR-011 |
| UAT-007 | save/rename/duplicate/delete, restart | data correct, confirmation/undo, no loss | FR-015..017 |
| UAT-008 | build from template & edit | template immutable; user copy saved | FR-013/014 |
| UAT-009 | WAV export 30s | valid file and 30s duration ± tolerance | FR-018 |
| UAT-010 | MP4 export 9:16 30s | playable, H264/AAC where supported, ≤1-frame AV offset | FR-019/020, NFR-02 |
| UAT-011 | share export / gallery | URI safe, file readable by 3rd-party player | FR-021/022 |
| UAT-012 | cancel export 1% / 50% / 99% | no broken published files, clean retry | FR-020/022, NFR-15 |
| UAT-013 | 2 simultaneous export taps | single owner, other request disabled / clear notice | FR-020 |
| UAT-014 | airplane-mode cold launch and full core path | functional save/edit/export, no network blocker | FR-025, NFR-06 |
| UAT-015 | Bluetooth/headphone unplug/phone call | audio focus correct; no crash | FR-031 |
| UAT-016 | background/minimize/restore during export | truthful progress or cancellation; no file corruption | NFR-05, NFR-15 |
| UAT-017 | near-full storage / codec failure | actionable error, no partial gallery item | FR-022 |
| UAT-018 | app process killed after save | saved preset remains, old draft policy obeyed | FR-023/034 |
| UAT-019 | TalkBack, text scaling, reduced motion | safe navigation, readable values | FR-027/028 |
| UAT-020 | no internet / ad request failure after P2 integration | no interruption to music or export | FR-025, NFR-13 |
| UAT-021 | consent EEA/UK/US as simulated | UMP flow, privacy options, appropriate ad behavior | FR-111 |
| UAT-022 | Hand Music camera denied P2 | no crash; manual mode remains, camera never activated | FR-105 |
| UAT-023 | Hand Music 1/2-hand gesture P2 | consistent chord events under good light; metrics logged locally | FR-105..108 |
| UAT-024 | Hand Music record/save/reopen P2 | explicit record, valid audio/video, camera released on stop | FR-107 |
| UAT-025 | 10-min loop + thermal | audio continuous, render adjusts quality gracefully | NFR-03/12 |

## Automated tests / gate expectations
- Music math: frequency and note event vectors, phase at `t=0`, stable deterministic seed, edge-index safety, scaling bounds.
- Audio mix: no out-of-bounds sample frame, clipping limiter, event ordering, sample counts.
- Export: monotonic pts, 30fps exactly as configured, correct audio/video track metadata, user cancellation and cleanup, encoder fallback when unsupported.
- DB: versioned preset round-trip; corrupt schema quarantined, migration tests.
- UI: Compose snapshot/semantics, navigation smoke, no developer-only banners, closed ad overlay during fullscreen playback.
- Lint: **0 errors**; warnings reviewed; unit tests all PASS. Device instrumentation compiled AND executed (not just compiled), report separately.

## Evidence format for every phase
`Build variant, device model/API, source HEAD, timestamp, steps, expected, actual, screenshots/video file names, failing stacktrace (if any), pass/partial/fail, unresolved limitations, next action.`

## Sign-off requirements
- **Technical spike:** owner approves repeatable audio/visual and MP4 demo on real phone.
- **SRD/UX:** owner approves screen/state inventory and navigation before screen coding.
- **MVP:** owner signs P1 parity limitations explicitly; don't imply Hand Music shipped.
- **Full parity:** owner tests P2 Camera, Songs, library, monetization, and locale states; no parity badge until all required tests passed.
- **Release:** Play listing/Privacy/Data Safety correct; sample licenses documented; no Play warnings; AdMob test IDs swapped correctly; crash/perf samples reviewed.
