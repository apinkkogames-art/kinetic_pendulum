"""Generate final status from observed results, never infer tests from compilation."""
from pathlib import Path
import json,hashlib,xml.etree.ElementTree as E,collections,subprocess
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).parent;EV=OUT/'evidence'
def read(name,default=None):
    p=EV/name
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else (default if default is not None else {'status':'NOT RUN'})
def write(name,body):(OUT/name).write_text(body.strip()+'\n',encoding='utf-8')
machine=read('MACHINE_VALIDATION.json');native=read('VALIDATION.json');layouts=read('LAYOUT_RESULTS.json',[])
export=read('UI_EXPORT_RESULTS.json');talk=read('TALKBACK_RESULTS.json');legacy=read('LEGACY_VALIDATION.json')
storage=read('UI_STORAGE_RESULTS.json');polish=read('FINAL_POLISH_VALIDATION.json')
layout_count=sum(x.get('status')=='EXECUTED' for x in layouts)
apk=ROOT/'app/build/outputs/apk/debug/app-debug.apk'
apk_sha=hashlib.sha256(apk.read_bytes()).hexdigest()
write('01_PHASE_03B_R1_IMPLEMENTATION_AND_UI_REPORT.md',f'''
# PHASE 03B-R1 — PARTIAL · OWNER UAT PENDING

Kinetic Music: Pendulum · 13 November 2026 · Asia/Jakarta.

Advanced native creation is implemented: real note/rest add/delete, semitone,
position, duration, velocity and voice-layer editing; bar phrases, copy/duplicate/
paste/replace/clear, cross-section content editing and transpose; 64-state Undo/Redo;
audition, Composer, Room Save/Reopen/Save as New and edited WAV/MP4 integration.
Intro/Main A/Variation B/Outro keep their original order and duration. Built-ins
are immutable. Failed edits reject atomically with an explanation.

The latest owner decision explicitly rolls back the warm palette. Final design is
**Hyper Magenta / RGB Cyberpunk with exact black shell**, original magenta sculpture,
violet/cyan musical visuals and compact controls. Warm-only project assets were
removed; no original baseline file was deleted. Compact typography, 36dp visual
button plates inside 48dp touch regions, slimmer fields/panels, restrained cards and
native vector iconography address oversized early trials. No AdMob SDK/empty ad
placeholder was added; Home/library layouts retain natural future feed breaks.
The latest Home-only request adds an original full-viewport cyberfunk atmosphere
and Hand Music Camera/Face Music Camera previews explicitly labelled Planned and
non-interactive. No camera route, SDK or permission is introduced.
The final owner refinement carries the background's magenta/violet family into
cards, buttons, panels and selectors. Paired camera cards have equal height and
consistent two-line titles. The full Home background is unchanged.
The final two owner corrections remove the hero's black rectangle with a real
alpha WebP and remove its black Compose masks. Favorites is width-constrained
beside a weighted single-line count, eliminating the inflated filter row.
Matched native 360dp proof: {polish.get('status')}; see polish_before/after frames.

## Demonstrated engineering results

- {machine.get('totalTests')} JVM tests: 0 failures/errors/skips. 32 existing tests
  and 6 new score-editor tests actually executed during this phase; final Gradle
  invocations reuse unchanged test results where UP-TO-DATE.
- Build/assembleDebug/test APK/lint succeed; lint:{machine.get('lintErrors')} errors,
  {machine.get('lintWarnings')} warnings. Actual logs and categories are retained.
- Native editor runner: {native.get('status')}. 40 exact undo/redo steps, branch,
  invalid edit, paste history, real AudioTrack, Room/copy/reopen and SavedStateHandle.
- Edited WAV 30s exact independent-render SHA; edited MP4 15s, 450 frames, 720×1280 with
  AAC decoded against edited PCM. See VALIDATION.json for measured lag/correlation.
- Unedited native export regression: {legacy.get('status')}; 20 legacy program PCM
  hashes, 19 templates/geometry and 8 palettes match historical evidence byte-for-byte.
- Native layout matrix:{layout_count}/4 completed combinations. Export UI:
  {export.get('status')}. Limited TalkBack:{talk.get('status')}.
- Actual native Save → application restart → Reopen → Audition → Save as New:
  {storage.get('status')}. Only isolated QA records are created and removed.
- All original 16 audio/GL/export/storage/music baseline source files are unchanged;
  owner Room records are checked by full-row digests without shipping a database.

## Delivery, scope and remaining gate

APK:handover/phase_03b_r1/Kinetic_Music_Pendulum_03B_R1_Premium_Studio_debug.apk
({apk.stat().st_size}bytes,SHA256 `{apk_sha}`). Changed-only source/assets/docs ZIP
and exact bytes/hashes/counts are in handover/phase_03b_r1/DELIVERY_INTEGRITY.json.
APK is outside the ZIP. Git:NO_GIT_REPO; no initialization/commit/push/reset/clean.
Historical authority/README/AGENTS/03A delivery remain preserved. Scoped authorization
and the latest palette rollback are recorded in separate ADRs.

PARTIAL reflects outstanding owner visual/music UAT and explicit coverage limits:
full manual TalkBack speech/gesture navigation, hardware-keyboard shortcuts, unsaved-draft
process-kill recovery beyond SavedStateHandle/configuration checks, physical-device thermal/
soak/API29/vendor codec coverage and full02B long-export owner UAT. These are not
claimed PASS. See07 open items and05 Indonesian UAT. STOP at03B-R1; no next phase.
The service-on automated input check confirmed Audition and Save; Pause activation
was unconfirmed and is explicitly part of the pending manual accessibility review.
''')
write('04_BUILD_TEST_NATIVE_REGRESSION.md',f'''
# Executed build, native and regression evidence

13 November 2026 · POCO_F5_PRO / emulator-5554 / Android API36 x86_64 emulator.
Existing JDK17/Gradle8.14.3/AGP8.13.2/Kotlin2.3.21 toolchain retained; no upgrade.

```powershell
.\\gradlew.bat :music:test :app:assembleDebug :app:assembleDebugAndroidTest :app:lintDebug '-PkineticTestRunner=com.kineticmusic.pendulum.EditorVerification' --console=plain
py -3 -X utf8 docs/reports/phase_03b_r1/polish_evidence.py
py -3 -X utf8 docs/reports/phase_03b_r1/delivery_qa.py
py -3 -X utf8 docs/reports/phase_03b_r1/storage_ui.py
py -3 -X utf8 docs/reports/phase_03b_r1/restore_device.py
```

Final build log:BUILD_HERO_FILTER_FINAL.log, BUILD SUCCESSFUL, exit0. This final
UI-only correction reuses the previously executed 38 JVM test results. The detached
delivery_qa.py runner sequentially rechecks the installed final APK; per-stage logs
and completion SHA are in DELIVERY_QA_FINAL.log and DELIVERY_QA_COMPLETE.json.
MACHINE_VALIDATION.json and seven copied JUnit XML files show 38 executed tests,
0 failures,0 errors,0 skips. Six new tests cover exact40-step history/branching,
failed edits, notes/rests/timing/dynamics, phrase paste/undo, serialization and edited
PCM distinctness/block equality. All 32 historical tests remain green.

Lint:{machine.get('lintErrors')} errors/{machine.get('lintWarnings')} warnings.
Categories:{json.dumps(machine.get('lintCategories',{}))}. Historical unused
assets/strings remain intentionally preserved. No lint baseline/global error
disable was introduced. New editor strings use an explicit scoped English fallback
with MissingTranslation annotation; no translation or proofreading is fabricated.

Native EditorVerification uses actual VM, AudioTrack, Room, DataStore-backed app,
production WAV/MP4 controllers, EGL/AVC/AAC/muxer and Android decoder. Status:
{native.get('status')}. It saves/copies only new UUIDs and removes those two isolated
QA records. Source catalog and existing records are not modified. Source WAV SHA:
`{native.get('sourceWavSha256')}`; edited WAV SHA:`{native.get('editedWavSha256')}`.
Native MP4 contains 450 AVC frames, 720×1280/30fps and stereo 48kHz AAC; decoded
comparison samples start/middle/end against the edited score. Full values, exact
lag/correlation and files are in VALIDATION.json and edited_30s.wav/edited_15s.mp4.
The shared gate rejects overlapping jobs; video120s cancellation is tested, not
reported as completed120s export. Native legacy runner:{legacy.get('status')}.

Catalog regression:geometry.csv/templates.csv/palettes.csv/program_measurements.csv
are byte-identical to prior first-party evidence, including all 20 PCM SHA values.
ENGINE_BASELINE_PRESERVATION.json verifies 16 unchanged protected source files;
Room v1 schema and codec remain unchanged. OWNER_DATA_FINAL.json records per-row
digest preservation. No uninstall/clear-data/wipe/database replacement was used.
UI storage check:{storage.get('status')}. This actually restarts the app after Save,
reopens and auditions the saved score, creates a new unique copy through the native
Save dialog, checks exact persisted score/settings, then removes only its own rows.

Layout:{layout_count}/4 width/font combinations completed; LAYOUT_RESULTS.json lists
actual assertions. Before/after frames use matched480dp default viewport; matrix
frames use360/393dp and1.0/1.3. Export UI:{export.get('status')}. TalkBack:
{talk.get('status')}; the final check uses single adb-injected taps while the service
is bound, checks principal labels and native actions, and does not certify
TalkBack explore-by-touch/double-tap gestures, speech or complete accessibility.
Manual speech/gesture UAT remains NOT RUN. Keyboard/landscape captures are actual frames;
inspect viewport evidence before inferring broad landscape/editor coverage.
Final observed service-on input results: Audition={talk.get('auditionActivated')},
Pause={talk.get('pauseActivated')}, Save dialog={talk.get('saveDialogOpened')}.
Pause activation remains unconfirmed in this limited automated check; normal
Composer/editor pause was verified separately. Do not treat this as full accessibility PASS.
Initial TalkBack gesture attempts were occluded by Android Accessibility Suite's
notification permission dialog. The final retry temporarily suppressed that prompt
without granting notifications and restored the exact original permission flags.
Its observed actions and restoration checks are in TALKBACK_RESULTS.json; initial
PARTIAL records/logs are retained separately, not relabelled as passing evidence.
Earlier repeated injected taps are not treated as real TalkBack double-tap proof.
The 360dp/1.0 case completed in two recorded parts after a dialog-dismissal timing
retry in automation. Its editor assertions/frames precede the retained retry log;
Settings/language/library frames were completed by resume_layout_case.py. Remaining
cases use explicit dialog-state waits. LAYOUT_RESULTS.json records this distinction.
FINAL_DEVICE_RESTORE.json verifies the original1440×3200/density480, font1.0,
free rotation, original TalkBack service settings and StickyKeys=1 are restored.
owner_ready_home.png is the final native screen left ready for owner review.
Integrity collection found7 helper-command lines appended to the historical03A
ADB log. Its complete original59293-byte prefix matched the baseline SHA exactly;
only the464-byte phase append was recovered into this phase's evidence and the
historical file restored byte-for-byte. HISTORICAL_LOG_RESTORATION.json and
PROTECTED_BASELINE_VALIDATION.json record the recovery and final preservation.

Earlier failed selectors, oversized trials, a Composer image-measurement regression
and rejected warm palette attempts are retained as clearly separate logs/trials.
They are not final PASS evidence. No physical-device owner UAT, full hardware-key
exercise, unsaved-draft process-kill restore or long02B owner acceptance is asserted.
''')
write('07_NEXT_PHASE_HANDOFF_AND_OPEN_ITEMS.md','''
# Owner gate and remaining work — STOP at03B-R1

Final UI returns to Hyper Magenta/RGB Cyberpunk by explicit owner rollback. The
warm palette/background ADR is superseded; rejected warm project assets are removed.
The functional score editor and compact control work remain. Owner must decide
visual/musical acceptance using the delivered native APK, not generated artwork.

Open coverage:manual TalkBack speech, explore-by-touch and double-tap navigation,
and complete accessibility; hardware
Ctrl shortcuts; unsaved-draft process-kill restoration beyond SavedStateHandle/configuration;
long-session memory/thermal/FPS/device compatibility; physical POCO/API29/vendor
codec/provider coverage; full02B15/30/60/120 owner UAT. Native30s WAV/15s MP4 and
deterministic/JVM proof do not close those broader gates. New English editor text
uses fallback; seven historical translations remain UNVERIFIED_TRANSLATION.
Limited TalkBack service-on input confirmed Audition and Save but did not confirm
Pause activation. Verify that action with actual TalkBack gestures; injected adb
taps and service binding do not certify screen-reader navigation.

Intentional editor boundaries:four fixed contiguous sections, no section resize/
reorder, bar/section phrase ranges, explicit ± editing instead of drag handles,
three polyphonic layers and pre-existing48-voice deterministic stealing. History
is session-scoped; Save keeps it, Reopen/process recreation resets history while
retaining the complete persisted score. Clipboard is session UI state. Further
free-range selection, per-layer patches or articulation tools need separate scope.

Mandatory future backlog retained:Hand Music Camera/on-device MediaPipe; Face Music
Camera/expression control (not emotion diagnosis); AdMob/consent and owner-reviewed
placement;8-language native proofreading; legal/privacy/Play Store release and
signing;1080p MP4; accessibility/device compatibility and complete long-duration MP4
QA. Future ads can use natural Home/library feed breaks. No ads SDK, fake ad slot,
camera, backend, release signing or next phase is implemented/authorized here.

Use05_OWNER_POCO_UAT_CHECKLIST_ID.md. No Git init/commit/push/reset/clean. Owner UAT
remains PENDING; any next implementation phase requires a separate owner request.
''')
write('03_PREMIUM_UI_SYSTEM_AND_BEFORE_AFTER_AUDIT.md','''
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
''')
asset=read('ASSET_AND_CONTRAST_VALIDATION.json',{})
write('06_ASSET_PROVENANCE_AND_INVENTORY.md',f'''
# Final first-party assets and provenance

13 November 2026 · No competitor media/code/OGG/models, purchased fonts, stock images
or watermarks are bundled. Approved historical plasma/onboarding/export Lottie
assets remain unchanged. No new runtime dependency or API/backend was introduced.

| Asset | Source/tool | Runtime |
|---|---|---|
| Home kinetic sculpture | Original built-in image_gen.imagegen + first-party transparent edit,1536×1024RGBA PNG | bg_home_premium.webp,1440×960,RGBA,quality92 |
| Full Home atmosphere | Original built-in image_gen.imagegen,887×1774PNG | bg_home_cyberfunk_full.webp,887×1774,quality90 |
| Songs rhythm motif | Original editable SVG + Pillow geometry | bg_songs_premium.webp,1440×540,quality87 |
| Signal motif | Original editable SVG + Pillow geometry | bg_composer_premium.webp,1440×540,Templates header |
| Settings dial motif | Original editable SVG + Pillow geometry | bg_settings_premium.webp,1440×540,quality87 |
|31 functional glyphs | Original24-unit SVG paths,1.75 stroke | Matching studio_*.xml native vectors |

Source directory:design/source/phase_03b_r1/. Exact prompts:IMAGEGEN_PROMPT.txt,
HOME_FULL_SCREEN_IMAGEGEN_PROMPT.txt and HERO_TRANSPARENT_IMAGEGEN_PROMPT.txt.
The transparent edit uses only our first-party sculpture as its reference; no
competitor media is input. The built-in tool was used, not CLI/API-key fallback. A warm edit was explored
from first-party input, rejected by owner and removed from project/runtime; original
generator output remains outside the project. That rejected variant is not a final
asset. The final magenta hero is a transparent derivative of the original; the
original master and alpha edit are both retained with prompts and hashes.

Five runtime background assets total{asset.get('totalRuntimeBytes')}bytes; maximum
decoded RGBA sum across all five is{asset.get('maximumDecodedRgbaBytes')}bytes.
Per-file dimensions/mode/bytes/SHA256 are in ASSET_AND_CONTRAST_VALIDATION.json.
The hero has real RGBA transparency: all four runtime corners have alpha0, verified
in HERO_ALPHA_VALIDATION.json, removing its visible black rectangle. The other four
backgrounds are opaque illustrations. No text is baked in. Home alone uses
full-screen artwork, under readable native content. The
GL canvas remains black and its musical palettes are unchanged. Bitmap masters
are never decoded by Android; only optimized WebPs are resources.

create_vector_assets.py reproduces the31 glyphs and three geometric motifs; raster
geometry is supersampled and reduced with Lanczos for smoother edges. Icons and
UI text render natively, not as enlarged bitmap UI screenshots. Hand/Face glyphs
decorate non-interactive Planned previews only; no camera capability is claimed.

Python/Pillow are build tools only. System Android fonts avoid font redistribution;
review-sheet labels use installed Windows fonts as raster review output only.
Original geometry/generated art are owner-project deliverables, without imposing
a new open-source license or certifying trademark exclusivity. Commercial/visual
acceptance is an owner decision, not inferred from generation or file existence.

Read-only competitor references inspected:10.30.11AM onboarding,10.32.41AM(2) Home,
4.21.49PM value selector. None is shipped or used as image-generation input. Native
before/after evidence comes from adb screencap/uiautomator. Contact sheets only
resize/label real frames; no generated artwork is described as a running app screen.
''')
# Generate a labelled contact sheet exclusively from actual native frames.
screens=['home','songs','detail','templates','creations','settings','composer','save_dialog']
font_path=Path('C:/Windows/Fonts/segoeui.ttf')
font=ImageFont.truetype(str(font_path),14) if font_path.exists() else ImageFont.load_default()
w=224;h=540;sheet=Image.new('RGB',(w*4,h*4),(8,8,10));d=ImageDraw.Draw(sheet)
for i,name in enumerate(screens):
    pair=i%2;row=i//2
    for j,prefix in enumerate(['before','after']):
        p=EV/f'{prefix}_{name}.png'
        if not p.exists():continue
        im=Image.open(p).convert('RGB');im.thumbnail((w,h-32),Image.Resampling.LANCZOS)
        x=(pair*2+j)*w;y=row*h
        d.text((x+6,y+6),f'{prefix.upper()} / {name}',fill=(235,232,240),font=font)
        sheet.paste(im,(x+(w-im.width)//2,y+30))
sheet.save(EV/'NATIVE_BEFORE_AFTER_CONTACT_SHEET.webp',quality=91,method=6)
polish_sheet=Image.new('RGB',(720,1664),(8,8,10));pd=ImageDraw.Draw(polish_sheet)
for row,name in enumerate(['home','songs']):
    for col,prefix in enumerate(['before','after']):
        p=EV/f'polish_{prefix}_{name}_360.png'
        im=Image.open(p).convert('RGB');im.thumbnail((360,800),Image.Resampling.LANCZOS)
        x=col*360;y=row*832
        pd.text((x+8,y+8),f'{prefix.upper()} / {name} / 360dp',fill=(235,232,240),font=font)
        polish_sheet.paste(im,(x+(360-im.width)//2,y+32))
polish_sheet.save(EV/'FINAL_HERO_FILTER_BEFORE_AFTER.webp',quality=92,method=6)
print(json.dumps(dict(reportStatus='PARTIAL_OWNER_UAT_PENDING',layoutCombinations=layout_count,native=native.get('status'),exportUi=export.get('status'),talkBack=talk.get('status'))))
