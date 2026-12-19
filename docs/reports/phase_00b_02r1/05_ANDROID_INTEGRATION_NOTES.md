# Later Compose integration — proposal only

No Android source or resources are created here. These notes define intended placement for a separately authorized implementation phase. Native fidelity and performance remain untested.

Use the WebP as a decorative alpha layer over a literal #000000 root, beneath the separate foreground illustration and UI. Normal alpha compositing is sufficient. Keep system/status/navigation surfaces black. Do not use the image as a full-screen wallpaper. SVG filters are authoring operations; do not assume they are supported by VectorDrawable. Future native pendulum motion still comes from the audio-clock-driven renderer, never this bitmap.

| Scene | Asset composition | Intended placement |
|---|---|---|
| Home | Asymmetric magenta current with cyan upper crest | Review aligns 1440×1800 overlay to screen width, top 70 CSS px; luminous region is approximately y=150–350 at 393px width. Clip within hero/CTA visual region in native layout; adapt to measured insets, not hardcoded physical pixels |
| Hear Motion | Open sweeping ribbon | Fit inside onboarding illustration region, centered behind the transparent Hear Motion cinematic candidate |
| Shape Sound | Opposing sculpted folds | Fit inside visual region, behind spiral and parameter illustration |
| Share Creation | Ascending current | Fit inside visual region, around existing portrait frame and outward arrow |

Foreground assets remain the existing phase 00B-02 candidates. The original opaque Hear Motion asset can hide a background: use the separately reviewed transparent cinematic candidate only after owner adoption. Do not silently change that original or introduce a blend mode.

All full exports are 1440×1800; 720 exports are 720×900. Home also supplies 512×640. Approximate RGBA pixel storage: full **9.89 MiB**, 720 **2.47 MiB**, 512 **1.25 MiB**, before decoder buffers, density handling, row stride, cache and GPU copies. These are arithmetic estimates, not measured Android allocations. Prefer 720 or target-density downsampling; do not retain three full onboarding backgrounds. Existing 720×847 foreground plus one 720×900 atmosphere is about **4.80 MiB** of RGBA pixels, excluding all other runtime memory.

Glow OFF removes atmosphere only. Low-memory fallback is no atmosphere or a small static gradient limited to the visual region; preserve the focal art and copy. All images are static, with no decorative animation requirement. No on-the-fly large blur or repeated SVG filter evaluation is needed. Composer receives no atmosphere.

Use separate resource-backed labels with flexible text blocks. Assets contain no rendered text; English browser copy is a review convenience, not a translated catalog. Android resource externalization, locale glyphs, TalkBack exclusion of decorative images, user font scale, touch targets and contrast must be tested in the native phase. No font acquisition or locale roster change occurs here.

Future acceptance must measure decode latency, memory, GPU overdraw, actual density/insets, 360/393dp at 1.0/1.3 font scale, page transitions, gradient banding on devices and low-glow fallback. Do not infer native performance or audio synchronization from these static captures.
