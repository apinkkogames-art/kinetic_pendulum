# Production AAB independent static audit

PRODUCTION AAB TECHNICAL: PASS. This is a new signed binary from the final4s startup plus loading-bar source, not the old baseline relabeled. Not installed/launched for production ad QA.

- AAB: `D:\PROJECT\KINETIC_PENDULUM\handover\monetization_final\Kinetic_Music_Pendulum_FINAL_MONETIZATION_PRODUCTION_UPLOAD_SIGNED_OWNER_REVIEW.aab` | 56039782 bytes | SHA256 `c595b505f527b70c48b7a268a62640407602cbcc2759efbb5b040aefa13933db`.
- Static-only APK: `D:\PROJECT\KINETIC_PENDULUM\handover\monetization_final\Kinetic_Music_Pendulum_FINAL_MONETIZATION_PRODUCTION_STATIC_ONLY.apk` | 93949692 bytes | SHA256 `c7a49029951d842ab3cc1c531114987934cd8fb4f208ed8c9c8324315204959c`. DO NOT INSTALL for QA.
- Package com.kineticmusic.pendulum; versionCode2/versionName0.1.0; min29/target36; debuggable=false/testOnly=false.
- Upload certificate `0E90424C7C9BD44548EF35B81A3143F5FECB8AB6D4B9D88E6627EE2C1CC95562`; existing pendulum_upload JKS only. Independent verifying JarFile reads every 638 signed payload entry; certificate pinned. ZIP CRC/casefold/path check, bundletool validate, jarsigner, APK apksigner and16KB zipalign pass. Self-signed/no trust-chain/timestamp warnings are disclosed, not trust approval.
- Actual manifest/initialization App ID: ca-app-pub-2977279147214946~9380267110.

| Actual optimized active loader | Production unit |
|---|---|
|AppOpenAd / AdRequest|ca-app-pub-2977279147214946/4369668921|
|NativeAdLoader / NativeAdRequest|ca-app-pub-2977279147214946/9127171584|
|InterstitialAd / AdRequest|ca-app-pub-2977279147214946/1142684447|

Actual DEX register/constructor/format mapping proof is external `production_runtime_path_review.json`, `production_dex_callsite_windows.json` and mapping excerpts. Generated BuildConfig alone was not treated as callsite proof. Production flags: ADS_TEST_ENABLED=false, ADS_QA_DIAGNOSTICS=false, ADS_ENABLED=true, FIREBASE_CONFIGURED=true, ADMOB_DEMO_ONLY=false, UMP_DEBUG_GEOGRAPHY=NONE, no app-configured test-device IDs. QA DEX uses official demo units and contains zero occurrences of these three production units. Main local Firebase config was only read; generated/compiled resource comparison retains booleans, no secret values in delivery.

All20 native libraries pass static16KB headers and match the corresponding APK;64-bit ABI retained.16KB runtime not proven on4096-page POCO. R8 mapping embedded in AAB equals local mapping; resource shrinking is enabled. Final APK/AAB DEX/native payload equality passes.

VERSION_CODE_CONSOLE_UNVERIFIED: code2 retained per owner prompt; check all Play tracks before upload. If already used, rebuild with a supported higher code based on actual Console evidence. Upload certificate is not a claim about Google's distribution certificate. Console association, actual published messages, app-ads.txt crawler, listing/Data Safety/legal readiness and owner release acceptance are external gates. PLAY_UPLOAD_NOT_PERFORMED; READY_TO_PUBLISH_NOT_CLAIMED.
