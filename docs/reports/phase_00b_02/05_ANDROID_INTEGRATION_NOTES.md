# Android integration notes — proposal only / OWNER_REVIEW

No Kotlin, Compose, Gradle, Android resource or APK is produced in this phase. These are future implementation constraints, not measured Android behavior. Existing engine/SDK decisions remain unresolved.

Use editable filtered SVG as the authoring master; use WebP for glow bitmaps. Do not assume VectorDrawable supports SVG filters. Decode to the displayed density/size and bound image lifetime; no runtime source-SVG parsing or full-screen dynamic blur in Compose. Common UI graphics stay native vectors/primitives; pendulum trajectories stay in the future OpenGL renderer driven by the audio clock.

## Proposed budgets and fallbacks

| Layer | Proposed runtime use | Decoded RGBA memory / gate |
|---|---|---|
| Home atmosphere | Prefer 720×933 static overlay clipped to hero illustration region; no shell/nav tint | 2,687,040 bytes = 2.56 MiB; full 1080 reference 5.77 MiB is not the default |
| Onboarding atmosphere | One shared 720×1067 overlay, lazily loaded for current page only | 3,072,960 bytes = 2.93 MiB; full 1080 reference 6.59 MiB is not default |
| Home focal/card art | Prefer 512×320 derivative when adequate; each 655,360 bytes | Keep initial focal+card assets within a proposed 6 MiB bitmap allocation budget, excluding baseline icon/cache/runtime overhead |
| Onboarding illustration | 720×847 = 2,439,360 bytes, one current page; evict off-screen stories | Current illustration + overlay 5.26 MiB; proposed <=6 MiB bitmap allocation budget, excluding native runtime overhead |
| Low-memory / glow off | Replace overlay with one static radial/linear gradient or disable atmosphere entirely; retain principal art | No extra atmosphere bitmap; no repeated blur passes |
| Composer | No atmosphere bitmap, including side edges; center/underlay #000000 | Any side-light proposal requires real renderer frame-time/thermal/audio-sync evidence in a separately authorized gate |

Encoded bytes do not equal resident memory. Registers use width×height×4, not a measured Android heap/texture allocation. GPU copies, premultiplication, row stride, decoder buffers, density scaling and cache policy can raise use. Never retain all 1080 masters/three onboarding pages concurrently. Lossless variants are supplied to preserve subtle alpha ramps; future lossy trials need perceptual re-review. Reference PNGs are QA only.

Home uses opaque original Templates art on black with localized card art for Creations. Transparent Create art accompanies the existing CTA, never another navigation card. The screen root/nav/status/system-bar underlay is #000000. Overlays stay below separate native text/controls and within selected visual regions. Don't replace entire screen background with the atmosphere WebP.

The preserved original Hear Motion WebP is opaque and can cover a behind-image overlay. The review uses the explicitly separate transparent cinematic candidate. If owner declines it, keep the opaque original and composite only where appropriate; don't silently apply browser blend modes or mutate the master. No blend mode is required for the supplied alpha candidates.

No decorative background motion. Reduce Motion keeps illustrations static; Glow off removes atmospheric overlays while preserving required content. Future TalkBack should ignore decorative layers and label actual UI controls. Black CTA text is the current preview candidate for contrast; reproduce and measure native gradients/font weights before adopting.

Planning only: resource-backed text for en, de-DE, fr-FR, es-ES, ja-JP, ko-KR, pt-BR, zh-Hant, flexible wrapping/heights and installed Android font fallback. No language strings are embedded in images, no fonts acquired, no translated resources delivered. Actual locale/glyph/IME/number formatting/system font scaling/insets/TalkBack and screen recreation remain NOT RUN.

Future benchmark gate: target-size decode/cold load and memory accounting, GPU overdraw/frame time in actual Compose screens, thermal behavior, repeated page transitions, real safe-area/cutout/font-scale tests, plus existing audio/GL synchronization gates. No performance PASS from static PNGs.
