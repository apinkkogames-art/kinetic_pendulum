# 06 — UI/UX Design System & Screen Specification v1.0

**Status: DESIGN PROPOSAL, NOT APPROVED.** Requirement: native premium, not a pixel copy of Kinetic Melody. Final appearance (light/dark, tokens, flow) requires owner review. No generated visual mocks have been approved yet.

## Product design principles
1. **Music first:** preview has immediate sound, no early paywall or ad.
2. **Visual canvas central:** large, uninterrupted animation surface; editor tools secondary.
3. **Progressive disclosure:** Simple tab first, Advanced settings when desired; one tap back to preview.
4. **Creator-focused:** presets & 9:16 output reachable without searching multiple menus.
5. **Accessible control:** color is never sole indicator; value + label, 48dp targets, reduce motion.
6. **Professional states:** no placeholder developer warnings, no buttons to unfinished features in release.
7. **Safe composition:** unsaved changes handled; UI state survives process death and low-memory.

## Proposed brand / visual tokens
Working name **Pendulum Music Studio**; naming not locked. Design original, not copy of competitor glow palette or screenshots.

| Token | Proposed value | Usage |
|---|---|---|
| Background dark | `#0B101B` | main screens |
| Surface dark | `#141D2D` | panels/cards |
| Elevated surface | `#1E2B3D` | modal/sheet |
| Text primary | `#F3F6FF` | main body |
| Text secondary | `#A7B5C8` | guidance |
| Accent aqua | `#39DAD4` | primary action |
| Accent indigo | `#8585FA` | secondary / selected |
| Success | `#4DD6A6` | completed work |
| Warning | `#F5C56C` | unsaved / low storage |
| Error | `#FF777E` | export fail |
| Canvas | near-black gradient custom | large animation |
| Radius | 12 / 20 / 28 dp | inputs / cards / sheets |
| Spacing | 4, 8, 12, 16, 24, 32dp | consistent grid |
| Typography | Material 3 type roles, system sans; legible numeric tabular style | localization ready |
| Dynamic Color | optional alternative, not allowed to degrade canvas contrast | owner review |

Motion: subtle transitions ≤200–300ms, no ambient constant animation outside preview unless user chooses; obey Reduce Motion. Visual palette options should include subdued contrast to reduce eye strain. Colorblind-friendly pattern and labels.

## Screen list, UI description, navigation, states
| Screen ID | Name | Required P1 elements | States | Entry / exit |
|---|---|---|---|---|
| UX-00 | Splash | app mark, fast bootstrap, not blocking on ads | init / recovery | launch → language/onboarding/home |
| UX-01 | Language | languages, selected indicator, Continue/Skip if optional | loaded | 1st run / settings |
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
| UX-12 | Settings | audio, quality, language, privacy options, About/Help, legal | ready | → home |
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
│ [mark] Pendulum Studio     [gear]  │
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
Dark theme first is a design proposal. If owner requires Light and Dark parity, create separate approved comps and QA both. Background of live canvas can remain dark in Light mode for artistic consistency while surrounding UI changes. No claim all states designed before walkthrough.

## UI Prototype acceptance before coding
- Owner reviews high-fidelity screens for UX-00..13, light/dark decision, typography and one-handed reachability.
- Need full screen/state matrix, not only Home screenshots; use distinct comps for permission, offline, exporter failure, empty library, saving and playing.
- Navigation flows clickable in *subsequent* HTML/Compose prototype if requested; **this pack is Markdown-only**.
- No exact text/icon/image assets from competitor. Every icon from licensed source or own shape drawing.
- UAT on device width 360dp, typical 393dp, foldable/tablet later; consider touch with safe insets/edge-to-edge.

## Mock screenshots for owner approval (not included)
The separate project should design actual source-own visuals first. Proposed sequence: Home dark, Composer dark idle/playing, Advanced parameter sheet, Template library, Save/Export sheets, Export success, Creations empty/filled, Settings, Hand Music UX after P1 signoff.
