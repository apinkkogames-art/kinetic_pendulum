"""Design/docs checks and changed-files-only ZIP. Run from project root.
--exports: derive exact WebP exports from Chromium PNG reference renders.
--package: validate, write evidence/register/manifest and create+verify DELTA.
--verify: read-only revalidation of content and closed archive.
"""
import argparse
import csv
import hashlib
import json
import math
import platform
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path, PurePosixPath
from PIL import Image, ImageChops, features, __version__ as PIL_VERSION

ROOT = Path(__file__).resolve().parents[3]
REPORT = ROOT/'docs/reports/phase_00b_01'
MANIFEST = REPORT/'DELTA_MANIFEST.csv'
ZIP = ROOT/'handover/phase_00b_01/PHASE_00B_01_ASSETS_AND_L10N_DELTA.zip'
BASELINE = json.loads((REPORT/'BASELINE_INVENTORY.json').read_text(encoding='utf-8'))
BEFORE = {r['path']:r for r in BASELINE['files']}
NS = '{http://www.w3.org/2000/svg}'
MASTERS = {
    'design/source/brand/kinetic_music_mark.svg':(512,512),
    'design/source/home/home_templates.svg':(1024,640),
    'design/source/onboarding/onboard_hear_motion.svg':(1080,1270),
}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def write_json(path, data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')

def write_csv(path, rows, columns):
    with path.open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=columns)
        writer.writeheader(); writer.writerows(rows)

def derive_exports():
    out=ROOT/'design/export/webp';out.mkdir(parents=True,exist_ok=True)
    for name in ['home_templates','onboard_hear_motion']:
        with Image.open(ROOT/f'design/export/previews/{name}_render.png') as source:
            image=source.convert('RGB')
            image.save(out/f'{name}.webp',format='WEBP',lossless=True,method=6)
            if name=='home_templates':
                image.resize((512,320),Image.Resampling.LANCZOS).save(out/'home_templates_512.webp',format='WEBP',lossless=True,method=6)

def table_rows(text, prefix):
    rows={}
    for line in text.splitlines():
        m=re.match(r'\| ('+prefix+r'-\d+) \|',line)
        if m:
            assert m[1] not in rows, f'Duplicate ID {m[1]}'
            rows[m[1]]=line
    return rows

def check_content(allow_pending_evidence=False):
    results=[]
    def check(name, details):
        results.append({'test':name,'result':'PASS','details':details})
    assert str(ROOT).lower()==r'D:\PROJECT\KINETIC_PENDULUM'.lower()
    assert BASELINE['git']=='NO_GIT_REPO' and not (ROOT/'.git').exists()
    check('Workspace and Git',{'root':str(ROOT),'git':'NO_GIT_REPO'})
    protected=[]
    for name,before in BEFORE.items():
        p=ROOT/name
        assert p.is_file(),f'Missing baseline file {name}'
        current=sha(p.read_bytes())
        assert current==before['sha256'] and p.stat().st_size==before['bytes'],f'Baseline changed {name}'
        protected.append({'path':name,'original_sha256':before['sha256'],'current_sha256':current,'bytes':p.stat().st_size,'result':'UNCHANGED'})
    check('Pre-existing files preserved',{'count':len(protected),'mismatch':0,'details_file':'PROTECTED_HASH_COMPARISON.csv'})
    prompt=ROOT/'codex/prompts/PHASE_00B_01_HYPER_MAGENTA_ASSETS_GLOBAL_MARKETS_R2.md'
    assert sha(prompt.read_bytes())==BASELINE['prompt_sha256']
    check('Verbatim task prompt',{'sha256':BASELINE['prompt_sha256']})
    actual={p.relative_to(ROOT).as_posix() for p in (ROOT/'design/source').rglob('*.svg')}
    assert actual==set(MASTERS),actual
    distinct=set()
    for name,size in MASTERS.items():
        data=(ROOT/name).read_bytes(); text=data.decode('utf-8'); svg=ET.fromstring(data)
        assert svg.tag==NS+'svg'
        vb=[float(x) for x in svg.get('viewBox').split()]
        assert len(vb)==4 and all(math.isfinite(x) for x in vb) and vb==[0,0,*size]
        assert (int(svg.get('width')),int(svg.get('height')))==size
        elements=list(svg.iter()); ids=[e.get('id') for e in elements if e.get('id')]
        assert len(ids)==len(set(ids))
        geometry=[e for e in elements if e.tag in [NS+t for t in ['path','circle','ellipse']]]
        assert len(geometry)>=5
        for e in elements:
            assert e.tag not in [NS+t for t in ['text','image','script','foreignObject','animate','animateTransform','style']]
            for key,val in e.attrib.items():
                assert not key.lower().endswith('href') and not key.lower().startswith('on')
                assert not re.search(r'(?i)(https?:|data:|file:|nan|infinity)',val)
                for ref in re.findall(r'url\(([^)]+)\)',val):assert ref.startswith('#') and ref[1:] in ids
        underlay=next(e for e in elements if e.get('id')=='black-underlay')
        assert underlay.get('fill')=='#000000'
        assert all(token in text for token in ['#000000','#FF2BB5','#19F1FF','#8854FF'])
        assert any(e.tag==NS+'feGaussianBlur' for e in elements)
        distinct.add(sha(data))
        check('SVG '+name,{'geometry_count':len(geometry),'viewBox':vb,'external_references':0,'rendered_text':0,'sha256':sha(data)})
    assert len(distinct)==3
    image_rows=[]
    expected={
        'kinetic_music_mark_512.png':(512,512),'kinetic_music_mark_48.png':(48,48),'kinetic_music_mark_24.png':(24,24),
        'home_templates_render.png':(1024,640),'onboard_hear_motion_render.png':(1080,1270),
    }
    for name,size in expected.items():
        p=ROOT/'design/export/previews'/name
        with Image.open(p) as source:
            assert source.format=='PNG' and source.size==size
            im=source.convert('RGB')
            sides=[im.crop((0,0,size[0],1)),im.crop((0,size[1]-1,size[0],size[1])),im.crop((0,0,1,size[1])),im.crop((size[0]-1,0,size[0],size[1]))]
            assert all(not edge.getbbox() for edge in sides),f'Clipped edge glow {name}'
            bright=im.point(lambda v:255 if v>16 else 0)
            bbox=bright.getbbox();assert bbox is not None
            margin=min(bbox[0],bbox[1],size[0]-bbox[2],size[1]-bbox[3])
            assert margin>0
            if name.startswith('kinetic_music_mark'):
                maximum=0
                for y in range(size[1]):
                    for x in range(size[0]):
                        if max(im.getpixel((x,y)))>32:
                            maximum=max(maximum,math.hypot(x+.5-size[0]/2,y+.5-size[1]/2))
                assert maximum<size[0]*.46, f'Mask safety {name}'
            image_rows.append({'path':p.relative_to(ROOT).as_posix(),'dimensions':size,'border_max':0,'visible_bbox_gt16':bbox,'margin_gt16':margin})
    for name,size in {'home_templates.webp':(1024,640),'home_templates_512.webp':(512,320),'onboard_hear_motion.webp':(1080,1270)}.items():
        p=ROOT/'design/export/webp'/name;data=p.read_bytes()
        assert data[:4]==b'RIFF' and data[8:12]==b'WEBP'
        with Image.open(p) as source:
            source.load();assert source.format=='WEBP' and source.size==size
            im=source.convert('RGB')
            assert source.convert('RGBA').getchannel('A').getextrema()==(255,255)
            base='home_templates' if name.startswith('home_templates') else 'onboard_hear_motion'
            reference=Image.open(ROOT/f'design/export/previews/{base}_render.png').convert('RGB')
            if size==(512,320):reference=reference.resize(size,Image.Resampling.LANCZOS)
            assert not ImageChops.difference(im,reference).getbbox(),f'Lossless mismatch {name}'
            assert all(im.getpixel(xy)==(0,0,0) for xy in [(0,0),(size[0]-1,0),(0,size[1]-1),(size[0]-1,size[1]-1)])
        image_rows.append({'path':p.relative_to(ROOT).as_posix(),'dimensions':size,'format':'WEBP','encoding':'lossless','opaque_black_safe':True,'pixel_delta_vs_reference':0})
    check('PNG dimensions, edge black, signature mask safety; lossless WebP',image_rows)
    assets=json.loads((REPORT/'BROWSER_ASSETS_RESULTS.json').read_text())
    previews=json.loads((REPORT/'BROWSER_PREVIEWS_RESULTS.json').read_text())
    for result in assets['results']+previews['results']:
        m=result['metrics'];assert m['black']=='rgb(0, 0, 0)' and not m['overflows']
        assert m['page'][0]<=result['width'] and m['page'][1]<=result['height']
        with Image.open(ROOT/result['destination']) as image:assert image.size==(result['width'],result['height'])
    assert len(previews['results'])==9
    assert len(previews['webpDecode'])==3
    assert {(x['width'],x['height']) for x in previews['webpDecode']}=={(1024,640),(512,320),(1080,1270)}
    assert all(x['pixel']==[0,0,0,255] for x in previews['webpDecode'])
    check('Independent browser WebP reader and static placements',{'browser':previews['version']['product'],'decoded_webp':3,'phone_composites':8,'contact_sheet':[1728,1720],'overflows':0,'native_claim':False})
    change_sets={}
    for basename,prefix,expected_count,allowed in [
        ('03_SRD_PRODUCT_REQUIREMENTS','FR',46,{'FR-001','FR-104'}),
        ('03_SRD_PRODUCT_REQUIREMENTS','NFR',16,{'NFR-16'}),
        ('06_UI_UX_DESIGN_SYSTEM_AND_SCREENS','UX',19,{'UX-01','UX-12'})]:
        old=(ROOT/f'docs/reference/design_pack_v1/docs/{basename}.md').read_text(encoding='utf-8')
        new=(ROOT/f'docs/drafts/v1_1/{basename}_v1.1.md').read_text(encoding='utf-8')
        before=table_rows(old,prefix);after=table_rows(new,prefix)
        assert len(before)==expected_count and before.keys()==after.keys()
        changed={key for key in before if before[key]!=after[key]};assert changed==allowed
        change_sets[prefix]={'count':len(after),'added':[],'removed':[],'renamed':[],'changed_rows':sorted(changed)}
    check('Complete draft ID sets and untouched unrelated rows',change_sets)
    localization=(ROOT/'docs/drafts/v1_1/LOCALIZATION_GLOBAL_MARKETS_SPEC.md').read_text(encoding='utf-8')
    states=[line for line in localization.splitlines() if '| MISSING | UNASSIGNED | NOT RUN | NO |' in line]
    assert len(states)==8
    assert all(s in localization for s in ['en-US','de-DE','fr-FR','es-ES','ja-JP','ko-KR','pt-BR','zh-Hant','NATIVE_REVIEWED','UAT_PASS','AppCompatActivity','Follow system','dirty','ar-XB','en-XA','Mainland China','Hong Kong','Taiwan'])
    check('Localization proposal and honest status matrix',{'target_families':8,'catalogs_missing':8,'native_reviews':0,'native_uat':'NOT RUN'})
    texts=[]
    for p in ROOT.rglob('*'):
        if p.is_file() and p.suffix in ['.md','.html','.svg','.json','.csv','.py','.mjs'] and p.relative_to(ROOT).as_posix() not in BEFORE:
            t=p.read_text(encoding='utf-8'); assert '\ufffd' not in t and '\x00' not in t,p
            texts.append(p.relative_to(ROOT).as_posix())
            if p.suffix=='.md':
                for target in re.findall(r'\[[^\]]+\]\(([^\s)]+)\)',t):
                    if '://' in target or target.startswith('#'):continue
                    target=target.split('#')[0]
                    resolved=(p.parent/target).resolve()
                    pending={REPORT/n for n in ['PROTECTED_HASH_COMPARISON.csv','06_VALIDATION_RESULTS.md','REQUIREMENT_ID_COMPARISON.json','DELTA_MANIFEST.csv']}
                    pending.add(ROOT/'design/inventory/ASSET_REGISTER.csv')
                    assert resolved.exists() or (allow_pending_evidence and resolved in pending),f'Broken link {p}: {target}'
    for p in ROOT.rglob('*'):
        if not p.is_file() or p.relative_to(ROOT).as_posix() in BEFORE:continue
        parts=p.relative_to(ROOT).parts
        assert parts[0] in ['design','docs','codex','handover'],p
        assert p.suffix not in ['.kt','.kts','.apk','.aab','.ogg','.wav','.mp4','.ttf','.otf'],p
        assert not any(x in parts for x in ['.git','.gradle','app','node_modules','__pycache__']),p
    check('UTF-8, local Markdown links, bounded non-Android scope',{'text_files_checked':len(texts),'android_files':0,'new_competitor_media':0})
    return results, protected

def asset_register():
    rows=[]
    for p in sorted((ROOT/'design').rglob('*')):
        if not p.is_file() or p.suffix not in ['.svg','.png','.webp']:continue
        name=p.relative_to(ROOT).as_posix()
        if name in BEFORE:continue
        if p.suffix=='.svg':
            width,height=MASTERS[name];source='ORIGINAL_CODEX_GEOMETRY';kind='EDITABLE_MASTER';method='hand-authored SVG paths and named groups; focused three-layer light'
        else:
            with Image.open(p) as im:width,height=im.size
            if 'kinetic_music_mark' in p.name:source='design/source/brand/kinetic_music_mark.svg'
            elif 'home_templates' in p.name:source='design/source/home/home_templates.svg'
            elif 'onboard_hear_motion' in p.name:source='design/source/onboarding/onboard_hear_motion.svg'
            else:source='design/inventory/PREVIEW_LAYOUTS.html + actual exported PNG/WebP assets'
            kind='REVIEW_COMPOSITE' if p.name.startswith(('home_360','home_393','onboarding_','ASSET_')) else 'DERIVED_EXPORT'
            method='Edge CDP PNG rasterization' if p.suffix=='.png' else 'Chromium SVG->PNG; Pillow lossless WebP method=6; independent Edge decode'
        rows.append({'path':name,'source':source,'license':'OWNER_PROJECT_ORIGINAL','width':width,'height':height,'bytes':p.stat().st_size,'type':kind,'provenance':method,'status':'PENDING_OWNER_REVIEW','sha256':sha(p.read_bytes()),'color_tokens':'#000000 #FF2BB5 #19F1FF #8854FF; #FFCF58 sparing onboarding accent'})
    for candidate in ['Android platform sans fallback','Noto Sans','Noto Sans JP','Noto Sans KR','Noto Sans TC']:
        rows.append({'path':'NOT_ACQUIRED: '+candidate,'source':'CANDIDATE_ONLY','license':'UNVERIFIED_NOT_BUNDLED','width':'','height':'','bytes':0,'type':'FONT_CANDIDATE','provenance':'No download; verify upstream license and glyph coverage before acquisition','status':'NOT_ACQUIRED','sha256':'','color_tokens':'N/A'})
    write_csv(ROOT/'design/inventory/ASSET_REGISTER.csv',rows,list(rows[0]))
    return rows

def changed_files():
    rows=[]
    for p in sorted(ROOT.rglob('*')):
        if not p.is_file() or p in [MANIFEST,ZIP]:continue
        name=p.relative_to(ROOT).as_posix();data=p.read_bytes();digest=sha(data)
        if name in BEFORE and digest==BEFORE[name]['sha256']:continue
        action='MODIFY' if name in BEFORE else 'ADD'
        if name.startswith('design/source/'):reason='Original editable visual sample'
        elif name.startswith('design/export/'):reason='Rendered sample/export or static placement QA'
        elif name.startswith('design/inventory/'):reason='Asset inventory, rights or review contact sheet'
        elif name.startswith('docs/drafts/'):reason='DRAFT_OWNER_REVIEW requirements/localization proposal'
        elif name.startswith('codex/prompts/'):reason='Verbatim owner-provided bounded phase specification'
        else:reason='Phase report, reproducible pipeline or validation evidence'
        rows.append({'path':name,'action':action,'sha256':digest,'bytes':len(data),'reason':reason})
    return rows

def verify_zip():
    rows=list(csv.DictReader(MANIFEST.open(encoding='utf-8',newline='')))
    assert rows==[{**r,'bytes':str(r['bytes'])} for r in changed_files()], 'Delta differs from current filesystem'
    expected={r['path'] for r in rows}|{MANIFEST.relative_to(ROOT).as_posix()}
    with zipfile.ZipFile(ZIP) as archive:
        names=archive.namelist();assert len(names)==len(set(names)) and set(names)==expected
        assert archive.testzip() is None
        for name in names:
            p=PurePosixPath(name)
            assert not p.is_absolute() and '..' not in p.parts and ':' not in name and '\\' not in name
            assert not any(part in ['.git','.gradle','node_modules','__pycache__'] for part in p.parts)
        for row in rows:
            data=archive.read(row['path']);assert sha(data)==row['sha256'] and len(data)==int(row['bytes'])
            assert data==(ROOT/row['path']).read_bytes()
        assert archive.read(MANIFEST.relative_to(ROOT).as_posix())==MANIFEST.read_bytes()
    return {'status':'PASS','path':ZIP.relative_to(ROOT).as_posix(),'payload_files':len(rows),'members':len(expected),'bytes':ZIP.stat().st_size,'sha256':sha(ZIP.read_bytes()),'crc':'PASS','membership':'CSV payload + manifest only','path_safety':'PASS','original_files_unchanged':len(BEFORE),'git':'NO_GIT_REPO'}

def package():
    results,protected=check_content(allow_pending_evidence=True)
    assets=asset_register()
    write_csv(REPORT/'PROTECTED_HASH_COMPARISON.csv',protected,list(protected[0]))
    write_json(REPORT/'VALIDATION_RESULTS.json',{'date':'2026-11-12 Asia/Jakarta','status':'PASS','python':sys.version,'platform':platform.platform(),'Pillow':PIL_VERSION,'WebP':features.version('webp'),'results':results})
    write_json(REPORT/'REQUIREMENT_ID_COMPARISON.json',next(x['details'] for x in results if x['test'].startswith('Complete draft')))
    # Written before closure; the same invocation aborts nonzero if archive checks fail.
    summary='\n'.join(f"| {r['test']} | PASS |" for r in results)
    (REPORT/'06_VALIDATION_RESULTS.md').write_text(f'''# Validation — phase 00B-01

Automated content checks: PASS. Detailed exact observations: [VALIDATION_RESULTS.json](VALIDATION_RESULTS.json), browser logs and protected-file hashes in this folder. Native and human-language gates remain NOT RUN / PENDING.

| Executed check | Result |
|---|---|
{summary}

Commands executed from D:\\PROJECT\\KINETIC_PENDULUM in PowerShell:

```powershell
node --version
py -c "import sys, PIL; from PIL import features; print(sys.version); print(PIL.__version__); print(features.check('webp'))"
node docs\\reports\\phase_00b_01\\render_phase_00b_01.mjs assets
py docs\\reports\\phase_00b_01\\author_phase_00b_01.py
py docs\\reports\\phase_00b_01\\validate_phase_00b_01.py --exports
node docs\\reports\\phase_00b_01\\render_phase_00b_01.mjs previews
py docs\\reports\\phase_00b_01\\validate_phase_00b_01.py --package
py docs\\reports\\phase_00b_01\\validate_phase_00b_01.py --verify
```

Python {platform.python_version()}, Pillow {PIL_VERSION}, bundled WebP {features.version('webp')}; Node/browser exact versions in BROWSER_ASSETS_RESULTS.json and BROWSER_PREVIEWS_RESULTS.json. WebP full-size pixels exactly match lossless reference PNG, and independent browser Image.decode/canvas readback succeeded. Opaque black-safe alpha is intentional. Original master count 3; asset register includes {len([r for r in assets if r['type']!='FONT_CANDIDATE'])} actual images and five unacquired font candidates.

Initial browser probes reported heading ink exceeding tight line boxes; final preview line height was increased and all eight final phone simulations plus contact sheet have zero measured overflow. Contact sheet viewport increased to include the complete footer. This is static English Windows/Chromium simulation, not Android font scaling/accessibility or translated-layout acceptance.

The first --package attempt stopped on a link to not-yet-generated PROTECTED_HASH_COMPARISON.csv before archive creation. Evidence generation order was corrected; the final strict link check runs after all referenced evidence and manifest exist. Subsequent package and read-only verification exited zero. No missing-link exception remains enabled for final verification.

Exploratory environment checks: git status/rev-parse reported no repository; Python websocket module unavailable (not used); no dedicated Inkscape/ImageMagick/resvg/FFmpeg/Gradle CLI selected. Existing Edge plus Node built-ins rendered real SVG blur successfully. No dependencies installed. Java was discovered but not executed for building. Web sources verified separately in OFFICIAL_REFERENCE_CHECK.md.

The --package invocation creates the CSV then ZIP and executes exact membership, duplicate/path traversal, CRC, each payload SHA-256/bytes, disk equality and changed-file inventory checks. --verify repeats read-only verification against the closed archive. Each exits nonzero on failure. Closed ZIP bytes/hash are printed after closure and reported outside the archive to avoid recursive self-hashing. Manifest excludes its own row and ZIP container; ZIP contains the manifest exactly once. No unchanged reference or prior ZIP is included.

NOT RUN: Android build/lint/JVM/instrumentation compilation or execution, emulator/physical-device UAT, native glyph/IME/locale/recreation/export/audio/GL tests, actual translated primary-flow screenshots, native linguistic review, trademark/competitor originality sign-off. Owner UAT remains PENDING. No native test was merely compiled or counted as executed.
''',encoding='utf-8',newline='\n')
    rows=changed_files();write_csv(MANIFEST,rows,['path','action','sha256','bytes','reason'])
    # All generated evidence and manifest now exist: strict link and scope check.
    check_content()
    ZIP.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(ZIP,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as archive:
        for row in rows:archive.write(ROOT/row['path'],row['path'])
        archive.write(MANIFEST,MANIFEST.relative_to(ROOT).as_posix())
    return verify_zip()

if __name__=='__main__':
    args=argparse.ArgumentParser();group=args.add_mutually_exclusive_group(required=True)
    group.add_argument('--exports',action='store_true');group.add_argument('--package',action='store_true');group.add_argument('--verify',action='store_true')
    options=args.parse_args()
    if options.exports:
        derive_exports();print('PASS: 3 genuine lossless WebP exports')
    elif options.package:print(json.dumps(package(),indent=2))
    else:
        checks,_=check_content();print(json.dumps({'content_checks':len(checks),**verify_zip()},indent=2))
