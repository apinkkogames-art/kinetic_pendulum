# Consolidated decision reconciliation proposal

PHASE 00C-00; 12 November 2026 (Asia/Jakarta). Status: DRAFT_OWNER_REVIEW.
This is a review proposal, not a second source of truth. Approved choices remain in [owner register](../../authority/01_OWNER_DECISIONS.md), and latest explicit owner instructions prevail.

## Existing choices retained

| Topic | Governing decision | Audit treatment |
|---|---|---|
| Product title / Play title | OD-001 | APPROVED: Kinetic Music: Pendulum. Namespace and trademark/listing availability not determined |
| Background and palette | OD-002/003; current phase prompt §5 | APPROVED: global #000000; #FF2BB5/#19F1FF/#8854FF, occasional #FFCF58; focused expressive glow, gradients local to art/CTA |
| First-party Kotlin and Compose | OD-004 | APPROVED direction; XML manifest/resources/icons permitted; no WebView implementation |
| Renderer / timing / persistence | OD-005 and current prompt | APPROVED direction: OpenGL ES candidate, sample-aligned deterministic timeline, Room/DataStore; technical backend remains PROPOSED |
| Offline core / original provenance | OD-006; active AGENTS | APPROVED: no paid backend/AI API dependency; no competitor code/audio/art/models reused |
| Delivery / authorization | OD-007..010 | APPROVED: phase-specific work, report/DELTA/UAT, no commit/push without separate permission |
| P2 / screen contracts | OD-011/012 | PROPOSED P2 delivery; DRAFT_OWNER_REVIEW screens, no blanket SRD LOCKED status |
| Application ID and versions | OD-013/014 | UNDECIDED; no namespace, minSdk, exact dependency versions chosen |

Legacy labels APPROVED_DIRECTION / APPROVED_STACK are interpreted as approval of direction only. This report uses APPROVED / DRAFT_OWNER_REVIEW / PROPOSED / UNDECIDED / DEPRECATED_REFERENCE for authority classification; immutable source terminology stays intact.

## Existing open decisions and proposed exit evidence

| Existing ID | Current status | Concrete next decision/evidence | Required before |
|---|---|---|---|
| APP-01 | UNDECIDED | Owner selects original applicationId/namespace | Android scaffold authorization |
| TECH-01 | UNDECIDED | minSdk and device/API matrix; verify then-current official toolchain/dependency compatibility | Native project creation |
| ENG-01 | UNDECIDED | Balls/BPM/delta bounds, eventsPerCycle, t=0, phase seed, MIDI limits, parameter-change boundaries and golden event vectors | 01A canonical math |
| ENG-02 | PROPOSED | AudioTrack first benchmark candidate; Oboe only if measurements justify; legal samples or accepted synth definition | 01B/03 |
| RENDER-01 | PROPOSED | OpenGL ES candidate; fps/frame metric, bloom/trail caps, low-end fallback and exact reference devices | 01C/02 |
| EXPORT-01 | UNDECIDED | WAV/MP4 profiles, 1080p placement, codecs/capability fallback, progress/cancel/error/background/process-death contract | 01D/05 |
| UX-01 | UNDECIDED | Contextual editor navigation after 360/393dp owner review | 02/03 |
| UX-02 | DRAFT_OWNER_REVIEW | Complete states, original logo/art, font/icon license, text scaling/insets/fullscreen review | 00B assets / each corresponding native screen |
| SCOPE-01 | UNDECIDED | Signed alpha subset and exceptions; six sounds/five patterns not silently reduced; Hand Music/Songs/19 sounds/15 patterns P2 | Full native contract |
| ADS-01 | UNDECIDED | Integration date and safe placements, UMP/SDK review later; alpha date gives no SDK permission | P2 monetization |
| GIT-01 | UNDECIDED | Owner may separately authorize first local checkpoint; push separate | Any commit |

## Proposed ADRs (not accepted or implemented)

- ADR-00C-01 — Engine behavior contract: define ENG-01 bounds and sample/event semantics independently of browser timers. Resolve C-04..08 before implementation; suggested golden vectors from legacy engine §6 are hypotheses to review.
- ADR-00C-02 — Export scope: propose 720p 9:16 H.264/AAC plus WAV as minimum P1, conditional 1080p placement explicitly selected by owner after 01D. Define one active export, transactional publication and lifecycle fallback. Resolve C-09; no current dependency/API advice supplied.
- ADR-00C-03 — Next visual sample: propose 00B-01 as logo + one Home card + one onboarding illustration, contact sheet and rights/provenance. Extra hero requires inclusion in the next owner's prompt. Clarify four feature cards versus optional fifth artwork file without changing navigation. Resolve C-11/GAP-02.

No functional owner choice was changed. No full v1.1 SRD/architecture copy was created. Future approved reconciliations should preserve FR/NFR/UX IDs and reference this audit; only explicit owner acceptance can promote them to authority.
