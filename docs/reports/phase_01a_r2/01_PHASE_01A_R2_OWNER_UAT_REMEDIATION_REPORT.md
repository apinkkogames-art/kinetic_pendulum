# PHASE 01A-R2 — PARTIAL / OWNER UAT PENDING

**Kinetic Music: Pendulum · 12 November 2026 · Asia/Jakarta.** Technical implementation, build, focused JVM tests and automated emulator smoke: **PASS**. Overall owner acceptance: **PARTIAL**, pending the owner's visual/listening UAT. No next phase is authorized.

## Authorization and baseline

The owner's latest request to execute the named attachment adopts **01A-R2 only**. [Authorization ADR](../../drafts/v1_1/ADR_01A_R2_LIVE_AUDIO_REMEDIATION.md) records the bounded override of historical 00C-00 process wording, while [the supplied prompt](OWNER_PHASE_PROMPT.md) is preserved byte-for-byte. Its contents are a task specification, not independent authorization for unrelated actions. Original AGENTS/README/authorities, legacy specs, approved art, R1 reports, old handover and competitor references remain untouched.

Baseline: **459 inventoried project files**, [initial SHA-256 inventory](BASELINE_INVENTORY.json), **NO_GIT_REPO**, no HEAD. R2 modifies exactly **15 existing files** and deletes none; **443 other baseline files remain present and byte-identical**. One reference ZIP was replaced by forty reference JPEGs during the run, outside R2-authored operations. The owner explicitly confirmed, "Ya, perubahan saya; pertahankan". Preserve those owner changes and exclude their media from DELTA; do not restore the old ZIP. **R2 preservation audit: PASS with this documented owner-authorized reference exception.** The original ZIP is absent by owner choice, so this does not assert that every original baseline byte still exists. [Concurrent-reference inventory](CONCURRENT_REFERENCE_CHANGES.json), [protected comparison](PROTECTED_HASH_COMPARISON.csv), [change manifest](DELTA_MANIFEST.csv) and the packager distinguish this from the phase delta. New phase reports/evidence/test/ADR are ADD. No Git init/commit/push/reset/clean was run. Existing SDK/JDK/Gradle/Kotlin/AGP and application ID are retained.

## Root causes and corrected behavior

| R1 root cause | R2 implementation and resulting behavior |
|---|---|
| Slider updated only local pending label; engine first changed at release | The actual integer Composition StateFlow changes during drag. UI label/thumb and ball-count geometry follow immediately. Audio gets a single latest-value snapshot, at most once/50 ms; release finalizes saved draft/dirty state. No Room write or synthesis inside onValueChange. |
| `configure` stopped/restarted AudioTrack and reset time for every edit | Preview uses phase-continuous piecewise snapshots at the next unwritten PCM block. No slider-driven track teardown or transport reset. Existing voices ring out; new crossings follow new tempo/pitch/program. Explicit reset/document load retain separate reset behavior. |
| Two short, quiet provisional pings and uncurated register | Four original modeled programs, harmonic/transient/tail design, repeating original scale-degree contour, tested C2–F♯5 register, polyphony-aware mix, quietest-voice fade and soft headroom. Default master80 with live 0–100 control; system media volume is untouched. |
| Stock-looking tick sliders, dropdown/choice fields, dialogs and flat tabs | Reusable continuous neon track/bright thumb, structured dark selector rows and scrollable bottom sheets, custom border/accent dialogs, compact selected tab treatment, themed Reset and cleaner bordered cards/settings choices. Native Compose throughout. |
| Small clustered GL scene with weak cores/dotted trails | Canvas-adaptive assembly lengths, larger layered balls, white hot cores, restrained bloom and strike emphasis, brighter rods/arcs, four fading continuous trail bands. Real GL ES2 driven by the consumed sample clock; black background and Home/onboarding art remain intact. |

Preview response is buffered rather than zero-latency: normally ~50 ms coalescing + one 512-frame block + ~200 ms queued output, with device/host latency on top. Positions remain continuous at applied boundaries; tempo changes velocity without starting over. Full contract, envelope/mapping and provenance: [live/audio design](02_LIVE_CONTROLS_AND_AUDIO_DESIGN.md).

## Scope of source changes

| Modified existing files | Purpose |
|---|---|
| `app/build.gradle.kts` | Debug versionName `0.1.0-01A-R2`; no toolchain/dependency/ID change |
| `audio/AudioEngine.kt` | Atomic preview mailbox, coherent phase history, transport resume reconstruction and startup ramp; 200 ms buffer/512-frame blocks |
| `ui/PendulumViewModel.kt` | Preview/commit split, bounded saved-draft checkpoint, four intentional template programs |
| `ui/PendulumApp.kt` | Live stepped controls, volume/program UI, bottom-sheet selectors, themed dialogs/tabs/cards/settings |
| `gl/PendulumSurface.kt` | Larger framed neon balls, crisp cores and cheaper continuous trail bands on shared phase segments |
| `data/Storage.kt` | Canonical legacy decoder; optional masterVolume JSON field, default80; unchanged Room schema |
| `music/.../Music.kt` | Original four-program synthesis, arrangement, phase transitions, bounded voices, register/mix controls and legacy enum aliases |
| Eight `values*/strings.xml` catalogs | Five new labels and corrected live/program/template copy; seven non-English candidates marked UNVERIFIED_TRANSLATION |

Added `RemediationTest.kt`, bounded ADR, five required reports, baseline/prompt/manifest, reproduction/validation helpers and native evidence. Full relative paths, actions, bytes and digests are in DELTA_MANIFEST.csv. R2 does not modify drawable/art, Room schema, manifest permissions, wrapper, authorities/references or old reports. The separately observed reference-folder change is recorded above. No competitor OGG enters the app or DELTA; local APKS metadata independently confirms 19 directories/160 OGG entries, without writing its audio to disk.

## Executed validation and evidence

Final actual wrapper command `gradlew.bat :music:test :app:assembleDebug :app:lintDebug`: **exit0**, seven executed JVM tests, zero failures/errors/skips; lint **0 errors/21 documented warnings**. All three R1 tests remain unchanged and green. Installed in place and cold-started actual debug APK on API36/SwiftShader with existing AVD data. [Build/native details and limits](03_BUILD_AND_NATIVE_SMOKE_RESULTS.md).

Final held-drag evidence: **72 applied previews / 3 release commits / 0 extra AudioTrack starts**, six before-release screenshots and [20-second native video](evidence/live_drag_393.mp4). Eight rapid BPM sweeps, paused edit, pause/resume, background pause and all four programs passed automated smoke without an error/underrun notice in that final short run. [Native results](evidence/FINAL_NATIVE_RESULTS.json), [trace](evidence/LIVE_TRACE.txt). These do not certify zero dropouts on every device.

Four final native output WAVs (48 kHz stereo capture):

| Program | Actual seconds | RMS / peak dBFS | Evidence |
|---|---:|---|---|
| Default Piano,84,A minor pentatonic,8 | 12.000 | −12.30 / −1.96 | [WAV](evidence/native_default_PIANO_84_A_MINOR_PENTATONIC_8.wav) |
| Music Box,64,C major,6 | 12.010 | −13.30 / −3.54 | [WAV](evidence/native_MUSIC_BOX_64_C_MAJOR_6.wav) |
| Kalimba,112,D natural minor,10 | 8.002 | −11.80 / −2.09 | [WAV](evidence/native_KALIMBA_112_D_NATURAL_MINOR_10.wav) |
| Warm Glass,96,G minor pentatonic,12 | 8.008 | −9.04 / −1.25 | [WAV](evidence/native_WARM_GLASS_96_G_MINOR_PENTATONIC_12.wav) |

All four have **zero full-scale samples**. Individual JSON records include SHA-256 and raw measurements. Twelve-second offline template renders also satisfy predefined level bounds; numbers do not replace listening. These WAVs are evidence only, not a product Export feature. No host microphone/audio was captured.

Sixteen actual Composer/Sound/Root/Scale captures cover 360/393dp × font1.0/1.3. Home is captured in that width/font matrix; three onboarding pages remain original. Paused scene pixels match. Native boundary captures show 2 and12 balls, volume0 and Glow10/100. German/Japanese dirty recreation, return to English and onboarding replay passed. Both original R1 rows remain identical; R2 Save/Reopen/update retained ID/createdAt. [Storage results](evidence/STORAGE_LOCALE_RESULTS.json). No DB/DataStore/device-volume wipe or modification to owner records. One named R2 test creation remains.

## Delivery

Separate debug APK:

`D:\PROJECT\KINETIC_PENDULUM\handover\phase_01a_r2\Kinetic_Music_Pendulum_01A_R2_debug.apk`

**35,976,201 bytes** · SHA-256 **`4a9f39b1134170dd6b6c35566f3ec65599ae7e7f49576ce12a10ba3e613ff034`**. Android debug certificate verified. No release signing.

Changed/new-files-only archive:

`D:\PROJECT\KINETIC_PENDULUM\handover\phase_01a_r2\PHASE_01A_R2_LIVE_AUDIO_PREMIUM_UX_DELTA.zip`

Closed archive bytes/SHA and exact ADD/MODIFY/DELETE counts are recorded outside the archive in `handover/phase_01a_r2/DELIVERY_INTEGRITY.json`, avoiding a recursive container hash. The manifest itself is bundled once, with no self-hash row; reported ADD includes it. Closed CRC, unique safe relative paths, exact manifest/disk/hash membership, unchanged protected files and separate APK equality are verified by `package_delta.py` and independent `--verify`. APK, caches/build folders, AVDs, private DB copies, decoded temporary audio and competitor archive/media are excluded. Small purpose-built native evidence WAVs are explicitly included.

## Remaining limits and owner gate

No unresolved build/install blocker remains on the tested final emulator setup. Early host emulator exit/System UI ANR, 100 ms audio underruns and test/harness corrections are documented in the build report, not hidden as PASS. Pinned lint warnings remain. These four procedural instruments are not a 19-instrument sample bank or proven acoustic piano quality. Owner headphone/speaker listening and visual acceptance, physical-device latency/CPU/thermal stability, TalkBack, older-API locale behavior, unsaved process-death recovery and native-speaker proofreading remain unverified. No user-facing WAV/MP4 export, camera/Hand/Face Music, Songs, AdMob, Lottie or release is delivered.

Follow the [short Indonesian UAT checklist](04_OWNER_EMULATOR_UAT_CHECKLIST.md) and return PASS/PARTIAL/FAIL. [Future mandatory backlog](05_NEXT_PHASE_GATE.md) stays visible and requires a new explicit authorization. **STOP after R2 handover. OWNER UAT is not signed by Codex.**
