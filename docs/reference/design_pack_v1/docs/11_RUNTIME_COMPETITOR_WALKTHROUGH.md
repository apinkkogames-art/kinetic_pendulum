# 11 — Competitor Runtime Walkthrough & Evidence Checklist

**Purpose:** close limitations of static APK audit. Competitor `.apks` was **not executed**; do not convert unverified UI resource into a functional parity assertion. Test **official Google Play install** when legally/accessibly available. Do not defeat application licensing or bypass protections.

## Evidence recording format
For each scenario, record `device / Android / app version / date / screen capture filename / step list / actual behavior / result PASS|FAIL|UNKNOWN`. Screenshots and clips are **reference evidence only**. Never put competitor proprietary visual assets into our final app or Play listing.

## Walkthrough grid
| RUN ID | Path to explore | What to record | Answer needed |
|---|---|---|---|
| R-01 | First launch → Language | locale order, skip option, network/prompt timing | can play without login/ads? |
| R-02 | Onboarding | screens/steps, tutorial reopen, ad interruptions | early friction |
| R-03 | Home | hero/cards/category layout, Hand Music and Songs entries | actual IA |
| R-04 | Create blank | defaults, min/max balls/BPM/tempo delta | control bounds |
| R-05 | Scale/root/instrument | available selections and Pro locks, response time | feature breadth |
| R-06 | Animations | actual 15 patterns, shape vs sound coupling | 15 resource labels playable? |
| R-07 | Template gallery | total templates, categories, offline? | true bundled completeness |
| R-08 | Preview / full-screen | audio behavior on pause/home/background | audio lifecycle |
| R-09 | Save → My Creations | rename/thumbnail/reopen, DB persistence | data contract |
| R-10 | Songs | song list, licensing, playing, speed & colors | copyright-safe equivalent |
| R-11 | Export audio | formats, duration options, quality, file path | A/V export spec |
| R-12 | Export video | aspect, fps, resolution, watermark, share | parity and unique selling point |
| R-13 | Offline | flight mode: create, save, export, Hand Music | is offline core truly independent? |
| R-14 | Ad experience | first launch, template browse, editor, play, export | quantify interruptions / copy improvements only |
| R-15 | Pro / purchase | exact locks, subscription/one-time, restore | business case not assumed |
| R-16 | Hand Music entry | camera permission rationale and instructions | real gesture feature scope |
| R-17 | Hand Music gestures | 1/2 hand, chord, pitch, volume, tutorial | actual recognition precision |
| R-18 | Hand Music recording | output format/gallery camera and audio tracks | privacy/proposed recording architecture |
| R-19 | Hand Music fail/deny | dim light, no camera, denied camera, battery | fallback specification |
| R-20 | Locales | French, German availability, RTL if any | localization correctness |
| R-21 | Tablet/foldable | layout scale & orientation behavior | responsive design choices |
| R-22 | Performance | FPS, memory, thermal, app size | benchmark target realistic |
| R-23 | Ratings/reviews | users' 1★ complaints and praise with URLs/dates | build differential evidence |

## Priority questions to answer first
1. Can editor+export run offline with no ad blocking?
2. Does Hand Music work with one hand and two, save video, and truly stop camera when leaving?
3. Is export MP4 vertical or fixed to screen aspect? What FPS and bitrate?
4. Does changing instrument while playing produce glitches?
5. How many *actual* templates and songs are visible without Pro?
6. Does Pro affect exported watermark or resolution?
7. Are 15 visual pattern names all present in runnable UI or only resources?

## Evidence boundaries
Static strings show permissions and UI intents; they cannot establish actual camera recording, uploads, retention or ad frequency. Log uncertainty in `.md` decision register and ask owner to capture a demo when necessary; never fabricate screenshots.
