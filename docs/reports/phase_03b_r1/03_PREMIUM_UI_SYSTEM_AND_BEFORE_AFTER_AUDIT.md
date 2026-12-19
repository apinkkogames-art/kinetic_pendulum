# Final native visual system — Hyper Magenta / RGB Cyberfunk

13 November 2026 · Final owner direction, visual UAT pending.

Home uses a dedicated original full-viewport atmosphere, not only hero artwork.
The owner explicitly likes this background and asks for the UI gradient family
to match. Cards/panels/buttons therefore share related plum→violet tones rather
than unrelated grey blocks. The warm exploration is rolled back; the latest
scoped ADRs preserve that decision and the Home-only atmosphere exception.

| Role | Final values |
|---|---|
| Foundation / GL / system bars | #000000 |
| Home atmosphere | Original magenta/violet kinetic edge artwork, sparse cyan, calm dark center |
| Card gradient | #211026 → #100B1E |
| Control gradient | #2D1234 → #171025 |
| Selected gradient | #4C1748 → #271B4F |
| Primary button gradient | #C21597 → #713ED6, white labels |
| Main / secondary text | #FCFAFF / #BCAAD0 |
| Functional accent | #FF2BB5 |
| Borders | restrained magenta40% → violet25% |
| Error | #FF8097 with explicit text |

System Android sans,26/20/18sp headline/title roles,13–14sp body,12sp button
labels and smaller noncritical metadata respect system scaling. Home headline is
27sp. Compact visible plates 32–36dp sit inside 48dp touch regions; icon strokes
are1.75 units in a24-unit viewport. Radii8/10/12/28, spacing4/6/8/10/12/16/22/24dp.
Brushes are shared stable values, with no full-card blur or animated wallpaper.
Outlined actions have subtle pressed scale; selection/disabled/native semantics
remain. Save busy/progress, export/cancel/retry and errors reflect actual state.

Role-specific layout remains: focused original Home sculpture; concise Song cards
with real geometry preview and actual preview/favorite/open; saved thumbnail/date/
actions; real motion Templates; grouped Settings; compact Composer transport and
live sliders; editor roll/ruler/contextual Note/Phrase/Section controls. Dialogs and
selectors share the same surface family. Paired future camera cards use equal
height and title rhythm and are non-interactive, explicitly Planned.

## Actual native comparison

BEFORE_UI_AUDIT.md records initial problems/severity. evidence/before_* and after_*
are actual screencap plus uiautomator XML at matched480dp default viewport. The
contact sheet only resizes/labels those frames. It is not a generated UI mockup.

| Screen | Matched evidence stem | Resulting change |
|---|---|---|
| Home | home | Full-screen atmosphere, coherent gradients, compact toolkit, Planned camera previews |
| Songs | songs | Search/chips/action family, quieter metadata and compact cards |
| Detail | detail | Numbered form and genuine owned-score editing entry |
| Templates | templates | Consistent surface/selector family; representative geometry preserved |
| My creations | creations | Real thumbnails/date/actions with consistent hierarchy |
| Settings | settings | Grouped gradient surfaces, quiet line icons and local art |
| Composer | composer | Compact transport/actions, larger available canvas, real score entry |
| Player | player | Immersive unchanged GL with coherent transport |
| Dialog | save_dialog | Shared layered surface, name field/busy/disabled states |
| WAV | export_wav / export_wav_setup | Shared selection/buttons, accepted artwork/progress preserved |
| MP4 | after_export_mp4_* | Native setup/success/player/share evidence; matched baseline MP4 capture unavailable |
| Editor | after_editor* | New feature, so baseline N/A; actual note/undo/redo/phrase interaction frames |

qa_360/393_10/13 evidence documents actual font/density cases. LAYOUT_RESULTS.json
records completed assertions and exact APK hash. Screenshots/reachability are not
a blanket pixel-level or accessibility certification; owner visual review remains.
Rejected trials are labelled under trial_r1/trial_warm, not final accepted screens.
The final owner-approved polish has additional matched360dp frames:
polish_before/after_home_360 and polish_before/after_songs_360. The transparent hero
reveals the unchanged Home atmosphere. Favorites and the count now fit one compact
row; FINAL_POLISH_VALIDATION.json records real count bounds and visibility.
FINAL_HERO_FILTER_BEFORE_AFTER.webp places these actual native frames side-by-side.

## Research and accessibility

[Android accessible apps](https://developer.android.com/guide/topics/ui/accessibility/apps?hl=en)
informed 48dp targets and contrast checks. [Compose API defaults](https://developer.android.com/develop/ui/compose/accessibility/api-defaults)
informed retained semantics/focus/disabled behavior. [Material color roles](https://m3.material.io/styles/color/the-color-system/)
informed separate text/surface/selected/error roles. Actual endpoint contrast is
recorded in ASSET_AND_CONTRAST_VALIDATION.json; primary white labels exceed4.5:1
at both gradient endpoints. This does not certify every background-overlap pixel.

Project R4/approved original art and actual03A screens establish brand continuity.
Three supplied competitor images were read-only affordance references, never asset
inputs, traced layout, media or deliverables. Latest owner instructions explicitly
authorize Home atmosphere and gradient surfaces; historical authority stays intact.
