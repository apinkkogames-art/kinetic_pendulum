# Native baseline audit — before installation of 03B-R1

13 November 2026, Asia/Jakarta. Installed 03A baseline, POCO_F5_PRO / emulator-5554.
Actual screencap + uiautomator XML are under evidence/before_*. No HTML composites
or generated UI mockups are used. Default viewport 1440×3200, density 480, font 1.0
(480dp wide); additional matched 360/393dp checks belong to the after QA matrix.
New advanced editor has no before state because it did not exist in 03A.

| Screen | Observed issue | Severity | Remediation |
|---|---|---|---|
| Home | Hero and secondary cards share heavy round outlines; CTA and selected dock both compete; little role distinction | High | Editorial heading, original kinetic sculpture, compact role-specific toolkit, restrained dock |
| Songs | Metadata/category/instrument compete through several accent colors; generic full-width pill actions; verbose cards | High | Neutral metadata, compact text, contextual actions, coherent glyphs/search/chips |
| Song detail | Section form is a plain text list; no edit action | High | Structured numbered form rows and explicit owned-copy editor entry |
| Templates | Repeated generic gradient shell around useful true motion previews | Medium | Graphite cards, compact typography and restrained category/color roles; preserve actual geometry |
| My creations | Large duplicate panel geometry, cyan metadata and uneven text/action hierarchy | Medium | Shared graphite system, neutral timestamps, native geometry thumbnails and differentiated actions |
| Settings | Same gradient panel and saturated cyan icon treatment in every group | Medium | Layered neutral groups, quiet glyph wells and distinct local dial motif |
| Composer | Bright gradient transport, cyan numeric controls and broad round container feel form-like | High | Solid signature transport, quieter control strip, rationalized selector/actions and real score entry |
| Expanded player | Immersive real GL is useful; transport inherits generic gradient styling | Medium | Preserve projection/trajectories; replace transport/button hierarchy |
| Save/leave dialogs | Coarse plum border, stock action hierarchy and text fields alongside custom art | High | Layered surface, shared action family, explicit busy/disabled states and native keyboard/insets |
| WAV/MP4 | Keep accepted loading/success artwork and actual state/progress; selection/action family inconsistent with library | Medium | Shared selectable chips, CTA contrast, outline states and graphite panels |
| New editor | Absent | New | Readable native piano-roll, section/bar contexts and precise explicit controls |

The first captures revealed Android SystemUI StickyKeysIndicator with a latched
SHIFT overlay occluding the top-right touch area. This is not app UI. Baseline
accessibility_sticky_keys=1 was recorded; it was temporarily set to 0 for capture
and touch QA and must be restored to 1 on completion. Failed attempts are retained
as logs. Final matched baseline captures are taken after removing that obstruction.

Comparator files were read-only: competitor supplied onboarding and configuration
screenshots inform compact creative-tool affordances only. No screenshot, branding,
layout trace, media, APK/OGG/model or competitor bytes enter the app/delta.
