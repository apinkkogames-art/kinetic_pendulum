# Owner-directed premium loading/result revision

12–13 November2026 · Asia/Jakarta · visual owner UAT PENDING.

During02A the owner explicitly requested a less rigid loading page, professional
premium direction, imagegen artwork animated with Lottie for loading/results,
and correction of black/overlapping text. The scoped motion ADR records this
additional authority; no broader roadmap phase is inferred.

## Delivered design

Original transparent magenta/violet glass kinetic sculpture for loading; a second
orbital waveform sculpture for completed export. Built-in image_gen was used with
no competitor/reference image input. Original alpha PNG masters stay under
`design/source/phase_02a/`. Prompts are in IMAGEGEN_PROMPTS.json; source hashes,
dimensions and derivations in IMAGEGEN_ASSET_REGISTER.json. Both masters have
alpha extrema0/255; runtime512px alpha WebP derivatives total113,394 bytes.
Only deterministic downscale/encoding was performed; original masters are intact.

Imagegen generates bitmap artwork. Actual Lottie motion is separately authored
in build_lottie_assets.py: a4-second looping hover/rotation plus fine orbital
traces for loading, and a2.4-second eased entrance/settle for success. Editable,
self-contained Lottie JSON lives in `design/motion/phase_02a/`; byte-identical
bundled JSON is in Android res/raw. No remote image/font/JSON URL. Native Lottie
Compose6.7.1 parses and draws it, with generated static art while local parsing
loads. Real frame-count export progress remains a separate native data panel.
No decorative animation claims a percentage or delays completion.

Loading and success now have separate artwork, typography, a compact status pill,
clear real-progress/file cards and grouped Play/Open/Share actions. Text is outside
art bounds, explicitly white/secondary lavender/cyan, with intrinsic height and
scrollable content. Filename input has explicit light text/cursor/borders. Duration
labels use compact type to keep120s together at small widths. Buttons use dark
magenta/violet surfaces with white labels and focused brand strokes. Exact#000000
global background remains; no full-page navy/gradient or starfield. The actual
startup loading state reuses the art without introducing an artificial delay.

Shared CTA/content colors were updated under the latest owner instruction. Solid
surface contrast measurements are in PREMIUM_TEXT_CONTRAST.json: primary text on
black20.26:1, secondary9.52:1, cyan15.07:1, white labels on CTA endpoints6.06–6.29:1
and dialog primary6.64:1. This numerical check does not replace full accessibility
or visual owner review. Existing first-party artwork and music/GL/Room remain intact.

## Validation and limits

Read PREMIUM_UI_RESULTS.json for actual final native export, motion-frame change,
screen-record clip,360/393dp × font1.0/1.3 ready/result cases, external chooser/open
and cancellation after this revision. The final Android instrumentation separately
parses both Lottie assets with zero warnings and renders distinct nonempty frames
at two positions. Software Lottie probes are distinguished from actual native
Composer screenshots/video. Earlier WAV/storage tests used the documented earlier
APK and remain attributable to it, not silently relabeled as the revised APK.

All DSP/timeline/storage contracts are unchanged. The revised UI must still export
the same Magenta WAV SHA-256. Native translations for two new strings join the
existing catalogs (42 keys ×8 catalogs); all seven translations remain
UNVERIFIED_TRANSLATION. Owner approves motion character/visual polish; no claim
of full TalkBack, physical frame rate/thermals or native-speaker proofreading.

## Runtime source and license

Only Lottie Compose/core6.7.1 is added; existing AGP/Gradle/Kotlin/Compose/SDK pins
are retained. Original notice bytes are preserved with an appended Lottie entry
and Apache2.0 license. No competitor code/assets, camera, MP4 export, ads, service,
cloud runtime or release signing is added.

Official references checked: [Airbnb release6.7.1](https://github.com/airbnb/lottie-android/releases/tag/v6.7.1),
[Compose local composition loading](https://github.com/airbnb/lottie-android/blob/v6.7.1/lottie-compose/src/main/java/com/airbnb/lottie/compose/rememberLottieComposition.kt)
and [Apache2.0 license](https://github.com/airbnb/lottie-android/blob/v6.7.1/LICENSE).
