# PHASE 00B-01 — PARTIAL / PENDING_OWNER_UAT

Kinetic Music: Pendulum · 12 November 2026 (Asia/Jakarta).

Asset/document production and automated checks: PASS when the accompanying validator exits zero. Overall phase acceptance: **PARTIAL**, because owner visual acceptance, proposed localization roster acceptance and human review remain pending. No translation, native implementation or full-parity claim is made.

## Execution authority and bounded scope

The owner's “jalnkan dengan presisi” request adopts the supplied R2 prompt for **00B-01 only**. Its text is a scoped task specification, not authority to change unrelated decisions. Verbatim prompt and hash are retained. Older AGENTS/README/authority current-phase wording still references 00C-00; latest owner request supplies this specific next-phase authorization. Those originals and 00C reports remain unchanged; their checklists are not retroactively signed. [Proposed ADR](../../drafts/v1_1/ADR_00B_01_BOUNDED_SAMPLE_AND_GLOBAL_L10N.md) records this handling and the proposed global roster.

Scope completed: exactly three original SVG sample masters, actual PNG/WebP derivations, static placement/contact-sheet previews, complete revised SRD/UX drafts and global localization/evidence documents, rights/register, validation, changed-file manifest and DELTA. No Create hero illustration, other Home/onboarding batch, icon batch, font download, Lottie/audio/store media, Android scaffold, Kotlin, Gradle, APK, Git init/commit/push or automatic next phase.

## Baseline and protected state

Exact root D:\PROJECT\KINETIC_PENDULUM. Baseline 51 files, no existing source/export/inventory assets and no Git repository. Git status/HEAD probes returned “not a git repository”; recorded as **NO_GIT_REPO**, not initialized. Initial sizes/SHA-256 and task-prompt hash: [baseline](BASELINE_INVENTORY.json). All 51 pre-existing files, including six docs/authority files, all design authority files, R4 screenshots, archived specs, prior reports/delivery and existing decision proposal retain exact bytes and hashes. [Original/current comparison](PROTECTED_HASH_COMPARISON.csv) provides every actual hash, rather than a partial hand-picked sample. No baseline files modified or deleted.

Competitor ZIP: **NOT AVAILABLE** in root/design/reference/competitor. Existing R4 Home/Composer screenshots inspected as our reference. Competitor observations are prompt-reported only; no invented image filenames/order or Composer/Export evidence. Details: [matrix](../../drafts/v1_1/COMPETITOR_VISUAL_REFERENCE_MATRIX.md).

## Three exact masters and exports

| Sample | Editable SVG | Main export / dimensions |
|---|---|---|
| Brand | design/source/brand/kinetic_music_mark.svg | design/export/previews/kinetic_music_mark_512.png, 512x512; 48x48 and 24x24 PNG checks |
| Templates Home card | design/source/home/home_templates.svg | design/export/webp/home_templates.webp, 1024x640; home_templates_512.webp, 512x320 |
| Hear motion onboarding | design/source/onboarding/onboard_hear_motion.svg | design/export/webp/onboard_hear_motion.webp, 1080x1270 |

Original deterministic SVG geometry, named editable groups and reusable gradients/filters. No rendered words, external references, embedded raster, competitor graphics or random starfield. Three light layers retain a sharp core, medium halo and dim broad bloom. Black-safe opaque underlays are intentional; these are not transparent cutouts, VectorDrawables or adaptive-icon layers. Two lossless PNG reference renders are retained solely for reproducible pixel/edge QA of WebP exports.

[Contact sheet](../../../design/inventory/ASSET_PREVIEW_CONTACT_SHEET.png): actual assets, brand at 512/48/24 pixels, Home card crops and onboarding layouts at 360/393dp on true black. Eight separate phone PNGs cover Home/onboarding x 360/393 x 1.0/1.3 text simulation; editable preview-only HTML is included. UI overlay hierarchy derives from R4, with a separate text Create CTA, available cards and no P2 functional entries. No fourth asset is created. This is browser UI simulation, not production UI or native text rendering.

[ASSET_REGISTER.csv](../../../design/inventory/ASSET_REGISTER.csv) records dimensions, bytes, source, provenance, checksum, color tokens and PENDING_OWNER_REVIEW status. [Rights](../../../design/inventory/RIGHTS_AND_LICENSES.md) distinguish original geometry from existing runtime tools and preview-only system fonts. No licenses inferred for unacquired font candidates.

## Complete draft revision and localization

[SRD v1.1](../../drafts/v1_1/03_SRD_PRODUCT_REQUIREMENTS_v1.1.md) preserves all 46 FR and 16 NFR IDs. Changed table rows only: FR-001 (P1 system/picker locale selection, persistence, sync, dirty-state-safe switching/fallback), NFR-16 (complete externalization/plurals/format/glyph/accessibility/no image copy), FR-104 (P2 twelve human-reviewed locales). All unrelated requirement rows remain byte-equivalent after newline normalization. Name, selected visual direction and conditional 25 November alpha passages updated minimally.

[UX v1.1](../../drafts/v1_1/06_UI_UX_DESIGN_SYSTEM_AND_SCREENS_v1.1.md) retains UX-00..18, updates selected palette/true-black shell and UX-01/12 language contracts, adds 360/393dp/1.3x/native-script/glyph/state requirements. All screen details remain DRAFT_OWNER_REVIEW. Existing reference and authority files are not rewritten or locked.

[Global spec](../../drafts/v1_1/LOCALIZATION_GLOBAL_MARKETS_SPEC.md) proposes eight P1 families: **en, de-DE, fr-FR, es-ES, ja-JP, ko-KR, pt-BR, zh-Hant**. English serves multiple markets with regional formats. All eight full-resource statuses: **MISSING**; native reviewers UNASSIGNED; primary-flow UAT NOT RUN; advertised NO. No Android resources or translations created. Recommended achievable alpha subset: reviewed English first; Japanese/Brazilian Portuguese conditional on reviewer capacity; remainder by readiness, owner decides. Core composer/export must not be displaced by unreviewed translations.

Country distribution differs from language coverage and does not imply app-specific eCPM. Brazil is strategic, not automatically US/Japan-equivalent revenue. Traditional Chinese targets Taiwan/Hong Kong; mainland China is excluded from normal P1 Google Play strategy. The official general content page currently links to a paid-app country list, which includes Taiwan/Hong Kong and omits mainland China; this alone is not a guarantee for all free apps or our eventual release. Developer registration eligibility is separate. Source check and limits: [official references](OFFICIAL_REFERENCE_CHECK.md). No market profitability claims or legal distribution assessment made.

## Actual validations and limitations

[Validation results](06_VALIDATION_RESULTS.md), machine observations, browser logs and [ID comparison](REQUIREMENT_ID_COMPARISON.json) provide commands/versions/outputs. Executed: XML/viewBox/geometry/reference checks; real Chromium blur rasterization; PNG format/dimensions; WebP signatures, Pillow decode, lossless pixel equality and independent browser decode; black edge/corner and mark circular-mask signature safety; eight phone previews plus complete contact-sheet bounds and text-box checks; FR/NFR/UX set/count/row preservation; localization matrix/contract audit; UTF-8/local links; all baseline hashes; bounded no-Android scope; closed ZIP path/CRC/membership/digest/disk-delta equality.

Initial heading line-box overflow was corrected by increasing preview line height. Final outputs have no measured overflow; this is not proof for translated Android labels. Human assessment of beauty, mark readability at 24/48, semantic clarity, perceptual banding and full originality remains owner UAT. No direct competitor-logo comparison is possible without supplied competitor media; provenance of our geometry is documented.

NOT RUN / NOT COMPILED: Android build/lint/JVM/instrumentation, emulator/device UAT, Android locale/glyph/IME/lifecycle/format accessibility, audio/GL/export runtime tests. No native tests are counted as compiled or executed. Native-language proofreading and translated primary-flow layout tests NOT RUN.

## Delivery and next gate

DELTA: handover/phase_00b_01/PHASE_00B_01_ASSETS_AND_L10N_DELTA.zip. [Manifest](DELTA_MANIFEST.csv): path,action,sha256,bytes,reason. Only new/changed payload files plus manifest; no unchanged source/history, competitor archive, browser cache/profile, build outputs or ZIP self. Manifest excludes its own hash row and ZIP container to avoid recursion. The validator verifies closed-archive CRC, relative safe paths, unique exact membership, hashes/bytes and disk equality. Actual closed ZIP bytes/SHA-256 are emitted after closure and delivered outside the archive in the final handover response.

P0 review gaps: owner mark/art/contact-sheet approval; roster/alpha subset approval; native reviewers/catalogs missing; existing APP/TECH/ENG/RENDER/EXPORT/UX decisions unresolved for future implementation. None is disguised as a working feature. Use [owner checklist](04_OWNER_UAT_CHECKLIST.md); every item PENDING. [Next plan](05_NEXT_PHASE_PLAN.md) is a proposal only. **STOP: 00B-02 and all native phases require new explicit owner authorization.**
