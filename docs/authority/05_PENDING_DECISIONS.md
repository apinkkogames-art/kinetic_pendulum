# Pending Decisions & Known Document Conflicts

## Requires owner decision before full Android implementation
- `APP-01` Application ID / namespace (must be original and unique; do not assume competitor package).
- `TECH-01` minSdk and targetSdk; final toolchain/dependency versions from official release docs at implementation time.
- `ENG-01` Exact BPM/delta/crossing-event musical semantics and visual timebase; prototype behavior is NOT a proven competitor spec.
- `ENG-02` AudioTrack vs Oboe/AAudio after benchmark; license/provenance for sample instruments.
- `RENDER-01` OpenGL ES constraints, postprocess bloom tiers and low-end fallback after benchmark.
- `EXPORT-01` WAV/MP4 encoder/fallbacks, valid codecs and progress/cancel process-lifecycle rules.
- `UX-01` Bottom navigation visibility in native Composer on 360dp/393dp; maximize canvas.
- `UX-02` Full screen state matrix, typography family/license, icon style and detailed UAT approval.
- `SCOPE-01` MVP subset vs P2 Hand Music/Songs/19 instruments; target 25 Nov alpha excludes full parity.
- `ADS-01` Exact AdMob integration date vs release gate and UMP, avoiding editor ads.
- `GIT-01` First checkpoint/commit only upon owner request.

## Existing documentation conflicts to register, not silently fix
- Legacy Design Pack v1 refers to **Pendulum Music Studio** and R4 System Design older prose refers to **Aureloop**; owner title **Kinetic Music: Pendulum** overrides both.
- Some original v1 UI tokens/HTML inherited styles are teal/navy vs **approved #000000 + Hyper Magenta**. Use computed R4 visual behavior as design reference, not stale CSS selectors.
- Old R4 document status says some branding decisions are open; owner has already chosen app title/color direction, but **has not approved final logo/artwork or all screen layouts**.
- Proposed Android minSdk varies between original references (26 vs 29); no decision is made in docs phase.
- List of 4 Home cards vs optional separate Create hero artwork may imply 5 graphic files; do not add extra navigation card without owner sign-off.
- HTML contains WebAudio/export/camera demo behavior that is not native test evidence.

Codex Phase 00C-00 should expand this into a **source-line-linked conflict register** and a proposed document crosswalk, without promoting draft requirements to approved baseline.
