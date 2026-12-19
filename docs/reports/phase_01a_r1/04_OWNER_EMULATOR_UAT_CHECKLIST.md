# PHASE 01A-R1 — owner UAT

Every owner outcome below is **PENDING**. Automated observations are recorded separately; this document does not sign owner/device acceptance. Use headphones or speakers and increase Android **media** volume to a comfortable level.

Install in an Android Studio emulator (API 29+). The phase-created API 36 AVD is `Kinetic_Phase_01A_API36`; source SDK image is google_apis x86_64. Its phase run used software GL, 4 GB RAM, 720×1600 pixels at density 320 (360dp). Existing user AVD files were not rewritten. Build and install in PowerShell:

```powershell
Set-Location 'D:\PROJECT\KINETIC_PENDULUM'
.\gradlew.bat :app:assembleDebug
adb install -r '.\app\build\outputs\apk\debug\app-debug.apk'
adb shell am start -W -n com.kineticmusic.pendulum.debug/com.kineticmusic.pendulum.MainActivity
adb logcat -d -s AndroidRuntime:E PendulumAudio:I
```

1. **PENDING** — Fresh debug install: Hear motion → Shape sound → Share creation. Check art, dots, Skip, Continue/Get started, black bars, no clipped text. Completion must persist after restart. Replay introduction must work from Settings.
2. **PENDING** — Home at 360dp and 393dp, font 1.0 and 1.3: approved atmosphere, brand, heading, CTA and both illustrated cards; scroll to all content. Navigation destinations all work. No unavailable P2/export/ads actions.
3. **PENDING** — Create opens the eight-ball Composer. Play produces clear audible notes and moving GL pendulums; the scene remains predominantly black. Observe alignment at center crossing. Judge loudness, timbres, clicks, dropouts and visual polish yourself.
4. **PENDING** — Pause freezes the scene and stops audio; Resume continues without restarting; Reset returns to zero and stops. Collapse controls by tapping the selected tab, and reopen them.
5. **PENDING** — Simple: adjust balls, BPM and delta within shown limits; scroll the compact control area to Root key/Scale. Changes must affect active state and audible notes, restarting at zero. Test at least 2 and 12 balls, both BPM limits, all three scales and a different root.
6. **PENDING** — Sound: audition Neon Pluck and Crystal Bell. Both are explicitly original synthetic patches. Visual: change glow intensity; verify visible difference. Confirm one implemented pattern.
7. **PENDING** — Save new with a chosen name; leave and find it in My Creations. Reopen, check every field, and Play. Update it, reopen, then Save as new; confirm separate IDs/items. Matching titles may coexist.
8. **PENDING** — Rename, cancel deletion, then confirm deletion of a test creation. Verify other projects remain. Force-stop/relaunch and reopen a saved project; values must persist exactly.
9. **PENDING** — Open/play each of four built-in Templates. Edits/saves create a user project without changing the bundled source.
10. **PENDING** — Open Settings from a dirty Composer. Choose each locale and Follow system; Back must return to the same title/fields/dirty state. Switch via Android 13+ system app-language settings too. Seven non-English catalogs are **UNVERIFIED_TRANSLATION**, including error/accessibility/plural copy; native proofreading and full layout review required.
11. **PENDING** — API 29–32 language override persists using DataStore/AppCompatActivity; API 33+ picker mirrors system app-language selection. Test unsupported system locale fallback to English, zh-Hant versus zh-Hans and pt-BR versus pt-PT expectations.
12. **PENDING** — Background during Play, return, and Resume. Rotate/recreate with dirty edits; title/fields/route/tab must survive and playback stay safely paused. Check audio focus loss and headphone disconnect on a physical device.
13. **PENDING** — Disable Wi-Fi/mobile data in the test emulator, cold launch, play template, save/reopen and change language. No network requirement or permissions prompt should occur.
14. **PENDING** — System Back in a dirty editor: Keep editing / Save / Discard each behaves as labeled. TalkBack labels, touch targets, long German labels, CJK glyphs, emoji names, keyboard and large text remain usable.
15. **PENDING** — Physical-device sound/synchronization, memory/thermal comfort and branding judgment. No automated screenshot or sample capture substitutes for owner listening and visual acceptance.

Width/font commands affect only the selected test emulator. Restore with wm reset and font_scale 1.0 afterward:

```powershell
adb shell wm size 720x1600
adb shell wm density 320
adb shell settings put system font_scale 1.3
# 393dp: use 786x1704 at density 320
adb shell wm size 786x1704
adb shell wm size reset
adb shell wm density reset
adb shell settings put system font_scale 1.0
```

Return owner PASS / PARTIAL / FAIL with screen/action and reproduction details. This checklist grants no permission for the next phase, Git initialization, commit or push.
