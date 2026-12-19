# Documentation Authority & Provenance

## Priority order
1. Latest explicit owner decisions (record in `01_OWNER_DECISIONS.md`).
2. Active approved authority docs under `docs/authority/` and eventual signed/locked versions of SRD/UX/engine spec.
3. R4 `design/authority/Kinetic_Music_Pendulum_PHASE_00A_R4_True_Black_Prototype.html` for **visual reference only**, plus R4 System Design and 00B Asset Spec **except where older wording conflicts with owner decisions**.
4. Draft source requirements `docs/reference/design_pack_v1/docs/03_...` through `10_...` for feature proposals/coverage; they remain draft until reconciled and signed.
5. Competitor static evidence `docs/reference/design_pack_v1/docs/01_COMPETITOR_APK_AUDIT.md` and Play listing; runtime behavior remains unknown until verified.
6. Previous color/design explorations are not active reference; do not use legacy teal/lime visuals.

## Non-negotiable conflict handling
- R4 System Design contains legacy statements such as `Aureloop` or "name not locked" and older approval prompts; **OD-001 supersedes them**. Do not rewrite the immutable original; record issue in `docs/reports/phase_00c_00/CONFLICT_REGISTER.md` and propose a clean consolidated v1.1.
- R4 HTML may contain a legacy browser localStorage migration key with `aureloop` for historical compatibility; it is not a consumer-facing app brand. Flag it without removing browser saves unless authorized.
- R4 prototype is **not production Kotlin/MediaCodec/audio** and any HTML animation/audio results are simulations only.
- If an artifact gives contradictory UI styles, true-black `#000000` and Hyper Magenta tokens from owner take precedence over inherited navy/teal CSS.
- Preserve archived original docs byte-for-byte; make proposed corrected docs separately under `docs/drafts/v1_1/` (not automatic authority).

## Reference layout
- `docs/reference/design_pack_v1/docs/*.md`: untouched v1 source pack.
- `design/authority/`: R4 visual direction candidate, system design and asset spec.
- `docs/authority/`: compact approved owner decisions and process rules.
- `docs/drafts/v1_1/`: future reconciled SRD/System Design/UX proposals (not automatically locked).
- `docs/reports/phase_<id>/`: reports, conflict registers, tests/manifest.
- `design/source`, `design/export`, `design/motion`: future asset production, **not filled during docs bootstrap**.

## Gate
Codex may organize, compare and report documents in Phase 00C-00 but must **not** declare SRD+UI locked, add production source, or proceed to the next phase without owner acceptance.
