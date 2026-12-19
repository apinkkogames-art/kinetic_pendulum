# Owner Decision Register — Approved vs Proposed

| ID | Decision | Status | Evidence/notes |
|---|---|---|---|
| OD-001 | Product/Google Play title: `Kinetic Music: Pendulum` | `APPROVED` | Owner selected explicitly, 12 Nov 2026 |
| OD-002 | Root/background shell **#000000 true black** | `APPROVED` | Owner: background black only, rest same |
| OD-003 | Visual direction **Hyper Magenta Drive**, magenta/cyan/violet focused glow/gradient | `APPROVED_DIRECTION` | Individual art/layout still requires owner UAT |
| OD-004 | First-party Kotlin + Jetpack Compose UI | `APPROVED_STACK` | XML resources remain valid |
| OD-005 | OpenGL ES for motion, sample-clock audio, Room, later MediaPipe Hand Music | `APPROVED_DIRECTIONS`, implementation still requires spike | Choose exact API after benchmark |
| OD-006 | Offline-first core, no paid AI API/backend dependency | `APPROVED` | Ads and consent online only when applicable |
| OD-007 | Work via Codex in VS Code, owner UAT on emulator/device | `APPROVED` | No work outside approved phase |
| OD-008 | Every phase: report + changed-file DELTA ZIP + test evidence | `APPROVED` | Manifest+status required |
| OD-009 | No Git commit or push without explicit owner permission | `APPROVED` | Do not infer from task authorization |
| OD-010 | Docs baseline first, assets phase second, Kotlin implementation after gates | `APPROVED_FOR_CURRENT_ORDER` | Do not create Android project in 00C |
| OD-011 | Hand Music is a later parity phase, not promised within 14-day alpha | `PLANNED` | Confirm final release split |
| OD-012 | Full screen-by-screen R4 UI layouts | `PENDING_UAT` | Selected direction != screen sign-off |
| OD-013 | Package namespace / applicationId | `UNDECIDED` | Do not choose silently at docs phase |
| OD-014 | minSdk/targetSdk/AGP/Kotlin/Compose versions | `UNDECIDED` | Verify current official support at Android foundation phase |

**Terminology:** `APPROVED` = direct owner choice; `APPROVED_DIRECTION` = visual character fixed but artwork/layout needs review; `PLANNED` = proposal, not committed requirement; `UNDECIDED` = requires decision or technical evidence. Codex must not mark unapproved items `LOCKED`.
