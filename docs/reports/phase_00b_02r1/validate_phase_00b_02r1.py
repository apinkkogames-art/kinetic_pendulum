"""Validate actual phase artifacts, then package and independently verify the closed DELTA."""
from pathlib import Path, PurePosixPath
import csv, hashlib, io, json, re, sys, zipfile, xml.etree.ElementTree as ET
from PIL import Image, ImageChops, features

ROOT=Path(__file__).resolve().parents[3]
REPORT=ROOT/'docs/reports/phase_00b_02r1'
ZIP=ROOT/'handover/phase_00b_02r1/PHASE_00B_02R1_PREMIUM_BACKGROUND_DELTA.zip'
MANIFEST=REPORT/'DELTA_MANIFEST.csv'
BASE=json.loads((REPORT/'BASELINE_INVENTORY.json').read_text(encoding='utf-8'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(name,obj): (REPORT/name).write_text(json.dumps(obj,indent=2)+'\n',encoding='utf-8')
def rel(p): return p.relative_to(ROOT).as_posix()
def check(ok,description):
    if not ok: raise AssertionError(description)

def protected():
    rows=[]
    for row in BASE['files']:
        p=ROOT/row['path'];check(p.is_file(),'Protected file missing: '+row['path'])
        actual=sha(p);check(actual==row['sha256'],'Protected file changed: '+row['path'])
        rows.append({**row,'current_sha256':actual,'result':'UNCHANGED'})
    return rows

def validate():
    preserved=protected()
    with (REPORT/'PROTECTED_HASH_COMPARISON.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['path','bytes','sha256','current_sha256','result']);w.writeheader();w.writerows(preserved)
    sources=json.loads((REPORT/'SOURCE_MAP.json').read_text(encoding='utf-8'))
    svgs=[];exports=[]
    for s in sources:
        p=ROOT/s['source'];text=p.read_text(encoding='utf-8');root=ET.fromstring(text)
        check(root.attrib['viewBox']=='0 0 1440 1800','viewBox')
        ids=[e.attrib['id'] for e in root.iter() if 'id' in e.attrib]
        check(len(ids)==len(set(ids)),'Duplicate SVG IDs')
        check(set(re.findall(r'url\(#([^\)]+)\)',text))<=set(ids),'Unresolved SVG references')
        tags=[e.tag.split('}')[-1] for e in root.iter()]
        check(not set(tags)&{'text','image','script','foreignObject','use'},'Non-geometric content')
        check('href=' not in text and not re.search(r'\b(?:NaN|Infinity)\b',text),'External/nonfinite SVG')
        svgs.append({'path':s['source'],'ids':len(ids),'paths':tags.count('path'),'rendered_text':0,'result':'PASS'})
        png=Image.open(ROOT/'design/export/previews/phase_00b_02r1'/ (s['name']+'_master_render.png')).convert('RGBA')
        for w in ([1440,720,512] if s['name'].startswith('home') else [1440,720]):
            path=ROOT/Path(s['export']).parent/(s['name']+('_full' if w==1440 else '_'+str(w))+'.webp')
            check(path.read_bytes()[:4]==b'RIFF' and path.read_bytes()[8:12]==b'WEBP','WebP signature')
            with Image.open(path) as reader:
                reader.load();check(reader.format=='WEBP','WebP decoder');im=reader.convert('RGBA')
            check(im.size==(w,round(w*1.25)),'Wrong dimensions')
            alpha=im.getchannel('A');check(alpha.getextrema()[0]==0 and alpha.getextrema()[1]>0,'Missing transparent light')
            borders=[alpha.crop((0,0,w,1)),alpha.crop((0,im.height-1,w,im.height)),alpha.crop((0,0,1,im.height)),alpha.crop((w-1,0,w,im.height))]
            check(all(b.getextrema()[1]==0 for b in borders),'Nontransparent border: '+str(path))
            expected=png if w==1440 else png.resize(im.size,Image.Resampling.LANCZOS)
            check(ImageChops.difference(im,expected).getbbox(alpha_only=False) is None,'Lossless pixels differ')
            exports.append({'path':rel(path),'source':s['source'],'width':w,'height':im.height,'bytes':path.stat().st_size,'rgba_bytes_estimate':w*im.height*4,'alpha_min':alpha.getextrema()[0],'alpha_max':alpha.getextrema()[1],'border_alpha':0,'lossless_pixels':'PASS','sha256':sha(path),'ownership':'Original project geometry','acceptance':'OWNER_REVIEW_PENDING'})
    check(len(svgs)==4 and len(exports)==9,'Required deliverable count')
    with (REPORT/'ASSET_REGISTER.csv').open('w',encoding='utf-8',newline='') as f:
        fields=list(exports[0]);w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(exports)
    write('SOURCE_VALIDATION.json',svgs)
    browser=json.loads((REPORT/'BROWSER_PREVIEWS_RESULTS.json').read_text(encoding='utf-8'))
    check(len(browser['results'])==25,'25 browser captures required')
    check(len(browser['webpDecode'])==9,'Independent decode all WebPs')
    for x in browser['webpDecode']:
        check(x['corner'][3]==0 and x['width'] in [1440,720,512],'Browser alpha/decode')
    primary=[r for r in browser['results'] if re.search(r'/(home|hear|shape|share)_\d+_font_',r['destination'])]
    check(len(primary)==16,'Primary width/scale matrix')
    contrast=[];control_count=0
    for r in primary:
        m=r['metrics'];w,h=r['width'],r['height']
        check(m['page']==[w,h],'Page overflow '+r['destination'])
        check(m['black']=='rgb(0, 0, 0)','Black body')
        check(not m['overflows'],'Text overflow '+r['destination'])
        check(all(x['scroll']<=x['client']+1 for x in m['scrollers']),'Scrollable Home '+r['destination'])
        for b in m['textBounds']:
            check(b['x']>=-1 and b['right']<=w+1 and b['y']>=29 and b['bottom']<=h-18,'Text outside safe area')
        for b in m['controls']:
            check(b['width']>=48 and b['height']>=48,'Control target too small');control_count+=1
        for b in m['localContrast']:
            check(b['minimumRatio']>=b['threshold'],'Contrast failure '+str(b));contrast.append(b['minimumRatio'])
        check(len(m['localContrast'])>=(17 if '/home_' in r['destination'] else 5),'Missing contrast observations')
        im=Image.open(ROOT/r['destination']).convert('RGB')
        # Defined exterior excludes the unchanged one-pixel Home navigation divider.
        divider=h-77 if '/home_' in r['destination'] else -1
        check(all(im.getpixel((x,y))==(0,0,0) for x in [0,w-1] for y in range(h) if y!=divider),'Side shell not black')
        if divider>=0:check(im.getpixel((0,divider))==(32,24,57),'Unexpected navigation divider')
        check(im.crop((0,h-18,w,h)).getbbox() is None,'Bottom shell not black')
    check(len(contrast)>=128,'Incomplete Home/onboarding contrast matrix')
    t=browser['toggleCheck'];check(all(x=='none' for x in t['after']) and all(x!='none' for x in t['before']),'ON/OFF control')
    differences=[];brightness=[]
    for kind in ['home','hear','shape','share']:
        p=ROOT/'design/export/previews/phase_00b_02r1'
        on=Image.open(p/(kind+'_393_font_100.png')).convert('RGB');off=Image.open(p/(kind+'_393_atmos_off.png')).convert('RGB')
        bbox=ImageChops.difference(on,off).getbbox();check(bbox is not None,'Invisible atmosphere')
        differences.append({'scene':kind,'changed_pixel_bbox':bbox})
        old=Image.open(ROOT/'design/export/previews/phase_00b_02'/(kind+'_393_font_100.png')).convert('RGB')
        roi=(0,110,393,350) if kind=='home' else (0,160,393,520)
        from PIL import ImageStat
        current=sum(ImageStat.Stat(on.crop(roi)).mean)/3;previous=sum(ImageStat.Stat(old.crop(roi)).mean)/3
        check(current>previous,'Revision not brighter in visual ROI')
        brightness.append({'scene':kind,'roi':roi,'before_mean_rgb':round(previous,3),'revised_mean_rgb':round(current,3),'note':'Descriptive pixel statistic, not a polish/quality score'})
    # Compare the actual embedded historical pixels, rather than a re-created before screen.
    for width in [360,393]:
        for scale in [100,130]:
            im=Image.open(ROOT/f'design/export/previews/phase_00b_02r1/home_comparison_{width}_font_{scale}.png').convert('RGB')
            old=Image.open(ROOT/f'design/export/previews/phase_00b_02/home_{width}_font_{scale}.png').convert('RGB')
            observation=next(r for r in browser['results'] if r['destination'].endswith(f'home_comparison_{width}_font_{scale}.png'))
            bounds=observation['metrics']['images'][0]['rect']
            box=tuple(round(bounds[k]) for k in ['x','y','right','bottom'])
            check(ImageChops.difference(im.crop(box),old).getbbox() is None,'Historical before pixels mismatch')
    html=(ROOT/'design/inventory/PHASE_00B_02R1_PREMIUM_BACKGROUND_REVIEW.html').read_text(encoding='utf-8')
    check(not re.search(r'(?:src|href)=[\"\']https?://',html),'External HTML dependency')
    check('static' in html.lower() and 'native' in html.lower(),'Static disclaimer')
    for r in browser['results']:
        im=Image.open(ROOT/r['destination']);im.load()
    contact=next(r for r in browser['results'] if 'CONTACT_SHEET' in r['destination'])
    check(contact['metrics']['page']==[1440,1170],'Contact sheet clipping')
    text_count=0;links=0
    for name in payload():
        p=ROOT/name
        if p.suffix in ['.md','.txt','.json','.csv','.py','.mjs','.svg','.html']:
            content=p.read_text(encoding='utf-8');text_count+=1
            if p.suffix=='.md':
                for target in re.findall(r'\]\(([^)]+)\)',content):
                    if target.startswith(('https://','http://','#')):continue
                    check((p.parent/target.split('#')[0]).exists(),'Broken local link: '+name+' -> '+target);links+=1
    prompt=next(Path('d:/KINETIC MUSIC PENDULUM PROMPT').glob('EXECUTE PHASE 00B-02R1*'))
    check(prompt.read_bytes()==(REPORT/'OWNER_PHASE_PROMPT.txt').read_bytes(),'Prompt copy changed')
    write('VALIDATION_RESULTS.json',{'phase':'00B-02R1','automated_asset_status':'PASS','phase_status':'PARTIAL','owner_visual_acceptance':'PENDING','git':'NO_GIT_REPO','protected_files':len(preserved),'all_baseline_files':'UNCHANGED','masters':4,'webps':9,'webp_bytes':sum(x['bytes'] for x in exports),'browser_captures':25,'asset_renders':4,'primary_matrix':16,'text_ranges':len(contrast),'minimum_local_contrast':min(contrast),'controls_checked':control_count,'utf8_files':text_count,'local_markdown_links':links,'owner_prompt_sha256':sha(prompt),'on_off_differences':differences,'visual_region_brightness':brightness,'browser':browser['version'],'offline_policy':browser['offlinePolicy'],'tools':{'python':sys.version,'pillow':Image.__version__,'webp':features.version('webp')},'not_run':['Android build','Kotlin compilation','Gradle','emulator/device UAT','native accessibility/performance','audio/GL/export runtime','owner aesthetic acceptance'],'package_validation':'Run --package followed by --verify; closed-archive digest is returned to terminal and final handover, not recursively embedded'})
    print(json.dumps({'validation':'PASS','protected':len(preserved),'masters':4,'webps':9,'captures':25,'minimum_contrast':min(contrast),'text_ranges':len(contrast),'brightness':brightness}))

def payload():
    baseline={r['path'] for r in BASE['files']}
    current={rel(p) for p in ROOT.rglob('*') if p.is_file()}
    new=sorted(current-baseline-{rel(MANIFEST),rel(ZIP)})
    allowed=['docs/reports/phase_00b_02r1/','docs/drafts/v1_1/ADR_00B_02R1_PREMIUM_BACKGROUND_REVISION.md','design/source/backgrounds/phase_00b_02r1/','design/export/webp/backgrounds/phase_00b_02r1/','design/export/previews/phase_00b_02r1/','design/inventory/PHASE_00B_02R1_PREMIUM_BACKGROUND_REVIEW.html','design/inventory/PHASE_00B_02R1_CONTACT_SHEET.png']
    check(all(any(n.startswith(a) for a in allowed) for n in new),'Unexpected out-of-scope output')
    check(all(not n.endswith(('.kt','.kts','.apk','.apks','.ogg','.class','.pyc')) for n in new),'Forbidden output')
    return new

def prepare_manifest():
    protected();names=payload()
    with MANIFEST.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['path','action','sha256','bytes','reason']);w.writeheader()
        for n in names:
            p=ROOT/n;w.writerow({'path':n,'action':'ADD','sha256':sha(p),'bytes':p.stat().st_size,'reason':'00B-02R1 original atmosphere, static review, provenance or validation evidence'})
    return names

def package():
    names=prepare_manifest()
    ZIP.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(ZIP,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for n in names+[rel(MANIFEST)]:z.write(ROOT/n,n)
    verify()

def verify():
    protected();expected=payload();rows=list(csv.DictReader(MANIFEST.open(encoding='utf-8',newline='')))
    check([r['path'] for r in rows]==expected,'Disk delta differs from manifest')
    with zipfile.ZipFile(ZIP) as z:
        names=z.namelist();check(z.testzip() is None,'CRC')
        check(len(names)==len(set(names)),'Duplicate ZIP entries')
        check(set(names)==set(expected+[rel(MANIFEST)]),'Wrong ZIP payload')
        for n in names:
            p=PurePosixPath(n);check(not p.is_absolute() and '..' not in p.parts and ':' not in n and '\\' not in n,'Unsafe ZIP path')
            check(z.read(n)==(ROOT/n).read_bytes(),'ZIP bytes mismatch '+n)
        for r in rows:check(sha(ROOT/r['path'])==r['sha256'] and (ROOT/r['path']).stat().st_size==int(r['bytes']),'Manifest digest mismatch')
    print(json.dumps({'closed_archive_validation':'PASS','payload_entries':len(names),'zip':rel(ZIP),'bytes':ZIP.stat().st_size,'sha256':sha(ZIP),'manifest_self_hash':'Excluded to avoid recursion; manifest included exactly once','all_baseline_files':'UNCHANGED'}))

if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else '--validate'
    {'--validate':validate,'--manifest':prepare_manifest,'--package':package,'--verify':verify}[mode]()
