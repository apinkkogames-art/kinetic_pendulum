# FINAL R5 — PARTIAL · OWNER UAT PENDING

**TECHNICAL_RELEASE_CANDIDATE_PASS; OWNER_UAT_PENDING.** 18 November 2026, Asia/Jakarta. Local source finalization, signed release and official bundle validation pass. No Google Play upload or account/listing/dashboard change was performed. This is a signed technical release candidate, not Google Play approval. No build/signature/bundle-validation blocker remains; the separate owner/runtime/serving gates below remain open.

## Implementation and identity

Workspace: `D:\PROJECT\KINETIC_PENDULUM_ARKHDEV_NEW_APP`. Application ID `com.arkhdev.kineticpendulum`; internal namespace `com.kineticmusic.pendulum`; developer **Arkh Dev**; support `akrh.dev08@gmail.com`; policy `https://sites.google.com/view/privacypolicykineticmusicpendu`. Version `0.1.0` / code `2`, min SDK 29, target/compile SDK 36. Code was not increased merely for a local rebuild; Play uniqueness was not checked without Console access.

The two packaged informational assets now describe actual Composer/Songs, optional on-device Hand/Face cameras, recordings, WAV/MP4, UMP/ads and optional telemetry. Current Settings reads open-source notices and native Privacy & Data; compatibility assets are retained without invented Terms. Unreferenced draft/legal-review labels were removed from eight locale sets. Fresh source/compiled release/asset audits find zero targeted old identity/demo-unit/placeholder values. Technical resource IDs such as `alpha_info`, graphics alpha values, translation-review comments and historical documents are explicitly outside that user-facing-text count.

Firebase JSON was kept local and validated against the package and generated debug/release resources. Project `arkh-128d0`, public Android app ID `1:249852664412:android:0edde96c97446374232499`. The full JSON/API key was never printed or put in DELTA. AdMob App ID `ca-app-pub-2977279147214946~7758690533`; Native `ca-app-pub-2977279147214946/4288338489`, Interstitial `ca-app-pub-2977279147214946/9477085987`, App Open `ca-app-pub-2977279147214946/2201231191`. Actual optimized release DEX has all three production units and no demo units/old IDs. Physical QA uses demo units only and retains the owner App ID for UMP; production release was not installed for ad QA. No banner was added.

R8 minify/resource shrink remain enabled with actual release mapping/resources. Release is non-debuggable, not testOnly, backup disabled; correct FileProvider authority `com.arkhdev.kineticpendulum.recordings`; camera optional, no microphone permission. Live UMP eligibility, privacy-generation/lifecycle/unsafe-route guards, cold-only App Open, recording completion, 15-second fullscreen floor and interstitial cap8/hour were retained. Save/Share never depends on an ad impression. Music, camera, export, Room schema, preference schemas and pinned dependencies were not redesigned.

## Icon

Edited the existing first-party SVG using the owner's supplied PNG as reference. Upper-right gap, raised halo pivot, refined weight/highlight, magenta/violet left arc and cyan right arc preserve the pendulum identity. One SVG derives the shared Home/onboarding mark, real adaptive launcher foreground/black background, correct legacy density silhouettes and opaque sRGB 512 Play icon. API33 monochrome has corresponding vector geometry in separate variants. Core radius32.025dp is inside the guaranteed33dp adaptive safe zone; 48/72/192/512 previews and circle/squircle/rounded masks were inspected. No text/watermark or competitor/Privacy Filter art was added.

Play icon: `D:\PROJECT\KINETIC_PENDULUM_ARKHDEV_NEW_APP\handover\arkhdev_r5\icon\Kinetic_ARKHDEV_PLAY_ICON_512.png` | 94,379 bytes | SHA-256 `67c368751fa0bbd5a1e880b753f2520f2881738638ac7bb42fb0af4e25fc4d26`.

Master/before-after/size/mask previews: `handover/arkhdev_r5/icon/`. `store_listing/assets/app_icon_512.png` also updated. **Existing feature graphic and all eight historical listing screenshots still show the old small header logo**; audited only, intentionally not rewritten/published per scope. They need a future listing consistency refresh before use. Existing screenshots are not claimed as R5 native captures.

## Executed validation

- Initial clean build exit0; initial task set exit0 in16m42s. It was superseded after physical inspection found the separate Home Canvas logo and legacy launcher shape warnings. Final task set exit0 in4m20s: `gradlew.bat --no-daemon --console=plain :music:test testDebugUnitTest :app:testReleaseUnitTest lintDebug lintRelease assembleDebug assembleDebugAndroidTest assembleRelease bundleRelease -PkineticAdmobDemoOnly=false`. Every requested task is recorded in the command log; a task set shares process exit0, not fabricated independent command exits.
- 227 unique cases, 323 final suite invocations of test cases (96 app debug +96 app release +131 music), 21 unique suite classes;0 failures/errors/skips. Historical R3 results are not used as fresh R5 passes.
- Lint debug/release:0 errors each; 113/113 warnings. Detailed IDs in optional `test_lint_summary.json`. No suppression/baseline change. Two legacy API26 monochrome notices remain although API33 variants supply monochrome; other warnings include preexisting unused resources, API/dependency/style/storage suggestions. SDK XML-version and existing Kotlin/deprecation notices are retained. Dependencies were not upgraded to silence them.
- Official bundletool validate exit0; final merged bundle manifest/config/resources inspected; ZIP CRC/duplicate/path checks pass. `20` native libraries across arm64-v8a, armeabi-v7a, x86, x86_64: ELF16KB static alignment PASS; bundle PAGE_ALIGNMENT_16K PASS; release APK zipalign16KB PASS. **Runtime16KB NOT_TESTED**: physical POCO page size4096.
- Actual final debug APK installed with `adb -s df286ab3 install -r -t`: POCO model24069PC21G, API36. Identity/Firebase/provider/save-reopen-rename-delete, Settings policy/About/contact,8 locale switches,360/393dp ×font1.0/1.3, Hand/Face real-camera/model readiness, AudioTrack, WAV30s (1,440,000 frames) and MP415s (720×1280/30fps,450 video frames, AVC/AAC48k stereo) pass bounded assertions. Two native regression exports were created and only those exact URIs removed.
- Four final CameraX/mux recordings (Face first/second, Hand first/second) passed with synthetic musical controls, real camera frames and nonzero audio; optical gesture correctness remains NOT_TESTED. Fullscreen observations: 0; recorded SDK impression deltas: 0. Actual guard outcomes are in the callback matrix; a CLOCK skip is not an impression.
- Additional actual UI smoke: `PARTIAL`; detail `evidence_optional/ui_smoke_result.json`. External Play/Open dispatch is distinguished from owner listening/complete playback. Sharesheets are opened without selecting a recipient or sending content.
- Final native bounded audio sample: writeErrors=0, underruns=0, observed peak=0.453186; no acoustic listening/latency/no-distortion guarantee. Live FPS is not re-certified by this branding phase.

## Signing investigation

Existing JKS `D:\PROJECT\KEYSTORES\kinetic_arkhdev_upload.jks`, alias `kinetic_arkhdev_upload`; no key regenerated. Hidden owner input used only transient process environment and was cleared. Final AAB certificate SHA-256 **03:29:A5:C2:3B:A8:28:FB:EB:92:1F:54:64:FC:74:03:91:CB:EF:52:AE:00:56:5F:2F:AB:FA:3B:43:EE:91:F9**, EXACT MATCH.

`jarsigner -verify -verbose -certs` exit0; strict exit4, explicitly not a clean strict exit0. Self-signed/untrusted JDK certificate-chain and absent trusted timestamp warnings remain. Separately, AGP puts MANIFEST.MF at index657 of658: streaming JarInputStream sees no initial manifest and verifies0 payloads; random-access JarFile verifies **all655 payloads**, each pinned to the owner certificate. Official bundletool validates the unmodified AAB. No signed ZIP reorder/rezip/byte editing. Full distinction and official provenance: `02_SIGNING_INVESTIGATION.md`; commands/exit codes/public certificate output and independent verifier are external evidence.

## Preservation, limits and gates

Protected original `D:\PROJECT\KINETIC_PENDULUM`: all3086 source files match captured sizes/SHA-256 before/after. Privacy Filter installed-package code/version/install timestamps match exactly; no source/key/install/data/listing operation targeted it. Existing new-package creation count1 and full row digest remain identical. The older three creations from prior phases are not newly claimed as inspected in this package; no old-app data was touched.

DataStore's raw byte hash changed from baseline because existing API33+ MainActivity mirrors the framework system-default language into storage. A read-only, exact full-message baseline hash match proves baseline stored `zh-Hant` while final stored tag is empty/system default; every other preference value is identical. This was disclosed, not mislabeled as byte-identical or silently restored from an unrelated backup. Framework app locale was restored to system default; favorites/FPS/onboarding were not reset.

One initial Settings harness assertion failed while a genuine demo App Open covered the UI. The test helper now uses SDK Back dismissal only; exact-final-APK rerun passed. Initial failed/superseded logs are preserved. An initial icon audit assumed PNG byte equality; AAPT2 recompression/profile stripping and RGB canonicalization under26 fully transparent pixels invalidate that assumption. Corrected validation requires identical decoded opaque pixels, exact alpha and every visible foreground RGB value; it passes. No app/bundle bytes were patched to satisfy a test.

Owner optical Hand/Face, subjective icon approval/listening, long WAV/MP4 playback, camera denial/revoke matrix where not executed, actual offline/reconnect, full regional UMP/serving, all-language proofreading, accessibility, runtime16KB and encrypted keystore backup/restore remain separate gates. No global volume/display/network setting was mutated. AVD preflight started briefly then exited before QA; all claimed runtime tests are physical USB, not emulator evidence.

`PLAY_UPLOAD_AUTHORIZED=false`; `PLAY_ACCOUNT_ELIGIBILITY=UNRESOLVED`; `ADMOB_STORE_ASSOCIATION=UNVERIFIED`; `KEYSTORE_BACKUP=OWNER_ACTION_PENDING`. Developer eligibility requires official resolution; icon changes do not fix eligibility. No Play/Console/login/track/listing/upload operation occurred.

## Deliverables and integrity

AAB: `D:\PROJECT\KINETIC_PENDULUM_ARKHDEV_NEW_APP\handover\arkhdev_r5\Kinetic_ARKHDEV_R5_SIGNED_RELEASE_OWNER_REVIEW.aab` | 56,372,403 bytes | SHA-256 `610b51efd7932d295a5c262705a6fc009a3c621c6b1d46d75301f530159c4b32`

DEMO QA APK: `D:\PROJECT\KINETIC_PENDULUM_ARKHDEV_NEW_APP\handover\arkhdev_r5\Kinetic_ARKHDEV_R5_DEMO_QA.apk` | 147,600,319 bytes | SHA-256 `df53fcfd9dba9748712c37b93f1659bc84394568b92483799313c0df0f3e1e64`

Release APK (static evidence only; do not install for ad QA): `D:\PROJECT\KINETIC_PENDULUM_ARKHDEV_NEW_APP\handover\arkhdev_r5\evidence_optional\Kinetic_ARKHDEV_R5_RELEASE_STATIC_ONLY.apk` | 94,284,029 bytes | SHA-256 `c65f4ca0a9ed7ea8625a5470942df01f906ded703287a1c41a4d8d30a6da687e`

Lean changed/new-only source ZIP: `handover/arkhdev_r5/Kinetic_ARKHDEV_R5_LEAN_DELTA.zip`. Byte size/SHA-256, CRC, duplicate/traversal, exact manifest membership and every payload hash are in external `handover/arkhdev_r5/DELIVERY_INTEGRITY.json` to avoid circular hashes. DELTA contains source/resources/production icon, concise reports and verification JSON; no APK/AAB/JKS/password/Firebase JSON/user database/cache/raw media or bulk evidence. No file deletions. Per-file inventory: `DELTA_MANIFEST.csv`; full scoped source diff: `ALL_CHANGES.csv`; optional evidence: `EVIDENCE_INDEX.csv`. The payload manifest excludes its own self-hash, which is checked separately by integrity JSON.

Indonesian owner checklist: `07_OWNER_UAT_CHECKLIST_ID.md`. Git: NO_GIT_REPO; no init/commit/push/reset/clean. **STOP — AWAIT OWNER REVIEW.**
