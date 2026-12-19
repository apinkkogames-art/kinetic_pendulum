"""Changed/new-only DELTA, separate debug APK, strict protected baseline verification."""
from pathlib import Path,PurePosixPath
import csv,hashlib,json,zipfile,shutil,sys
ROOT=Path(__file__).resolve().parents[3]; REPORT=Path(__file__).parent
DEST=ROOT/'handover/phase_02a'
SKIP={'.gradle','.kotlin','.git','build','__pycache__'}
ALLOWED_MODIFY={
 'app/build.gradle.kts',
 'app/src/main/java/com/kineticmusic/pendulum/MainActivity.kt',
 'app/src/main/java/com/kineticmusic/pendulum/PendulumApplication.kt',
 'app/src/main/java/com/kineticmusic/pendulum/ui/PendulumViewModel.kt',
 'app/src/main/java/com/kineticmusic/pendulum/ui/PendulumApp.kt',
 'app/src/main/java/com/kineticmusic/pendulum/ui/PremiumComponents.kt',
 'app/src/main/assets/information/open_source_notices.txt',
}
MANIFEST='docs/reports/phase_02a/DELTA_MANIFEST.csv'
def info(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return {'sha256':h.hexdigest(),'bytes':p.stat().st_size}
def scan():
    baseline=json.loads((REPORT/'BASELINE_INVENTORY.json').read_text(encoding='utf8'))
    changes=[];protected=[]
    for name,before in baseline.items():
        p=ROOT/name;assert p.is_file(),'Unauthorized deletion: '+name
        after=info(p)
        if before!=after:
            assert name in ALLOWED_MODIFY,'Protected baseline modified: '+name
            changes.append({'path':name,'action':'MODIFY',**after,'reason':'Scoped native WAV export integration; pinned tools preserved'})
        else:protected.append({'path':name,'sha256':after['sha256'],'bytes':after['bytes'],'result':'IDENTICAL'})
    for p in ROOT.rglob('*'):
        rel=p.relative_to(ROOT);name=rel.as_posix()
        if not p.is_file() or name in baseline or name==MANIFEST or SKIP.intersection(rel.parts) or rel.parts[0]=='handover':continue
        assert rel.parts[0] in {'app','music','docs','design'},'Unexpected new path: '+name
        if rel.parts[0]=='design':assert name.startswith(('design/source/phase_02a/','design/motion/phase_02a/')),name
        assert not any(t in name.lower() for t in ['.apks','.apk','.ogg','.jks','.keystore','local.properties','creations.db']),name
        changes.append({'path':name,'action':'ADD',**info(p),'reason':'02A first-party source/resources, scoped documentation or actual QA evidence'})
    return sorted(changes,key=lambda r:r['path']),protected
def verify(archive,rows):
    with zipfile.ZipFile(archive) as z:
        names=z.namelist();assert len(names)==len(set(names))
        assert set(names)=={r['path'] for r in rows}|{MANIFEST}
        assert z.testzip() is None
        for name in names:
            p=PurePosixPath(name)
            assert not p.is_absolute() and '..' not in p.parts and ':' not in name and '\\' not in name
        for r in rows:
            b=z.read(r['path']);assert len(b)==int(r['bytes']) and hashlib.sha256(b).hexdigest()==r['sha256']
            assert b==(ROOT/r['path']).read_bytes()
        assert z.read(MANIFEST)==(ROOT/MANIFEST).read_bytes()
def main():
    DEST.mkdir(exist_ok=True)
    _,protected=scan()
    with (REPORT/'PROTECTED_HASH_COMPARISON.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=['path','sha256','bytes','result']);w.writeheader();w.writerows(protected)
    rows,protected=scan()
    with (ROOT/MANIFEST).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=['path','action','sha256','bytes','reason']);w.writeheader();w.writerows(rows)
    archive=DEST/'PHASE_02A_WAV_EXPORT_DELTA.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for r in rows:z.write(ROOT/r['path'],r['path'])
        z.write(ROOT/MANIFEST,MANIFEST)
    verify(archive,rows)
    apk=DEST/'Kinetic_Music_Pendulum_02A_WAV_Export_debug.apk'
    shutil.copyfile(ROOT/'app/build/outputs/apk/debug/app-debug.apk',apk)
    integrity={'phase':'02A','status':'PARTIAL','ownerUat':'PENDING','git':'NO_GIT_REPO',
      'apk':{'path':str(apk),**info(apk)},'delta':{'path':str(archive),**info(archive)},
      'counts':{a:sum(r['action']==a for r in rows)+(a=='ADD') for a in ['ADD','MODIFY','DELETE']},
      'baselineFiles':len(json.loads((REPORT/'BASELINE_INVENTORY.json').read_text())),
      'protectedUnchanged':len(protected),'zipCrc':'PASS','safeUniquePaths':'PASS','membershipAndPayloadHashes':'PASS',
      'manifestConvention':'Membership = manifest payload rows plus exactly one manifest. Self-hash omitted to avoid recursion, as prior phase protocol. ADD count includes manifest; external integrity holds closed-container hashes.',
      'excluded':['APK delivered separately','ZIP itself','unchanged baseline','competitor references/audio/archives','private databases','SDK/caches/keys/credentials']}
    (DEST/'DELIVERY_INTEGRITY.json').write_text(json.dumps(integrity,indent=2),encoding='utf8')
    print(json.dumps(integrity,indent=2))
if __name__=='__main__':
    if '--verify' in sys.argv:
        result=json.loads((DEST/'DELIVERY_INTEGRITY.json').read_text())
        rows=list(csv.DictReader((ROOT/MANIFEST).open(newline='',encoding='utf8')))
        verify(Path(result['delta']['path']),rows)
        for k in ['apk','delta']:assert info(Path(result[k]['path']))=={n:result[k][n] for n in ['sha256','bytes']}
        assert info(Path(result['apk']['path']))==info(ROOT/'app/build/outputs/apk/debug/app-debug.apk')
        current,_=scan();assert current==[{**r,'bytes':int(r['bytes'])} for r in rows]
        print('PASS: independent closed ZIP CRC/path/membership/size/SHA check, APK equality, unchanged protected baseline.')
    else:main()
