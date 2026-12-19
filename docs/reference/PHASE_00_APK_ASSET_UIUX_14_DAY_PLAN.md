# PHASE 00 ADDENDUM — APK Asset & UI/UX Audit + 14-Day Execution Plan

**Project:** Pendulum Music Maker / working name Pendulum Music Studio  
**Audit:** 11 November 2026  
**Status:** DRAFT — AWAITING OWNER APPROVAL; NO PRODUCTION CODE AUTHORIZED  
**Target planning window:** 12–25 November 2026 (14 calendar days, including weekends)

## 1. Source, method, and evidence limits

Sources physically inspected:
- `Kinetic-Melody-Pendulum_1.0.9_apkcube.apks`: ZIP wrapper, `base.apk`, split `arm64_v8a` and density APKs.
- `Pendulum_Design_Pack.zip`: 18 files, including 13 documentation Markdown files in `docs/`.

Method: ZIP/resource file inventory, image metadata and internal inspection of reference images, license text, native library inventory; review against Design Pack SRD, architecture, UI/UX, roadmap and runtime checklist. **No runtime installation, launch, instrumentation, network observation, decompilation of proprietary algorithms, or verification of locked/pro features.** Evidence is STATIC, not runtime parity.

`base.apk` SHA-256: `bd95a82fc94366ddd70769d3523116861ac574627e8767b49be1c445d6468fd9` (matches prior audit).

## 2. Competitor asset inventory — directly confirmed

| Group | Observed evidence | Implication | Reuse policy |
|---|---|---|---|
| Onboarding illustrations | `img_onboarding_1/2/3.webp`, each 1080×1270 | Three introductory art scenes | Use only as reference; generate original art |
| Backgrounds | `img_bg_2.webp` 841×1871, `img_space_bg.webp` 1080×2404 | Dark full-bleed scene backgrounds | Recreate visual identity independently |
| Home cards | `img_home_card_hand_music/mine/songs/templates.webp`, each 512×414 | Four custom illustrated navigational tiles | Do not copy/tracing |
| Brand bitmap | `img_app_logo.webp`, 360×360; launcher icon density variants | Custom app branding and adaptive launcher | New logo entirely |
| Locale flags | 12 country/locale WebPs, 72×72 | Locale picker iconography | Prefer native language labels; optional licensed graphics |
| Typeface resources | 10 TTF: Inter 3, Lexend 6, Roboto numbers 1 | Uses distinct UI type scales | Acquire licensed fonts independently, never redistribute extracted files |
| App UI resource drawable | `bg_home_card`, `bg_param_card`, `bg_template_card`, `bg_dialog_glow`, `ic_param_*`, icons etc. | Reusable control and sheet categories | Compose own UI components/vector icons |
| Instruments | 19 instrument folders with 160 `.ogg` files total | Offline sample-based soundbank implied, exact DSP unverified | Do not copy audio; source separately |
| Hand tracking model | `assets/hand_landmarker.task` 7,819,105 bytes | On-device gesture recognition candidate | Acquire model/library independently with valid license |
| Native ML library | `libmediapipe_tasks_vision_jni.so` 14,389,592 bytes in arm64 split | Large ML footprint | Do not include in MVP without Hand Music |
| Ad-related template folder | `assets/template/metadata.json` references `ecPlayable`, `video904`, etc. | Likely ad SDK resources, NOT a verified music-template catalog | Build original preset data schema |

**Audio license note:** `assets/instruments/LICENSE.txt` identifies recorded instrument sets derived from VSCO-2 CE (described as CC0), while other sets are specifically synthesized for the reference app. That is **not authorization to copy reference APK audio assets**. Build and document an independent license trail for every sound file.

**Stylistic observation:** competitor art is highly saturated neon cosmic purple/blue/pink on near-black, with glowing music trajectories and large illustrations. We should differentiate via original kinetic, editorial and scientific-music styling.

**Important distinction:** Home imagery and onboarding are bitmaps, but the pendulum action appears to be rendered by custom graphical code (static clue `PendulumGLSurfaceView` in original audit). Do not plan to replace the playable canvas with a looping image, GIF or canned animation.

## 3. Proposed original product visual direction

**Working visual direction: _Kinetic Atelier_** — premium music instrument meets generative kinetic art. Near-black navy studio background, thin orbital guide lines, restrained cyan/blue and warm amber highlights, crisp white numerals and one signature motion accent. No purple-space-art clone, no rainbow fan icon copy.

### Visual tokens to approve
- Dark background: `#0A111C`; surface `#142030`; foreground text `#F2F6FB`.
- Accent teal: `#44DDD0`; secondary blue: `#82A7FF`; accent amber for active-note flash: `#FFCD77`.
- Neutral dark cards, high-contrast numeric values; shapes 12/18/24dp; spacing 4/8/12/16/24dp.
- Default font family: open-source Inter acquired from publisher/source, or system sans if size/weight readability wins; separately license any external typeface.
- Accessibility: text sizing, 48dp touch targets, non-color-only selected states, reduced visual motion mode.
- Video framing: portrait-safe preview with a safe content zone suitable for 9:16 export.

**Proposed navigation P1:** Home → Templates → Composer → Fullscreen; Home → Creations → Composer; Composer → Save or Export → Export Result; Settings and Help. Songs and Hand Music are hidden until they actually function.

### P1 UI priorities and states

| Priority | Screen or flow | Mandatory states/design |
|---|---|---|
| P0 | App icon and splash | adaptive icon, dark/light-compatible system splash |
| P0 | Home | initial, returning with creations, empty-recent, preview loading |
| P0 | Composer | idle, playing, paused, dirty, long title, invalid parameter, sheet open |
| P0 | Parameter controls | balls, BPM, delta, root, scale, instrument, animation, color; stepper and text-boundary errors |
| P0 | Templates | grid, category, preview, empty/failed local data |
| P0 | Save and Creations | save/new, rename, duplicate, delete confirm/undo, empty/full list |
| P0 | Export | format/duration/quality, running, cancelled, failed, retry, success, share |
| P1 | Onboarding and first-run language | 3 steps, skip, no ads or mandatory permissions |
| P1 | Settings, help, accessibility | audio settings, language, privacy, FAQ, reduced motion |
| Deferred | Songs/Hand Music/Pro | design specs now; implementation requires separate runtime and acceptance |

**UI implementation rule:** Canvas is an actual renderer; editor controls are reusable Compose components layered outside the rendering time-critical path; preview thumbnails generated procedurally where possible. No unfinished button/teaser in production UI.

## 4. Original asset production checklist

The following is the **desired asset package**, not a claim that the assets already exist:

| ID | Original asset | Suggested output | Delivery / QA |
|---|---|---|---|
| AS-01 | Brand mark/wordmark | Editable SVG + vector adaptation | Must remain distinguishable at 48px |
| AS-02 | Adaptive app icon | foreground/background vectors + Play 512×512 artwork | No similarity to competitor fan/rainbow pendulum |
| AS-03 | Onboarding illustration: `Hear motion` | 1080×1270 WebP + editable source | Legible with headline; device-safe crop |
| AS-04 | Onboarding illustration: `Shape music` | 1080×1270 WebP + editable source | Shows user control, not a fabricated UI screenshot |
| AS-05 | Onboarding illustration: `Share your creation` | 1080×1270 WebP + editable source | Portrait-sharing theme |
| AS-06 | Home hero background | Original SVG/gradient or WebP | Keep text readable; renderer can supply animation |
| AS-07 | Templates entry tile artwork | 1024×640 source, optimized WebP | Original and consistent |
| AS-08 | My Creations entry tile artwork | 1024×640 source, optimized WebP | Original and consistent |
| AS-09 | 6 instrument pictograms | Vector icons | Names readable, states selected/unselected |
| AS-10 | 5 pattern pictograms | Generated preview frames or vectors | Accurate to real renderer style |
| AS-11 | 12 starting template previews | **Generated** from composition metadata | No static images needed per preset when renderer available |
| AS-12 | Empty creations/export states | Two lightweight vector illustrations | No unrelated stock art |
| AS-13 | Help/tutorial diagrams | 3–5 vector explainers | Balls, tempo, delta, save/export |
| AS-14 | Export preview cover | Procedural frame + composed metadata | Must match output as closely as feasible |
| AS-15 | Android icons / app store graphic | Licensed icon set + original 1024×500 store graphic | Store asset can wait until release readiness |

**Stretch / P2 asset package:** Songs tile, Hand Music tile, camera tracking overlays, one/two-hand gesture infographics, recording indicator; any external MediaPipe model and legal notice. These can be specified now, but should not take engineering time away from the 14-day P1 critical path.

### Recommended asset folder contract (future production repo)
```
design/
  source/branding/
  source/illustrations/
  source/screens/
  tokens/
  approvals/
app/src/main/res/
  drawable/              # vector and optimized original WebP
  mipmap-*/              # launcher icons
  values/                # reusable color and string resources
assets/
  instruments/           # independently sourced samples and license manifest
  presets/               # JSON composition data; not image-only demos
```
No files from the third-party APK are to be moved into these production folders.

## 5. Critical requirements still unresolved

1. **Music math:** meaning of BPM and tempo delta `1/X`, note-trigger boundary, balls frequency, pause/resume behavior. Static labels are not enough. Set a versioned behavior spec and golden vectors.
2. **Export:** device H.264/AAC encoder support, EGL offscreen compatibility, frame/audio PTS and no partial MediaStore file. This is the leading technical gate.
3. **UI approval:** actual 360dp/393dp high-fidelity screens and all system states, light-theme policy, identity approval. Text-only wireframes are not sufficient.
4. **Instrument licensing:** six usable original/CC0 sound sets; independent provenance with license metadata.
5. **Pattern definitions:** exact geometry and behavior for five intended P1 styles, not just names; each must be driven by the same timing model.
6. **Hand Music feature definition:** gesture map, one/two hands, chord quality, recording design, permissions, latency. It is P2 and outside the 14-day alpha unless owner trades off core scope explicitly.
7. **Runtime competitor evidence:** screenshots/screenshare or official installed build walkthrough for actual parameters, dialogs, PRO locks, ads and export formats. The provided third-party APK is NOT runtime-verified.
8. **Monetization:** explicit decision on MVP ad-free alpha versus AdMob integration. UMP and real ad QA cannot be smuggled into the last day.
9. **MVP success definition:** never describe the 14-day output as full parity if Hand Music/Songs/19 instruments/15 patterns do not ship.
10. **Android minimum SDK:** proposal min 26 vs competitor min 29 must be chosen after device/codec tests.
11. **Store and discovery:** screenshots and localization are distinct from core functional QA; Google Play production readiness is not demonstrated by a local APK.

## 6. Fourteen-day schedule — aggressive, with explicit quality gates

**Assumptions:** one focused Android developer assisted by Codex; owner reviews UI and APK on the same day; weekends available for design/QA; no server or paid AI backend. This schedule targets an **integrated alpha / tightly scoped MVP candidate**, not guaranteed Play-ready full parity. No coding starts before owner design/requirement approval.

| Day | Date | Focus | Evidence / Gate |
|---|---|---|---|
| 1 | Thu 12 Nov | Finish APK asset inventory; approve brand direction, scope and UI screen map | Asset register; gap/decision register |
| 2 | Fri 13 Nov | Original logo/icon concepts, visual tokens; high-fidelity Home + Composer | 360dp/393dp owner preview |
| 3 | Sat 14 Nov | Complete P1 screen/state designs; original onboarding/home artwork briefs; editor/export flows | UI design pack and state matrix |
| 4 | Sun 15 Nov | Prototype navigation + owner design sign-off; freeze technical requirements | **P0 DESIGN LOCK**; no implementation without explicit approval |
| 5 | Mon 16 Nov | Codex spike: deterministic clock, event tests, basic audio playback | First audible event and timing test |
| 6 | Tue 17 Nov | Real-time renderer linked to clock; frame performance | 8-ball stable playback, observed A/V coherence |
| 7 | Wed 18 Nov | Compose shell and Composer controls; edit/live preview | Native UI follows approved prototype |
| 8 | Thu 19 Nov | Templates and Room/creation persistence; legal soundbank minimum | Save/reopen, data integrity, offline templates |
| 9 | Fri 20 Nov | WAV export, event-consistent audio render | 30s playable WAV from actual composition |
| 10 | Sat 21 Nov | MP4 9:16 hardware export with EGL/MediaCodec test | 30s valid portrait MP4 on owner device |
| 11 | Sun 22 Nov | Export progress/cancel/cleanup/share; encode fallback | Partial file not published; owner export UAT |
| 12 | Mon 23 Nov | Integrate approved asset pack, full screens, accessibility, error states | Navigation/state and visual regression |
| 13 | Tue 24 Nov | Real-device UAT, performance, offline, save/export regression | Evidence per user journey; blocker list |
| 14 | Wed 25 Nov | Fix blocker defects; release/debug packaging and scope disclosure | **ALPHA ACCEPTANCE / NO-GO**; owner signs limitations |

### Non-negotiable exit gates for the 14-day candidate
- Create, hear, change and visually observe a deterministic composition in a real app.
- No blank/fake UI, no dead buttons; all shipped flows complete enough to use.
- Save/reopen configurations without loss; launch and work offline.
- Playable MP4 portrait and WAV from the same composition when relevant encoder/renderer is supported; if MP4 gate fails, it must be **reported as a blocker**, never claimed complete.
- Original artwork and auditable sound licenses; no copied competitor assets.
- Owner device install + test evidence; no crash in acceptance journeys.
- Label build ALPHA/MVP Candidate with exact omissions; do not present as full feature parity or public-store ready.

### Scope staging / contingency rules
- **Hard critical path:** engine → composer → save → WAV → MP4 → UAT, with design approval before code.
- **Expected target but capacity-sensitive:** 6 legal instruments, 5 distinct patterns, 12 presets, extra visual polish; do not silently relax written SRD. Owner must explicitly accept any reduction.
- **Out of two-week alpha:** complete 19-instrument library, all 15 patterns, full Songs library, on-device Hand Music/recording, all languages, Remove Ads billing, advanced AdMob QA, unrestricted device support.
- If MP4 tech spike proves infeasible or unstable by Day 10, stop new features and surface the go/no-go decision, rather than publishing broken output.
- If only weekdays count (10 working days), compress design scope or extend deadline; do not count weekend labor as guaranteed.

## 7. Owner UAT mini-matrix

| Check | PASS definition |
|---|---|
| UAT-DESIGN-01 | Home, Composer, template, export, library, onboarding screens reviewed at 360dp and 393dp |
| UAT-DESIGN-02 | All main action/disabled/empty/error/saving/export states represented and navigable |
| UAT-AUDIO-01 | Press play, hear notes, change BPM/instrument; no obvious glitches |
| UAT-RENDER-01 | Visual ball motion corresponds to music; frame drop/fallback reported |
| UAT-DATA-01 | Save → kill app → reopen → same composition plays |
| UAT-EXPORT-01 | 30s WAV and portrait MP4 can play in an external player; no cumulative drift beyond agreed tolerance |
| UAT-EXPORT-02 | Cancel or fail export does not leave an invalid visible result |
| UAT-OFFLINE-01 | Cold launch, template/edit/play/save/export with airplane mode |
| UAT-ASSET-01 | Source, attribution, license, and originality register pass |
| UAT-QA-01 | Build, tests, lint, screenshots, known limitations and git diff delivered; no push |

## 8. Owner decisions / formal checkpoints

- Decide: `14-day integrated alpha` (recommended) vs `public-ready release` (high risk) vs `full competitor parity` (unrealistic for one person in 14 days).
- Approve identity/dark theme and whether a light mode is a Day-14 hard gate.
- Approve whether 6 instruments and 5 patterns are hard Day-14 criteria or post-alpha; no unilateral scope cuts.
- Approve P1 AdMob placement now vs post-alpha; do not inject ads into audio preview/export.
- Approve min API after feasibility, not from competitor assumptions.
- Approve UI design before instructing Codex to write production code.
- No git push, no automatic commits without owner approval.

**Recommended next action:** complete original visual identity decisions and high-fidelity Home/Composer + end-to-end export-state prototype, then review/lock; only afterward authorize bounded Codex execution.
