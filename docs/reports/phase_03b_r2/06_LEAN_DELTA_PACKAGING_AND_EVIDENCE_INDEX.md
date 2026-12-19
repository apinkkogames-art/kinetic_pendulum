# Lean DELTA packaging and optional evidence — 03B-R2

The packager at `handover/phase_03b_r2/package_delta.py` uses a literal closed
allowlist: eight first-party Kotlin/Gradle product/test files, six Markdown
reports and named concise JSON/CSV proof. It never recursively packages a report
or evidence directory. Only added/modified files enter DELTA; unchanged baseline
source/assets, historical reports and old deliveries are not repackaged.

**No QA WAV/MP4/other audio, screenshots, recordings, trace, raw logs, XML dumps,
database, cache, SDK, old APK/ZIP, competitor/reference media or secret enters ZIP.**
No contact sheet is needed. Test APKs and debug APK remain outside ZIP. All large
media and profiling evidence are optional local files under
`handover/phase_03b_r2/evidence_optional/`.

OPTIONAL_EVIDENCE_INDEX.csv lists each optional file’s local path, byte size,
SHA-256 and purpose/validity. Final A/B uses `baseline_*` and **`post_verified_*`**.
`post_final_*` is the rejected ~91ms candidate; `post_release_*` is the earlier
200ms/pre-integer-lookup candidate; `span_candidate_*` is a discarded mixer trial.
Older failed smoke attempts are harness failures, retained and labelled separately.
The first compressed baseline trace was redirected through PowerShell text and is
not a usable trace. Only the later raw-byte post_atrace.trace supports trace summary;
it is a separate perturbed profile run, not acceptance-window FPS evidence.

The APK is copied separately to:
`handover/phase_03b_r2/Kinetic_Music_Pendulum_03B_R2_Performance_debug.apk`.
DELTA is:
`handover/phase_03b_r2/PHASE_03B_R2_PERFORMANCE_AUDIO_LEAN_DELTA.zip`.

After closing ZIP the packager tests CRC, safe project-relative paths, exact
allowlist membership, no duplicate entries and every member’s bytes/SHA-256 against
disk. DELTA_MANIFEST.csv records every changed payload file. The manifest is the
sole extra ZIP member; its own hash is certified externally to avoid recursive
self-hashing. Baseline preservation is checked again before packaging.

**Actual final APK/ZIP sizes, SHA-256, changed-file/member counts, compressed-size
breakdown by category, ZIP-container overhead and each member’s CRC/hash are in
`handover/phase_03b_r2/DELIVERY_INTEGRITY.json`, outside ZIP.** This avoids a report
inside an archive depending on its own final size/hash. The packager rejects an
unexpected DELTA above10MiB for inspection; correctness is not reduced to hit a size.

The complete baseline inventory and local helper scripts remain available beside
their reports/handover but are excluded from the lean archive. The archive is a
delta for this existing project, not a standalone full-source distribution.
No Git initialization/commit/push/reset/clean, owner data deletion, AVD reset or
automatic next phase occurs. Use checklist05; STOP and await owner acceptance.
