"""Verify protection, package exactly this phase's source/docs delta, independently recheck ZIP.
Run from the workspace root after the final reports are complete. APK is a separate artifact.
"""
from pathlib import Path,PurePosixPath
import csv,hashlib,json,zipfile,shutil,xml.etree.ElementTree as ET,re

ROOT=Path.cwd()
REPORT=ROOT/'docs/reports/phase_01a_r1'
HANDOVER=ROOT/'handover/phase_01a_r1'
ZIP=HANDOVER/'PHASE_01A_R1_NATIVE_IMPLEMENTATION_DELTA.zip'
MANIFEST=REPORT/'DELTA_MANIFEST.csv'

def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def excluded(rel):
    return any(part in {'.gradle','.kotlin','.idea','.git','build','__pycache__'} for part in rel.parts) or rel.parts[0]=='handover' or rel.name=='local.properties'
def allowed(rel):
    s=rel.as_posix()
    return s in {'.gitignore','build.gradle.kts','settings.gradle.kts','gradle.properties','gradlew','gradlew.bat','app/build.gradle.kts','music/build.gradle.kts',
        'docs/drafts/v1_1/ADR_01A_R1_OWNER_AUTHORIZATION.md'} or any(s.startswith(prefix) for prefix in ('app/src/','app/schemas/','music/src/','gradle/wrapper/','docs/reports/phase_01a_r1/'))

def prepare():
    assert str(ROOT)==r'D:\PROJECT\KINETIC_PENDULUM'
    baseline=json.loads((REPORT/'BASELINE_INVENTORY.json').read_text(encoding='utf8'))['files']
    old={r['path']:r for r in baseline}
    protected=[]
    for row in baseline:
        p=ROOT/row['path']
        actual=digest(p) if p.is_file() else 'MISSING'
        protected.append({'path':row['path'],'baseline_sha256':row['sha256'],'current_sha256':actual,'result':'PASS' if actual==row['sha256'] else 'FAIL'})
    assert all(r['result']=='PASS' for r in protected),'Protected baseline changed'
    asset_map=json.loads((REPORT/'RUNTIME_ASSET_MAP.json').read_text(encoding='utf8'))
    for name,source in asset_map.items():
        assert digest(ROOT/'app/src/main/res/drawable-nodpi'/name)==digest(ROOT/source),('Runtime asset mismatch',name)
    with (REPORT/'PROTECTED_HASH_COMPARISON.csv').open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=protected[0].keys()); writer.writeheader(); writer.writerows(protected)
    # All resource catalogs parse and cover every translatable default key / format argument.
    defaults=ET.parse(ROOT/'app/src/main/res/values/strings.xml').getroot()
    needed={n.get('name'):n for n in defaults if n.get('translatable')!='false'}
    for p in (ROOT/'app/src/main/res').glob('values-*/strings.xml'):
        translated={n.get('name'):n for n in ET.parse(p).getroot()}
        assert set(translated)==set(needed),(p,'key mismatch')
        for name,node in translated.items():
            expected=set(re.findall(r'%\d+\$[ds]', ''.join(needed[name].itertext())))
            assert set(re.findall(r'%\d+\$[ds]',''.join(node.itertext())))==expected,(p,name,'format mismatch')
    rows=[]
    for p in sorted(ROOT.rglob('*')):
        if not p.is_file(): continue
        rel=p.relative_to(ROOT)
        if excluded(rel) or p==MANIFEST: continue
        s=rel.as_posix()
        if s in old and digest(p)==old[s]['sha256']: continue
        assert allowed(rel),('Unexpected phase path',s)
        reason='Native alpha source/build configuration'
        if s.startswith('docs/'): reason='Phase authorization, report, validation or native evidence'
        if s.startswith('app/src/main/res/drawable-nodpi/'): reason='Exact copy of approved original project export; source map recorded'
        rows.append({'path':s,'action':'MODIFY' if s in old else 'ADD','sha256':digest(p),'bytes':p.stat().st_size,'reason':reason})
    assert rows and all(r['action']=='ADD' for r in rows)
    with MANIFEST.open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['path','action','sha256','bytes','reason']); writer.writeheader(); writer.writerows(rows)
    HANDOVER.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(ZIP,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as archive:
        for row in rows: archive.write(ROOT/row['path'],row['path'])
        archive.write(MANIFEST,MANIFEST.relative_to(ROOT).as_posix())
    verify()

def verify():
    baseline=json.loads((REPORT/'BASELINE_INVENTORY.json').read_text(encoding='utf8'))['files']
    assert all((ROOT/r['path']).is_file() and digest(ROOT/r['path'])==r['sha256'] for r in baseline),'Protected baseline changed'
    rows=list(csv.DictReader(MANIFEST.open(encoding='utf8',newline='')))
    expected={r['path'] for r in rows}|{MANIFEST.relative_to(ROOT).as_posix()}
    assert len(rows)+1==len(expected)
    with zipfile.ZipFile(ZIP) as archive:
        assert archive.testzip() is None,'CRC failure'
        names=archive.namelist()
        assert len(names)==len(set(names)) and set(names)==expected,'ZIP membership mismatch'
        for name in names:
            path=PurePosixPath(name)
            assert not path.is_absolute() and '..' not in path.parts and ':' not in name and '\\' not in name
            assert not name.lower().endswith(('.apk','.jks','.keystore'))
            assert not excluded(Path(name))
        for row in rows:
            payload=archive.read(row['path'])
            assert len(payload)==int(row['bytes'])
            assert hashlib.sha256(payload).hexdigest()==row['sha256']==digest(ROOT/row['path'])
        assert archive.read(MANIFEST.relative_to(ROOT).as_posix())==MANIFEST.read_bytes()
    actual_delta={p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file() and not excluded(p.relative_to(ROOT))
        and p!=MANIFEST and p.relative_to(ROOT).as_posix() not in {r['path'] for r in json.loads((REPORT/'BASELINE_INVENTORY.json').read_text(encoding='utf8'))['files']}}
    assert actual_delta=={r['path'] for r in rows},'Disk/new-file delta mismatch'
    apk=ROOT/'app/build/outputs/apk/debug/app-debug.apk'
    delivered=HANDOVER/'Kinetic_Music_Pendulum_01A_debug.apk'
    assert apk.is_file() and digest(apk)==digest(delivered)
    with zipfile.ZipFile(apk) as archive: assert archive.testzip() is None
    summary={'phase':'01A-R1','git':'NO_GIT_REPO','add':len(rows),'modify':0,'delete':0,'manifest_members':len(names),
        'protected_files':len(json.loads((REPORT/'BASELINE_INVENTORY.json').read_text(encoding='utf8'))['files']),
        'zip':str(ZIP),'zip_bytes':ZIP.stat().st_size,'zip_sha256':digest(ZIP),
        'apk':str(delivered),'apk_bytes':delivered.stat().st_size,'apk_sha256':digest(delivered),
        'checks':'PASS: CRC, uniqueness, safe paths, manifest membership, bytes, SHA256, disk delta, protected hashes, separate APK',
        'owner_uat':'PENDING'}
    # Container hash lives only outside DELTA, preventing recursive hashes.
    (HANDOVER/'DELIVERY_INTEGRITY.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':
    import sys
    verify() if '--verify' in sys.argv else prepare()
