# PHASE08C — PARTIAL · OWNER UAT PENDING

Current owner08C authorization plus ADR09 App Open follow-up was implemented. Protected source/assets/schema and explicit data handling are recorded; no next phase, Git mutation or online release operation.

| Technical gate | Status | Evidence / limit |
|---|---|---|
| R8 and resource shrinking | PASS | final_native_app_open_validation.log; mapping/configuration/usage/resources; actual optimized POCO smoke |
| Main package and release flags | PASS | upload_artifact_summary.json; min29/target36; nondebug/nontestOnly |
| JVM / lint | PASS | app83 unique + music131=214 unique; release repeats app83; lint0errors/113warnings per variant |
| Upload key | PASS | upload_key_verification.json; RSA4096/10000days; owner backup action remains pending |
| Final APK/AAB signing | PASS | final_upload_apk_signature.txt; final_upload_aab_all_entries.json:638 signed data entries |
| Static16KB compatibility | PASS | upload_native_alignment.json; upload_zipalign_final.txt; bundle PAGE_ALIGNMENT_16K |
| 16KB runtime | NOT_TESTED | Physical POCO4096; no controlled16KB image available |
| Final signed native smoke | PASS | final_signed_core, final_signed_camera, final_signed_settings; no breaking app crash observed in these bounded runs |
| App Open owner revision | PASS | First skipped; entries2/3/4 real impressions; Composer protected; actual standby SDK impression/dismissal |
| Firebase/UMP real release wiring | PASS | Configured optional toggles defaultOFF; real UMP eligible callback; official demo ads on final release; no forced geography |
| Complete regional/privacy/ad placement matrix | NOT_TESTED | Full EEA/US forms and all natural recording/session/native opportunities remain unexecuted |
| Localization/static production Settings audit | PASS | 676 source keys x8 locales no missing/format mismatch; normal branding/contact flow; no disabled Store/Terms placeholder |
| Every locale/screen/font/accessibility proof | NOT_TESTED | 8 Settings switches only;360/font baseline bounded; final four-combination harness incomplete; native proofreader pending |
| Google Play / production ads readiness | BLOCKED | No three production unit IDs; delivered signed candidate explicitly NOT_UPLOAD_DEMO; no online release operations |
| Owner acceptance | BLOCKED | OWNER UAT PENDING, no automated owner acceptance |

## Artifacts

- `D:\PROJECT\KINETIC_PENDULUM\handover\phase_08c\Kinetic_Music_Pendulum_08C_UPLOAD_SIGNED_NOT_UPLOAD_DEMO.apk` | 93948916 bytes | SHA-256 `d569de7d7c1c204a7bdf8dd5dcd1cac393467532ca646d8cc6e0845399168c3b`
- `D:\PROJECT\KINETIC_PENDULUM\handover\phase_08c\Kinetic_Music_Pendulum_08C_UPLOAD_SIGNED_NOT_UPLOAD_DEMO.aab` | 56037296 bytes | SHA-256 `8cf0ec9ed198c8ee244e4f74e08c1b26ccf033acd7187b8eec99c8315216d760`
- `D:\PROJECT\KINETIC_PENDULUM\handover\phase_08c\Kinetic_Music_Pendulum_08C_debug_testOnly.apk` | 147399817 bytes | SHA-256 `3888b80f339dadf7173881818e96db5282e995ee7d440dc75b394b2f7544beee`

## Remaining objective gates

- OWNER UAT PENDING; final acceptance is separate from implementation authorization.
- No production unit IDs; signed QA AAB remains NOT_UPLOAD_DEMO. No Play upload or account change.
- 16KB_RUNTIME_NOT_TESTED: physical POCO uses4096-byte pages; static ELF/ZIP/bundle checks passed.
- Complete EEA accept/reject/manage and US opt-out matrix, all native placements and natural Hand/Face/recording interstitials were not rerun on final binary.
- Static localization coverage is complete; every visible state in8languages, native proofreading, accessibility and all360/393/font1.0/1.3 combinations are not fully verified. Final layout harness recorded360/1.0 only before navigation failure; earlier optimized360/1.3 evidence exists.
- Camera model readiness passed, but actual optical musical performance/recording/save/share and long-duration behavior were not proven.
- Speaker/headphone listening, full frame-pacing/jank measurement, large exports and all-device compatibility remain unverified.
- Upload-key backups remain OWNER_ACTION_PENDING; no backups claimed.

Early checkpoint00 and pre-revision artifacts describe historical intermediate state only. This final report and the exact hashes above supersede them for delivery. SDK callbacks do not constitute owner acceptance or revenue. All-device, all-locale-screen, optical musical-recording and long-duration behavior are not inferred from bounded smoke.

DELTA_MANIFEST.csv lists payload files; DELIVERY_INTEGRITY.json outside ZIP also covers the manifest itself, ZIP CRC/path/casefold/membership/hashes and baseline protection. APK/AAB, credentials/JKS/PEM, private Google config, databases, logs/screenshots/media/traces/mapping/builds/caches and unchanged source are excluded. Evidence index is outside DELTA.

Data: Baseline main package was absent, so three historical protected owner creations could not be verified. Before final certificate switch, two current QA-created records and DataStore preferences were copied to an owner-only local evidence directory and verified against a read-only logical SHA256 snapshot. Update failed with INSTALL_FAILED_UPDATE_INCOMPATIBLE. Owner prompt explicitly preauthorized dummy main-package reinstall; only main and this phase instrumentation package were uninstalled/reinstalled. First restore source access failed (count0); host rejected that result. Correcting permissions only on the derived QA transfer directories allowed exact restore: count2, creations SHA2564436ee1c679762f33714ee651e42c4174ac41ab804551f2f2460932c483a94dd, preferences SHA2568fa0f56b1fa9fe63039b31547ba9968f73126644ca8a67933f3326ccd3a6aaa3. Device transfer source removed after verified restore. UMP/ad journal not copied or fabricated. Final core smoke adds one separately named QA creation; no original restored row edited. External music, other applications, authorities/assets/schema untouched. Signed runner predates two backup-only/source-readability guard changes in delivered test source; it contains and executed the same restoration/core/camera/settings/layout logic. Final test-source compile recorded separately; production source unchanged since owner final signing.

NO_GIT_REPO; no init/commit/push/reset/clean. STOP — AWAIT OWNER REVIEW. Do not auto-start Final Integration.
