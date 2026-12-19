# 10 — Roadmap, Effort, Feasibility & Development Gates

**Objective:** enable Codex-based execution without jumping prematurely into coding. Times are **rough owner planning ranges**, not guarantees; assume one focused Android developer directing Codex plus manual owner UAT, not a staffed team. Development schedule does not include store review delays, unknown codec/camera defects, or extensive graphic design outsourcing.

## Proposed phase roadmap
| Phase | Scope | Indicative effort | Hard stop / owner gate |
|---|---|---|---|
| 00 — Design Validation | Audit this pack, competitor runtime walkthrough, approve SRD, UI, licensing and technical decisions | 3–5 working days | Owner signs design baseline |
| 01 — Technical Spike | Deterministic event timeline, realtime audio, GL/Canvas 8-ball visual, 30s WAV + MP4 proof | 1–3 weeks | Owner real-device AV sync UAT PASS |
| 02 — Core Shell/UI | Kotlin multi-module scaffold, navigation, Home, Language/Onboarding, Compose design system | 1–2 weeks | UI states & parity approved |
| 03 — Composer & Templates | Edit, 7 scales, 6 licensed instruments, 5 patterns, preview/full-screen, bundled templates | 2–4 weeks | 60fps/audio tests PASS |
| 04 — Save/Export/Share | Room, library, thumbnail, reliable 9:16 MP4/AAC, WAV, MediaStore, error/retry/cancel | 2–4 weeks | Export and offline QA PASS |
| 05 — MVP Hardening | accessibility, localization hooks, performance, crash, owner UAT, privacy, Play prep | 1–2 weeks | P1 release candidate accepted |
| 06 — Full Pendulum Parity | 19 instruments, ≥15 visuals/equivalent, original songs catalog, locale QA | 2–4 weeks | Parity core verified |
| 07 — Hand Music Parity | CameraX, on-device ML, gestures, tutorial, record & gallery, quality/fallback | 3–6 weeks | P2 camera/privacy/perf UAT PASS |
| 08 — AdMob + Billing | UMP, appropriate ads, optional Remove Ads SKU, analytics, US/UK compliance | 1–2 weeks | Policies and real ad behavior QA PASS |

**Parallelization caution:** total phases may exceed simple sums due to feedback and refactor. Rough: P0+P1 **7–14 weeks**; full parity including Hand Music and monetization **additional 6–12+ weeks**; high variance depending on skills and devices. Treat these as estimates, not delivery promises.

## Phase execution contract
- One phase = **one Codex prompt**, restricted scope, *no* out-of-scope redesign, tests + report.
- At phase start: read locked SRD, approved prototype, ADR, previous checkpoint, git status. Do not use these DRAFT docs as locked until signed.
- At phase end: changed file list, requirements mapping, tests/lint/build results, device test checklist, known limitations, small delta archive and owner review.
- All fixes must be reviewed and signed off; local commits only when owner authorizes; no push unless explicitly asked.
- No auto-skip of incomplete P0 or camera privacy gates. Do not add unnecessary permissions or analytics libraries early.

## Risk register
| Risk | Severity | Mitigation / exit |
|---|---|---|
| R-01 Audio and visual desync | CRITICAL | single audio timeline, offline frame events, test 60s 30fps |
| R-02 MediaCodec fragmentation | HIGH | capability discovery, 720p fallback, process cancellation tests |
| R-03 Prototype scope balloon (Hand Music) | HIGH | separate P2 module and signed cut-line |
| R-04 Frame drops and battery/thermal | HIGH | OpenGL vs Canvas spike; dynamic trail/glow quality |
| R-05 Sample licensing/size | HIGH | audit provenance, use CC0/created sounds, do not copy APK |
| R-06 Audio underflow / Bluetooth | HIGH | buffer tuning, AudioFocus, audio-device tests |
| R-07 Ad UX causes poor ratings | HIGH | no entry/play/record/export interstitial; optional placements |
| R-08 US/UK demand not proven organic | HIGH | avoid revenue forecasts; validate ASO & source via soft launch |
| R-09 Competition threshold might be exceeded | CRITICAL | audit PenduGalSon and other synonym search before claiming Blue Ocean |
| R-10 Store policy/privacy | HIGH | verify 2026 Play and ads policies, UMP, camera handling |
| R-11 Repeated export corrupts files | HIGH | global export owner, transactional staging/publish |
| R-12 Android min version / target rules | MEDIUM | select SDK versions against official Play requirement at implementation |
| R-13 ML gesture accuracy / camera | HIGH | only P2, test multiple skin tones/light/phone cameras; no false claim |
| R-14 Language QA incomplete | MEDIUM | en core then reviewed DE/FR etc, fallback locales |

## Architecture selection and go/no-go gates
1. Spike 01A: Compare Compose Canvas vs OpenGL (same animation), 1/8/16/32 balls. Select renderer based on actual FPS and export reusability.
2. Spike 01B: Compare AudioTrack vs Oboe need; prefer simplest stack meeting audio latency and stability, avoid JNI by default.
3. Spike 01C: Try MediaCodec/MediaMuxer procedural frames then assess Media3 Transformer composition for postprocessing. Fail to reliable sync => **NO-GO** full implementation.
4. Assets: documented licensed sample pack; if absent, synthesizer fallback with owner acceptance.
5. Camera: only after core accepted. Runtime official app walkthrough before phase feature scope final.

## Backlog priority
- **Must for P1:** Editor, timed audio/visual, templates, save, 9:16 export, local share, offline, error states, original design.
- **Should for P1:** Undo/redo, advanced fine BPM control, reduced-motion, one-tap recording of demonstration.
- **Must for full parity (P2):** Hand Music camera flow, finger chord logic, recording, songs, 19+ instruments, visual pattern variety, consent/monetization if deployed.
- **Could after release:** User-generated template sharing file, generative variations, landscape tablet studio, 4K where performance permits, cloud/social only after separate business case.

## Required owner decisions at project initialization
- Confirm baseline acceptance, brand identity, relative priority of Hand Music vs first Play release, whether to ship AdMob in v1, paid upgrades, UI dark/light, target min Android, audio samples licensing, repo location and git rules. Approval captured once, not repeated per subtask unless changed.
