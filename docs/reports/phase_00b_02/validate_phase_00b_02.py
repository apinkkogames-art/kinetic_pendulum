"""Design evidence, exact baseline protection and closed DELTA ZIP verification.

--package creates reports/manifest/archive; --verify is read-only.
Run from the project root in PowerShell with the existing py launcher.
"""
from pathlib import Path, PurePosixPath
import csv, hashlib, io, json, math, re, sys, zipfile
import xml.etree.ElementTree as ET
from PIL import Image, features

ROOT=Path(__file__).resolve().parents[3]
R=ROOT/'docs/reports/phase_00b_02'
P=ROOT/'design/export/previews/phase_00b_02'
Z=ROOT/'handover/phase_00b_02/PHASE_00B_02_PREMIUM_PLASMA_ASSETS_DELTA.zip'
MANIFEST=R/'DELTA_MANIFEST.csv'
UX='docs/drafts/v1_1/06_UI_UX_DESIGN_SYSTEM_AND_SCREENS_v1.1.md'
BASE=json.loads((R/'BASELINE_INVENTORY.json').read_text(encoding='utf-8-sig'))
INITIAL={x['path']:x for x in BASE['files']}

def sha(data):return hashlib.sha256(data).hexdigest()
def put(name,text):
    p=ROOT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text.rstrip()+'\n',encoding='utf-8')
def dump(p,obj):p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def rel(p):return p.relative_to(ROOT).as_posix()
def ensure(ok,message):
    if not ok:raise AssertionError(message)
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig',newline='')))
def csvwrite(p,rs):
    with p.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)

def protected():
    result=[]
    for name,old in INITIAL.items():
        p=ROOT/name;ensure(p.is_file(),'Missing baseline '+name)
        data=p.read_bytes();status='UNCHANGED'
        if name==UX:
            ensure(sha(data[:old['bytes']])==old['sha256'],'UX original prefix changed')
            ensure(b'## Phase 00B-02 localized atmosphere proposal' in data[old['bytes']:],'Missing UX appendix')
            status='APPEND_ONLY_OWNER_REVIEW'
        else:ensure(sha(data)==old['sha256'],'Protected file changed '+name)
        result.append({'path':name,'baseline_sha256':old['sha256'],'current_sha256':sha(data),'status':status})
    return result

def crop_cards(browser):
    evidence=[]
    for width in [360,393]:
        item=next(x for x in browser['results'] if x['destination'].endswith(f'/home_{width}_font_100.png'))
        art=[x for x in item['metrics']['images'] if abs(x['rect']['height']-135)<.01]
        ensure(len(art)==2,'Need two actual card art rectangles')
        image=Image.open(ROOT/item['destination'])
        for name,entry in zip(['templates','creations'],art):
            r=entry['rect'];box=(math.floor(r['x']),math.floor(r['y']),math.ceil(r['right']),math.ceil(r['bottom']))
            out=P/f'crop_{name}_{width}.png';image.crop(box).save(out)
            evidence.append({'path':rel(out),'from':item['destination'],'css_rect':r,'pixel_box':box,'method':'Exact pixel crop of final Home screenshot; floor origin / ceil far edge preserves fractional CSS coverage'})
    dump(R/'EXACT_CARD_CROPS.json',evidence)

def asset_checks():
    data=json.loads((ROOT/'design/inventory/PHASE_00B_02_SOURCE_MAP.json').read_text())
    ids=set();source_rows=[]
    for a in data:
        p=ROOT/a['source'];doc=ET.fromstring(p.read_bytes());ns='{http://www.w3.org/2000/svg}'
        ensure(doc.tag==ns+'svg','Not SVG '+str(p))
        box=list(map(float,doc.attrib['viewBox'].split()))
        ensure(box==[0,0,a['width'],a['height']] and all(math.isfinite(v) for v in box),'Invalid viewBox')
        local=[e.attrib['id'] for e in doc.iter() if 'id' in e.attrib]
        ensure(len(local)==len(set(local)) and not ids.intersection(local),'Duplicate new-master SVG ID')
        ids.update(local)
        for e in doc.iter():
            ensure(e.tag not in [ns+x for x in ['text','image','script','foreignObject','animate','animateTransform']],'Disallowed SVG node')
            ensure(not any(k.endswith('href') for k in e.attrib),'External SVG dependency')
        ensure(set(re.findall(r'url\(#([^)]+)\)',p.read_text())).issubset(set(local)),'Dangling SVG reference')
        png=Image.open(P/(p.stem+'_render.png')).convert('RGBA');ensure(png.size==(a['width'],a['height']),'PNG dimensions')
        alpha=png.getchannel('A')
        borders=[alpha.crop(b).getextrema()[1] for b in [(0,0,png.width,1),(0,png.height-1,png.width,png.height),(0,0,1,png.height),(png.width-1,0,png.width,png.height)]]
        ensure(max(borders)==0,'Visible alpha at artboard edge')
        opaque=Image.new('RGBA',png.size,(0,0,0,255));opaque.alpha_composite(png)
        ensure(opaque.getpixel((0,0))==(0,0,0,255),'Nonblack exterior')
        source_rows.append({'path':a['source'],'width':png.width,'height':png.height,'bytes':p.stat().st_size,'sha256':sha(p.read_bytes()),'alpha_extrema':alpha.getextrema(),'alpha_bbox':alpha.getbbox(),'max_edge_alpha':max(borders),'status':'PASS'})
    exports=rows(R/'ASSET_EXPORT_REGISTER.csv')
    ensure(len(exports)==15,'Incorrect export count')
    for row in exports:
        p=ROOT/row['path'];b=p.read_bytes();im=Image.open(p);im.load()
        ensure(b[:4]==b'RIFF' and b[8:12]==b'WEBP' and im.format=='WEBP','False WebP')
        ensure(im.size==(int(row['width']),int(row['height'])),'WebP dimensions')
        ensure(sha(b)==row['sha256'] and len(b)==int(row['bytes']),'Export register mismatch')
        ensure(im.convert('RGBA').getchannel('A').getextrema()==(int(row['alpha_min']),int(row['alpha_max'])),'Alpha mismatch')
        if not p.stem.endswith(('_512','_720')):
            ref=Image.open(P/(p.stem+'_render.png')).convert('RGBA')
            ensure(im.convert('RGBA').tobytes()==ref.tobytes(),'Lossless full-size mismatch')
    return source_rows,exports

def browser_checks():
    b=json.loads((R/'BROWSER_PREVIEWS_RESULTS.json').read_text(encoding='utf-8'))
    ensure(len(b['results'])==33,'Wrong final browser capture count')
    text=[];controls=0;primary=0
    for x in b['results']:
        m=x['metrics'];ensure(not m['overflows'],'Element overflow '+x['destination'])
        ensure(m['page'][0]<=x['width'] and m['page'][1]<=x['height'],'Page clipping '+x['destination'])
        ensure(not any(s['scroll']>s['client']+1 for s in m['scrollers']),'Unexpected scroll in sample')
        ensure(m['black']=='rgb(0, 0, 0)','Nonblack body')
        for c in m['controls']:
            ensure(c['width']>=48 and c['height']>=48,'Small simulated control')
            ensure(c['y']>=29 and c['bottom']<=x['height']-20,'Unsafe simulated control')
            controls+=1
        if '/home_comparison_' not in x['destination']:
            for t in m['textBounds']:
                ensure(t['x']>=0 and t['right']<=x['width']+.01 and t['y']>=29 and t['bottom']<=x['height']-20,'Text outside safe viewport '+x['destination'])
        for t in m.get('localContrast',[]):
            ensure(t['minimumRatio']>=t['threshold'],'Text contrast '+t['text'])
            text.append(t['minimumRatio'])
        if re.search(r'/(home|hear|shape|share)_\d+_font_',x['destination']):primary+=1
        im=Image.open(ROOT/x['destination']).convert('RGB')
        ensure(im.size==(x['width'],x['height']),'Screenshot size mismatch')
        if re.search(r'/(home|hear|shape|share|templates|composer)_\d+_',x['destination']):
            for point in [(0,0),(x['width']-1,0),(0,x['height']-1),(x['width']-1,x['height']-1),(0,100)]:
                ensure(im.getpixel(point)==(0,0,0),'Black shell pixel mismatch')
    ensure(primary==16,'Missing mandatory Home/onboarding matrix')
    ensure(len(b['webpDecode'])==7 and all(x['corner'][3]==0 for x in b['webpDecode']),'Independent alpha decode failed')
    ensure(all(x=='block' for x in b['toggleCheck']['before']) and all(x=='none' for x in b['toggleCheck']['after']) and b['toggleCheck']['restored']=='Atmosphere: ON','Toggle failed')
    # Each ON/OFF pair must differ while system/copy zones stay black.
    differences=[]
    for name in ['home','hear','shape','share']:
        from PIL import ImageChops
        on=Image.open(P/f'{name}_393_font_100.png').convert('RGB');off=Image.open(P/f'{name}_393_atmos_off.png').convert('RGB')
        box=ImageChops.difference(on,off).getbbox();ensure(box is not None,'Atmosphere toggle has no visual effect')
        differences.append({'screen':name,'changed_pixel_bbox':box})
    return b,{'captures':len(b['results']),'primary_matrix':primary,'text_rectangles':len(text),'minimum_local_contrast':min(text),'controls_checked':controls,'overflows':0,'atmosphere_on_off':differences,'status':'PASS'}

def requirements():
    s=(ROOT/'docs/drafts/v1_1/03_SRD_PRODUCT_REQUIREMENTS_v1.1.md').read_text(encoding='utf-8')
    u=(ROOT/UX).read_bytes();prefix=u[:INITIAL[UX]['bytes']].decode('utf-8')
    current=u.decode('utf-8')
    pattern=lambda name,text:sorted(set(re.findall(r'^\|\s*('+name+r'-\d+)\s*\|',text,re.M)))
    out={name:pattern(name,text) for name,text in [('FR',s),('NFR',s),('UX',current)]}
    ensure([len(out[x]) for x in ['FR','NFR','UX']]==[46,16,19],'Requirement ID counts changed')
    ensure(pattern('UX',prefix)==out['UX'],'UX IDs changed')
    return {**out,'status':'PASS; unchanged sets; SRD itself is hash-protected'}

def late_reference():
    audit=json.loads((R/'LATE_OWNER_REFERENCE_INPUT.json').read_text(encoding='utf-8'))
    p=ROOT/audit['path'];b=p.read_bytes()
    ensure(len(b)==audit['bytes'] and sha(b)==audit['sha256'],'Read-only late reference changed')
    ensure(audit['path']=='design/reference/competitor/KINET DEISNG COMPOTITOR.zip','Unexpected excluded input path')
    with zipfile.ZipFile(p) as archive:
        ensure(archive.testzip() is None,'Reference archive CRC')
        ensure(len(audit['members'])==17 and len(archive.namelist())==17,'Reference inventory changed')
        for row in audit['members']:
            data=archive.read(row['name'])
            ensure(sha(data)==row['sha256'] and len(data)==row['bytes'],'Reference member changed')
            im=Image.open(io.BytesIO(data));im.load()
            ensure(im.size==(row['width'],row['height']),'Reference image dimensions')
    return audit

def delta_files():
    found=[]
    for p in ROOT.rglob('*'):
        if not p.is_file() or p==Z:continue
        name=rel(p)
        # A single observed late reference is an external read-only input, not our output.
        # Exclusion is tied to its exact path, bytes, SHA and member checks above.
        if name=='design/reference/competitor/KINET DEISNG COMPOTITOR.zip':continue
        if name not in INITIAL or sha(p.read_bytes())!=INITIAL[name]['sha256']:found.append(p)
    return sorted(found,key=rel)

def links(files):
    checked=0
    for p in files:
        if p.suffix.lower() not in ['.md','.html','.py','.mjs','.json','.csv']:continue
        text=p.read_text(encoding='utf-8-sig');ensure('\ufffd' not in text,'Replacement character '+str(p))
        if p.suffix!='.md':continue
        for target in re.findall(r'\[[^\]]+\]\(([^)]+)\)',text):
            if target.startswith(('http:','https:','#','data:')):continue
            target=target.split('#')[0]
            ensure((p.parent/target).exists(),'Missing link '+str(p)+' -> '+target);checked+=1
    return checked

def register(source_rows):
    regs=[]
    for p in sorted((ROOT/'design').rglob('*')):
        if not p.is_file() or rel(p) in INITIAL:continue
        if p.suffix not in ['.svg','.webp','.png']:continue
        im=None
        if p.suffix!='.svg':im=Image.open(p);im.load()
        source=next((x for x in source_rows if x['path']==rel(p)),None)
        regs.append({'path':rel(p),'kind':'EDITABLE_MASTER' if p.suffix=='.svg' else ('DERIVED_WEBP' if p.suffix=='.webp' else 'QA_ONLY_PNG'),'width':source['width'] if source else im.width,'height':source['height'] if source else im.height,'bytes':p.stat().st_size,'sha256':sha(p.read_bytes()),'status':'OWNER_REVIEW; no native UAT'})
    csvwrite(R/'COMPLETE_ASSET_REGISTER.csv',regs)
    return regs

def report(source_rows,exports,browser_summary,assets):
    total=sum(int(r['bytes']) for r in exports)
    table='\n'.join(f"| {Path(r['path']).name} | {r['width']}×{r['height']} | {r['bytes']} | {r['alpha_min']}–{r['alpha_max']} | {r['decoded_rgba_bytes']} |" for r in exports)
    put('docs/reports/phase_00b_02/01_PHASE_00B_02_REPORT.md',f'''# PHASE 00B-02 — PARTIAL / OWNER_UAT_PENDING

Kinetic Music: Pendulum · 12 November 2026 (Asia/Jakarta).

Automated asset/layout checks: **PASS** in [VALIDATION_RESULTS.json](VALIDATION_RESULTS.json). Overall phase: **PARTIAL** until owner visual acceptance. The output is design candidates and static browser evidence, not native implementation.

## Authority, baseline and scope

The current owner request “jalankan dengan presisi” adopts the supplied prompt specifically for 00B-02. [Verbatim prompt](OWNER_PHASE_PROMPT.md) is a bounded task specification, not authority for unrelated actions. Historical AGENTS/README/authority wording still names 00C-00; this is documented in [ADR proposal](../../drafts/v1_1/ADR_00B_02_LOCALIZED_PLASMA_ATMOSPHERE.md), without changing active authority or signing prior UAT.

Root: D:\\PROJECT\\KINETIC_PENDULUM. Initial inventory **98 files**; **NO_GIT_REPO**, no HEAD. [Baseline](BASELINE_INVENTORY.json) records every original hash/size. All **97** protected files remain byte-identical, including all authority/reference/prior 00B-01 reports, original three masters and existing ZIPs. The sole modified baseline file is UX v1.1 with a strictly appended OWNER_REVIEW section; its entire initial byte prefix is preserved. [Comparison](PROTECTED_HASH_COMPARISON.csv). No files deleted; no Git init/commit/push/reset/clean.

Competitor ZIP: absent at preflight, then discovered as a late read-only reference after first archive closure. All 17 JPEGs were decoded and directly visually inspected; [late reference review](07_REFERENCE_REVIEW.md) and exact input/member audit distinguish static evidence from runtime claims. Its original archive/media remain unchanged and excluded from DELTA. Existing R4 Home/Composer imagery and R4 HTML/system/asset specs were also reviewed.

## Changes and files

Seven new editable SVG candidates: home_plasma_atmosphere (1080×1400), onboarding_plasma_atmosphere (1080×1600), home_create_hero and home_creations (1024×640), onboard_shape_sound and onboard_share_creation (1080×1270), plus a separate onboard_hear_motion_cinematic_proposal (1080×1270). Original Templates and Hear Motion masters remain unchanged. The variation retains original Hear Motion path geometry, removes only its opaque underlay, namespaces IDs and adds a fading violet depth field; owner adoption pending.

15 genuine lossless WebPs, totaling **{total:,} bytes**. Full-size plus 720px overlay/onboarding and 512px Home derivatives; one explicitly opaque 720px derivative of unchanged Hear Motion. All new masters and their exports are transparent, with alpha zero at every outer border. No text is rendered inside assets. [Export register](ASSET_EXPORT_REGISTER.csv) records source, dimensions, bytes, alpha, memory and SHA-256; [complete asset register](COMPLETE_ASSET_REGISTER.csv) lists all {len(assets)} actual new SVG/WebP/PNG assets.

Review: [standalone offline HTML](../../../design/inventory/PHASE_00B_02_PREMIUM_PLASMA_REVIEW.html), [contact sheet](../../../design/inventory/PHASE_00B_02_CONTACT_SHEET.png), 33 browser captures plus four exact screenshot-derived card crops. True before images are embedded existing 00B-01 Home screenshots, not recreated approximations. Home retains their screen text and frame sizes; artwork/layout and CTA text color change deliberately. No fake P2 entry or fifth navigation card. All three onboarding stories at both widths/scales; Templates and Composer explicitly static simulations. Composer gets no atmosphere overlay. [QA](02_VISUAL_COMPARISON_QA.md).

New [P1 checklist](../../../design/inventory/PHASE_00B_02_P1_FOUNDATION_CHECKLIST.md) distinguishes native primitives/common icons, specialized vectors, deferred states/patterns/fonts/Lottie/brand/store/P2 work. [Rights supplement](../../../design/inventory/PHASE_00B_02_RIGHTS_AND_DERIVATION.md) and reproducible scripts specify exact derivation; no font download, third-party art import or paid API.

## Evidence, limits and issues

Executed source XML/viewBox/reference/ID checks; Edge transparent PNG rendering; Pillow WebP signature/decode/alpha and full-size lossless equality; independent browser decode; exact black exterior checks; 360/393dp 1.0×/1.3× DOM/page/control/text bounds; ON/OFF visual differences and functional review toggle; {browser_summary['text_rectangles']} text-background rectangle contrast samples (minimum {browser_summary['minimum_local_contrast']}:1); all 46 FR / 16 NFR / 19 UX IDs preserved; UTF-8/local links; protected hashes; closed ZIP CRC/path/unique membership/hash/size/on-disk DELTA equality. Commands, observed results and limitations in [QA](02_VISUAL_COMPARISON_QA.md) and validator output.

Initial 360dp/1.3× Home scroll and contact-sheet/footer bounds were corrected; final captures contain no measured overflow. CTA text is black to improve contrast over unchanged magenta/violet. Screen text remains separate HTML; system bars/nav stay black. No source Templates revision was needed.

Outstanding: owner visual preference and banding review PENDING, competitor comparison limited to 17 supplied static images (no Composer/export runtime evidence), final mark/other P1 inventory unresolved, native memory/performance/glyph/inset behavior unmeasured. Full-size alpha overlays cost up to 6.59 MiB decoded; smaller variants and static gradient/off fallback are specified in [integration notes](05_ANDROID_INTEGRATION_NOTES.md). Localized atmosphere is OWNER_REVIEW, not a locked R4 replacement. These are material limits, not automated failures.

**NOT RUN / NOT COMPILED:** Android/Gradle/Kotlin builds, lint/JVM/instrumentation, emulator/device UAT, native rendering/performance/audio clock, WAV/MP4, locale/glyph/IME/TalkBack tests. No translated catalogs or verified translations. Planned roster only: en, de-DE, fr-FR, es-ES, ja-JP, ko-KR, pt-BR, zh-Hant.

## Delivery / owner gate

[DELTA manifest](DELTA_MANIFEST.csv) and D:\\PROJECT\\KINETIC_PENDULUM\\handover\\phase_00b_02\\PHASE_00B_02_PREMIUM_PLASMA_ASSETS_DELTA.zip contain only phase changes, preserving project-relative paths. Manifest excludes its own hash row and ZIP container to avoid recursive hashes; manifest itself is included once. Exact closed ZIP bytes/SHA-256 and verification are emitted by the validator after closure and supplied in the final handover message. No unchanged historical source or competitor media is bundled. On-disk DELTA equality explicitly excludes the one late read-only reference archive, pinned by exact path/bytes/SHA and all 17 member hashes. Initial protected-file baseline remains unchanged.

[Owner UAT](04_OWNER_UAT_CHECKLIST.md): every verdict PENDING. [Next gate](06_NEXT_PHASE_GATE.md) is a proposal only. **STOP at 00B-02 handover.**
''')
    put('docs/reports/phase_00b_02/02_VISUAL_COMPARISON_QA.md',f'''# Visual comparison QA — 00B-02

Automated design evidence **PASS**; owner visual acceptance **PENDING**. Browser screenshots are static simulations, not Android UAT.

## What was actually executed

```powershell
Set-Location -LiteralPath 'D:\\PROJECT\\KINETIC_PENDULUM'
py docs\\reports\\phase_00b_02\\author_phase_00b_02.py sources
node docs\\reports\\phase_00b_02\\render_phase_00b_02.mjs assets
py docs\\reports\\phase_00b_02\\author_phase_00b_02.py exports
py docs\\reports\\phase_00b_02\\build_preview.py
node docs\\reports\\phase_00b_02\\render_phase_00b_02.mjs previews
py docs\\reports\\phase_00b_02\\validate_phase_00b_02.py --package
py docs\\reports\\phase_00b_02\\validate_phase_00b_02.py --verify
```

Existing toolchain: Python 3.13.15, Pillow 12.3.0, bundled WebP {features.version('webp')}; Node v24.20.0 / Edge 157.0.4341.46 per browser JSON. No new dependency installed. No Android toolchain used. Scripts write only phase candidate/evidence paths except the explicitly appended UX proposal. Re-running author/render changes evidence; repackage only after all edits are complete.

| Executed check | Expected / final observed | Evidence |
|---|---|---|
| SVG structure / original sources | 7 finite editable viewBoxes, unique namespaced IDs, resolved internal references; no rendered text/script/raster/external link | SOURCE_VALIDATION.json |
| Actual alpha WebP | RIFF/WEBP + real decode; full-size pixels exactly match rendered RGBA PNG; alpha zero at all new-master outer borders | ASSET_EXPORT_REGISTER.csv / SOURCE_VALIDATION.json |
| Independent WebP reader | Browser Image.decode + canvas corner alpha 0 for all 7 full-size exports | BROWSER_PREVIEWS_RESULTS.json |
| Black shell | #000000 body and screenshot corner/side samples; all artwork exterior composites exactly black | VALIDATION_RESULTS.json |
| Mandatory primary matrix | 16 Home/onboarding screens = 4 screens × 2 widths × 2 font scales; zero measured text, page or scroll overflow | BROWSER_PREVIEWS_RESULTS.json |
| Other captures | 8 Templates/Composer width/scale simulations + 4 true before/after comparisons + 4 atmosphere-OFF + contact sheet = 33 captures total | Browser JSON / preview PNGs |
| Exact card crops | 4 pixel crops from final Home capture; floor/ceil bounds include fractional CSS edge coverage | EXACT_CARD_CROPS.json |
| Control/safe-area simulation | {browser_summary['controls_checked']} measured button instances >=48×48; top >=29px and bottom reserve >=20px | Browser JSON |
| Local contrast | {browser_summary['text_rectangles']} text range rectangles; text paint removed only for background capture; conservative minimum {browser_summary['minimum_local_contrast']}:1, meets 4.5 small / 3 large thresholds | Browser JSON localContrast |
| Atmosphere ON/OFF | Actual overlay display toggle tested; each screen pair has changed pixels in recorded bbox; focal art remains | Browser JSON toggleCheck / VALIDATION_RESULTS.json |
| Preservation | 97 unchanged hashes; UX original bytes preserved as prefix; 46 FR/16 NFR/19 UX retained | Protected CSV / REQUIREMENT_ID_COMPARISON.json |
| Closed ZIP | CRC, traversal/drive/absolute path rejection, unique exact members, every SHA/size and disk DELTA equality | --package / --verify terminal results |

Before/after comparisons: [360dp 1.0×](../../../design/export/previews/phase_00b_02/home_comparison_360_font_100.png), [360dp 1.3×](../../../design/export/previews/phase_00b_02/home_comparison_360_font_130.png), [393dp 1.0×](../../../design/export/previews/phase_00b_02/home_comparison_393_font_100.png), [393dp 1.3×](../../../design/export/previews/phase_00b_02/home_comparison_393_font_130.png). Before panels embed exact historical PNG pixels; their pre-existing contrast is not retroactively passed. After keeps the same Home words and widths/heights, adds focal/card/atmosphere art, slightly changes spacing and uses black CTA text. Brand subtitle scales with the simulated font setting.

Codex visually inspected: full contact sheet, before/after at 360dp/1.3×, final 360dp/1.3× Home, all three onboarding stories (including Share at 393dp), and Composer/reference evidence. New card art communicates stored melody through layered frames/bookmark; Shape links trajectory to parameter marks; Share links a portrait composition frame to an outward arrow. Sharp cores retain legibility over dim violet depth; cyan supplies counter-light; gold stays rare. Actual aesthetic acceptance is the owner's decision.

Initial preview exposed 11px of scroll at 360dp/1.3× and contact-sheet footer extent. Hero height was reduced by 20px, capture canvases expanded to include all review labels/footer, then all captures regenerated. A hard-edged low-opacity disk in the first Hear variation was replaced with a fading radial field before final export. Final measured overflow is zero. No native claims follow from these browser corrections.

Sampling limits: alpha-zero source borders and black exterior samples prove those defined regions, not every visual quality judgment. Conservative local-background samples use source foreground color and browser compositing, excluding antialias edge pixels and testing only tagged visible preview text. Status glyphs and real Android dynamic text/semantics/system inset variations are not accessibility certified. Rounded review frames/contact labels are not application chrome. Controls are inert. Locales are plan-only; native reviewer tests NOT RUN. Direct competitor visual review was completed after the late archive appeared; see [reference review](07_REFERENCE_REVIEW.md). It supplies static Home/onboarding/Templates/camera examples only, not runtime or Composer/export evidence. The first read-only ZIP verification correctly rejected this unexpected new input; the final verifier excludes only its exact pinned path/hash while preserving it unchanged. Packaging also rejected UTF-16 console logs produced by PowerShell redirection; those new evidence logs were normalized to UTF-8. Composer lower safe-area pixels initially exposed the control-panel surface; a 24px black reserve was added and all preview/contrast checks re-run.
''')
    put('docs/reports/phase_00b_02/03_ASSET_PRODUCTION_REGISTER.md',f'''# Asset production register — 00B-02

**OWNER_REVIEW.** Seven editable masters, 15 WebPs. Detailed machine records: [complete SVG/WebP/PNG register](COMPLETE_ASSET_REGISTER.csv), [export derivation register](ASSET_EXPORT_REGISTER.csv), [source alpha/XML checks](SOURCE_VALIDATION.json), [source map](../../../design/inventory/PHASE_00B_02_SOURCE_MAP.json). Every actual asset has bytes, dimensions and SHA-256; full DELTA file hashes are in [manifest](DELTA_MANIFEST.csv).

| WebP | Pixels | Encoded bytes | Actual alpha min–max | RGBA decode bytes |
|---|---|---:|---|---:|
{table}

No Templates revision; its original 1024×640 master/export is referenced directly. Hear Motion original remains untouched, with an explicitly optional transparent candidate and a separate smaller opaque export. New-master outer borders all have alpha=0. Lossless alpha exports prioritize smooth low-opacity glow without introducing compression banding; perceptual quality remains owner review. QA PNGs must not be copied as runtime assets.

Derived PNG screenshots and 4 exact crop sizes are recorded in COMPLETE_ASSET_REGISTER.csv. SVG source metadata contains names/descriptions only; no rendered language strings. Preview English is separate UI. No imagegen/stock/competitor inputs, no font binaries and no new third-party dependency. [Provenance and exact variation changes](../../../design/inventory/PHASE_00B_02_RIGHTS_AND_DERIVATION.md). [Remaining P1 checklist](../../../design/inventory/PHASE_00B_02_P1_FOUNDATION_CHECKLIST.md) is inventory only, not produced features.
''')
    put('docs/reports/phase_00b_02/04_OWNER_UAT_CHECKLIST.md','''# Owner UAT — 00B-02 / every verdict PENDING

No native APK/device is needed for this visual review. Browser acceptance does not approve native UX, timing or performance.

1. PENDING — Open `D:\\PROJECT\\KINETIC_PENDULUM\\design\\inventory\\PHASE_00B_02_PREMIUM_PLASMA_REVIEW.html` in Edge. Select 360/393 and text 1.0×/1.3×. Compare the actual before image and Premium Plasma Home: hero, Create CTA, Templates and My Creations must be distinct and readable.
2. PENDING — Toggle Atmosphere OFF/ON. Confirm the shell/system/nav stay exact black and the effect remains local. Focal pendulum > CTA > cards > atmosphere should stay clear, with no wallpaper/noise/stars or distracting excessive bloom.
3. PENDING — Review all three onboarding stories at both widths/scales. Confirm semantic clarity, legibility, top focal point, no cut glow and clear text-safe lower region. Accept or reject the optional Hear Motion cinematic candidate separately; original source remains available.
4. PENDING — Inspect `design\\inventory\\PHASE_00B_02_CONTACT_SHEET.png` and exact Home crops under `design\\export\\previews\\phase_00b_02`. Review smooth alpha fade/banding at actual size. Confirm the original Templates art needs no revision.
5. PENDING — Inspect the explicitly static Templates and Composer samples. Composer receives no atmosphere overlay; runtime events/performance are NOT demonstrated. Confirm no unimplemented Songs/Hand Music entry is shown.
6. PENDING — Review provenance/register/checklist, proposed memory/fallback notes and appended UX/ADR. Accept/revise the localized atmosphere contract without promoting all SRD/UX screens to LOCKED. Eight locales remain planning only; no translation or native-language UAT passed.
7. PENDING — Run the read-only verifier and compare the final handover SHA-256. Confirm 97 original files unchanged plus one append-only UX proposal, safe exact DELTA membership and no competitor/history dump.

```powershell
Set-Location -LiteralPath 'D:\\PROJECT\\KINETIC_PENDULUM'
py docs\\reports\\phase_00b_02\\validate_phase_00b_02.py --verify
Get-FileHash -Algorithm SHA256 -LiteralPath 'handover\\phase_00b_02\\PHASE_00B_02_PREMIUM_PLASMA_ASSETS_DELTA.zip'
```

Owner verdict: **PENDING (PASS / PARTIAL / FAIL)**. Revisions: PENDING. Native/emulator UAT: NOT RUN. Next phase authorization: NOT GIVEN. Git commit/push: NOT AUTHORIZED.
''')
    put('docs/reports/phase_00b_02/05_ANDROID_INTEGRATION_NOTES.md','''# Android integration notes — proposal only / OWNER_REVIEW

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
''')
    put('docs/reports/phase_00b_02/06_NEXT_PHASE_GATE.md','''# Next phase gate — STOP after 00B-02

Current deliverable: automated asset evidence PASS; phase **PARTIAL / OWNER_UAT_PENDING**. Review Home before/after, onboarding set, contact sheet, atmosphere ON/OFF, provenance, localized-atmosphere ADR and P1 checklist. Record owner PASS/PARTIAL/FAIL and requested revisions before freezing candidates.

Do not infer 00B-01 mark/contact-sheet sign-off from this phase's execution. Earlier pending choices remain pending. The late 17-image reference is audited and excluded from outputs; no Composer/export runtime evidence is invented. Eight locale catalogs and native reviewers remain absent.

Recommended next proposal after owner visual review: reconcile APP/TECH/ENG/RENDER/EXPORT/UX decisions and separately authorize **01A MUSIC CLOCK SPIKE** if design assets are sufficient. That phase may create minimal native implementation only under its own approved prompt. Optional P1 icon/state/font batches should be separately scoped and should not delay engine feasibility by default. Neither recommendation is authorization.

No further asset batch, Kotlin/Compose/Gradle, build/APK, soundbank, MediaPipe, AdMob, translation production, Git init/commit or push is authorized here. No background continuation after handover. Owner must explicitly authorize the next phase and any Git checkpoint.
''')

def package():
    late_reference();protect=protected();sources,exports=asset_checks();browser,summary=browser_checks();req=requirements()
    crop_cards(browser);assets=register(sources)
    dump(R/'SOURCE_VALIDATION.json',sources);dump(R/'REQUIREMENT_ID_COMPARISON.json',req)
    csvwrite(R/'PROTECTED_HASH_COMPARISON.csv',protect)
    report(sources,exports,summary,assets)
    result={'phase':'00B-02','automated_asset_status':'PASS','phase_status':'PARTIAL','owner_visual_acceptance':'PENDING','git':'NO_GIT_REPO','baseline_files':len(protect),'unchanged_baseline_files':97,'modified_baseline_files':{UX:'APPEND_ONLY'},'new_masters':len(sources),'webp_exports':len(exports),'browser':summary,'requirements':{k:len(req[k]) for k in ['FR','NFR','UX']},'native_build_compilation_execution':'NOT RUN / NOT COMPILED','device_emulator_UAT':'NOT RUN','competitor_visual_comparison':'17 late-arriving JPEGs directly inspected; static evidence only; reference ZIP excluded and hash-pinned','zip_validation':'Executed after closure; emitted by --package/--verify, not self-hashed into this file'}
    dump(R/'VALIDATION_RESULTS.json',result)
    files=delta_files()
    ensure(not any(rel(p).startswith(('app/','.git/')) or p.suffix in ['.kt','.kts','.apk','.ogg','.ttf','.otf','.aar'] or p.name.startswith(('gradle','settings.gradle')) for p in files),'Out of scope production file')
    for p in files:ensure('competitor' not in rel(p).lower(),'Competitor file in delta')
    records=[{'path':rel(p),'action':'MODIFY' if rel(p) in INITIAL else 'ADD','sha256':sha(p.read_bytes()),'bytes':p.stat().st_size,'reason':'Append-only OWNER_REVIEW visual proposal' if rel(p)==UX else '00B-02 original candidate, derivation, review or validation evidence'} for p in files if p!=MANIFEST]
    csvwrite(MANIFEST,records)
    links(delta_files())
    Z.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(Z,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as archive:
        for p in delta_files():archive.write(p,rel(p))
    return verify()

def verify():
    reference=late_reference();protected();asset_checks();_,summary=browser_checks();requirements()
    records=rows(MANIFEST);expected={r['path']:r for r in records}
    ensure(len(expected)==len(records),'Duplicate manifest row')
    disk={rel(p) for p in delta_files()};want=set(expected)|{rel(MANIFEST)}
    ensure(disk==want,'On-disk delta differs from manifest '+str(disk^want))
    with zipfile.ZipFile(Z) as archive:
        names=archive.namelist();ensure(len(names)==len(set(names)),'Duplicate ZIP member')
        ensure(set(names)==want,'ZIP membership mismatch')
        for name in names:
            pure=PurePosixPath(name)
            ensure(not pure.is_absolute() and '..' not in pure.parts and ':' not in name and '\\' not in name,'Unsafe ZIP path')
            ensure(archive.read(name)==(ROOT/name).read_bytes(),'ZIP/disk bytes mismatch '+name)
            if name in expected:
                b=archive.read(name);row=expected[name]
                ensure(len(b)==int(row['bytes']) and sha(b)==row['sha256'],'Manifest bytes/hash mismatch '+name)
        ensure(archive.testzip() is None,'ZIP CRC failure')
    n=links(delta_files())
    return {'status':'PASS','phase':'00B-02 PARTIAL / OWNER_UAT_PENDING','zip':str(Z),'zip_bytes':Z.stat().st_size,'zip_sha256':sha(Z.read_bytes()),'zip_members':len(names),'delta_adds':sum(x['action']=='ADD' for x in records),'delta_modifications':sum(x['action']=='MODIFY' for x in records),'crc_safe_paths_unique_members_hash_size_disk_delta':'PASS','late_readonly_reference_excluded':{'path':reference['path'],'sha256':reference['sha256'],'image_count':17,'preserved':True},'local_links_checked':n,'git':'NO_GIT_REPO','browser':summary}

if __name__=='__main__':
    try:
        ensure(sys.argv[1] in ['--package','--verify'],'Use --package or --verify')
        result=package() if sys.argv[1]=='--package' else verify()
        print(json.dumps(result,indent=2))
    except Exception as e:
        print('FAIL: '+str(e),file=sys.stderr);raise
