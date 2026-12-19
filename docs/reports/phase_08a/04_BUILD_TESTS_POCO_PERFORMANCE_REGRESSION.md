# PHASE 08A — executed build, physical tests and delivery

14 November 2026, Asia/Jakarta. **PARTIAL · OWNER UAT PENDING**. The latest owner directive switched validation to physical POCO; earlier emulator work remains labeled historical.

## Final build / native result

| Check | Executed result |
|---|---|
| Normal debug with real root JSON present | `:app:testDebugUnitTest :music:test :app:assembleDebug :app:assembleDebugAndroidTest :app:lintDebug` — successful |
| Configured QA | `:app:assembleFirebaseQa :app:assembleFirebaseQaAndroidTest :app:testFirebaseQaUnitTest :app:lintFirebaseQa -PkineticFirebaseVariant=firebaseQa` — successful |
| JVM distinct tests | **131 music + 29 app = 160 / 0 failures / 0 errors**; the same 29 app cases also passed under QA, not counted twice as unique tests |
| Lint | debug **0 errors / 100 warnings**; QA **0 errors / 100 warnings**. Prior Phase07 report had99; no unrelated dependency upgrade to suppress warnings |
| Physical Firebase client | **PASS_CLIENT_ASSERTIONS**: real resource/client identity, defaults denied, two SDK event dispatches, independent controls, actual Crashlytics/Perf runtime flags, real trace, revoke, choices/property restored |
| Physical native privacy UI | **PASS**, four actual app-local configurations: 360/393dp × font1.0/1.3; Settings row, Back/scroll/control lookup, collection defaults, no visible ad view, once/process guard |
| Physical native audio/exports | **PASS**: nonzero live AudioTrack, WAV30s, MP415s, only two exact newly created QA URI deletions |
| Analytics backend | **PASS — owner independently confirmed both QA events in DebugView**, physical window17:23:33–17:23:50 WIB |
| Crashlytics/Performance backend | **NOT VERIFIED**; initialization/control/trace client evidence is separate; zero forced crashes |

Physical device: **24069PC21G / df286ab3 / Android API36**. Existing owner `.debug` remained version0.1.0-07/versionCode2 with its original install. Production package and QA test package were absent before this task's physical QA install. Exactly one new QA app install and its one test APK; no existing owner APK replacement. QA is `com.kineticmusic.pendulum`, version0.1.0-08a-firebase-qa, DEBUGGABLE + TEST_ONLY, existing debug signer. Native tests use explicit custom Instrumentation runners via `am instrument`; no claim that `connectedAndroidTest` or default calibration runner executed.

`FIREBASE_QA_POCO_SUMMARY.json`, `poco_privacy_ui.txt`, `poco_native_regression.txt` and `BACKEND_VERIFICATION.json` are outside DELTA. Codex had no connected Firebase Console session; the backend attribution is **owner observed**, not a fabricated screenshot/direct tool observation. DebugView confirmation is not whole-phase owner acceptance.

## Physical measurements and limits

Actual ~4s post-start Koto/helix playback: **377 rendered blocks**, 1 track start, **0 underruns**, **0 write errors**, 0 partial writes. Render p50 **4.078646ms**, p95 **11.481927ms**, p99 **13.947396ms**, max **14.714427ms**. Budget **10.666667ms**; **5.57%** render samples exceeded it. This limitation is disclosed despite zero underruns. Blocking AudioTrack write p95 **56.756875ms** is buffered output waiting, not CPU render time or acoustic latency. Peak **0.453186**, RMS **0.104661** (~6.9dB sample headroom). No OS volume change, subjective listening/acoustic latency or sustained smoothness PASS.

WAV **30s / 1,440,000 frames** verified by production controller. MP4 **15s / 720×1280 / 30fps / AVC+AAC / 2 tracks / 3,004,912 bytes**, controller-verified output/duration/hash. Snapshot and fixed export profile were not changed. **2 QA exports created / 2 removed**, only exact returned new QA URIs; existing owner media was not deleted.

No matched physical before/after performance baseline was fabricated. No new camera callback/present FPS, gesture latency, thermal/battery, long-file export, full SAF-provider matrix, every-catalog-item UAT or acoustic/optical result. These remain FINAL INTEGRATION or specific owner gates. SDK initialization runs after first UI draw; SDK network does not gate Home/music.

## Data integrity

**Physical owner `.debug`: 80 baseline files → 80 after; 80 byte-identical, 0 changed, 0 missing**, including database, DataStore and private recording-index files. Hashing ran on device; no private database/media/rows were copied. Current physical row counts and public-recording contents were not queried, so historical zero/absent creations or six Hand recordings are not presented as fresh counts or deletions. No schema/ID/favorite/preset/index migration or user-data reset. Fresh QA has a separate sandbox and does not access `.debug` owner data.

Earlier emulator evidence (before the final physical directive) recorded three creations with unchanged row/ID digests; 325/326 baseline private files unchanged and one AndroidX `files/profileInstalled` marker changed, none missing. Those three AVD records are not equated to physical historical records. No subsequent emulator use.

Packaging verifies captured source/asset hashes; original music sources, AudioEngine, CameraX/gesture/controllers, schema/codec, deterministic renderers, PCM/models/geometries and authority files are preserved. UI-only action/stage observers are the required SDK hooks. Room v1 is unchanged.

## Earlier evidence / tooling limits

The same-task emulator idle comparison, before the real-config/physical continuation, measured delivered07 median705ms vs then-08A median966ms (three samples each); immediate PSS94,751 vs127,469KiB (one asynchronous snapshot). HWUI had only2/1 frames, both janky; no representative jank/present-FPS conclusion. A resource-contention run during Gradle measured6–7s and was excluded from that comparison. This is historical emulator evidence, not current physical performance.

An early native accessibility probe failed due stale cache/scroll and was corrected. An early audio probe captured zero blocks before asynchronous start; its preliminary PASS field is **not valid audio evidence**. Delivered native regression asserts actual nonzero blocks/track starts. A debug incremental packaging attempt after switching build-plugin mode failed on missing generated resource metadata; an explicit `--rerun-tasks` rebuilt all89 tasks successfully without clean/delete/source reset. SDK XML-tool mismatch and Perf optional-class-resolution warnings are disclosed; no native crash observed in tested final scenarios, not universal compatibility certification.

## G01–G10

| Gate | Status | Evidence / remaining boundary |
|---|---|---|
| G01 | PARTIAL | Actual Next-Gen dependency/background adapter; actual initialize held because initialization can preload and audience/no-preload policy unresolved |
| G02 | PARTIAL | Official UMP once/process and real SDK status; required-message/options Console matrix still unverified |
| G03 | PARTIAL | Real JSON + three plugins/SDKs + client privacy controls pass; Analytics backend owner-confirmed; Crashlytics/Perf backend pending |
| G04 | PASS scoped | Native physical four size/font cases, honest settings/eight complete draft locales; full proofreading/TalkBack/landscape still later |
| G05 | PASS inspected |80/80 physical owner private files unchanged; no overwrite/reset/schema change; unqueried public data limits disclosed |
| G06 | PARTIAL | Physical core SDK/audio/export smoke passed; synth budget overruns and missing representative baseline/jank/camera/gesture metrics disclosed |
| G07 | PASS tested | Both APK variants built;160 distinct JVM cases, QA rerun, lint, three physical native suites passed |
| G08 | PASS on integrity | Separate APKs/lean ZIP, manifest, CRC/casefold/path/member/hash/protection validation in adjacent integrity JSON |
| G09 | PASS | No ad placements/real requests/preloads/shows, next phase, new signing key, AAB or Play publish |
| G10 | PARTIAL / OWNER PENDING | Owner confirmed Analytics point only; whole08A review pending |

UMP eligibility and no-op form checks are distinguished from actual form shows in the native results. GMA stays DISABLED; actual GMA initialization NO; application ad requests/preloads/shows0 by source contract/gate, no ad-unit/placement API. No audience flags guessed. UMP and Firebase choices remain independent.

## Artifacts / integrity

Normal debug: `D:\PROJECT\KINETIC_PENDULUM\handover\phase_08a\Kinetic_Music_Pendulum_08A_Privacy_Firebase_debug.apk` — **145,759,304 bytes; SHA-256 `37f3817bd6d215d7c88ead16e6c0d0875820cf177c522ea06011f12eeeed1338`**. It deliberately does not use production Firebase registration.

Real Firebase QA: `D:\PROJECT\KINETIC_PENDULUM\handover\phase_08a\Kinetic_Music_Pendulum_08A_Firebase_QA_production_package.apk` — **145,882,574 bytes; SHA-256 `b0aaf823703d326ce19120d45e1d61175c2eed41446c8c21626110675e33551f`**. Same exact configured APK used on physical POCO. Existing debug certificate SHA-256 `3fccc7d6cdf548cb3338f66d8b637438da565cb9e256fd002be91e9c61af3ba7`; no production keystore/change.

Lean DELTA: `handover/phase_08a/PHASE_08A_GMA_UMP_FIREBASE_FOUNDATION_LEAN_DELTA.zip`. Byte lengths/SHA-256/counts are in `DELIVERY_INTEGRITY.json` and `docs/reports/phase_08a/DELTA_MANIFEST.csv`. ZIP membership is every payload row plus the manifest itself; manifest self-hash is recorded externally to avoid circularity. CRC, duplicate/casefold/traversal checks and each payload hash are verified after writing. No APK, real JSON, private data, raw QA media/logs, SDK/model/native binaries or baseline tree inside ZIP.

Evidence outside DELTA: `handover/phase_08a/evidence_optional/EVIDENCE_INDEX.csv` (per-file bytes/SHA-256). Indonesian UAT/config guide: reports05/06. **NO_GIT_REPO**; no Git mutation; the single failed initial read-only status probe is disclosed in report01. All later owner directives and limits are recorded in report08.

STOP — AWAIT OWNER REVIEW. DO NOT START 08B.
