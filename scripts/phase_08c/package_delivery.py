"""Package only reviewed 08C changes; verify baseline, archive and payload integrity."""
from pathlib import Path, PurePosixPath
import csv, hashlib, io, json, zipfile

R=Path(__file__).resolve().parents[2]
H=R/'handover/phase_08c'; E=H/'evidence_optional'
baseline=json.loads((E/'baseline.json').read_text(encoding='utf-8-sig'))
state=json.loads((H/'FINAL_STATE.json').read_text(encoding='utf-8-sig'))

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''): h.update(block)
    return h.hexdigest()

reviewed={
 'app/build.gradle.kts','app/src/androidTest/AndroidManifest.xml',
 'app/src/test/java/com/kineticmusic/pendulum/ads/AdPolicyTest.kt',
 'app/src/test/java/com/kineticmusic/pendulum/ads/AppEntryBoundaryTest.kt',
 'app/src/test/java/com/kineticmusic/pendulum/ads/RevisionOpportunityTest.kt',
 'app/src/test/java/com/kineticmusic/pendulum/privacy/Phase08aContractTest.kt',
 'app/src/main/java/com/kineticmusic/pendulum/ads/AdPolicy.kt',
 'app/src/main/java/com/kineticmusic/pendulum/ads/AdsOrchestrator.kt',
 'app/src/main/java/com/kineticmusic/pendulum/ads/AppEntryBoundary.kt',
 'app/src/main/java/com/kineticmusic/pendulum/ads/GoogleDemoAds.kt',
 'app/src/main/java/com/kineticmusic/pendulum/privacy/PrivacyFoundation.kt',
 'app/src/main/java/com/kineticmusic/pendulum/ui/SettingsScreen.kt',
}
reviewed.update('app/src/main/res/'+p+'/strings.xml' for p in [
 'values','values-b+zh+Hant','values-de-rDE','values-es-rES',
 'values-fr-rFR','values-ja-rJP','values-ko-rKR','values-pt-rBR'])
modified=[];removed=[];unchanged=0
for name,digest in baseline.items():
    p=R/name
    if not p.is_file():removed.append(name)
    elif sha(p)!=digest:modified.append(name)
    else:unchanged+=1
assert not removed,('Unexpected baseline deletion',removed)
assert set(modified)==reviewed,('Unexpected/missing baseline change',set(modified)^reviewed)
print('Baseline verified:',len(baseline),'files;',unchanged,'unchanged;',len(modified),'reviewed changes',flush=True)

payload=set(modified)
payload.add('app/proguard-rules.pro')
payload.add('app/src/androidTest/java/com/kineticmusic/pendulum/OptimizedUiVerification.java')
payload.update(p.relative_to(R).as_posix() for p in (R/'app/src/main/res').glob('*/strings_08c.xml'))
payload.update(p.relative_to(R).as_posix() for p in (R/'scripts/phase_08c').iterdir() if p.is_file() and p.suffix in ('.py','.ps1','.java'))
payload.update(p.relative_to(R).as_posix() for p in (R/'docs/reports/phase_08c').iterdir() if p.is_file() and not p.name.startswith('00_'))
payload.add('handover/phase_08c/FINAL_STATE.json')

def safe(name):
    parts=PurePosixPath(name).parts
    assert not PurePosixPath(name).is_absolute() and '..' not in parts and '\\' not in name and ':' not in name
    assert not any(p in parts for p in ['build','.gradle','__pycache__','evidence_optional'])
    assert Path(name).suffix.lower() not in ['.apk','.aab','.jks','.pem','.jar','.db','.png','.mp4','.wav']
    assert Path(name).name not in ['google-services.json','local.properties','gradle.properties']
    return True

records=[]
for name in sorted(payload):
    safe(name);p=R/name
    digest=sha(p); assert name not in baseline or baseline[name]!=digest
    classification='REPORT' if name.startswith(('docs/reports/','handover/')) else 'TEST' if '/test/' in name or '/androidTest/' in name else 'SCRIPT' if name.startswith('scripts/') else 'RESOURCE' if '/res/' in name else 'CONFIG' if p.suffix in ('.kts','.pro') else 'SOURCE'
    records.append(dict(path=name,operation='MODIFY' if name in baseline else 'ADD',classification=classification,bytes=p.stat().st_size,sha256=digest))
manifest_name='handover/phase_08c/DELTA_MANIFEST.csv'
with (R/manifest_name).open('w',newline='',encoding='utf-8') as stream:
    writer=csv.DictWriter(stream,fieldnames=['path','operation','classification','bytes','sha256']);writer.writeheader();writer.writerows(records)
archive=H/'Kinetic_Music_Pendulum_PHASE_08C_LEAN_DELTA.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for name in sorted(payload|{manifest_name}):z.write(R/name,name)
with zipfile.ZipFile(archive) as z:
    names=z.namelist();assert z.testzip() is None
    assert len(names)==len(set(n.casefold() for n in names))
    assert set(names)==payload|{manifest_name}
    for name in names:safe(name)
    for row in records:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
    assert z.read(manifest_name)==(R/manifest_name).read_bytes()

evidence=[]
canonical=['app_open_upload_signed','final_signed_core','final_signed_camera','final_signed_settings',
           'final_signed_layouts_attempt','final_signed_layouts_assisted','locales_final','layouts_attempt2']
files={p for folder in canonical for p in (E/folder).rglob('*') if p.is_file()}
files.update(p for p in E.iterdir() if p.is_file() and p.suffix in ('.json','.txt','.log') and p.name!='baseline.json')
files.update(p for p in (R/'app/build/outputs/mapping/release').glob('*') if p.is_file())
for p in sorted(files):
    if 'private_' in p.name:continue
    evidence.append(dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)))
evidence_path=H/'EVIDENCE_INDEX.csv'
with evidence_path.open('w',newline='',encoding='utf-8') as stream:
    writer=csv.DictWriter(stream,fieldnames=['path','bytes','sha256']);writer.writeheader();writer.writerows(evidence)
artifacts=[]
for name in state['artifacts']:
    p=R/name;artifacts.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)))
result=dict(phase='08C',result=state['phase_result'],owner_gate='OWNER_UAT_PENDING',
 archive=dict(path=str(archive),bytes=archive.stat().st_size,sha256=sha(archive)),
 add=sum(r['operation']=='ADD' for r in records),modify=len(modified),delete=0,removals=[],
 payload_files=len(records),archive_entries=len(records)+1,manifest=dict(path=manifest_name,bytes=(R/manifest_name).stat().st_size,sha256=sha(R/manifest_name),self_membership='Manifest is included once; its own hash is covered here to avoid self-reference.'),
 zip_crc='PASS',duplicate_casefold='PASS',path_traversal='PASS',manifest_membership='PASS',per_file_hashes='PASS',
 baseline=dict(files_checked=len(baseline),unchanged=unchanged,reviewed_modified=len(modified),deleted=removed,protected_nonpayload='All baseline files outside the reviewed modification set match their original SHA256, including authority/reference/music/assets/schema/toolchain where present.'),
 evidence_index=dict(path=str(evidence_path),bytes=evidence_path.stat().st_size,sha256=sha(evidence_path),files=len(evidence),exclusions='Private database backup, Google configuration, SDK/tool jars, build caches and media beyond selected canonical evidence are not packaged or indexed.'),
 artifacts=artifacts,payload=records,git='NO_GIT_REPO; no init/commit/push/reset/clean',stop='AWAIT OWNER REVIEW')
(H/'DELIVERY_INTEGRITY.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k not in ('payload','artifacts')},indent=2))
