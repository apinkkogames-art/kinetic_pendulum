# PHASE 02A — PARTIAL · OWNER UAT PENDING

Kinetic Music: Pendulum · 12–13 November2026 · Asia/Jakarta. Delivery13 November2026.

Implemented real native offline WAV export, not microphone/system-audio recording.
Composer Export opens filename, duration, format and size review; real render progress,
Cancel, verified result, Play/Open, Share, Done and Export another follow. Default
MediaStore.Audio output is `Music/Kinetic Music/`. A secondary system CreateDocument
route uses the same renderer. MP4 is absent; no enabled unfinished-format action.
Latest owner steering adds original imagegen artwork, actual native Lottie loading/
result motion, white text/CTA contrast and responsive result actions; see
[premium motion/art report](07_PREMIUM_UI_ASSETS_AND_REVIEW.md). Imagegen makes the
raster art; authored Lottie keyframes animate it. All artwork is bundled offline.

## Authorization, baseline and preservation

The owner's current “Jalankan dengan presisi” adopts the specifically supplied 02A
prompt as scope, not as independent authority. [Scoped authorization ADR](../../drafts/v1_1/ADR_02A_OWNER_AUTHORIZATION.md)
preserves historic 00C-only wording and earlier pending UAT. Exact prompt retained.
Pre-edit baseline: **1,327 files**, latest integrated R3R1 APK/source/report/delta;
`NO_GIT_REPO`, no HEAD and no init/commit/push/reset/clean/branch mutation.

Seven baseline files are intentionally modified: app debug versionName/optional
QA runner selector/Lottie dependency,
application singleton, MainActivity foreground cancellation, ViewModel coordination,
Composer export/covered GL lifecycle/shared content colors, shared CTA contrast,
and append-only open-source notices for Lottie. New renderer, controller, native export
UI, resources, focused tests, scoped ADRs/reports and QA scripts are additions.
All original DSP, event timeline, 19 patterns/templates, 20 programs, eight palettes,
AudioEngine, GL renderer, Room entity/codec/schema1, old reports, authorities,
references, artwork and POCO runner remain byte-identical. Full baseline comparison
is enforced by the packager, not inferred from a successful build.

## Supported behavior and contracts

- 15/30/60/120 seconds exactly; default30. 48,000 Hz, signed PCM16 little endian,
  two identical channels (dual mono), fixed44-byte RIFF/WAVE header.
- One immutable current Composition snapshot at confirmation, including unsaved
  edits. No implicit Save/Room write; filename changes do not rename a composition.
- Shared original PcmSynth/PhaseSnapshot, independent export voice state, bounded
  blocks, deterministic bytes across reruns/block sizes, existing master volume,
  intentional opening interval, final200 ms fade inside the requested duration.
- One app-wide export, no queue. Foreground only; background cancels; rotation
  retains the job; persisted pending MediaStore entries recover after process death.
- Explicit pause policy: export pauses live playback at its position. Resume is a
  deliberate Composer action afterward. Covered GL is detached while the opaque
  dialog is shown; a new surface reads the same engine phase afterward. See
  [resource policy ADR](../../drafts/v1_1/ADR_02A_FOREGROUND_EXPORT_RESOURCE_POLICY.md) and
  [owner motion revision ADR](../../drafts/v1_1/ADR_02A_PREMIUM_EXPORT_MOTION_REVISION.md).

Concurrent playback candidate produced correct bytes but many emulator underruns;
it was rejected as the final behavior. Final tests verify the transparent pause
policy. No claim of smooth concurrent live synthesis or background export.

## Executed validation and gate

JVM: **20 tests,0 failures/errors/skips** (12 existing +8 focused new tests).
Final Windows wrapper build/test/lint and Android-test APK build exit0; lint
**0 errors / 41 warnings**. New resource catalogs contain42
keys across English and seven draft locales; translations are UNVERIFIED_TRANSLATION.

Native evidence presence (absence means NOT RUN, never PASS):
```json
{
  "two_template_native_exports": true,
  "lifecycle": true,
  "saf_layout": true,
  "custom_draft_saved": true,
  "instrumentation": true,
  "ownerDirectedPremiumMotionUi": true
}
```

Native POCO serial was emulator-5556, then verified emulator-5554 after restart;
both identified POCO_F5_PRO / API36. UI-produced
Magenta Current and Glass Garden WAVs independently parse and have identical left/
right channels, no full-scale samples and exact30-second duration. Glass Garden
opens and plays in the installed external YouTube Music audio preview. Share opens
the chooser; no message/file was sent. See [executed evidence](04_BUILD_TEST_AND_NATIVE_EXPORT_EVIDENCE.md).

**PARTIAL** is deliberate: the requested native media-volume5/15 versus12/15 A/B
was NOT RUN because changing system volume requires explicit owner permission.
Preflight level was15/15 and resumed snapshot level5/15; neither was modified.
Pure JVM determinism and complete
absence of AudioManager in export prove architectural independence; they are not
misrepresented as that unexecuted native A/B. Physical-device listening/performance,
API29 hardware/provider coverage, full TalkBack/all-locale UAT and owner R3R1
19-mode/instrument visual/listening acceptance remain pending. SAF cloud/provider
deletion and abrupt process-death limitations are documented separately.
After the interruption, POCO loaded an older snapshot: one row and an older APK,
versus five rows at the end of the previous session. RESUMED_AVD_BASELINE.json
records this BEFORE reinstalling the final APK. Earlier checks prove all four
original rows unchanged through that session; resumed checks preserve the one row
present in the older snapshot. No database restore/wipe/migration was performed.
Cross-snapshot owner-data acceptance remains pending; the earlier preservation
PASS does not establish current five-row presence.

## Delivery

Debug APK: `D:\PROJECT\KINETIC_PENDULUM\handover\phase_02a\Kinetic_Music_Pendulum_02A_WAV_Export_debug.apk`
— 36958084 bytes, SHA-256 `b6edb8e11b502d34ccb6c915c5e7723b334139ed54a3a6a2038106608963fa7b`. Original release applicationId and
debug certificate retained; no release signing. DELTA and its closed-container
hash/counts are in `handover/phase_02a/DELIVERY_INTEGRITY.json` outside the archive.
Manifest contains all payload files; its own hash row is omitted to avoid recursion,
as in prior phases. CRC, unique safe paths, exact membership, bytes/SHA and baseline
preservation are rechecked after packaging. APK is delivered separately from DELTA.

Read [Indonesian owner checklist](05_OWNER_POCO_UAT_CHECKLIST_ID.md). No owner
acceptance is inferred from engineering evidence. **STOP: PHASE 02B/MP4 and Git
mutations await separate owner review/authorization.**
