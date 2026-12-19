# APP-OPEN-R4 - owner authorization and acceptance

The owner reports FIX-R3 device QA PASS for all features except App Open.
Current scope: fix App Open for each genuinely closed/reopened app entry,
after the existing Lottie has been visible for four seconds. Home/minimize,
permission return, ad dismissal and configuration recreation must not create
another entry. Preserve the accepted camera/music/layout/Back/export behavior.

This explicitly supersedes the older process-only, immediate-show/max-four-
second App Open contract. A fresh MainActivity after a finished/removed task
is a new entry even when Android keeps the process alive. Back from Home
finishes/removes this app's task; Home/Recents backgrounding retains it.
First installation/onboarding remains excluded from App Open. Current UMP,
fullscreen mutex and creative freshness remain mandatory. No network or
fill guarantee: at four seconds use a valid ready creative, otherwise continue
to content, keeping a late creative only for a later genuine entry.

Keep a bounded App Open cache on safe passive surfaces, independently of
navigation/output caches and clocks. No App Open fifteen-second repeat gap
between distinct four-second entry windows. Never display a late ad over Home.
Production app ID/three unit IDs, signing, version39, Room/data/assets remain.
Deliver an updated manually installable debug APK in the same FIX-R3 QA
package (preserving owner QA data), plus a lean DELTA/report/UAT. An isolated
optimized test package is allowed for R8/lifecycle checks, without resetting
any existing installation. No upload or production-ad QA traffic.

Owner scope extension: reproduce/fix Songs crashing on Android11/API30 and
missing Hand tracking/music on older hardware. Preview is visible but hand
lines are absent. Preserve all accepted features. Deliver QA APK plus signed
R8 release AAB with a higher version (local floor39 -> code40/version2.4.8).
Production identity/certificate stay Mythic's. Validate the actual APK derived
from final AAB too. No uninstall/clear-data/Play upload. Do not claim old
physical hardware passed based on x86 emulator results.
