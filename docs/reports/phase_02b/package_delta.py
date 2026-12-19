"""Changed/new-only first-party payload. Fail on any unapproved baseline edit/deletion."""
from pathlib import Path,PurePosixPath
import hashlib,json,csv,zipfile
ROOT=Path(__file__).resolve().parents[3];REPORT=Path(__file__).parent;DEST=ROOT/'handover/phase_02b'
ALLOWED={
 'app/build.gradle.kts','music/src/main/kotlin/com/kineticmusic/pendulum/music/OfflineWavRenderer.kt',
 'app/src/main/java/com/kineticmusic/pendulum/MainActivity.kt',
 'app/src/main/java/com/kineticmusic/pendulum/PendulumApplication.kt',
 'app/src/main/java/com/kineticmusic/pendulum/audio/WavExportController.kt',
 'app/src/main/java/com/kineticmusic/pendulum/gl/PendulumSurface.kt',
 'app/src/main/java/com/kineticmusic/pendulum/ui/AudioExportFlow.kt',
 'app/src/main/java/com/kineticmusic/pendulum/ui/PendulumApp.kt',
 'app/src/main/java/com/kineticmusic/pendulum/ui/PendulumViewModel.kt'}
SKIP={'build','.gradle','.kotlin','.git','__pycache__','.idea'}
MANIFEST='docs/reports/phase_02b/DELTA_MANIFEST.csv'
def info(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return {'bytes':path.stat().st_size,'sha256':h.hexdigest()}
before={x['path']:x for x in json.loads((REPORT/'evidence/BASELINE_INVENTORY.json').read_text())['files']}
changes=[];protected=[]
for name,old in before.items():
    p=ROOT/name;assert p.is_file(),'Unauthorized deletion: '+name
    after=info(p)
    if any(after[k]!=old[k] for k in after):
        assert name in ALLOWED,'Unrelated/protected owner file changed: '+name
        changes.append({'path':name,'action':'MODIFY',**after,'rationale':'Scoped 02B integration; preserve accepted WAV/data/toolchain'})
    else:protected.append({'path':name,**after,'result':'IDENTICAL'})
with (REPORT/'PROTECTED_HASH_COMPARISON.csv').open('w',encoding='utf8',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=['path','bytes','sha256','result']);writer.writeheader();writer.writerows(protected)
for p in ROOT.rglob('*'):
    if not p.is_file():continue
    rel=p.relative_to(ROOT);name=rel.as_posix()
    if name in before or name==MANIFEST or SKIP.intersection(rel.parts) or rel.parts[0]=='handover':continue
    assert (name.startswith('app/src/') or name.startswith('music/src/') or name.startswith('docs/reports/phase_02b/') or name=='docs/drafts/v1_1/ADR_02B_OWNER_AUTHORIZATION.md'),'Unexpected new owner file: '+name
    assert p.suffix.lower() not in {'.apk','.apks','.ogg','.jks','.keystore','.db','.zip'},'Forbidden payload: '+name
    changes.append({'path':name,'action':'ADD',**info(p),'rationale':'First-party 02B implementation, focused QA, actual evidence or handover documentation'})
changes.sort(key=lambda x:x['path'])
with (ROOT/MANIFEST).open('w',encoding='utf8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['path','action','bytes','sha256','rationale']);w.writeheader();w.writerows(changes)
target=DEST/'PHASE_02B_MP4_EXPORT_DELTA.zip'
with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for row in changes:z.write(ROOT/row['path'],row['path'])
    z.write(ROOT/MANIFEST,MANIFEST)
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None
    names=z.namelist();assert len(names)==len(set(names))
    assert set(names)=={r['path'] for r in changes}|{MANIFEST}
    for name in names:
        p=PurePosixPath(name);assert not p.is_absolute() and '..' not in p.parts and ':' not in name and '\\' not in name
    for row in changes:
        data=z.read(row['path']);assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256']
    assert z.read(MANIFEST)==(ROOT/MANIFEST).read_bytes()
apk=DEST/'Kinetic_Music_Pendulum_02B_MP4_Export_debug.apk'
assert info(apk)==info(ROOT/'app/build/outputs/apk/debug/app-debug.apk')
separate=json.loads((REPORT/'evidence/EXTERNAL_EVIDENCE_INDEX.json').read_text())
for entry in separate:
    path=PurePosixPath(entry['path']);assert not path.is_absolute() and '..' not in path.parts
    assert info(ROOT/entry['path'])=={k:entry[k] for k in ['bytes','sha256']}
integrity={'phase':'02B','ownerUat':'PENDING','git':'NO_GIT_REPO; no init/commit/push',
 'apk':{'path':apk.relative_to(ROOT).as_posix(),**info(apk)},
 'delta':{'path':target.relative_to(ROOT).as_posix(),**info(target)},
 'manifest':{'path':MANIFEST,**info(ROOT/MANIFEST)},
 'changedFilesExcludingManifest':len(changes),'zipEntries':len(changes)+1,
 'add':sum(x['action']=='ADD' for x in changes),'modify':sum(x['action']=='MODIFY' for x in changes),'delete':0,
 'protectedBaselineFiles':len(protected),'crc':'PASS','membershipPathsAndHashes':'PASS',
 'manifestSelfHashPolicy':'Manifest itself is the sole extra ZIP member; its hash is stored here to avoid recursion.',
 'separateEvidence':separate}
(DEST/'DELIVERY_INTEGRITY.json').write_text(json.dumps(integrity,indent=2))
print(json.dumps({k:v for k,v in integrity.items() if k!='separateEvidence'},indent=2))
