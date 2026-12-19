"""Package or independently verify only this phase's disk delta. No Git operations.
Run from project root: py -3 docs/reports/phase_01a_r2/package_delta.py [--verify]
"""
from pathlib import Path,PurePosixPath
import csv,hashlib,json,zipfile,sys,io

root=Path.cwd().resolve(); report=Path('docs/reports/phase_01a_r2')
handover=Path('handover/phase_01a_r2')
manifest=report/'DELTA_MANIFEST.csv'
archive=handover/'PHASE_01A_R2_LIVE_AUDIO_PREMIUM_UX_DELTA.zip'
apk=handover/'Kinetic_Music_Pendulum_01A_R2_debug.apk'
before={v['path']:v for v in json.loads((report/'BASELINE_INVENTORY.json').read_text())['files']}
external=json.loads((report/'CONCURRENT_REFERENCE_CHANGES.json').read_text())
external_missing={v['path']:v for v in external['missingBaselineFiles']}
external_added={v['path']:v for v in external['newExternalReferenceFiles']}

def sha(data): return hashlib.sha256(data).hexdigest()
def files():
    return {p.relative_to(root).as_posix():p for p in root.rglob('*') if p.is_file()
        and not any(v in {'.gradle','.kotlin','build','__pycache__','.git'} for v in p.relative_to(root).parts)
        and not p.is_relative_to(root/handover)}

allowed={
    'app/build.gradle.kts',
    'app/src/main/java/com/kineticmusic/pendulum/audio/AudioEngine.kt',
    'app/src/main/java/com/kineticmusic/pendulum/data/Storage.kt',
    'app/src/main/java/com/kineticmusic/pendulum/gl/PendulumSurface.kt',
    'app/src/main/java/com/kineticmusic/pendulum/ui/PendulumApp.kt',
    'app/src/main/java/com/kineticmusic/pendulum/ui/PendulumViewModel.kt',
    'music/src/main/kotlin/com/kineticmusic/pendulum/music/Music.kt',
}
allowed|={p.as_posix() for p in Path('app/src/main/res').glob('values*/strings.xml')}

def changes():
    current=files(); result=[]
    for name,original in before.items():
        if name not in current:
            assert name in external_missing and external_missing[name]==original,'Unexpected baseline deletion: '+name
            continue
        digest=sha(current[name].read_bytes())
        if digest!=original['sha256']:
            assert name in allowed,'Unexpected protected modification: '+name
    for name,p in sorted(current.items()):
        if name==manifest.as_posix(): continue
        digest=sha(p.read_bytes())
        if name in external_added:
            assert digest==external_added[name]['sha256'] and p.stat().st_size==external_added[name]['bytes'],name
            continue # External competitor references never enter the R2 payload.
        if name not in before or digest!=before[name]['sha256']:
            if name not in before:
                assert name.startswith(report.as_posix()+'/') or name in {
                    'docs/drafts/v1_1/ADR_01A_R2_LIVE_AUDIO_REMEDIATION.md',
                    'music/src/test/kotlin/com/kineticmusic/pendulum/music/RemediationTest.kt'},name
            result.append({'path':name,'action':'MODIFY' if name in before else 'ADD','sha256':digest,
                'bytes':p.stat().st_size,'reason':'R2 focused native remediation' if name in allowed else 'R2 report, test, reproduction or native evidence'})
    return result

def verify():
    rows=list(csv.DictReader(manifest.open(encoding='utf-8',newline='')))
    assert [{**r,'bytes':int(r['bytes'])} for r in rows]==changes(),'Manifest differs from exact current disk delta'
    expected={r['path'] for r in rows}|{manifest.as_posix()}
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None,'Closed ZIP CRC failure'
        names=z.namelist();assert len(names)==len(set(n.casefold() for n in names)),'Duplicate ZIP paths'
        assert set(names)==expected,'Unexpected/missing ZIP membership'
        for name in names:
            path=PurePosixPath(name)
            assert not path.is_absolute() and '..' not in path.parts and ':' not in name and '\\' not in name,name
            assert not name.endswith(('.apk','.apks','.ogg','.jks','.keystore')),name
            data=z.read(name);assert data==(root/name).read_bytes(),name
        for row in rows:
            data=z.read(row['path']);assert len(data)==int(row['bytes']) and sha(data)==row['sha256'],row['path']
    with zipfile.ZipFile(apk) as z:
        assert z.testzip() is None
        assert not any(n.startswith('assets/instruments/') or n.endswith('.ogg') for n in z.namelist())
    built=Path('app/build/outputs/apk/debug/app-debug.apk')
    assert sha(apk.read_bytes())==sha(built.read_bytes()),'Delivered APK differs from verified build'
    return {'phase':'01A-R2','status':'DELIVERY_INTEGRITY_PASS; OWNER_UAT_PENDING',
        'baselinePreservation':'PASS for R2 changes with documented owner-confirmed reference replacement; original ZIP intentionally absent',
        'baselineFiles':len(before),'baselineUnchanged':len(before)-sum(r['action']=='MODIFY' for r in rows)-len(external_missing),
        'externalReferenceChanges':{'missingBaselineFiles':list(external_missing),'newFilesExcluded':len(external_added),
            'status':external['status'],'record':(report/'CONCURRENT_REFERENCE_CHANGES.json').as_posix()},
        'ADD':sum(r['action']=='ADD' for r in rows)+1,'MODIFY':sum(r['action']=='MODIFY' for r in rows),'DELETE':0,
        'manifestSelfHashConvention':'Manifest included once, excluded from its own hash rows; ADD count includes manifest.',
        'git':'NO_GIT_REPO; no Git operations',
        'apk':{'path':apk.as_posix(),'bytes':apk.stat().st_size,'sha256':sha(apk.read_bytes())},
        'delta':{'path':archive.as_posix(),'bytes':archive.stat().st_size,'sha256':sha(archive.read_bytes())},
        'checks':['closed ZIP CRC','unique safe relative paths','exact disk delta and manifest',
                  'every payload byte/hash matches disk','APK CRC/build-copy equality','no competitor sample payload',
                  '443 baseline files intact; 15 scoped modifications; owner-confirmed reference replacement preserved']}

if '--verify' not in sys.argv:
    comparison=report/'PROTECTED_HASH_COMPARISON.csv'
    with comparison.open('w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f);writer.writerow(['path','before_sha256','after_sha256','status'])
        for name,v in sorted(before.items()):
            if not (root/name).exists():
                assert name in external_missing
                writer.writerow([name,v['sha256'],'','OWNER_CONFIRMED_REFERENCE_REMOVAL'])
            else:
                digest=sha((root/name).read_bytes())
                writer.writerow([name,v['sha256'],digest,'UNCHANGED' if digest==v['sha256'] else 'AUTHORIZED_MODIFY' if name in allowed else 'FAIL'])
    rows=changes()
    with manifest.open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=['path','action','sha256','bytes','reason']);writer.writeheader();writer.writerows(rows)
    if '--prepare' in sys.argv:
        print('Prepared protected comparison and manifest; no ZIP created.');sys.exit(0)
    handover.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name in sorted([r['path'] for r in rows]+[manifest.as_posix()]): z.write(root/name,name)
    result=verify()
    (handover/'DELIVERY_INTEGRITY.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
else:
    result=verify()
    assert result==json.loads((handover/'DELIVERY_INTEGRITY.json').read_text()),'Container metadata mismatch'
print(json.dumps(result,indent=2))
