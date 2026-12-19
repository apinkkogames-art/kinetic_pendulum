# Phase Plan & Gates — 12 to 25 Nov 2026 (Alpha Goal)

| Phase | Scope | Acceptance owner | Native build? |
|---|---|---|---|
| **00C-00 DOCS** (NOW) | Stage & audit documentation, source-of-truth, conflicts, docs traceability | report+delta, no overwritten source, open decisions classified | NO |
| **00B-01 DESIGN SAMPLE** | Hyper Magenta original logo + one Home card + one onboarding art; contact sheet, SVG/preview | approve design direction & art quality | NO |
| 00B-02 ASSET P0 | 4 Home cards, onboarding 3, icons, states; WebP derivation & licenses | preview 360/393, original/legal, sizes validated | NO |
| 01A MUSIC CLOCK SPIKE | Pure Kotlin event timeline and deterministic tests | clock algorithm and note events reviewed | MAY create minimal Android project if explicitly authorized |
| 01B AUDIO SPIKE | Accurate on-device playback, short demo | sound/no dropouts, report on emulator/device | YES |
| 01C VISUAL SPIKE | OpenGL ES live pendulum, focused neon bloom | visual sync/FPS and resource use | YES |
| 01D EXPORT SPIKE | Short deterministic WAV/MP4 9:16 | real files, metadata/sync quality reviewed | YES |
| 02 APP FOUNDATION | Compose nav, tokens, accepted screen states | native Home/Composer parity with approved HTML | YES |
| 03 CORE COMPOSER | Real parameter controls, playback/visual | functional UAT and state persistence | YES |
| 04 TEMPLATES & STORAGE | Room, presets, creations | save/open/rename/delete tests | YES |
| 05 EXPORT & SHARING | production cancel/progress/media publishing | device file validation | YES |
| 06 ALPHA UAT | regression, performance, fixes | owner alpha verdict | YES |
| P2 PARITY | Songs, 19 timbres, visual catalog, Hand Music camera | separate full parity UAT | YES |

**Schedule caveat:** 25 Nov is a stretch **alpha** milestone, not a guaranteed delivery or release. Scope must reduce if export/engine feasibility fails, rather than falsely marking P2 features complete. Design assets and native phases may be parallel only by explicit owner decision; do not let Codex auto-run all phases.

## Gates to unlock phases
- 00C-00 closes only on owner docs approval.
- 00B-01 closes only on owner approved contact sheet and asset license provenance.
- 01A starts only after owner explicitly authorizes Android implementation and docs+technical contract is reconciled.
- No phase can auto-advance without owner approval even if automated tests PASS.
