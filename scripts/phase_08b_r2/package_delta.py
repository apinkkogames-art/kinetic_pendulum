"""Changed/new only, exact baseline protection, independent ZIP/manifest/APK verification."""
from pathlib import Path,PurePosixPath
from collections import Counter
import hashlib,json,csv,zipfile,zlib,subprocess,re
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'handover/phase_08b_r2';E=OUT/'evidence_optional';R=ROOT/'docs/reports/phase_08b_r2'
APK=OUT/'Kinetic_Music_Pendulum_08B_R2_testOnly.apk';ZIP=OUT/'PHASE_08B_R2_LEAN_DELTA.zip';MANIFEST=R/'DELTA_MANIFEST.csv'
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def metadata(p):return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
baseline=json.loads((E/'baseline.json').read_text())
allowed={
'app/build.gradle.kts','app/src/androidTest/AndroidManifest.xml',
'app/src/androidTest/java/com/kineticmusic/pendulum/UmpRuntimeVerification.kt',
'app/src/main/java/com/kineticmusic/pendulum/MainActivity.kt',
'app/src/main/java/com/kineticmusic/pendulum/ads/AdPolicy.kt',
'app/src/main/java/com/kineticmusic/pendulum/ads/AdsOrchestrator.kt',
'app/src/main/java/com/kineticmusic/pendulum/ads/AdOpportunities.kt',
'app/src/main/java/com/kineticmusic/pendulum/privacy/ConsentCoordinator.kt',
'app/src/main/java/com/kineticmusic/pendulum/privacy/PrivacyFoundation.kt',
'app/src/main/java/com/kineticmusic/pendulum/privacy/UmpConsentDriver.kt',
'app/src/main/java/com/kineticmusic/pendulum/ui/PendulumApp.kt',
'app/src/main/java/com/kineticmusic/pendulum/ui/AdPlacements.kt',
'app/src/main/java/com/kineticmusic/pendulum/ui/HandMusicScreen.kt',
'app/src/main/java/com/kineticmusic/pendulum/ui/SongsScreen.kt',
'app/src/test/java/com/kineticmusic/pendulum/ads/AdPolicyTest.kt',
'app/src/test/java/com/kineticmusic/pendulum/ads/RevisionOpportunityTest.kt',
'app/src/test/java/com/kineticmusic/pendulum/privacy/PrivacyFoundationTest.kt'}
assert all((ROOT/p).exists() for p in baseline),'No deletions authorized'
actual_modified={p for p,v in baseline.items() if sha(ROOT/p)!=v['sha256']}
assert actual_modified==allowed,('Unexpected scope difference',actual_modified^allowed)
protected=set(baseline)-allowed
assert all(sha(ROOT/p)==baseline[p]['sha256'] for p in protected)
files=[ROOT/'app/build.gradle.kts']+[p for p in (ROOT/'app/src').rglob('*') if p.is_file()]
files += list((ROOT/'scripts/phase_08b_r2').glob('*.py'))
files += [p for p in R.iterdir() if p.is_file() and p.name not in ['DELTA_MANIFEST.csv','DELIVERY_INTEGRITY.json']]
private=json.loads((ROOT/'handover/phase_08b_r1/evidence_optional/ump_device_private.json').read_text())
owner_id=re.search(r'^kineticAdmobAppId=(.+)$',(ROOT/'local.properties').read_text(),re.M).group(1).strip()
rows=[]
for p in sorted(set(files)):
    path=p.relative_to(ROOT).as_posix();digest=sha(p)
    if path in baseline and digest==baseline[path]['sha256']:continue
    assert p.suffix in ['.kt','.kts','.xml','.py','.csv','.json','.md']
    assert not any(x in path for x in ['/build/','evidence_optional','local.properties','google-services.json','__pycache__'])
    content=p.read_text(encoding='utf-8-sig')
    assert private['testDeviceHash'] not in content and owner_id not in content,'Private configuration leaked'
    rows.append({'path':path,'action':'MODIFY' if path in baseline else 'ADD','classification':'SOURCE_OR_BUILD' if path.startswith('app/') and '/test/' not in path and '/androidTest/' not in path else 'TEST' if path.startswith('app/') else 'QA_TOOL' if path.startswith('scripts/') else 'REPORT','bytes':p.stat().st_size,'sha256':digest})
with MANIFEST.open('w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=['path','action','classification','bytes','sha256']);w.writeheader();w.writerows(rows)
expected={v['path'] for v in rows}|{MANIFEST.relative_to(ROOT).as_posix()}
with zipfile.ZipFile(ZIP,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for name in sorted(expected):z.write(ROOT/name,name)
with zipfile.ZipFile(ZIP) as z:
    names=z.namelist();assert len(names)==len({n.casefold() for n in names})
    assert set(names)==expected and z.testzip() is None
    for name in names:
        p=PurePosixPath(name)
        assert not p.is_absolute() and '..' not in p.parts and ':' not in name and '\\' not in name
        assert hashlib.sha256(z.read(name)).hexdigest()==sha(ROOT/name)
    for row in rows:
        assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
        assert len(z.read(row['path']))==row['bytes']
independent=subprocess.check_output(['powershell','-NoProfile','-Command',f"(Get-FileHash -LiteralPath '{APK}' -Algorithm SHA256).Hash"],text=True).strip().lower();assert independent==sha(APK)
evidence=[{'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(E.rglob('*')) if p.is_file() and p.name not in ['physical_runner.lock','packaging_result.json']]
index=OUT/'EVIDENCE_INDEX.csv'
with index.open('w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=['path','bytes','sha256']);w.writeheader();w.writerows(evidence)
result={'phase':'08B-R2','status':'PARTIAL_WITH_EXPLICIT_BLOCKERS','owner_gate':'PENDING','apk':metadata(APK),'zip':metadata(ZIP),'manifest':metadata(MANIFEST),'evidence_index':metadata(index),'actions':dict(Counter(v['action'] for v in rows)),'deletions':[],
        'zip_crc32':f'{zlib.crc32(ZIP.read_bytes())&0xffffffff:08x}','all_member_crcs':'PASS','casefold_duplicates':False,'path_traversal':False,'manifest_membership':'PASS','per_file_hashes_and_sizes':'PASS','independent_apk_sha256':'PASS_POWERSHELL_DOTNET',
        'baseline_files':len(baseline),'unchanged_baseline_files_verified':len(protected),'baseline_missing':0,'protected_authority_R1_music_assets_schemas_resources':'PASS','private_test_registration_and_owner_app_config_in_delta':False,
        'manifest_self_hash':'Manifest itself independently hashed here; excluded self-row to avoid recursion','integrity_json':'External to ZIP to avoid recursive ZIP hash; identical copy under docs/reports/phase_08b_r2','git':'NO_GIT_REPO; no init/commit/push/reset/clean'}
payload=json.dumps(result,indent=2)
(OUT/'DELIVERY_INTEGRITY.json').write_text(payload,encoding='utf-8');(R/'DELIVERY_INTEGRITY.json').write_text(payload,encoding='utf-8')
print(payload)
