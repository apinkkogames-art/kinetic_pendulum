"""Closed-container changed-only delta. Manifest self hash lives outside the ZIP."""
from pathlib import Path,PurePosixPath
import csv,hashlib,json,os,re,shutil,subprocess,zipfile,collections
ROOT=Path(__file__).resolve().parents[3];REPORT=Path(__file__).parent
DELIVERY=ROOT/'handover/phase_03a';DELIVERY.mkdir(parents=True,exist_ok=True)
APK=DELIVERY/'Kinetic_Music_Pendulum_03A_Songs_debug.apk'
ZIP=DELIVERY/'PHASE_03A_SONGS_LIBRARY_DELTA.zip';MANIFEST=REPORT/'DELTA_MANIFEST.csv'
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def info(p):return {'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)}
ui=json.loads((REPORT/'evidence/UI_FULL_RESULTS.json').read_text())
assert ui['status'].startswith('PASS'),ui
assert json.loads((REPORT/'evidence/UI_STORAGE_RESULTS.json').read_text())['status'].startswith('PASS')
assert json.loads((REPORT/'evidence/UI_EXPORT_RESULTS.json').read_text())['status'].startswith('PASS')
assert json.loads((REPORT/'evidence/OWNER_DATA_FINAL.json').read_text())['originalRowsUnchanged']
machine=json.loads((REPORT/'evidence/MACHINE_VALIDATION.json').read_text())
assert machine['totalTests']==32 and machine['lintErrors']==0 and not machine['lintDelta']
assert all(int(s['failures'])==int(s['errors'])==int(s['skipped'])==0 for s in machine['tests'])
shutil.copyfile(ROOT/'app/build/outputs/apk/debug/app-debug.apk',APK)
shutil.copyfile(Path.home()/'Downloads/CODEX_PHASE_03A_SONGS_LIBRARY_MUSICAL_ARRANGEMENTS.md',REPORT/'OWNER_PHASE_PROMPT.md')
baseline={r['path']:r for r in json.loads((REPORT/'BASELINE_INVENTORY.json').read_text())['files']}
changed=[]
for base,dirs,names in os.walk(ROOT):
    dirs[:]=sorted(d for d in dirs if d not in {'.git','.gradle','.kotlin','.idea','build','__pycache__'})
    for name in sorted(names):
        p=Path(base)/name;rel=p.relative_to(ROOT).as_posix()
        if rel.startswith('handover/') or p==MANIFEST or name=='local.properties':continue
        prior=baseline.get(rel)
        if prior is None or sha(p)!=prior['sha256']:
            assert not rel.endswith(('.db','.db-wal','.apk','.keystore','.jks')),rel
            action='ADD' if prior is None else 'MODIFY'
            reason='03A original score/shared engine/UI/storage integration' if rel.startswith(('app/','music/')) else '03A scoped audit, reports or authentic validation evidence'
            changed.append(dict(path=rel,action=action,bytes=p.stat().st_size,sha256=sha(p),reason=reason))
missing=[r for r in baseline if not (ROOT/r).exists()]
assert not missing,missing
with MANIFEST.open('w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=['path','action','bytes','sha256','reason']);w.writeheader();w.writerows(changed)
with zipfile.ZipFile(ZIP,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for r in changed:z.write(ROOT/r['path'],r['path'])
    z.write(MANIFEST,MANIFEST.relative_to(ROOT).as_posix())
with zipfile.ZipFile(ZIP) as z:
    names=z.namelist();assert len(names)==len(set(names))
    assert z.testzip() is None
    assert set(names)=={r['path'] for r in changed}|{MANIFEST.relative_to(ROOT).as_posix()}
    for name in names:
        path=PurePosixPath(name);assert not path.is_absolute() and '..' not in path.parts and ':' not in name and '\\' not in name
    for r in changed:
        data=z.read(r['path']);assert len(data)==r['bytes'] and hashlib.sha256(data).hexdigest()==r['sha256']
    assert z.read(MANIFEST.relative_to(ROOT).as_posix())==MANIFEST.read_bytes()
    crcs=[{'path':i.filename,'crc32':format(i.CRC,'08x'),'bytes':i.file_size} for i in z.infolist()]
cert=subprocess.check_output([str(Path(os.environ['LOCALAPPDATA'])/'Android/Sdk/build-tools/36.0.0/apksigner.bat'),'verify','--print-certs',str(APK)],text=True)
certsha=re.search(r'certificate SHA-256 digest: (\w+)',cert).group(1)
priorcert='3fccc7d6cdf548cb3338f66d8b637438da565cb9e256fd002be91e9c61af3ba7'
assert certsha==priorcert
installed=subprocess.check_output(['adb','-s','emulator-5554','exec-out','run-as','com.kineticmusic.pendulum.debug','sha256sum',
    subprocess.check_output(['adb','-s','emulator-5554','shell','pm','path','com.kineticmusic.pendulum.debug'],text=True).strip().split('package:')[-1]],text=True).split()[0]
assert installed==sha(APK),(installed,sha(APK))
counts=collections.Counter(r['action'] for r in changed)
integrity={'phase':'03A','technicalStatus':'PASS','ownerUat':'PENDING','package':'com.kineticmusic.pendulum.debug',
    'debugCertificateSha256':certsha,'debugCertificateMatchesPrevious':True,'git':'NO_GIT_REPO; no init/commit/push/reset/clean',
    'apk':info(APK),'installedApkSha256':installed,'delta':info(ZIP),'manifest':info(MANIFEST),
    'changedFilesExcludingManifest':len(changed),'zipEntries':len(names),'add':counts['ADD'],'modify':counts['MODIFY'],'delete':0,
    'sourceAndResourceFiles':sum(r['path'].startswith(('app/','music/')) for r in changed),
    'protectedBaselineFiles':len(baseline)-counts['MODIFY'],'crc':'PASS','safeRelativePaths':'PASS','duplicates':0,'membershipPathsAndHashes':'PASS',
    'manifestSelfHashPolicy':'Manifest itself is the sole extra ZIP member; its hash is here to avoid recursion.',
    'separateEvidence':[info(p) for p in sorted((DELIVERY/'evidence').glob('*')) if p.is_file()],
    'zipMemberCrc32':crcs}
(DELIVERY/'DELIVERY_INTEGRITY.json').write_text(json.dumps(integrity,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in integrity.items() if k not in ['zipMemberCrc32','separateEvidence']},indent=2))
