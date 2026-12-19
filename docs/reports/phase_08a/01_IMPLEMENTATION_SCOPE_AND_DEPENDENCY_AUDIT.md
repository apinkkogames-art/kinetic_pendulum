# PHASE 08A — SDK, consent and Firebase foundation

14 November 2026, Asia/Jakarta. **PARTIAL · OWNER UAT PENDING.** Current scope is 08A only; no ads, 08B/08C, release/publishing or Git mutation.

## Authorization and scoped decisions

1. The owner directly invoked `CODEX_PHASE_08A_GMA_NEXT_GEN_UMP_FIREBASE_FOUNDATION_FINAL.md` (SHA-256 `8d51c88ebb5e5c41ffb11b8a6a7f850bb9265bdaddd1fd5ff2ea9681bf10bad3`). Initial TEST STRATEGY OVERRIDE made physical development testing optional and reserved comprehensive physical performance/gesture UAT for FINAL INTEGRATION.
2. The actual contract is `docs/reports/CONTRACT_PHASE_08_MONETIZATION_PLAY_STORE_AND_FINAL_INTEGRATION_V1_1.md`, SHA-256 `4834c8f7395ca920f033c9ad439a657664187ada7a0bcf5394fdbfe17f7c910e`. The named `docs/contracts/...` path is absent. Its old design-proposal/00C execution wording is superseded for this explicitly authorized 08A scope; protected history/root authority is unchanged. The latest owner task treats Phase 07 as accepted with documented limitations; no historical UAT report was rewritten to fabricate acceptance.
3. **ADR 08A-04 — latest real Firebase directive:** use the ONE owner production Firebase project **Kinetic-Music-Pendulum**, existing production registration `com.kineticmusic.pendulum`, and actual local `app/google-services.json`. Do not create another project, register `.debug`, fabricate JSON or change production identity. Initial CONFIG_MISSING work remains completed evidence, superseded by the real configuration below.
4. **ADR 08A-05 — latest device directive:** after reconnection the owner explicitly requested physical POCO instead of emulator. Subsequent tests used only verified physical **24069PC21G / df286ab3 / API 36**. Earlier emulator evidence is identified as historical within this same task; no new emulator work followed that directive. Comprehensive gesture/acoustic/performance UAT remains FINAL INTEGRATION.

## Actual build/configuration matrix

| Variant | applicationId | Firebase | Signing / installation boundary |
|---|---|---|---|
| debug | `com.kineticmusic.pendulum.debug` | Intentionally disabled; production JSON does not match it | Existing debug identity/signing retained; owner physical installation was not replaced |
| firebaseQa | `com.kineticmusic.pendulum` | Actual owner root JSON, explicit `-PkineticFirebaseVariant=firebaseQa` | Existing debug certificate; debuggable + testOnly + QA launcher label; install only after absent-package or task-owned QA verification |
| release | `com.kineticmusic.pendulum` | Not enabled by this QA task | Existing release identity/signing unchanged; no release build or publishing |

The real JSON has one client matching production and no `.debug` client. Its local SHA-256 is `2017e1476b15250b85e7edc3b873b48e1f3159e914b8905b5103193ab4b5b06c`. No API key, project number or client app ID is reproduced in reports/evidence. It is excluded from DELTA and ignored by `.gitignore`. A configured QA APK necessarily contains Google's generated client resources; it contains no service-account/server/private key.

Before physical install, both production and QA test packages were absent; the existing `.debug` app was version `0.1.0-07`, versionCode 2. Exactly one new physical QA app installation plus its separate instrumentation APK were performed, without replacing that owner app. The test package is `com.kineticmusic.pendulum.firebaseqatest`, not another Firebase client registration. No uninstall/data clear, incompatible update, new keystore, OS volume/network/display change or AVD reset.

## Dependency audit

Retained: Gradle 8.14.3, AGP 8.13.2, Kotlin/Compose plugin 2.3.21, KSP 2.3.10, JDK 17, min 29 / compile-target 36 / build tools 36.0.0, Compose BoM 2026.06.01, CameraX 1.6.2, Tasks Vision 1.2.3, Room 2.8.5 and DataStore 1.2.1.

Added/resolved: **GMA Next-Gen 1.6.0**, **UMP 4.0.0**, **Firebase BoM 35.2.0**, Analytics **24.0.0**, Crashlytics **21.1.0**, Performance **23.0.1**; Google services **4.6.0**, Crashlytics plugin **3.0.8**, Perf plugin **2.0.2**. All three plugins actually ran on the configured QA build. Mapping/symbol upload tasks remain disabled. No obsolete Firebase `-ktx` artifact or legacy `play-services-ads` dependency/import was introduced. Vendor compatibility classes are distinguished from legacy SDK use.

Transitive WorkManager 2.7.0 / AndroidX Startup 1.1.1 and merged metadata/providers were inspected. FirebaseInitProvider is removed; explicit initialization follows preference restoration and first UI draw. INTERNET/ACCESS_NETWORK_STATE now support the authorized SDKs; microphone is still excluded, camera/backup policy retained. Sample AdMob App ID is debug/QA only; release App ID is empty. Official API/version signatures compiled. Perf bytecode tooling emitted unresolved optional-class warnings (including Unsafe/window/optional adapter classes); configured native QA executed successfully, but this is not an R8/native compatibility certification.

## ADR 08A-02 — GMA actual initialization remains held

[Google's quick start](https://developers.google.com/admob/android/next-gen/quick-start) warns initialization can preload ads. The prompt also prohibits all preload/requests and leaves audience policy unresolved. A verified general no-preload guarantee was not found in the documented builder. Therefore the actual background `MobileAds.initialize` adapter, timeout and atomic once/eligibility coordinator are compiled, but the initialization-policy gate remains false. **REAL GMA INITIALIZED: NO; G01 PARTIAL.** No UI/Gradle switch bypasses this. No ad unit IDs, placements, requests, caches, ad views or shows were added. Firebase configuration/UMP eligibility cannot open that gate.

## Preservation and references

AudioEngine, CameraX/gesture/controllers, Room schema/codec, deterministic WAV/MP4 renderers, music sources, PCM/models/geometry and existing visual assets were not refactored. Required telemetry hooks observe distinct domain stages/actions on main, outside audio/GL/inference/mux callbacks. Existing catalogs remain intact; comprehensive module UAT is not inferred from source hashes.

Root AGENTS/README/authority/history remain unchanged. **NO_GIT_REPO**; one failed read-only `git status --short` probe occurred during initial mandatory preflight before reconciling the prompt's stricter no-command wording. No init/add/commit/push/checkout/reset/clean or subsequent Git command occurred. Competitor reference directory exists and was not used/copied for this SDK task.

Official references: [GMA releases](https://developers.google.com/admob/android/next-gen/rel-notes), [UMP](https://developers.google.com/admob/android/next-gen/privacy), [Firebase versions](https://firebase.google.com/support/release-notes/android), [Android setup](https://firebase.google.com/docs/android/setup). STOP — AWAIT OWNER REVIEW.
