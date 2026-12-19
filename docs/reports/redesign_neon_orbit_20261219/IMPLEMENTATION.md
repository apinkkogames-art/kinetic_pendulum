# Neon Orbit visual refresh · 2026-12-19

## Authorization and scope

The owner requested a black, green-gradient identity mixed with a compatible second color, a changed Hand/Face video watermark, and image-generated assets. The owner then clarified that the **logo must have a different shape**, while the remaining visual work was acceptable. This document records that scoped change after the earlier redesign/localization commits; historical reports remain historical evidence.

## Implemented

- New original **open circular orbit** symbol with a diagonal pendulum arm, bob and two motion strokes. Its silhouette is distinct from the prior triangular stand. Generated from a new image prompt, then a refinement prompt; prepared for Home, onboarding, the Android adaptive launcher and its monochrome themed-icon variant. The generated masters are retained outside the shipping source tree; the optimized PNG resources are first-party assets.
- Image-generated Home background and hero artwork use green, mint and cyan on near-black while preserving the existing content layout. Existing art outside those surfaces gets a consistent tint through the shared UI filter.
- Shared Compose shell uses true black, dark green surfaces and mint/cyan actions. Existing OpenGL palettes and persisted compositions remain selectable and unchanged.
- The shared encoded-video `ExportSignature` now uses mint/cyan and the current title, affecting Composer, Hand and Face exports through their existing call sites. Its placement, geometry, codec and camera behavior are unchanged.
- Updated watermark color assertions and the stale title assertion in instrumentation source. No data schema or permissions changed in this scoped update.

## Verification and limits

- Source/reference inspection, resource presence, PNG/WebP decoding and dimension checks, XML parsing, `git diff --check`, archive CRC and per-file SHA-256 integrity: performed in the handover script.
- This execution environment has no Android SDK or Gradle distribution. Native Gradle compile, emulator instrumentation and physical-phone camera recording were **not run here**. The owner's earlier Windows build success predates this visual change and cannot validate the new assets.
- Visual previews of the generated mark were inspected at full size and a simulated 28-pixel width. Owner review on actual launcher masks, 360/393dp devices and light/dark camera footage remains **PENDING**.
- The new application ID `aulorganization.pendulum.music` is a separate Android installation. Demo AdMob IDs remain demo-only. These were established in the earlier redesign and are unchanged here.

## Delivery

The changed-file manifest, lean DELTA ZIP and Indonesian owner checklist are in `handover/redesign_neon_orbit_20261219/`. No APK was produced in this environment. Owner gate: **PARTIAL · UAT PENDING** until Windows build and device review.
