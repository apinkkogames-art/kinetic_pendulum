# Phase 01A-R3 — Owner UAT

12 November 2026, Asia/Jakarta. **OWNER RESULT: PENDING.** Automated checks do not sign visual, listening, accessibility or physical-device acceptance. Install the handover APK as an update; do not uninstall or clear data. Debug package: `com.kineticmusic.pendulum.debug`.

```powershell
Set-Location D:\PROJECT\KINETIC_PENDULUM
adb install -r .\handover\phase_01a_r3\Kinetic_Music_Pendulum_01A_R3_debug.apk
adb shell am start -W -n com.kineticmusic.pendulum.debug/com.kineticmusic.pendulum.MainActivity
```

Run on the owner's phone, including a compact 360dp viewport and enlarged text where available. Mark each item PASS / PARTIAL / FAIL and record device/API, screenshot and observations.

| ID | Steps | Expected | Owner result |
|---|---|---|---|
| R3-01 | Cold open Home; inspect and scroll | Original pendulum hero, true-black shell, readable CTA/cards, stable bottom navigation | PENDING |
| R3-02 | Open each of four Templates | Distinct original parameter-derived previews; each opens a working editable melody | PENDING |
| R3-03 | Open My Creations with old and new items | Titles/dates/ball-tempo metadata readable; preview reflects actual parameters; Open/Rename/Delete reachable | PENDING |
| R3-04 | On a separate fresh install/test profile, open an empty library | Clear empty message and Create action; no fake saved items | PENDING — empty branch not forced in the owner's existing database |
| R3-05 | Rename a disposable creation, cancel delete, then confirm its deletion | Rename persists; cancel preserves; confirm removes only selected record | PENDING |
| R3-06 | Open Settings; inspect all four groups and scroll to About | Grouped language/replay, Audio, Support & Community, Legal & Information; current R3 version displayed | PENDING |
| R3-07 | Open language picker; switch German/Japanese/English and Follow system | Selection and summary update; dirty melody/title survives recreation; all entries reachable | PENDING |
| R3-08 | Replay introduction, skip or finish | Existing original art and localized text; returns to Settings and then the previous composer | PENDING |
| R3-09 | Open Audio preferences from an active composer; change volume, save, reopen | Actual melody volume changes and persists; Home entry explains how to access melody controls | PENDING |
| R3-10 | Share with friends, then cancel Android sharesheet; inspect rating | App-introduction message only; rating clearly unavailable until store launch | PENDING |
| R3-11 | Open Privacy, Terms, Open-source licenses and About | Clearly labelled unpublished/draft legal status; factual English notes; actual third-party license notices | PENDING |
| R3-12 | Create; play; adjust Balls/BPM/Delta while holding sliders; change Sound/Root/Scale/Glow | Existing live updates and audio timing remain usable; no silent control or unexpected reset | PENDING |
| R3-13 | During playback, Expand canvas; Show controls; repeat using Back | Larger canvas, no bottom tabs in expanded mode, transport/exit remain reachable; same composition and playback continue | PENDING |
| R3-14 | Pause/Resume/Reset; background and return | Audio and GL agree; background pauses safely; no duplicate playback | PENDING |
| R3-15 | Save an unsaved melody, reopen after restart, Save as new | Correct fields/title, independent copy identity, older creations preserved | PENDING |
| R3-16 | Back from dirty composer; inspect Keep editing/Discard/Save and keyboard in name dialog | High-contrast dialog title, clear action hierarchy, no accidental data loss; scrollable with IME | PENDING |
| R3-17 | Repeat principal screens/dialogs at 360/393dp, font 1.0/1.3; try a long title and CJK | No clipped critical actions, usable scrolling, clear text/art separation and correct glyphs | PENDING |
| R3-18 | TalkBack, touch/keyboard focus, contrast, 10-minute physical playback and speakers/headphones | Accessible labels/targets and comfortable listening; no claimed all-device quality from emulator tests | PENDING |

Retained automated test creation: `R3_Premium_UX_Reviewed` (Kalimba, roughly 70% volume). R1/R2 records are preserved. A separate `R3_Delete_Smoke` record is used only to validate confirmed deletion, then removed. Neither action targets owner creations.

Return a phase verdict and specific revisions. **STOP at the R3 review gate.** No export, camera, monetization or release phase follows automatically.
