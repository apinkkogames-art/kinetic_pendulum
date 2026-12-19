"""Local evidence and read-only protected-row collection; never delivers a database."""
from pathlib import Path
import json,hashlib,importlib.util,xml.etree.ElementTree as E,collections,subprocess
from PIL import Image
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).parent;EV=OUT/'evidence'
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
baseline=json.loads((OUT/'BASELINE_INVENTORY.json').read_text())['files']
modified=[];missing=[]
for row in baseline:
    p=ROOT/row['path']
    if not p.exists():missing.append(row['path'])
    elif digest(p)!=row['sha256']:modified.append(row['path'])
assert not missing
assert all(p=='app/build.gradle.kts' or p.startswith('app/src/main/java/com/kineticmusic/pendulum/ui/') for p in modified),modified
(EV/'PROTECTED_BASELINE_VALIDATION.json').write_text(json.dumps(dict(status='PASS',baselineFiles=len(baseline),modified=modified,deleted=missing,unchangedFiles=len(baseline)-len(modified)),indent=2))
spec=importlib.util.spec_from_file_location('phase03a_preflight',ROOT/'docs/reports/phase_03a/preflight.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.OUT=OUT;m.owner('final')
assets=[]
runtime_dir=ROOT/'app/src/main/res/drawable-nodpi'
for p in sorted([*runtime_dir.glob('bg_*_premium.webp'),runtime_dir/'bg_home_cyberfunk_full.webp']):
    im=Image.open(p);item=dict(path=p.relative_to(ROOT).as_posix(),width=im.width,height=im.height,bytes=p.stat().st_size,decodedRgbaBytes=im.width*im.height*4,sha256=digest(p),mode=im.mode)
    if im.mode=='RGBA':
        alpha=im.getchannel('A');item.update(alphaRange=alpha.getextrema(),cornerAlpha=[alpha.getpixel(point) for point in [(0,0),(im.width-1,0),(0,im.height-1),(im.width-1,im.height-1)]])
        assert item['cornerAlpha']==[0,0,0,0]
    assets.append(item)
def lum(h):
    v=[int(h[i:i+2],16)/255 for i in [0,2,4]];v=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v]
    return sum(x*y for x,y in zip(v,[.2126,.7152,.0722]))
pairs=[('main/card gradient start','FCFAFF','211026'),('main/card gradient end','FCFAFF','100B1E'),('secondary/card','BCAAD0','211026'),('primary gradient start','FCFAFF','C21597'),('primary gradient end','FCFAFF','713ED6'),('control gradient start','FCFAFF','2D1234'),('error/panel','FF8097','211026')]
contrast=[dict(role=role,foreground=a,background=b,ratio=round((max(lum(a),lum(b))+.05)/(min(lum(a),lum(b))+.05),2)) for role,a,b in pairs]
assert all(x['ratio']>=4.5 for x in contrast)
asset_result=dict(assets=assets,totalRuntimeBytes=sum(x['bytes'] for x in assets),maximumDecodedRgbaBytes=sum(x['decodedRgbaBytes'] for x in assets),contrast=contrast,opaqueRoleContrast='PASS',scope='Opaque tokens only, not a complete pixel audit')
(EV/'ASSET_AND_CONTRAST_VALIDATION.json').write_text(json.dumps(asset_result,indent=2))
rows=[]
for p in (ROOT/'music/build/test-results/test').glob('TEST-*.xml'):
    r=E.parse(p).getroot();rows.append({k:r.get(k) for k in ['name','tests','failures','errors','skipped','time']});(EV/p.name).write_bytes(p.read_bytes())
lint=ROOT/'app/build/reports/lint-results-debug.xml';issues=E.parse(lint).getroot().findall('issue')
machine=dict(tests=rows,totalTests=sum(int(x['tests']) for x in rows),lintErrors=sum(x.get('severity')=='Error' for x in issues),lintWarnings=sum(x.get('severity')=='Warning' for x in issues),lintCategories=dict(collections.Counter(x.get('id') for x in issues)),git='NO_GIT_REPO',visualDecision='ADR_03B_R1_RESTORE_HYPER_MAGENTA')
(EV/'MACHINE_VALIDATION.json').write_text(json.dumps(machine,indent=2));(EV/'lint-results-debug.xml').write_bytes(lint.read_bytes())
print(json.dumps(dict(preserved=len(baseline)-len(modified),modified=len(modified),deleted=len(missing),assetsBytes=asset_result['totalRuntimeBytes'],tests=machine['totalTests'],lintErrors=machine['lintErrors'],lintWarnings=machine['lintWarnings'])))
