# R6 FAST ADS — PARTIAL · OWNER UAT PENDING

18 November 2026, Asia/Jakarta. **TECHNICAL_AAB_PASS · ADS_DEMO_PASS**.
One final signed production release build; DEMO QA only installed on physical POCO.
`PLAY_UPLOAD_AUTHORIZED=false`. Account eligibility remains unresolved.

## Diagnosis and bounded change

- **CONFIRMED App Open suppression on baseline R5:** cold PID25812, creative ready
  within approximately2.55s, official consent eligible, opportunity `CLOCK`, zero
  SDK show/impression. Baseline Hand PID17250: real verified CameraX/mux output,
  preloaded creative age10828ms, opportunity `CLOCK`, destination available.
  Both are supported by the new baseline callback captures, not inference from
  unit-test totals. Face used the same policy, but its individual pre-patch skip
  is **LIKELY**, not newly measured in R6 baseline.
- **CONFIRMED persisted guard:** baseline boot55 matches current boot55;
  elapsed monotonic time advanced from153956576ms to154530490ms; no rollback or
  reboot was observed. `inFlight=false` at R6 entry; prior recovery deadline
  `blockedUntil=1794941397188` is retained. The initial journal summary and live
  CLOCK callback agree. Source app/src/main/java/com/kineticmusic/pendulum/ads/AdPolicy.kt:22
  and app/src/main/java/com/kineticmusic/pendulum/ads/AdPolicy.kt:47 apply that deadline.
  A previous interrupted fullscreen **or boot/clock recovery** can create it;
  the exact original trigger is **LIKELY prior interrupted SDK fullscreen**,
  not conclusively reconstructed. The R5 report records a real App Open covering
  its first Settings test. No claim of a current clock rollback is made.
- **CONFIRMED QA lifecycle defect:** the former recording runner waited only15s
  for startup/Home without dismissing an App Open. Finishing a runner in-flight
  can create legitimate recovery on its next process. The runner now observes
  SDK fullscreen and dismisses it before recording work at
  app/src/androidTest/java/com/kineticmusic/pendulum/FinalMonetizationVerification.kt:155.
  That fixes test sequencing; it does not establish the exact historical guard trigger.
- **No production ads behavior defect was confirmed.** The seven compared startup/
  ads classes were byte identical to the pre-migration baseline. R6 retains
  production policy, cache/preload, consent, first-ever exclusion, cold-only4s,
  15s impression floor, cap8/h and output deduplication. No90s recording clock
  is added. The existing recovery expired by real time; no history was erased,
  guard disabled or preference reset. Production code changes are QA-only event
  diagnostics and official SDK show-failure code propagation, including
  app/src/main/java/com/kineticmusic/pendulum/ads/AdsOrchestrator.kt:117.

## Actual SDK evidence on exact R6 QA binary

Physical POCO model24069PC21G, API36; not an emulator. Exact QA SHA-256
`1fb762aac390736b4974fd95ec1330eb6edd507a897277bb518fe9649481780c`. PID, process launch, monotonic and wall timestamps and
official show/impression/dismiss callbacks are in `R6_ADS_EVENT_MATRIX.csv` and
external `sdk_demo_results.json`/callback logs.

- Cold processes: [{"case": "COLD_1", "pid": "21013", "status": "PASS", "show_ms": 2418, "shows": 1, "impressions": 1}, {"case": "COLD_2", "pid": "22420", "status": "PASS", "show_ms": 2558, "shows": 1, "impressions": 1}].
- Warm returns: [{"case": "WARM_1", "status": "PASS", "events": 0}, {"case": "WARM_2", "status": "PASS", "events": 0}].
- Official recording callbacks: `{"hand": {"verified": 2, "shows": 1, "impressions": 1, "dismissals": 1, "skips": ["NOT_READY"]}, "face": {"verified": 1, "shows": 1, "impressions": 1, "dismissals": 1, "skips": []}}`.
- Controlled no-ready: `{"module": "hand", "index": 2, "duration_us": 4266666, "video_samples": 128, "audio_samples": 200, "peak": 0.4130337, "fullscreen_observed": false, "sdk_impression_delta": 0, "controlled_no_ready": true, "save_share_destination_available": true, "input": "SYNTHETIC_COMMAND_REAL_CAMERA_AND_MUX"}`. Only the QA-loaded DEMO cache was
  destroyed for that case, after recording started; consent/history/cap/clocks
  were unchanged. Destination remains available and no late show is requested.
- Native first-ever fresh install: **NOT RUN**, preserving owner data.
  First-ever exclusion has executed JVM coverage; no native first-ever PASS is
  claimed. Real optical gesture correctness and owner listening are outside this
  synthetic-control QA; CameraX/video/audio/mux verification actually executed.
  In the matrix `safe_surface` describes passive preload/Native safety; a verified
  recording uses its separately checked natural completion boundary for fullscreen.
  A false passive-surface flag on a verified recording is not itself an UNSAFE skip.
- QA wrapper initially encountered UiAutomator exit137 while instrumentation owned
  accessibility. The inspected official SDK header was used for dismissal and the
  same instrumentation run continued to completion; cold/recording tests were not
  repeated. Its retained wrapper error is not an app failure or SDK impression.
  An initial static-verifier assertion incorrectly looked for manifest App ID in
  resources.pb; it was corrected to use the actual parsed bundle manifest, which
  already contained the required App ID. The same signed bundle was reverified;
  no artifact byte edits or second release build occurred.

## Build, identity and signing

- Debug targeted ads/privacy tests: 98; release regression
  tests: 98. Both zero failures/errors/skips. Debug and
  release lint0 errors, warnings113/113.
  Exact commands and exits0 in optional evidence; no full UI/music re-audit.
- Package `com.arkhdev.kineticpendulum`, version0.1.0/code2, min29/target36.
  Existing Firebase JSON hash unchanged and generated IDs match. Manifest
  permissions/provider unchanged. Release `debuggable=false`, `testOnly=false`,
  R8 minify/resource shrink ON. Actual release DEX has all three production units;
  final DEX/resources contain no DEMO unit. App ID `ca-app-pub-2977279147214946~7758690533`;
  units `["ca-app-pub-2977279147214946/4288338489", "ca-app-pub-2977279147214946/9477085987", "ca-app-pub-2977279147214946/2201231191"]`. Native placement unchanged.
- Official bundletool1.18.3 validate PASS, ZIP CRC/duplicate/unsafe-path PASS,
  jarsigner verify exit0; strict exit4.
  Self-signed/untrusted-chain/no trusted timestamp notices remain. Streaming
  JarInputStream ordering limitation is separately recorded. Independent JarFile
  payload verification: `{"jarfile_all_payload_signed": true, "signed_payload_entries": 655, "certificate_sha256": "0329A5C23BA828FBEB921F5464FC740391CBEF52AE00565F2FABFA3B43EE91F9", "manifest_entry_index": 657, "total_entries": 658, "jarinputstream_manifest_available": false, "stream_signed_payload": 0, "stream_unverified_payload": 655, "duplicate_path_check": true}`. Bundle bytes were never reordered.
- Existing upload certificate SHA-256 `03:29:A5:C2:3B:A8:28:FB:EB:92:1F:54:64:FC:74:03:91:CB:EF:52:AE:00:56:5F:2F:AB:FA:3B:43:EE:91:F9` — MATCH.
  Owner entered credentials only through hidden terminal input; transient
  environment cleared by helper. No new/reset/rotated key.
-20 actual native libraries pass static ELF16KB alignment; bundle PAGE_ALIGNMENT_16K
  and release APK zipalign16KB PASS. **16KB runtime NOT_TESTED**.

## Preservation, delivery and remaining gates

Protected original workspace: 3086 files match before/after sizes
and SHA-256. Existing new-package owner creation count1, full
creation digest and raw preferences hash unchanged. Historical three creations
in old application were not inspected or touched. No schema/music/camera/mux/
export/design/locale/permission/Native change. No unrelated app operation.

- aab: `D:\PROJECT\KINETIC_PENDULUM_ARKHDEV_NEW_APP\handover\arkhdev_r6_fast_ads\Kinetic_ARKHDEV_R6_SIGNED_RELEASE_OWNER_REVIEW.aab` | 56,372,325 bytes | SHA-256 `e57c8e57e5a0518fa0aebc0c87f871ba1f39c565639adc277220982daa245965`
- qa_apk: `D:\PROJECT\KINETIC_PENDULUM_ARKHDEV_NEW_APP\handover\arkhdev_r6_fast_ads\Kinetic_ARKHDEV_R6_ADS_DEMO_QA.apk` | 147,600,319 bytes | SHA-256 `1fb762aac390736b4974fd95ec1330eb6edd507a897277bb518fe9649481780c`
- release_static_apk: `D:\PROJECT\KINETIC_PENDULUM_ARKHDEV_NEW_APP\handover\arkhdev_r6_fast_ads\evidence_optional\Kinetic_ARKHDEV_R6_RELEASE_STATIC_ONLY.apk` | 94,284,029 bytes | SHA-256 `a180274538fc7ec36520e05b510a6f97005ebfc0be07bb7b5db6c29357e822b7`

Lean DELTA: `handover/arkhdev_r6_fast_ads/Kinetic_ARKHDEV_R6_LEAN_DELTA.zip`.
Exact bytes/SHA-256/CRC/membership/per-file hashes in `DELIVERY_INTEGRITY.json`;
manifest `docs/reports/arkhdev_r6/DELTA_MANIFEST.csv`. No deletions; only listed
changed/new source, QA helpers and concise reports. APK/AAB/keys/Firebase JSON/
databases/cache/raw media/logs excluded. Optional evidence remains at
`handover/arkhdev_r6_fast_ads/evidence_optional/`, indexed outside DELTA.

Owner checklist `docs/reports/arkhdev_r6/07_OWNER_UAT_CHECKLIST_ID.md`.
Remaining: owner cold/Hand/Face ad UAT, native first-ever, production serving/
consent regions, real optical/listening and runtime16KB. No guarantee of ad fill.
Git **NO_GIT_REPO**, no init/commit/push/reset/clean. No Play/dashboard/upload.
**STOP — AWAIT OWNER REVIEW.**

Official integration reference checked for SDK callback/consent semantics:
[App Open single-load](https://developers.google.com/admob/android/next-gen/app-open/single-load),
[UMP eligibility](https://developers.google.com/admob/android/next-gen/privacy).
