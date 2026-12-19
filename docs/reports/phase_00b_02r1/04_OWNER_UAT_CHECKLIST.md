# Owner UAT — Phase 00B-02R1

**Overall: PARTIAL / OWNER_REVIEW_PENDING. All owner verdicts below are PENDING.**

Open [offline review](../../../design/inventory/PHASE_00B_02R1_PREMIUM_BACKGROUND_REVIEW.html) and [contact sheet](../../../design/inventory/PHASE_00B_02R1_CONTACT_SHEET.png). This is a static browser design review, not native Android UAT. No emulator is needed to review this phase.

1. Compare the actual 00B-02 Home capture with revised Home. Confirm the hero and CTA feel richer and sufficiently alive. Verdict: PENDING.
2. Select both 360 and 393 widths, then Text 1.0× and 1.3×. Check heading, Create CTA, cards and bottom navigation. Verdict: PENDING.
3. Review Hear Motion, Shape Sound and Share Creation. Confirm a cohesive palette with intentionally different backgrounds; distinguish background ribbons from the foreground feature illustration. Verdict: PENDING.
4. Toggle Atmosphere OFF and ON. Foreground artwork and all UI copy must stay visible; the black shell, system bars and bottom navigation must remain black. Verdict: PENDING.
5. Check plasma edges, alpha fades, banding and color intensity at actual phone size and on an OLED display if available. Decide whether Home needs more or less glow. Verdict: PENDING.
6. Confirm artwork contains no baked text, stars, random particles or competitor imagery. Inspect SVG named groups if editability matters. Verdict: PENDING.
7. Verify the asset register, integration notes and DELTA manifest. The archive contains only this phase's new files; apply onto the existing workspace, not as a standalone full project. Verdict: PENDING.
8. Record final owner decision: PASS / PARTIAL with requested changes / FAIL. Asset adoption and phase acceptance: PENDING.

PowerShell integrity check (compare output with the delivered SHA-256):

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath 'D:\PROJECT\KINETIC_PENDULUM\handover\phase_00b_02r1\PHASE_00B_02R1_PREMIUM_BACKGROUND_DELTA.zip'
```

Android font scaling, density, cutouts, TalkBack, decode memory, frame time, thermals and physical-device behavior remain NOT RUN. This checklist does not authorize Android implementation.

**STOP at PHASE 00B-02R1. Await owner approval before PHASE 01A.**
