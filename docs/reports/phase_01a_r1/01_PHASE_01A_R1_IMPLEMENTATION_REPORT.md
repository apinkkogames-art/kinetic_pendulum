# PHASE 01A-R1 — PASS (technical implementation and delivery)

Kinetic Music: Pendulum. 12 November 2026, Asia/Jakarta. **Owner visual/listening/device UAT remains PENDING.** This is the authorized native MVP vertical slice, not full parity, Play release, an export build or a timing-lab application.

## Authority and protected baseline

The owner's current request adopts the supplied [phase specification](OWNER_PHASE_PROMPT.md) specifically for 01A-R1. [Authorization ADR](../../drafts/v1_1/ADR_01A_R1_OWNER_AUTHORIZATION.md) records the newer permission and accepted R1 art direction without rewriting historical AGENTS/README/authority files or signing old UAT. No 01B or other phase is executed.

Exact workspace `D:\PROJECT\KINETIC_PENDULUM`. [Baseline inventory](BASELINE_INVENTORY.json) captures all **262 pre-existing files**, sizes and SHA-256, including authority, design masters/exports, reference material and prior reports/archives. Git: **NO_GIT_REPO**, no HEAD. [Protected comparison](PROTECTED_HASH_COMPARISON.csv) and the packager enforce byte-for-byte preservation of every baseline file. No original file is modified or deleted. No Git initialization, commit, reset, clean or push.

## Functional implementation

Two real modules, `:app` and `:music`, implement Kotlin/Compose production UI and an Android-independent immutable music model. The app launches into three skippable onboarding pages, then the accepted true-black Home with project-authored R1 atmosphere, brand, Create CTA and two working illustrated cards. Settings and bottom navigation link only implemented destinations. Home and onboarding scroll; labels are separate native text. No WebView or simulated feature is used.

Composer embeds an actual EGL/OpenGL ES 2 scene with analytically timed rods, arcs, balls, bounded trails and layered glow. The default is eight playable balls. Play/Pause/Resume/Reset, ball count, BPM, delta, root, three scales, two explicitly synthetic timbres and glow intensity all update real state/engine. Compact scrollable Simple/Sound/Visual controls can collapse by tapping the selected tab. No wallpaper or oversized fixed visual footer.

Actual float PCM is synthesized/mixed on an audio worker and streamed through AudioTrack; GL reads the consumed-sample clock. Event queries are half-open and stable; no note is triggered by render callbacks. Edits reset at a worker boundary with explicit UI copy. Audio focus/lifecycle handling pauses safely. Detailed frequency/crossing/sample policy and provisional choices: [architecture ADR](02_ARCHITECTURE_AND_TIMELINE_ADR.md).

Room provides save-new, update-existing, Save as new, reopen, rename and confirmed deletion. UUID/schema/timestamps and every playable field persist; matching titles may coexist without overwriting another ID. Four bundled read-only original templates open playable Composer copies. DataStore stores onboarding/settings. AppCompat/framework locale handling supports Follow system and the eight requested locale choices; English default and seven complete draft catalogs cover 83 translated strings plus the plural resource each. All seven candidates are **UNVERIFIED_TRANSLATION**. Native speaker approval is not claimed.

## Validation actually executed

- `gradlew.bat :app:assembleDebug :app:lintDebug`: final **exit 0**, [final build log](BUILD_FINAL_SAMPLE_POSITION.log), lint **0 errors, 15 warnings**. Earlier compile/lint failures were corrected, not hidden or waived; all iteration logs remain.
- `gradlew.bat :app:assembleDebug :app:lintDebug :music:test`: **exit 0** at the engine revision; [log](BUILD_VERIFIED.log). Three focused JVM tests executed, 0 failures/errors/skips: adjacent-window ordering/determinism, pause/resume/reset, PCM block/resume equivalence and distinct finite non-silent timbres. Later changes affect only the Android adapter/UI; the tested music source is unchanged afterward.
- Installed/launched the real debug APK on isolated emulator **37.1.11.0 / API 36 google_apis x86_64 / 4 GB / software GL**. ADB interactions cover first run, Home/Create, real moving GL, actual PCM output, transport, committed parameter edits, save/update/copy/reopen/rename/delete, all four templates, offline cold start, dirty locale recreation, framework per-app locales, return/back and background pause. [Results and precise limits](03_BUILD_AND_SMOKE_RESULTS.md).
- Native captures at 360dp/1.0, selected 360dp/1.3 locale screens, 393dp/1.0 and 393dp/1.3 Home/three onboarding pages are in [evidence](evidence/). These are native screenshots; older asset contact sheets are not repackaged as native evidence.
- Captured approximately **five seconds** of the final emulator's actual non-silent stereo PCM output at 48 kHz through emulator gRPC. Exact PCM bytes, duration, peak and RMS are in [capture measurements](evidence/AUDIO_CAPTURE_RESULTS.json); [actual WAV evidence](evidence/emulator_output.wav) is supplied. No host/microphone audio captured. This is test evidence; the app does **not** offer WAV export. Human speaker/headphone listening remains owner PENDING.
- Independently copied the stopped debug app's Room DB to TEMP and read with SQLite: one retained `Precision_01A` row, schema 1, stable UUID/createdAt with later updatedAt and exact expected fields (10 balls, 119 BPM, delta 30, C major, Crystal Bell, intensity 91). [Persistence evidence](evidence/ROOM_PERSISTENCE_RESULTS.json). Temporary DB binaries are not shipped.
- APK CRC and Android debug certificate verification; source asset-copy hashes; complete translation key/format coverage; protected hashes; DELTA CRC, unique safe paths, exact manifest membership, bytes/SHA and disk-delta equality are enforced during packaging and independent verification.

No instrumentation tests were compiled/executed, no physical-device UAT or acoustic latency benchmark, no 10-minute soak/performance campaign, native-speaker review, export/ads/camera tests or release build. Lint's AndroidTest analysis task is not an executed Android test. All owner outcomes stay [PENDING](04_OWNER_EMULATOR_UAT_CHECKLIST.md).

## Toolchain and artifacts

JDK **17.0.20+8**; Kotlin/Compose compiler **2.3.21**; Gradle **8.14.3** authentic checksum-verified wrapper; AGP **8.13.2**; KSP **2.3.10**; Compose BOM **2026.06.01** (UI/Foundation **1.11.4**, Material 3 **1.4.0**). Room **2.8.5**, DataStore **1.2.1**, Activity Compose **1.12.4**, AppCompat **1.7.1**, Lifecycle **2.10.0**. SDK compile/target **36**, build tools **36.0.0**, minSdk **29**. Debug ID `com.kineticmusic.pendulum.debug`; release applicationId/target approval remains OWNER_REVIEW.

Built APK: `D:\PROJECT\KINETIC_PENDULUM\app\build\outputs\apk\debug\app-debug.apk`.

Separate owner artifact: `D:\PROJECT\KINETIC_PENDULUM\handover\phase_01a_r1\Kinetic_Music_Pendulum_01A_debug.apk`.

Both: **36,285,557 bytes**, SHA-256 **`4f7531a08ee251c98b119fc72aa5955382c91b1e62cb225464cd7678c28aa2e3`**. [Debug signer verification](evidence/APK_SIGNATURE.txt). No release signing key is created or delivered.

Changed/new-files-only ZIP: `D:\PROJECT\KINETIC_PENDULUM\handover\phase_01a_r1\PHASE_01A_R1_NATIVE_IMPLEMENTATION_DELTA.zip`. Its closed size/SHA and exact ADD count are recorded outside the archive in [delivery integrity](../../../handover/phase_01a_r1/DELIVERY_INTEGRITY.json), avoiding recursive container hashes. [Full change manifest](DELTA_MANIFEST.csv) lists every payload path, ADD action, size, digest and reason; the manifest itself appears once without a self-hash row.

ADD groups: authentic wrapper/build configuration; Kotlin app/music sources and three focused JVM checks; manifest/theme/locale/string resources; exactly 11 copied original runtime images and Room schema; new authorization ADR, reports, evidence and small reproduction/packaging helpers. **MODIFY 0 / DELETE 0 baseline files.** No old historical pack, competitor archive, unchanged masters, APK, local.properties, caches, build intermediates, credentials or signing materials enter DELTA. APK and closed-container integrity metadata are separate handover artifacts.

## Remaining limits and gate

No unresolved blocker prevents installing/using this vertical slice on the tested API 36 emulator. Early emulator system ANRs and UI Automator failures came from the pre-existing low-memory AVD; final checks use a new isolated AVD. Earlier audio buffers exhibited underruns during UI activity; complete 200 ms priming, indexed voice traversal and lifecycle fixes were applied. Final short transport/template captures showed no underrun notice; this is **not** a dropout-free or performance certification. Tiny worker-side event collections and deterministic oldest-voice stealing remain alpha tradeoffs. Driver failures before GL callbacks, day-long playback-head rollover, Bluetooth/output latency, older-API locale runtime and complete accessibility/device matrices still need validation.

The 15 lint warnings are documented rather than suppressed: pinned older stable dependencies, API-specific localeConfig, screen-height sizing advice, backup policy metadata, two unused resource labels, provisional launcher shape and programmatically constructed GL view tooling constructor. No lint errors or MissingTranslation failures remain. Final launcher/adaptive icon polish is deferred.

Owner visual/listening UAT, physical-device robustness and translation proofreading are the immediate review gate. Export and subsequent release-critical work are [proposals only](05_NEXT_PHASE_SCOPE.md) for the 25 November alpha; Songs/Hand Music/ads/19 instruments/15-pattern parity remain excluded. Run the [owner checklist](04_OWNER_EMULATOR_UAT_CHECKLIST.md); listening comfort, quality and human acceptance cannot be signed by automated evidence.

**STOP — await owner review before next Codex phase.**
