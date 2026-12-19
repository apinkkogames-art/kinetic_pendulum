# Per-Phase Delivery, DELTA ZIP & Owner UAT Protocol

## Phase execution
1. Owner explicitly authorizes the phase and provides prompt.
2. Codex captures baseline: `git status --short`, `git rev-parse HEAD` **only if git repo exists**; file inventory/hash when no repo.
3. Codex reads authority docs and lists **in-scope changes** and possible conflicts.
4. Codex implements only approved scope, with tests/evidence matching the phase.
5. Codex provides one Markdown phase report, a machine-readable file manifest, and one DELTA ZIP (relative paths rooted at project root).
6. Owner reviews report and manually UATs only if phase affects native UX/device behavior. Owner returns PASS, PARTIAL or FAIL.
7. Codex may create **one local commit only after explicit permission**. Git push requires separate explicit permission.

## Required report sections
`Phase ID / Baseline / Scope / Changes / Files / Evidence / Tests actually run / Tests not run / Risks or conflicts / UAT checklist / PASS-PARTIAL-FAIL / Next proposed step`.
For tests, show `command`, expected/actual, result and log file; distinguish build success from executed instrumentation and from owner UAT.

## DELTA ZIP contract
- Put artifacts under `handover/phase_<ID>/` or `docs/reports/phase_<ID>/` as the task defines.
- ZIP should contain **ONLY files created or modified during this phase**, preserving repository-relative directories. Never include unchanged files to make a "full source" dump.
- Include required report, `DELTA_MANIFEST.csv` (`path,action,sha256,bytes,reason`), environment/test notes, and Git status/HEAD (or `NO_GIT_REPO`).
- Do not include raw reference APK, sample OGG from competitors, `.git/`, build caches, `.gradle`, `.idea`, emulator images, secrets, keystores, logs containing tokens, node_modules, or personal device data.
- Deletions are **listed as `DELETE`** in the manifest and report. They cannot be physically represented inside the ZIP. Never delete without approval.
- Validate ZIP paths for traversal (`../`, absolute, drive-letter); ensure every added/modified file appears once and SHA-256 matches the disk file.
- In docs phase, content verification, crosslinks, UTF-8, manifest and ZIP integrity count as automated checks; do not claim JVM/Android tests were run.

## Owner UAT
- Documentation-only: verify folder paths, sign-off proposed conflicts, check report and DELTA ZIP integrity. **No emulator needed**.
- Asset design: image contact sheet + actual sizes; approve or request revisions. Device emulator optional for design preview; not native UX acceptance.
- Kotlin/UI: provide debug APK, emulator API/device configuration, screenshots/video, exact test steps.
- Audio/renderer/video export/Hand Music: physical device or target emulator as appropriate; real-device hardware tests when latency, thermals, camera or codec are material.

## Blocked condition
If tooling unavailable, report `BLOCKED` with the actual command/log and avoid fabricated success. Stop at gate; no background jobs or auto continuation.
