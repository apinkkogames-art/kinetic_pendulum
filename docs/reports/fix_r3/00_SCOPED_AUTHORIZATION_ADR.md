# FIX-R3 — camera, compact layouts and ads

20 November 2026, Asia/Jakarta. Owner directly authorizes fixing Hand/Face model
failures, Songs crashes and headers on small screens, Native ads below all three
introduction pages, and a navigation interstitial after three completed Back
transitions with its own90-second cooldown. Export/recording interstitials and
App Open retain their existing triggers; navigation counters/timing must not
change or be reset by those placements. Fullscreen visibility remains mutually
exclusive for safety; this does not create a shared trigger/cooldown.

Deliver debug APK for later owner device UAT. Owner has no USB connection and
authorizes Android emulator testing. Use the installed Android SDK and named
POCO_F5_PRO AVD headlessly, without wiping data, loading/saving snapshots or
changing its persistent config. AVD simulated camera is not physical camera UAT.
No Play upload, new keystore, Firebase, data reset or unrelated phase.

Baseline: package com.akrh.mlb_guide, version2.4.7/code39. Source and prior signed
deliveries are protected by hashes. Add an isolated optimized QA build type to
reproduce R8-only defects with official demo IDs. Do not install production ads
or use production traffic for QA. Preserve saved data, original assets, schemas,
deterministic audio/export and current violet/cyan design.

Interpretation of navigation: count completed in-app Back route transitions,
including toolbar/system back, not closing dialogs, collapsing a player or
canceling/discarding an edit until the route actually changes. Never interrupt
active camera/music/recording/export. Third qualifying transition is an
opportunity subject to consent, ready creative and90s since the last navigation
impression; no queued late ad over the destination.

Introduction Native is now explicitly authorized on all three pages and remains
subject to UMP eligibility. This supersedes older first-entry Native exclusion
for these slots only. Music/onboarding remain usable when consent/ad serving is
unavailable. Existing production App ID and three unit IDs stay unchanged.

Owner debug delivery uses com.akrh.mlb_guide.fixr3qa, testOnly=false, the owner's
App ID for genuine UMP and official demo ad units. It can be installed from a
file alongside production without USB debugging. Release identity/signing/IDs
stay as approved. Navigation and App Open have separate policy journals;
navigation also has its own creative inventory. One fullscreen visibility
mutex remains, without shared cooldowns.

Earlier QA runners stopped while a demo ad was open and triggered the existing
interrupted-ad recovery guard in older QA packages. Those histories were not
cleared or modified to force a pass. The dedicated FIX-R3 QA package provides
a separate installation for the final SDK flow and owner testing.
