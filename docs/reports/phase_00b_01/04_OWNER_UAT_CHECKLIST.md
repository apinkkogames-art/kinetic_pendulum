# Owner UAT — every item PENDING

Phase 00B-01. No emulator is required to review these samples; native/device acceptance is NOT RUN. Choosing a name/palette or requesting execution is not acceptance of final artwork or localization claims.

1. PENDING — Open D:\PROJECT\KINETIC_PENDULUM\design\inventory\ASSET_PREVIEW_CONTACT_SHEET.png at 100%. Inspect 512/48/24 mark, all four placement frames and full footer.
2. PENDING — Inspect design\export\previews\kinetic_music_mark_48.png and kinetic_music_mark_24.png at actual pixel size. Confirm pendulum recognition, optical balance and acceptable round/squircle masking. Request geometry changes if small-size identity is weak.
3. PENDING — Review Home Templates artwork at full size and in home_360_font_100.png / home_393_font_100.png. Confirm mobile crop, local glow, originality and premium quality. No Songs/Hand Music functional entry is represented.
4. PENDING — Review onboarding_360_font_100.png / onboarding_393_font_100.png. Confirm swing-to-sound relation, whitespace and title/button outside image. No phone screenshot or translatable image copy.
5. PENDING — Review the four *_font_130.png files for readable English and wrapping. This does not approve any translated/native layout. Confirm exact black shell, sharp edges and no visibly clipped glow/banding.
6. PENDING — Review RIGHTS_AND_LICENSES.md / ASSET_REGISTER.csv. Compare against competitor logo/screenshots if the owner has them; none were available to Codex. Confirm source/provenance acceptance, not a trademark-clearance claim.
7. PENDING — Review complete SRD/UX v1.1 and the global spec; accept or revise proposed eight families en/de/fr/es/ja/ko/pt-BR/zh-Hant, country mapping, Traditional Chinese Taiwan/Hong Kong focus and separate mainland strategy.
8. PENDING — Confirm all catalogs currently MISSING, native reviewers UNASSIGNED, UAT NOT RUN. Assign native reviewers and choose an achievable alpha subset; do not advertise incomplete languages or displace core composer/export for unreviewed translations.
9. PENDING — Review FR-001/NFR-16/FR-104 and UX-01/UX-12 changes, fallback, lifecycle/state/plurals/format/glyph/QA contracts, alpha target and P2 twelve-reviewed-locales rule. Entire drafts are not LOCKED by this phase.
10. PENDING — Run the read-only verification below; confirm exact payload-only ZIP, all 51 initial hashes unchanged and NO_GIT_REPO. Send report and DELTA for architect review if accepted.

```powershell
Set-Location -LiteralPath 'D:\PROJECT\KINETIC_PENDULUM'
py docs\reports\phase_00b_01\validate_phase_00b_01.py --verify
Get-FileHash -Algorithm SHA256 -LiteralPath 'handover\phase_00b_01\PHASE_00B_01_ASSETS_AND_L10N_DELTA.zip'
```

Owner verdict: PENDING (`PASS / PARTIAL / FAIL` to be supplied by owner). Revisions requested: PENDING. Next phase authorization: NOT GIVEN. No item is checked on the owner's behalf; no commit or push authorized.
