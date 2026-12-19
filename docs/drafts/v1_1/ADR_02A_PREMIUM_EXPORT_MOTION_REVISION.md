# ADR 02A — owner-directed premium loading/result revision

12 November 2026 · Asia/Jakarta · latest owner steering within the active02A task.

Owner now explicitly requests a more professional/premium loading page and export
result, original imagegen assets animated with Lottie, and correction of text that
collides or becomes black on a black background. This authorizes bounded loading/
result art/motion and UI contrast refinements in02A; it does not authorize the rest
of the Lottie backlog, new musical modes, MP4, camera, ads, release or next phase.

Use built-in imagegen to make two original transparent illustrations; preserve
masters/prompts/provenance, prepare small alpha WebP derivatives, author actual
Lottie JSON with bounded layer transforms and draw it with native Lottie Compose.
Imagegen creates raster art; authored Lottie keyframes supply animation. Never
claim the image model emitted native animated JSON. All assets are bundled/offline.

Add only com.airbnb.android:lottie-compose:6.7.1 (Apache2.0), verified against
official Airbnb releases/source. Existing AGP/Gradle/Kotlin/Compose/SDK versions,
application ID/debug identity, DSP, storage/Room and export profile remain pinned.
No remote Lottie URL, generated animation timer as progress, or new background
service. Real frame-count progress remains independent of decorative motion.

Keep exact#000000 root, white primary copy and controlled magenta/cyan/violet
local art/CTA. Native text stays outside the bitmap/Lottie art. Refine hierarchy,
responsive spacing, duration chips and the file-result action area; verify
360/393dp at1.0/1.3 font scale again. Correct shared CTA/content contrast where
required by the owner's latest explicit instruction; no old artwork is overwritten.

Earlier engineering/media tests remain valid for unchanged DSP/storage sources,
but their APK/UI fingerprints are historical candidates. Build/install the revised
APK, demonstrate actual Lottie motion/real export/open/share/cancel, repeat targeted
layout checks and deliver updated reports/APK/DELTA. Owner visual UAT stays pending.

Native inspection of the animated candidate revealed static text disappearing on
later emulator frames, despite explicit light colors. Use an opaque black dialog
window with no dim underlay and detach the covered GL SurfaceView while export is
visible. On dismissal a fresh GL surface reads the same AudioEngine position;
neither music transport nor composition is reset. Renderer source stays unchanged.
Verify static header/copy pixels on later animation frames, not semantics alone.
