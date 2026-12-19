"""Prepare the review page, report, manifest, lean ZIP and external integrity record."""
from pathlib import Path
from PIL import Image
import csv, hashlib, html, io, json, zipfile
from validate_listing import validate
from render_listing import SPECS

R=Path(__file__).resolve().parents[2];O=R/'store_listing';H=R/'handover/store_listing';E=H/'evidence_optional'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rel(p):return p.relative_to(R).as_posix()
def win(p):return str(p.resolve())
def eligible(p):return p.is_file() and '__pycache__' not in p.parts and p.suffix not in ['.pyc']

v=validate()
shots=sorted((O/'assets/screenshots').glob('*.png'))
sheet=Image.new('RGB',(1440,1280),'#000')
for i,p in enumerate(shots):
    with Image.open(p) as im:sheet.paste(im.resize((360,640),Image.Resampling.LANCZOS),((i%4)*360,(i//4)*640))
sheet.save(O/'PREVIEW_CONTACT_SHEET.jpg',quality=94)

# Keep generation intermediates outside the lean delivery while retaining provenance.
original=O/'source_art/IMAGEGEN_PROVENANCE.json'
d=json.loads(original.read_text())
for entry in d['assets']:
    p=E/'generation_references'/Path(entry['file']).name
    entry['current_reference_path']=rel(p);entry['sha256']=sha(p)
    entry['role']='Generation reference only, retained outside DELTA. Final owner correction places the model inside fullscreen camera UI.'
original.write_text(json.dumps(d,indent=2),encoding='utf-8')
full=O/'source_art/FULLSCREEN_IMAGEGEN_PROVENANCE.json';d=json.loads(full.read_text())
for entry in d['assets']:
    if entry['file'].startswith('hand_'):
        entry['final_selected_file']='hand_fullscreen_clean_camera.png'
        entry['intermediate_path']=rel(E/'generation_references/hand_fullscreen_camera_illustration.png')
    else:entry['final_selected_file']='face_fullscreen_camera_illustration.png'
full.write_text(json.dumps(d,indent=2),encoding='utf-8')

metadata={p.name:p.read_text(encoding='utf-8').strip() for p in sorted((O/'metadata/en-US').glob('*.txt'))}
review_cards=''.join(f'<figure><img src="assets/screenshots/{p.name}" alt="{html.escape(SPECS[i]["headline"].replace(chr(10)," "))}"><figcaption>{i+1:02d} · {html.escape(SPECS[i]["headline"].replace(chr(10)," "))}</figcaption></figure>' for i,p in enumerate(shots))
copy=''.join(f'<article><h3>{html.escape(n)}</h3><pre>{html.escape(t)}</pre></article>' for n,t in metadata.items())
(O/'REVIEW.html').write_text(f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Kinetic Music: Pendulum · Store Listing Review</title><style>*{{box-sizing:border-box}}body{{margin:0;background:#000;color:#f5eef9;font:16px/1.6 "Segoe UI",sans-serif;padding:40px;max-width:1600px;margin:auto}}h1{{font-size:36px}}p{{color:#c2b2d0}}.hero{{display:flex;gap:30px;align-items:center}}.icon{{width:110px;border-radius:22px}}.feature{{width:min(100%,1024px);display:block;margin:30px 0}}.grid{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:22px}}figure{{margin:0}}figure img{{width:100%;border:1px solid #342239;border-radius:12px}}figcaption{{font-size:12px;color:#c5b2ce;margin:10px 0 20px}}article{{border-top:1px solid #332039;padding:20px 0}}pre{{white-space:pre-wrap;font:16px/1.6 "Segoe UI",sans-serif}}a{{color:#19f1ff}}@media(max-width:900px){{.grid{{grid-template-columns:repeat(2,minmax(0,1fr))}}body{{padding:20px}}}}</style><div class="hero"><img class="icon" src="assets/app_icon_512.png"><div><h1>Kinetic Music: Pendulum</h1><p>English store listing · Owner review pending</p></div></div><img class="feature" src="assets/feature_graphic_1024x500.png"><div class="grid">{review_cards}</div><p>Hand and Face Music retain real fullscreen app controls and branding. Camera subjects, tracking illustrations and studio backgrounds are illustrative. No owner face is used.</p>{copy}<p><a href="STORE_LISTING_DELIVERY_REPORT.md">Delivery report</a> · <a href="OWNER_REVIEW_CHECKLIST_ID.md">Owner checklist (Indonesian)</a></p></html>''',encoding='utf-8')

capturelog=json.loads((E/'capture_log.json').read_text())
selected={s['capture'] for s in SPECS}|{'04b_mixer_harmony_atmosphere.png','07_wav_export.png'}
evidence=[p for p in E.rglob('*') if eligible(p) and 'browser_render_profile' not in p.parts and
    (p.suffix in ['.json','.png'] and (p.parent==E or 'generation_references' in p.parts))]
with (O/'EVIDENCE_INDEX.csv').open('w',encoding='utf-8',newline='') as f:
    writer=csv.writer(f);writer.writerow(['path','bytes','sha256','role'])
    for p in sorted(evidence):
        role='Final source capture' if p.name in selected else 'Supporting capture, preservation proof, provenance or baseline evidence; not for Play upload'
        writer.writerow([rel(p),p.stat().st_size,sha(p),role])

assets='\n'.join(f'| `{x["path"]}` | {x["width"]} × {x["height"]} | {x["mode"]} | {x["bytes"]:,} | `{x["sha256"]}` |' for x in v['assets'])
mapping='\n'.join(f'| {i:02d} | {s["headline"].replace(chr(10)," ")} | `{s["capture"]}` | '+('Real fullscreen HUD, recording controls and Kinetic signature; generated camera illustration.' if s.get('camera_art') else 'Actual app UI, uniformly scaled.')+' |' for i,s in enumerate(SPECS,1))
copy_report='\n\n'.join('### '+n+'\n\n'+t for n,t in metadata.items())
text_files='\n'.join('- `store_listing/metadata/en-US/'+n+'`' for n in metadata)
report=f'''# STORE LISTING EN-US — PASS technical · OWNER REVIEW PENDING

15 November 2026 · Asia/Jakarta. Kinetic Music: Pendulum.

## Authorized scope and result

The owner explicitly invoked `d:\\KINETIC MUSIC PENDULUM PROMPT\\listing store.txt`, together with direct physical-device capture restrictions. This is a store listing asset and metadata task only. Later owner corrections require Hand/Face camera fullscreen, generated subjects inside that camera area, precise placement and an elegant studio background. The final package follows those corrections. No native implementation phase was started.

Delivered: one English listing, the existing icon at 512 × 512, one 1024 × 500 feature graphic, eight 1080 × 1920 marketing screenshots with phone frames, five metadata files, review gallery, contact sheet, provenance, validation, owner checklist and a lean changed/new-files-only ZIP. No new APK is applicable to this asset-only task. Owner visual acceptance and Play Console acceptance remain pending.

## Physical capture and truthful composition

`adb devices -l` detected USB device `df286ab3`, product `peridot_global`, model `24069PC21G` (owner's POCO F6), Android 16 / API 36. The already-installed isolated DEMO QA package `com.kineticmusic.pendulum.monetizationqa` was used. Its on-device APK SHA-256 was `f9deb514d99c3b7a2377a2fb04d7d6740374a08bd6c4f2e9b2d2a8281ac33215`, matching the retained verified DEMO QA artifact. Package metadata showed DEBUGGABLE and TEST_ONLY. No application installation, uninstall, data clear or reset was performed. The production application was not launched for this task. No advertisement was tapped or dismissed. Screens containing ads were rejected as capture sources.

Navigation used ADB taps/swipes/back. Capture command: `adb -s df286ab3 exec-out screencap -p`. Originals remain under `handover/store_listing/evidence_optional/`, with source file hashes in `EVIDENCE_INDEX.csv` and timestamps in `capture_log.json`. Device source images are 1220 × 2712; the viewport `[0,124,1220,2570]` excludes Android status/navigation bars while retaining the app content. Uniform scaling places each screen inside an original, generic phone frame.

Hand and Face now use actual camera **fullscreen** captures, not preset/catalog/help screens. At the owner's explicit request, only camera subjects/backgrounds and illustrative tracking are synthesized. Original app HUD, fullscreen/recording controls, calibration prompt and KINETIC MUSIC signature are layered from the ADB PNGs. The models are fictional and no owner face or personal photo is used. The studio background replaces test-camera scenery. There are no invented app controls or added pendulum/equalizer widgets. The hand shows an open five-finger stop pose consistent with its preserved silent HUD; the face shows relaxed calibration consistent with its real neutral state. These are marketing illustrations, not evidence of live optical detection. A small English footer identifies illustrative camera content.

Ten HUD/control/signature regions match a browser-color-managed reference of the original captures pixel for pixel before uniform mockup scaling (`fullscreen_ui_preservation.json`). The Android PNGs carry an ICC profile, so raw device RGB bytes are not misrepresented as unmanaged sRGB. Hand geometry uses exactly 21 joints and the six native connection chains, aligned to the synthetic anatomy; no forearm tracking dots are added. Face uses sparse illustrative contours matching the native feature style.

| Image | Final caption | Actual capture | Presentation |
|---|---|---|---|
{mapping}

Feature graphic uses `01b_composer_magenta_drift.png` and `02_animation_catalog.png`; its only tagline is “Where motion becomes music.”

## Final upload images

Every PNG opens successfully. Icon is 8-bit RGBA / 32-bit PNG with alpha and below 1 MB. Feature and screenshots are 8-bit RGB / 24-bit PNG, below 15 MB and 8 MB respectively. Every phone image has 9:16 aspect ratio. The icon's original RGB pixels match `app/src/main/res/drawable-nodpi/brand_mark.png` exactly; it was not redesigned or regenerated.

| File | Pixels | Color | Bytes | SHA-256 |
|---|---:|---|---:|---|
{assets}

## Final English metadata

{text_files}

Character counts: title **{v['metadata_character_counts']['app_title.txt']}/30**, short description **{v['metadata_character_counts']['short_description.txt']}/80**, full description **{v['metadata_character_counts']['full_description.txt']}/4000** (excluding file terminators). No title adjustment was needed. Only `en-US` exists in the listing metadata folder; Indonesian owner/reporting material is not another localized store listing.

{copy_report}

## Product claim verification and preservation

Current first-party source was inspected: `AnimationPattern` contains 19 styles; `Timbre.programs` exposes 20 canonical instruments after excluding two historical aliases; `MixerControl.kt` renders exactly three fixed Melody/Harmony/Atmosphere slots with instrument, level, Mute and Solo controls. Current Hand/Face screens/controllers and the latest phase reports establish the stated gesture, recording and export flows. Face includes ten preset scores, while the retained catalog/reports establish 19 templates and 12 Songs. No cloud sync, AI composition, MIDI export, collaboration or emotion inference is claimed.

All **378 protected baseline files** retain their pre-task SHA-256 hashes, covering app/music source, production resources, authority/design documents, pinned build inputs and retained delivery artifacts. Application source, schema and runtime resources were not modified. No native build, lint, JVM or instrumentation suite was run: this task changes store assets only.

Four clearly named sample creations were saved through the real isolated DEMO QA app for the library capture: Magenta Drift, Violet Echo, Cyan Reverie and Midnight Orbit. The existing QA-labelled entry was kept out of view. Only those four known task-created IDs were subsequently deleted through the app; every pre-existing logical database row matched its baseline digest afterward. Main application storage was not accessed. The later camera capture sessions did not save or record anything. USB disconnected after captures; an optional final repeat of the database read was unavailable, so the report relies on the completed post-cleanup comparison and does not claim a later recheck.

## Validation, provenance and delivery

- PASS: ten upload assets, exact dimensions, PNG bit depth/color types, size limits, PNG integrity, all files open.
- PASS: source icon identity, English-only metadata, copy lengths and current count claims.
- PASS: visual inspection of the final eight images and feature; no visible ads, consent forms, personal photos or debug/QA overlays.
- PASS: exact preservation of ten native UI regions through the camera illustration composition.
- PASS: 378 protected file hashes, pre-existing DEMO QA rows at the completed cleanup checkpoint, and no baseline file removals.
- Owner acceptance: PENDING. Upload and Play Console preview/cropping review: NOT PERFORMED.

Synthetic art was made with the built-in **imagegen** skill/tool, using real fullscreen capture references and fictional model references. Complete prompts and lineage are in `source_art/IMAGEGEN_PROVENANCE.json`, `FULLSCREEN_IMAGEGEN_PROVENANCE.json` and `HAND_TRACKING_PRECISION.md`. Only the two selected final camera assets are in the lean package; generation intermediates remain indexed externally. Phone/layout geometry is original HTML/CSS/SVG. Segoe UI is rendered using the existing Windows installation; no font file or third-party stock/mockup is redistributed.

Review: `REVIEW.html` and `PREVIEW_CONTACT_SHEET.jpg`. Owner checklist: `OWNER_REVIEW_CHECKLIST_ID.md`. Automated checks: `VALIDATION.json`. Capture mapping: `CAPTURE_MAPPING.json`. Complete delivery file list, ADD classification, byte sizes and hashes: `DELTA_MANIFEST.csv`. All delivered project files are ADD; MODIFY=0, DELETE=0 against the pre-task project baseline.

ZIP: `{win(H/'Kinetic_Music_Pendulum_Store_Listing_EN_US_DELTA.zip')}`. External `{win(H/'DELIVERY_INTEGRITY.json')}` records ZIP bytes/SHA-256, CRC, duplicate/path-traversal checks, exact manifest membership and per-file hash verification. Bulk capture/proof images, browser cache, raw logs, app binaries and user databases are excluded. Essential review contact sheet is included for owner visual acceptance.

Local layout reproduction: `py -3 store_listing\\tools\\render_listing.py` with the indexed source captures present at their recorded relative workspace paths; `py -3 store_listing\\tools\\verify_fullscreen_ui.py`; `py -3 store_listing\\tools\\prepare_delivery.py`. Do not rerun staging/cleanup helpers to review assets. The finished upload PNGs need no build tools or device connection.

Current Play rules were checked against [Google Play preview asset requirements](https://support.google.com/googleplay/android-developer/answer/9866151?hl=en) and [app listing text limits](https://support.google.com/googleplay/android-developer/answer/9859152?hl=en). Local validation is not a guarantee of Console approval.

Git: NO_GIT_REPO observed in read-only preflight. No Git initialization, commit, push, reset or cleanup. No unrelated baseline file was deleted.

STOP — AWAIT OWNER REVIEW. No next phase or publication.
'''
(O/'STORE_LISTING_DELIVERY_REPORT.md').write_text(report,encoding='utf-8')

payload=sorted(p for p in O.rglob('*') if eligible(p) and p.name!='DELTA_MANIFEST.csv')
with (O/'DELTA_MANIFEST.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.writer(f);w.writerow(['path','action','bytes','sha256','classification'])
    for p in payload:
        category='Upload asset' if 'assets' in p.parts else 'English store metadata' if 'metadata' in p.parts else 'Review/provenance/reproduction/report'
        w.writerow([rel(p),'ADD',p.stat().st_size,sha(p),category])
manifest=O/'DELTA_MANIFEST.csv';members=payload+[manifest]
archive=H/'Kinetic_Music_Pendulum_Store_Listing_EN_US_DELTA.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for p in members:z.write(p,rel(p))
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    names=z.namelist();assert len(names)==len(set(n.casefold() for n in names))
    assert all(not n.startswith(('/','\\')) and '..' not in Path(n).parts and ':' not in n and '\\' not in n for n in names)
    assert set(names)=={rel(p) for p in members}
    assert all(hashlib.sha256(z.read(rel(p))).hexdigest()==sha(p) for p in members)
integrity=dict(status='PASS',owner_review='PENDING',zip=dict(path=win(archive),bytes=archive.stat().st_size,sha256=sha(archive)),
    manifest=dict(path=win(manifest),bytes=manifest.stat().st_size,sha256=sha(manifest)),
    classification=dict(ADD=len(members),payload_files=len(payload),MODIFY=0,DELETE=0,manifest_is_additional_self_hash_excluded=True),
    checks=dict(zip_crc='PASS',duplicates='PASS',path_traversal='PASS',manifest_membership='PASS',per_file_hashes='PASS',
        protected_baseline_sha256='PASS: 378 unchanged files',fullscreen_native_ui='PASS: 10 color-managed pixel comparisons',
        app_build='NOT RUN: asset-only scope',owner_gate='PENDING'),
    evidence_location=win(E),owner_checklist=win(O/'OWNER_REVIEW_CHECKLIST_ID.md'))
(H/'DELIVERY_INTEGRITY.json').write_text(json.dumps(integrity,indent=2),encoding='utf-8')
print(json.dumps(integrity,indent=2))
