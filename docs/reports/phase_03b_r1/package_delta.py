"""Changed-only source/docs delivery with closed ZIP membership and per-file hashes."""
from pathlib import Path,PurePosixPath
import csv,hashlib,json,os,re,shutil,subprocess,zipfile,collections
ROOT=Path(__file__).resolve().parents[3];REPORT=Path(__file__).parent
DELIVERY=ROOT/'handover/phase_03b_r1';DELIVERY.mkdir(parents=True,exist_ok=True)
APK=DELIVERY/'Kinetic_Music_Pendulum_03B_R1_Premium_Studio_debug.apk'
ZIP=DELIVERY/'PHASE_03B_R1_ADVANCED_EDITOR_PREMIUM_UI_DELTA.zip';MANIFEST=REPORT/'DELTA_MANIFEST.csv'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def info(p):return dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=sha(p))
machine=json.loads((REPORT/'evidence/MACHINE_VALIDATION.json').read_text())
assert machine['totalTests']==38 and machine['lintErrors']==0
assert all(int(x['failures'])==int(x['errors'])==int(x['skipped'])==0 for x in machine['tests'])
assert json.loads((REPORT/'evidence/VALIDATION.json').read_text())['status'].startswith('PASS')
assert json.loads((REPORT/'evidence/OWNER_DATA_FINAL.json').read_text())['originalRowsUnchanged']
assert json.loads((REPORT/'evidence/CATALOG_REGRESSION.json').read_text())['all20ProgramPcmUnchanged']
current_sha=sha(ROOT/'app/build/outputs/apk/debug/app-debug.apk')
complete=json.loads((REPORT/'evidence/DELIVERY_QA_COMPLETE.json').read_text())
assert complete['apkSha256']==current_sha and complete['status'].startswith('COMPLETE')
layouts=json.loads((REPORT/'evidence/LAYOUT_RESULTS.json').read_text())
assert len(layouts)==4 and all(x.get('status')=='EXECUTED' and x.get('apkSha256')==current_sha for x in layouts)
for result_name in ['FINAL_POLISH_VALIDATION.json','UI_EXPORT_RESULTS.json','LEGACY_VALIDATION.json']:
    assert json.loads((REPORT/'evidence'/result_name).read_text())['status'].startswith('PASS'),result_name
storage=json.loads((REPORT/'evidence/UI_STORAGE_RESULTS.json').read_text())
assert storage['status'].startswith('PASS') and storage['noOwnedQaRowsRemain']
assert json.loads((REPORT/'evidence/HERO_ALPHA_VALIDATION.json').read_text())['status']=='PASS_REAL_ALPHA'
assert json.loads((REPORT/'evidence/FINAL_DEVICE_RESTORE.json').read_text())['status']=='PASS_RESTORED_RECORDED_OWNER_SETTINGS'
shutil.copyfile(ROOT/'app/build/outputs/apk/debug/app-debug.apk',APK)
baseline={r['path']:r for r in json.loads((REPORT/'BASELINE_INVENTORY.json').read_text())['files']}
changed=[]
for base,dirs,names in os.walk(ROOT):
    dirs[:]=sorted(d for d in dirs if d not in {'.git','.gradle','.kotlin','.idea','build','__pycache__'})
    for name in sorted(names):
        p=Path(base)/name;rel=p.relative_to(ROOT).as_posix()
        if rel.startswith('handover/') or p==MANIFEST or name=='local.properties':continue
        prior=baseline.get(rel)
        if prior is None or sha(p)!=prior['sha256']:
            assert not rel.endswith(('.db','.db-wal','.apk','.keystore','.jks')) and not rel.startswith('design/reference/competitor/'),rel
            changed.append(dict(path=rel,action='ADD' if prior is None else 'MODIFY',bytes=p.stat().st_size,sha256=sha(p),
                reason='03B-R1 immutable music editor / premium native UI' if rel.startswith(('app/','music/')) else '03B-R1 original assets, scoped documentation or actual QA evidence'))
missing=[p for p in baseline if not (ROOT/p).exists()];assert not missing,missing
modified=[r['path'] for r in changed if r['action']=='MODIFY']
assert all(p=='app/build.gradle.kts' or p.startswith('app/src/main/java/com/kineticmusic/pendulum/ui/') for p in modified),modified
with MANIFEST.open('w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=['path','action','bytes','sha256','reason']);w.writeheader();w.writerows(changed)
with zipfile.ZipFile(ZIP,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for r in changed:z.write(ROOT/r['path'],r['path'])
    z.write(MANIFEST,MANIFEST.relative_to(ROOT).as_posix())
with zipfile.ZipFile(ZIP) as z:
    names=z.namelist();assert len(names)==len(set(names));assert z.testzip() is None
    assert set(names)=={r['path'] for r in changed}|{MANIFEST.relative_to(ROOT).as_posix()}
    for name in names:
        path=PurePosixPath(name);assert not path.is_absolute() and '..' not in path.parts and ':' not in name and '\\' not in name
    for r in changed:
        data=z.read(r['path']);assert len(data)==r['bytes'] and hashlib.sha256(data).hexdigest()==r['sha256']
    assert z.read(MANIFEST.relative_to(ROOT).as_posix())==MANIFEST.read_bytes()
    crcs=[dict(path=i.filename,crc32=format(i.CRC,'08x'),bytes=i.file_size) for i in z.infolist()]
cert=subprocess.check_output([str(Path(os.environ['LOCALAPPDATA'])/'Android/Sdk/build-tools/36.0.0/apksigner.bat'),'verify','--print-certs',str(APK)],text=True)
certsha=re.search(r'certificate SHA-256 digest: (\w+)',cert).group(1)
priorcert=json.loads((ROOT/'handover/phase_03a/DELIVERY_INTEGRITY.json').read_text())['debugCertificateSha256'];assert certsha==priorcert
installedPath=subprocess.check_output(['adb','-s','emulator-5554','shell','pm','path','com.kineticmusic.pendulum.debug'],text=True).strip().split('package:')[-1]
installed=subprocess.check_output(['adb','-s','emulator-5554','exec-out','run-as','com.kineticmusic.pendulum.debug','sha256sum',installedPath],text=True).split()[0]
assert installed==sha(APK)
counts=collections.Counter(r['action'] for r in changed)
integrity=dict(phase='03B-R1',status='PARTIAL',ownerUat='PENDING',package='com.kineticmusic.pendulum.debug',
    debugCertificateSha256=certsha,debugCertificateMatchesPrevious=True,git='NO_GIT_REPO; no mutation',
    apk=info(APK),installedApkSha256=installed,delta=info(ZIP),manifest=info(MANIFEST),
    add=counts['ADD'],modify=counts['MODIFY'],delete=0,zipEntries=len(names),
    changedFilesExcludingManifest=len(changed),protectedBaselineFiles=len(baseline)-counts['MODIFY'],
    crc='PASS',safeRelativePaths='PASS',duplicates=0,membershipPathsAndHashes='PASS',
    manifestSelfHashPolicy='Manifest is the sole extra ZIP member; its SHA256 is here to avoid recursion. APK/integrity are outside ZIP.',
    modifiedBaselinePaths=modified,zipMemberCrc32=crcs)
(DELIVERY/'DELIVERY_INTEGRITY.json').write_text(json.dumps(integrity,indent=2),encoding='utf-8')
shutil.copyfile(MANIFEST,DELIVERY/'DELTA_MANIFEST.csv')
print(json.dumps({k:v for k,v in integrity.items() if k!='zipMemberCrc32'},indent=2))
