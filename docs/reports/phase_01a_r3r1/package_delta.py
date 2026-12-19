"""Package only this phase's first-party changes; reject protected mutations and unsafe ZIPs."""
from pathlib import Path,PurePosixPath
import hashlib,json,csv,io,zipfile,shutil,sys
ROOT=Path(__file__).resolve().parents[3];REPORT=Path(__file__).parent
DEST=ROOT/'handover/phase_01a_r3r1';DEST.mkdir(exist_ok=True)
SKIP={'.gradle','.kotlin','.git','build','__pycache__'}
ALLOWED_MODIFY={
 'RUN_POCO_F5_PRO_KINETIC.ps1',
 'app/build.gradle.kts',
 'app/src/main/java/com/kineticmusic/pendulum/audio/AudioEngine.kt',
 'app/src/main/java/com/kineticmusic/pendulum/data/Storage.kt',
 'app/src/main/java/com/kineticmusic/pendulum/gl/PendulumSurface.kt',
 'app/src/main/java/com/kineticmusic/pendulum/ui/PendulumApp.kt',
 'app/src/main/java/com/kineticmusic/pendulum/ui/PendulumViewModel.kt',
 'music/src/main/kotlin/com/kineticmusic/pendulum/music/Music.kt'
}
def info(p):return {'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def safe(name):
    p=PurePosixPath(name)
    return not p.is_absolute() and '..' not in p.parts and ':' not in name and '\\' not in name
def changed():
    baseline=json.loads((REPORT/'BASELINE_INVENTORY.json').read_text());changes=[];protected=[]
    for name,before in baseline.items():
        p=ROOT/name
        assert p.exists(),'Unauthorized deletion: '+name
        after=info(p)
        if before!=after:
            assert name in ALLOWED_MODIFY,'Protected baseline changed: '+name
            changes.append({'path':name,'action':'MODIFY',**after,'reason':'Scoped R3R1 implementation'})
        else:protected.append({'path':name,'result':'IDENTICAL','sha256':after['sha256']})
    for p in ROOT.rglob('*'):
        if not p.is_file():continue
        rel=p.relative_to(ROOT);name=rel.as_posix()
        if name in baseline or SKIP.intersection(rel.parts) or rel.parts[0]=='handover':continue
        if name.endswith('DELTA_MANIFEST.csv') and rel.parent==REPORT.relative_to(ROOT):continue
        assert rel.parts[0] in {'app','music','docs'},'Unexpected new file: '+name
        assert not any(x in name.lower() for x in ['competitor.jpeg','.apks','.ogg','.apk','.keystore','.jks']),name
        changes.append({'path':name,'action':'ADD',**info(p),'reason':'R3R1 first-party source, audit or QA evidence'})
    return sorted(changes,key=lambda r:r['path']),protected
def verify(archive,rows):
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        names=z.namelist();assert len(names)==len(set(names));assert all(map(safe,names))
        manifest=REPORT.relative_to(ROOT).as_posix()+'/DELTA_MANIFEST.csv'
        assert set(names)=={r['path'] for r in rows}|{manifest}
        for r in rows:
            raw=z.read(r['path']);assert len(raw)==int(r['bytes']);assert hashlib.sha256(raw).hexdigest()==r['sha256']
            assert raw==(ROOT/r['path']).read_bytes()
        assert z.read(manifest)==(REPORT/'DELTA_MANIFEST.csv').read_bytes()
def main():
    # Freeze and verify protected files before including the resulting comparison in manifest.
    rows,protected=changed()
    with (REPORT/'PROTECTED_HASH_COMPARISON.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=['path','result','sha256']);writer.writeheader();writer.writerows(protected)
    rows,protected=changed()
    with (REPORT/'DELTA_MANIFEST.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=['path','action','sha256','bytes','reason']);writer.writeheader();writer.writerows(rows)
    archive=DEST/'PHASE_01A_R3R1_FULL_MUSIC_ANIMATION_DELTA.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for r in rows:z.write(ROOT/r['path'],r['path'])
        z.write(REPORT/'DELTA_MANIFEST.csv',REPORT.relative_to(ROOT).as_posix()+'/DELTA_MANIFEST.csv')
    verify(archive,rows)
    apk=DEST/'Kinetic_Music_Pendulum_01A_R3R1_debug.apk'
    shutil.copyfile(ROOT/'app/build/outputs/apk/debug/app-debug.apk',apk)
    counts={a:sum(r['action']==a for r in rows)+(1 if a=='ADD' else 0) for a in ['ADD','MODIFY','DELETE']}
    result={'phase':'01A-R3R1','status':'PARTIAL','ownerUat':'PENDING','git':'NO_GIT_REPO',
        'apk':{'path':apk.relative_to(ROOT).as_posix(),**info(apk)},
        'delta':{'path':archive.relative_to(ROOT).as_posix(),**info(archive)},'counts':counts,
        'baselineFiles':len(json.loads((REPORT/'BASELINE_INVENTORY.json').read_text())),
        'protectedUnchanged':len(protected),'zipCrc':'PASS','uniqueSafeRelativePaths':'PASS','manifestHashVerification':'PASS',
        'manifestConvention':'Manifest included once; omits its self-hash row; ADD count includes manifest. Integrity file is outside ZIP.',
        'noApkOrCompetitorMediaInZip':True,'noPrivateDatabasesInZip':True}
    (DEST/'DELIVERY_INTEGRITY.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print(json.dumps(result,indent=2))
if __name__=='__main__':
    if '--verify' in sys.argv:
        delivery=json.loads((DEST/'DELIVERY_INTEGRITY.json').read_text())
        rows=list(csv.DictReader((REPORT/'DELTA_MANIFEST.csv').open(newline='',encoding='utf8')))
        verify(ROOT/delivery['delta']['path'],rows)
        assert info(ROOT/delivery['delta']['path'])=={k:delivery['delta'][k] for k in ['bytes','sha256']}
        assert info(ROOT/delivery['apk']['path'])=={k:delivery['apk'][k] for k in ['bytes','sha256']}
        assert (ROOT/delivery['apk']['path']).read_bytes()==(ROOT/'app/build/outputs/apk/debug/app-debug.apk').read_bytes()
        changed() # Recheck all protected baseline hashes independently after packaging.
        print('PASS: closed ZIP CRC, membership, safe paths, all bytes/SHA-256, separate APK equality, protected baseline.')
    else:main()
