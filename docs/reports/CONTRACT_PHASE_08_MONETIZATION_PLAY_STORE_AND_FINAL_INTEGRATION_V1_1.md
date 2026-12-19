# KINETIC MUSIC: PENDULUM — PHASE 08 + FINAL INTEGRATION
## Product/Engineering Contract v1.1 — 14 November 2026 (Asia/Jakarta)

**STATUS: DESIGN PROPOSAL FOR OWNER LOCK — NOT CODEX EXECUTION AUTHORIZATION.**

### 0. Scope and authority
- Base: Phase 07 owner accepted with documented limitations. Preserve all Hand/Face/Composer/Songs/recording outputs and historical owner data. No Git init/commit/push/reset/clean, no data clearing, no publishing until explicit owner authorization.
- Target: monetization that maximizes **valid, viewable impressions and retention**, with minimum disruption to music creation; Firebase Analytics + Crashlytics + Performance Monitoring; legal/privacy/locales; signing and Play-ready AAB. **Never sacrifice function or user access for ad fill.**
- Four ad formats: App Open, Interstitial, Native Advanced, Collapsible Adaptive Banner. All are supported by **Google Mobile Ads Next-Gen SDK**; do not mix old Google Mobile Ads SDK APIs.
- Distinguish internal feature acceptance from final release approval.

### 1. Verified dependency baseline (as of 14 Nov 2026)
- GMA Next-Gen: `com.google.android.libraries.ads.mobile.sdk:ads-mobile-sdk:1.6.0`, released 22 Oct 2026.
- UMP: `com.google.android.ump:user-messaging-platform:4.0.0`; consent checked every app launch and `canRequestAds()` verified before requests.
- Firebase Android BoM `35.2.0` (11 Nov 2026). Add core Firebase Analytics, Crashlytics, Performance Monitoring modules by BoM; don't add removed `-ktx` Firebase artifacts.
- Target API >=36 (Play requirement as of Aug 31, 2026), min SDK check against Next-Gen SDK >=24 and existing app baseline. Preserve existing Kotlin/CameraX/MediaPipe pins unless compatibility requires safe tested changes.
- Verify native `.so` and AAB alignment for 16 KB page size, ABI splits, consumer rules, R8, signing, App Bundle Explorer compatibility and distribution size; never cut ABI support silently.
- All version pins must be checked again by Codex on implementation day, but new upgrades require test justification.

### 2. Ad placement contract
| App area | Ad format | When | Never |
|---|---|---|---|
| Splash/loading on eligible foreground | App Open | Only while real loading; not first ever app use | After main UI interactive, after returning from camera/share/SAF, immediately after another fullscreen ad |
| Home (after core CTA/featured content) | Native Advanced compact + anchored adaptive banner (collapsed when user wants) | Native visible in-feed, banner anchored in safe inset | Over navigation or core buttons |
| Songs Library | Native Advanced inline | After ~5–7 real entries and when content exists; one per visible group | At top ahead of first playable item; masquerade as song |
| Face Presets / My Face Recordings | Native Advanced inline | At most one in first small content screen; more only after meaningful list scroll | Between currently selected video and its controls |
| Hand Recordings | Native Advanced inline | Between library entries only | Over playback details |
| Hand/Face setup (optional) | None initially | Reevaluate from analytics if substantial stable spare space | Force ad in camera viewport |
| Composer Editor / Pendulum live / Camera / record / audio preview | None | Only preloading in background when safe and consented | Any display over interactive art, camera, gestures, slider, timeline, MIDI/audio |
| Export loading/progress | None | User-owned operation runs uninterrupted | Artificial waiting, ad overlay while file writes |
| Export result transition | Interstitial only if eligible | After file saved AND verified, before navigating to Result; result remains reachable | On failed/cancelled export, while result is being validated, immediate consecutive ad |
| Settings, legal, consent, help | None | Direct access | Paywall/ad obstructing privacy choices |

Native Advanced must use SDK NativeAdView, clear localized "Ad"/"Iklan" attribution, visible AdChoices, registered assets and SDK click-handling; ad visually separate from in-app song/preset/recording cards. Do not manufacture custom click targets. Reserve space to avoid layout jumping. Never count unviewed/failed loads as impressions.

Collapsible banners should be **conservative**: start anchored adaptive banner on Home only, optional collapsible bottom after UX inspection (it expands over content by design). Do not request every time user scrolls; don't overlap a native ad, bottom bar, or other critical control. Allow collapse and never artificially reopen; comply with SDK refresh setting only when visible. If collapsible intrusive, fallback to standard anchored adaptive.

### 3. Fullscreen policy and state machine
Global `AdOrchestrator` owns one fullscreen ad at a time; lifecycle-, navigation-, and feature-aware. All ad formats use actual SDK callbacks for show/dismiss/failure; no UI deadlock and no deferred display after destination is already interactive. Preload once, show only if still fresh and eligible.

**Revised v1.1 — Separate placement cooldowns, shared short anti-spam guard:**
- **NORMAL interstitial bucket:** nominal minimum **120 seconds** after the last *NORMAL* interstitial impression. Eligible moments are natural breaks after a completed feature/session, not opening a feature, every click, repeated Back, or application exit. An export ad must **not reset the NORMAL-specific 120-second clock**; however shared fullscreen protections below still apply.
- **EXPORT interstitial bucket:** **no independent multi-minute EXPORT cooldown**. After **each successfully verified completed export**, consider one ad at the pre-result natural break. EXPORT eligibility is independent of NORMAL's 120-second clock. It is **not a guaranteed ad for every export**, because the shared safety guard, meaningful-interaction rule, consent, SDK readiness and policy constraints still apply. Never show after failed/cancelled export or block access to the saved result.
- **SHARED fullscreen guard** across NORMAL, EXPORT and App Open: at least **90 seconds since any fullscreen ad was shown/dismissed**, plus **at least two meaningful in-app actions between interstitial impressions**, and never show two fullscreen ads consecutively or during active editing/preview/camera/recording/export. This short guard is *not* the former 4-minute combined cooldown and may override either bucket. Do not count artificial navigations or ad clicks as meaningful activity. No forced wait solely to satisfy an ad condition.
- **Initial rolling safety cap:** at most **8 interstitial impressions per 60-minute window** across NORMAL+EXPORT combined, subject to stricter app-state protections and owner UX review. This hourly safety ceiling is independent from bucket timing and is not a target to achieve. Never treat a successful ad request/load as an impression unless its SDK callback confirms it.
- **First eligible NORMAL or EXPORT interstitial** requires meaningful prior engagement and a natural transition; no arbitrary initial bucket timer is required if all other gates pass. No interstitial on first app opening, application exit, or first tap. These are adjustable experimental product defaults, **not Google-approved safe-harbor thresholds**.

Priority: 1) export-success transition; 2) finish a completed session and navigate to a library/hub; 3) transition away from a completed non-recording task. Back is NEVER a blanket trigger, nor triggered on unsaved exit, cancel, leave app, Help close, picker close, permission screen, or repeated navigation. On eligible export completion, an interstitial may be shown when EXPORT-specific criteria and the shared 90-second fullscreen guard allow, **even when the NORMAL-specific 120-second cooldown is still running**. Export has high priority but never bypasses the shared anti-spam guard. If any fullscreen ad played less than 90 seconds ago, or the action count/eligibility fails, skip the export ad and immediately show the result. No ad available/UMP not ready/network offline/SDK error -> continue result immediately.

Global suppression whenever `CAMERA_ACTIVE`, `RECORDING`, `AUDIO_PLAYBACK`, `COMPOSER_EDITING`, `EXPORT_RUNNING`, `CONSUMER_DIALOG`, `PERMISSION_PROMPT`, `UMP_FORM`, `SAF_PICKER`, `BACKGROUND`, `FULLSCREEN_AD_SHOWING`, `TEST_FAILURE_RECOVERY`. App Open on first use disabled. On foreground resume only after sufficient away time (propose >=30 min initially), while the app is *loading*, not after content already displayed, and not immediately after any fullscreen ad; never interrupt recording/audio or return from share/camera/consent. App Open cached ad expiry 4 hours.

Avoid **ad sandwich**: do not show App Open immediately after an interstitial or vice versa; the **shared minimum 90-second gap** and actual meaningful task progression apply across all fullscreen formats. App Open also needs its independent foreground/loading/lifecycle eligibility. Persist applicable last-impression timestamps and rolling counts across process recreation; use monotonic time for in-process intervals and a safe persisted-clock strategy across restarts. Fail open to functionality. No multiple show due to dual lifecycle callbacks.

**Branded transition screen:** reuse actual splash/app logo and premium violet animation ONLY for legitimate task navigation/loading. Text may say localized "This action may show an ad" / "Tindakan ini mungkin menampilkan iklan" if appropriate, never mimic ad itself, never artificially delay navigation to wait for a creative. A preloaded ad may show immediately at the safe break. If not available, transition instantly. Export processing must not depend on ad success; Android back and SDK callbacks must always resolve navigation.

### 4. Exact Google demo IDs — DEBUG/QA only
- Sample AdMob App ID (Next-Gen SDK initialization): `ca-app-pub-3940256099942544~3347511713`.
- App Open: `ca-app-pub-3940256099942544/9257395921`.
- Interstitial: `ca-app-pub-3940256099942544/1033173712`.
- Anchored adaptive and collapsible banner testing: `ca-app-pub-3940256099942544/9214589741` (collapsible creative availability not guaranteed).
- Native Advanced: `ca-app-pub-3940256099942544/2247696110`.
- Native Video optional only if needed: `ca-app-pub-3940256099942544/1044960115`.
- No live ad units during POCO UAT or QA; debug strict asserts reject production identifiers; release build must fail if demo IDs remain, and release configuration must be explicitly provided by owner. Use test-device configuration if testing real ad units later. Test ad impressions are not revenue.

### 5. Privacy, consent and policy
- UMP requestConsentInfoUpdate at every app launch, load/show consent form if required, expose "Privacy choices" in Settings whenever required. Respect EEA/UK and relevant US state privacy requirements; test representative UMP debug geographies. Request ads only if `canRequestAds()`; prevent duplicate requests.
- Separate Firebase Analytics/Crashlytics/Performance data-collection permissions from AdMob consent logic as required by applicable regions and configured product settings. Keep default privacy-safe until consent/config is resolved; do not assume UMP consent alone licenses all analytics collection. Implement clear privacy policy / controls; do not collect face camera frames, landmarks, biometric templates, audio, compositions, file names, SAF URIs, or personal identifiers into Analytics or logs.
- Privacy policy must accurately disclose on-device face/hand analysis and camera, local recordings, ad vendors, possible Advertising ID/device/network data, Firebase Analytics/Crashlytics/Performance, collection/sharing/retention, opt-out and contact information. Data Safety declaration must be audited against actual merged manifests, SDK Data Safety disclosures and enabled features; cannot claim "No data collected" merely because face tracking is local.
- UMP privacy choices accessible, regardless of ads fill. Play Console declarations: Ads, Data Safety, target audience, content rating, app access, permissions, trader status for EEA/UK as relevant, privacy policy, account deletion only if account feature exists, in-app purchase disclosures only if present. No new account/login or paid API required.
- Do not target underage audiences improperly; verify actual audience/category declarations rather than guessing. Test GDPR choice paths, offline mode, no consent and consent change. Never make music/recording conditional on ads consent.

### 6. Firebase product & observability contract
- Use Firebase Analytics (product/retention funnel), Crashlytics (crash/non-fatal/ANR), Performance Monitoring (startup, screen responsiveness, export paths), linked AdMob metrics. Consider Remote Config *optional future* for ad frequency tuning; do not add remote code execution or unrestricted ad-rate parameters.
- Event taxonomy (no PII/media/landmarks): `app_session_start`, `home_feature_select`, `composer_open`, `song_preview`, `song_save`, `hand_camera_start`, `face_camera_start`, `face_preset_selected`, `record_start`, `record_complete`, `export_begin`, `export_success`, `export_failure`, `recording_open`, `consent_status_changed` (non-sensitive coarse status), `ad_eligible`, `ad_request`, `ad_loaded`, `ad_show`, `ad_dismiss`, `ad_skip_reason` (eligible reason only, no per-user fingerprint). Stable parameter enumerations: `feature={composer,hand,face,songs}`, `export_type={wav,mp4}`, `ad_format={app_open,interstitial,native,banner}`, `placement={home,library,recordings,export_transition}`, `skip_reason={cooldown,feature_active,no_fill,consent,not_loaded,already_showing,frequency_cap}`.
- Link Firebase <> AdMob; Google's Firebase AdMob integration can automatically measure `ad_impression`; **do not double-log** ad impressions. Use test-only observer for lifecycle metrics, and compare revenue and ad data in production AdMob dashboard later. Track `ad_show` vs `impression` separately.
- Performance traces: cold start, screen start, camera startup to first valid frame, optically measured track age from sampled instrumented test (not every frame), audio underrun counters locally with sampled aggregate metrics, WAV/MP4 export duration, audio-session lifecycle, app ANR/crash-free sessions. No per-frame Firebase events or upload of raw QA logs. Crashlytics must not include personal content or image/audio buffers.
- Product KPIs for later release: D1/D7 retention, sessions/user, average session length, Composer/Hand/Face engagement, recordings/export success, ads per session, rewarded? (none in scope), opt-out/consent funnel, app start latency, export failure, frame cadence, audio underruns, Play vitals crash/ANR. Avoid optimizing *only* impressions; guard session length and D1/D7.

### 7. Eight language scope and accessibility
Existing 8 locales **English default, German, French, Spanish, Portuguese (Brazil), Japanese, Korean, Chinese Traditional** (verify exact Android BCP-47 resources vs baseline). Cover new Ad UI, disclosure, UMP entry point, privacy/legal links, Settings, error messages, offline, export and recording text. Native language QA required: existing translations marked unverified, do not falsely label accurate. No hardcoded English in visible ad/consent/navigation UI. L10n pseudo-long strings, 360/393 dp screens, font scaling >=1.3 and accessibility services.

Accessibility: Compose semantics, screen-reader descriptions, logical reading order, touch targets >=48dp, contrast, navigation controls reachable independent of ads, reduced animation support where practical, avoid flashing. Face/Hand control features may depend on camera gesture but offer accessible alternatives where already present; don't regress them. Keep footer safe areas, keyboard and insets correct.

### 8. Play release engineering and assets
- Preserve current original visual system Hyper Magenta/Violet, splash and existing assets; screenshot's "This action may contain ads" can be corrected/localized if it accurately describes eligible transition, but no ads shown on first ever startup.
- Verify accurate app name, package/applicationId, versionName/versionCode, manifest flags, permissions, ProGuard/R8, signing certificate continuity or owner-chosen Play App Signing upload key, secure secrets handling, targetSdk >=36, release minification, AAB and bundletool device targeting. Do not create/sign with unapproved new keystore; do not commit/export private keys.
- Verify native 16 KB page-size support for MediaPipe and any `.so`, ABI support across devices, 64-bit support, size by ABI split, installed download size from Play generated splits; don't assume 133 MB debug APK equals Play download size.
- Store listing assets: title, short/full description, eight-locale localized copy where practical, feature graphic, Play screenshot sets showing actual implemented screens, privacy policy URL, contact, support, content rating, ads declaration, Data Safety, camera details; accurate description no exaggerated music generation claim.
- Prepare release-ready AAB for internal testing, **not upload or publish without explicit owner approval**.

### 9. Execution plan (separate owner gates)
- **08A: SDK + Consent + Firebase Foundation** — Next-Gen 1.6.0, UMP 4.0.0, Firebase BoM and opt-in gates, crash/performance instrumentation, privacy screens. Physical POCO lifecycle test. No ad placement yet.
- **08B: Ads Placement + Frequency/QA** — Native and banner Home/Library, App Open safe foreground, NORMAL and EXPORT interstitial buckets with independent timing plus a short shared fullscreen guard. Demo IDs only; global orchestration, cooldown, no-ad mode, back-stack and lifecycle tests, owner screenshot/UAT. Explicitly test NORMAL→EXPORT, EXPORT→NORMAL, App Open→EXPORT, multiple rapid exports, export failure, repeated Back and low-ad-fill. Keep all real-time music surfaces ad-free.
- **08C: Localization + Policy + AAB Preparation** — eight languages, accessibility, Data Safety/private policy drafts, Play listing assets, key/app signing preflight, AAB and native ABI/16 KB checks. Still no production ads or publication.
- **FINAL INTEGRATION: Optimization & UAT** — broad reproducible physical POCO UAT of all modules and media (30/60/120s as feasible), ad lifecycle under music/export/back/home/rotate, external player/SAF/recording, memory/leaks/battery/thermal, 16 KB and several API/device classes, Crashlytics & Performance live test event verification; compare no-ads vs test-ads frame/audio quality; audit app size, jank, ANR, ad experience and privacy declarations. User data must remain unchanged. Final owner release signoff separate.
- Deliver separate APK/AAB, lean changed/new-source delta ZIP only, reports, manifest/hashes, and raw QA evidence outside ZIP. No Git ops without owner authorization; NEVER claim owner UAT PASS by automated tests alone.

### 10. Owner signoff needed before engineering prompt
Lock recommended four-format map and **separate NORMAL 120-second / EXPORT event-driven placement rules**, with **shared 90-second fullscreen safety gap**, at least two meaningful actions between interstitials, and **no forced uncapped export/back interstitial** compromise; consent/analytics privacy model and 08A/08B/08C stage gates. Firebase/ad units remain TEST until explicit release approval. If business prioritizes stronger monetization, run a privacy-compliant post-launch experiment using observed retention/ad data rather than preemptively forcing ads at every action.

### Official references checked (14 Nov 2026)
1. GMA Next-Gen quick start: https://developers.google.com/admob/android/next-gen/quick-start
2. GMA Next-Gen release notes: https://developers.google.com/admob/android/next-gen/rel-notes
3. Native Advanced: https://developers.google.com/admob/android/next-gen/native/advanced
4. Collapsible: https://developers.google.com/admob/android/next-gen/banner/collapsible
5. App Open: https://developers.google.com/admob/android/next-gen/app-open
6. Interstitial implementation: https://developers.google.com/admob/android/next-gen/interstitial
7. AdMob disallowed interstitial patterns: https://support.google.com/admob/answer/6201362
8. AdMob demo IDs: https://developers.google.com/admob/android/next-gen/test-ads
9. UMP: https://developers.google.com/admob/android/next-gen/privacy
10. Firebase releases: https://firebase.google.com/support/release-notes/android
11. Firebase ad measurement: https://firebase.google.com/docs/analytics/measure-ad-revenue
12. Firebase Performance: https://firebase.google.com/docs/perf-mon/get-started-android
13. Google Play target API: https://support.google.com/googleplay/android-developer/answer/11926878
14. Android 16 KB pages: https://developer.android.com/guide/practices/page-sizes
