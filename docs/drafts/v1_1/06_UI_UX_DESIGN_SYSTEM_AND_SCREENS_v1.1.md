# 06 — UI/UX Design System & Screen Specification v1.1

**Status: DRAFT_OWNER_REVIEW; screen details are NOT APPROVED / NOT LOCKED.** Kinetic Music: Pendulum, revision 12 November 2026 (Asia/Jakarta). Selected owner direction is true black / Hyper Magenta; full layouts, typefaces and all states require review. Native Kotlin/Compose; browser composites are illustration-placement simulations only.

## Product design principles
1. **Music first:** preview has immediate sound, no early paywall or ad.
2. **Visual canvas central:** large, uninterrupted animation surface; editor tools secondary.
3. **Progressive disclosure:** Simple tab first, Advanced settings when desired; one tap back to preview.
4. **Creator-focused:** presets & 9:16 output reachable without searching multiple menus.
5. **Accessible control:** color is never sole indicator; value + label, 48dp targets, reduce motion.
6. **Professional states:** no placeholder developer warnings, no buttons to unfinished features in release.
7. **Safe composition:** unsaved changes handled; UI state survives process death and low-memory.

## Proposed brand / visual tokens
Selected title **Kinetic Music: Pendulum**. Original design; final symbol and screen layouts await owner review. Global screen/status/navigation/empty-space background is exactly #000000. Gradients and bloom are local to art and selected CTA; no starfield or full-page navy wash.

| Token | Proposed value | Usage |
|---|---|---|
| Background dark | `#000000` | all application shell / status / navigation / empty areas |
| Surface dark | `#151329` | local panels/cards |
| Elevated surface | `#201839` | local modal/sheet |
| Text primary | `#FCFAFF` | main body |
| Text secondary | `#ADABD1` | guidance |
| Neon magenta | `#FF2BB5` | primary art / selected CTA |
| Neon cyan | `#19F1FF` | complementary luminous accent |
| Neon violet | `#8854FF` | local depth / gradient bridge |
| Success | `#4DD6A6` | completed work |
| Warning / event gold | `#FFCF58` | sparing warning / transient note flash |
| Error | `#FF647E` | export fail |
| Canvas | `#000000` underlay; local focused glow | large animation, no wallpaper |
| Radius | 12 / 20 / 28 dp | inputs / cards / sheets |
| Spacing | 4, 8, 12, 16, 24, 32dp | consistent grid |
| Typography | Material 3 type roles, system sans; legible numeric tabular style | localization ready |
| Dynamic Color | excluded from alpha proposal unless separately approved | must not override selected owner identity |

Motion: subtle transitions ≤200–300ms, no ambient constant animation outside preview unless user chooses; obey Reduce Motion. Visual palette options should include subdued contrast to reduce eye strain. Colorblind-friendly pattern and labels.

## Screen list, UI description, navigation, states
| Screen ID | Name | Required P1 elements | States | Entry / exit |
|---|---|---|---|---|
| UX-00 | Splash | app mark, fast bootstrap, not blocking on ads | init / recovery | launch → language/onboarding/home |
| UX-01 | Language | Follow system, available reviewed language names in native script, selected indicator, Continue/Skip if optional; English fallback | loaded / applying / preserved dirty state / failure recovery | 1st run / settings / system sync |
| UX-02 | Onboarding | 3 concise pages, Skip/Get started; animated demo is optional but offline | ready | → Home |
| UX-03 | Home | live mini preview, **Create** hero CTA, Template, My Creations, Settings; Songs/Hand Music only when ready | loading / ready / offline | → editor/library |
| UX-04 | Template Library | categories, thumbnails, preview, Use this, no forced ads | loading/empty/ready | → Editor |
| UX-05 | Composer Editor | large canvas top, Play/Pause, Save, Export, controls bottom segmented Simple/Advanced | ready/playing/dirty/error | → player/saved/export |
| UX-06 | Fullscreen Player | canvas full, minimal transport bar, exit overlay | ready/playing/paused | from editor/library |
| UX-07 | Saved Creations | grid/list thumbnail, Open, Duplicate, Rename, Export, Delete | empty/loading/ready | → edit/player |
| UX-08 | Save Dialog | name, action, version conflict note | idle/validation/saving | → Editor/Success |
| UX-09 | Export Sheet | audio/video, duration, aspect, quality with device fallback, estimated size | idle/validating | → progress |
| UX-10 | Export Progress | stage indicator, %, Cancel, safe minimize notes | preparing/rendering/encoding/publishing/fail | → Export Result |
| UX-11 | Export Result | verified thumbnail/file info, Play, Share, Done | success/fail | → composer/library |
| UX-12 | Settings | audio, quality, language summary and picker, Follow system, privacy options, About/Help, legal | ready / language applying / restored after recreation | → home / UX-01; system locale reflected |
| UX-13 | Tutorial/Help | parameter explanations, gesture of +/- , playable examples | ready | → editor |
| UX-14 | Songs catalog P2 | category original demos, preview, song view | ready/empty | → song player |
| UX-15 | Hand Music hub P2 | privacy cue, templates, play free, camera optional | no-permission/ready | → hand tracker |
| UX-16 | Camera Music P2 | camera view with chord overlays, tracking status, record, quit | permission/warmup/tracking/recording/error | → hand result |
| UX-17 | Hand recording result P2 | preview, save, share and retry | saving/success/error | → Creations |
| UX-18 | Pro/Remove Ads P2 | only after owner approval, correct pricing/restore | loading/error/success | settings or natural entry |

## Required high-fidelity screen arrangements (text wireframes for prototype)
### Home / UX-03 (portrait 360–440dp width)
```text
┌────────────────────────────────────┐
│ [mark] Kinetic Music      [gear]  │
│        PENDULUM                    │
│                                    │
│  Animated hero sample (not ad)     │
│        ● ╲ / ● ╲ / ●              │
│     Hear music from motion         │
│                                    │
│  [ + Create your melody ]          │
│                                    │
│  Explore templates      [See all]  │
│   [Classic] [Relax] [Shape]  →     │
│                                    │
│  Your creations         [See all]  │
│     [thumb]  [thumb]  [thumb]      │
│                                    │
│  Home  Templates  Creations        │
└────────────────────────────────────┘
```
### Composer / UX-05 (editor with max canvas area)
```text
┌────────────────────────────────────┐
│ [←] Untitled 01       [Save][Export]│
│                                    │
│                                    │
│      EXPANSIVE LIVE CANVAS        │
│      glowing moving ball paths    │
│                                    │
│               [▶] [fullscreen]    │
│ ┌────────────────────────────────┐ │
│ │ Simple   Advanced    Visual    │ │
│ │ Balls: 12     [−] [slider] [+] │ │
│ │ Tempo: 90 BPM [−] [slider] [+] │ │
│ │ Instrument   Piano    [▾]      │ │
│ │ Scale        Major    [▾]      │ │
│ └────────────────────────────────┘ │
└────────────────────────────────────┘
```
### Export / UX-09/10
```text
┌────────────────────────────────────┐
│ Export Creation                    │
│   [ Video ]    [ Audio ]           │
│ Ratio [9:16] [1:1 P2] [16:9 P2]  │
│ Duration  [10 s] [30 s] [60 s]     │
│ Quality   [Best available ▾]      │
│                                    │
│ [ Export MP4 ]                     │
│   Rendering 62%  ·  Cancel        │
└────────────────────────────────────┘
```

## Detailed interaction rules
- Editor **canvas is never hidden by a persistent full-width bottom ad**; controls expand in 2-level sheet. Gesture touch targets on sheet; scrolling a long list doesn't shrink canvas below safe minimum.
- Changing slider while playing updates tempo musically at a safe boundary (e.g. next note event, TBD P0), not abrupt unreliable mixed states. Display precise numeric value.
- Save vs export are distinct: saved preset is editable metadata; exported video immutable asset.
- When leaving dirty editor: Save / Discard / Keep Editing. App back should not silently lose state.
- Playing full screen hides Chrome/navigation as allowed, tap to show overlay, no ad displayed during music.
- Export error screen states include Storage Full, Encoder Failed, Permission/MediaStore, Cancelled, Unsupported Profile with Retry/Fallback options.
- Deleted creation: confirm and/or undo snackbar; avoid destructive action by accidental swipe.
- Hand Music P2: explicit camera entry; show live indicator; Stop always closes camera; no hidden capture. Permission denial exposes 'Learn more' & Retry.
- Settings does not include multiple overlapping monetization nags; privacy preferences discoverable.

## Light/Dark theme decision
True-black #000000 / Hyper Magenta is the selected owner direction. Alpha is proposed dark-only; light theme needs separate authorization and comps. Screen details still require walkthrough and UAT; selected colors do not approve every layout.

## UI Prototype acceptance before coding
- Owner reviews high-fidelity screens for UX-00..13, light/dark decision, typography and one-handed reachability.
- Need full screen/state matrix, not only Home screenshots; use distinct comps for permission, offline, exporter failure, empty library, saving and playing.
- Navigation flows clickable in *subsequent* HTML/Compose prototype if requested; **this pack is Markdown-only**.
- No exact text/icon/image assets from competitor. Every icon from licensed source or own shape drawing.
- UAT on device width 360dp, typical 393dp, foldable/tablet later; consider touch with safe insets/edge-to-edge.

## Mock screenshots for owner approval (not included)
The separate project should design actual source-own visuals first. Proposed sequence: Home dark, Composer dark idle/playing, Advanced parameter sheet, Template library, Save/Export sheets, Export success, Creations empty/filled, Settings, Hand Music UX after P1 signoff.


## Global language UX contract — DRAFT_OWNER_REVIEW

The proposed P1 roster and statuses are owned by [LOCALIZATION_GLOBAL_MARKETS_SPEC.md](LOCALIZATION_GLOBAL_MARKETS_SPEC.md). It supersedes English-only/P2-only locale assumptions in older R4 prose without changing immutable references. All 19 original screen IDs above are preserved. P2 routes remain unavailable in P1 until functional; Home keeps a separate Create CTA plus available Templates / My Creations / Settings. No fourth art sample is created here.

UX-01: Follow system is the initial choice; resolve only ready/advertised languages, else complete English fallback. Target native-script names (not translated UI resources): English; Deutsch; Français; Español; 日本語; 한국어; Português (Brasil); 繁體中文（台灣／香港）. Review names and regional expectations with native speakers. Do not use flags as language identifiers. Target languages without passed reviews are excluded from the released picker and system list. A scrollable list, wrapping rows, selected semantics and >=48dp targets must remain usable at 360/393dp and text 1.3x. List order and wording await owner review.

UX-12: display active app language and whether it follows system; reopen UX-01 without losing settings scroll/focus. Android 13+ system selection and picker share a single locale authority; pre-13 integration must be selected after the actual activity superclass is known. Return from system settings refreshes the summary without stale custom persistence. Do not mutate music pitch, seed, tempo, user-created names or canonical preset identifiers on language change.

Safe switching: snapshot unsaved editor fields/config, dirty flag, route, selected tabs, scroll and playback intent before recreation. In-app changes while playing offer a deliberate safe pause boundary; export uses an immutable snapshot and is never restarted by locale changes. System-triggered recreation cannot be gated by a dialog, so restoration must work independently. Preserve pending save/export status through lifecycle recreation; save/discard prompts use the current locale. Process-death restore and crash recovery need future native tests, not browser simulation.

Layout/glyph gate: test every primary UX-00..13 flow, errors, dialogs, accessibility semantics and keyboard at 360/393dp and text 1.0x/1.3x. Japanese kana/kanji, Hangul, Traditional Han, Latin accents and combining marks must render without tofu, clipped ascent/descent or unexpected line-height. Use installed Android font fallback first; no unlicensed bundled fonts. Candidate families only: system sans or separately license-verified Noto Sans variants. Do not download fonts here. Multiline labels and increased row height take priority over ellipsis on critical actions. Avoid fixed heights that clip long German or non-Latin strings.

No translatable copy in SVG/WebP/Lottie; titles and controls are native text outside illustrations. Resource-backed plurals, complete messages with positional arguments, locale-aware numbers/date/time and TalkBack descriptions share translation QA. User-created names remain unchanged; invariant serialized numeric values never depend on locale decimal separators. RTL Arabic is future P2 candidate work: start/end placement, bidi user content, mirrored directional icons and unchanged music/time-axis semantics need a separately reviewed design.

25 November 2026 alpha gate: English-ready subset first, additional languages only after human proofreading and clipping/formatting UAT. Current full-resource status for all eight targets is MISSING. Browser 360/393dp contact sheet and 1.3x English simulations are design evidence only; no translation accuracy, Android glyph coverage, native UI or device UAT PASS is claimed.


## Phase 00B-02 localized atmosphere proposal ? OWNER_REVIEW

Append-only visual proposal; all earlier screen/requirement IDs and locale contracts remain unchanged. See [ADR 00B-02](ADR_00B_02_LOCALIZED_PLASMA_ATMOSPHERE.md). The latest owner feedback requests localized static plasma/refraction light in Home hero and onboarding illustration regions. These alpha overlays sit over #000000; no global wallpaper, colored system/nav shell or ambient animation is proposed. Text remains separate and outside the strongest glow. A black/off fallback retains the principal pendulum artwork.

Home keeps the existing Create CTA and exactly two P1 cards (Templates / My Creations), plus Settings; Create artwork is not another navigation card. Templates source is unchanged. Onboarding Shape Sound and Share Creation join the preserved Hear Motion story; a separate transparent Hear Motion variant is a proposal, never a silent replacement. Templates/Creations use card-local artwork. Composer receives no atmosphere overlay, including side edges, until a separate renderer/performance gate.

360/393dp and 1.0x/1.3x English static simulations are supplied for review. Black CTA labels improve contrast over the unchanged magenta/violet gradient. Browser evidence cannot approve native insets, glyphs, TalkBack, audio timing, renderer or device performance. Owner visual acceptance is PENDING. No Kotlin/Compose implementation, translated strings or next-phase authorization is included.
