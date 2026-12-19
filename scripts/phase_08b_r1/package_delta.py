"""Lean baseline-diff delivery; no logs, APK, media, config or caches enter the ZIP."""
from pathlib import Path,PurePosixPath
from collections import Counter
import csv,hashlib,json,zipfile,zlib,subprocess

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'handover/phase_08b_r1'
E=OUT/'evidence_optional'
R=ROOT/'docs/reports/phase_08b_r1'
MANIFEST=R/'DELTA_MANIFEST.csv'
ZIP=OUT/'PHASE_08B_R1_LEAN_DELTA.zip'
APK=OUT/'Kinetic_Music_Pendulum_08B_R1_testOnly.apk'
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def metadata(p): return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}

def main():
    baseline=json.loads((E/'baseline/inventory.json').read_text(encoding='utf-8'))
    missing=[p for p in baseline if not (ROOT/p).exists()]
    assert not missing, f'Unapproved deletions: {missing}'
    def protected(p):
        return (p in ['AGENTS.md','README.md'] or p.startswith(('docs/authority/','design/authority/','music/src/',
            'app/src/main/java/com/kineticmusic/pendulum/data/','app/src/main/java/com/kineticmusic/pendulum/gl/'))
            or p.startswith('app/src/main/assets/') and p!='app/src/main/assets/information/open_source_notices.txt'
            or p.startswith('app/src/main/res/') and not Path(p).name.endswith('.xml')
            or p.endswith(('/AudioEngine.kt','/NativeMp4Renderer.kt','/HandCameraSession.kt','/FaceCameraSession.kt')))
    protection=[p for p in baseline if protected(p)]
    assert all(sha(ROOT/p)==baseline[p]['sha256'] for p in protection),'Protected source/asset changed'
    scoped=[ROOT/'app/build.gradle.kts']+[p for p in (ROOT/'app/src').rglob('*') if p.is_file()]
    scoped += [p for p in R.iterdir() if p.is_file() and p not in [MANIFEST,R/'DELIVERY_INTEGRITY.json']]
    scoped += [p for p in (ROOT/'scripts/phase_08b_r1').glob('*.py')]
    rows=[]
    for p in sorted(set(scoped)):
        path=p.relative_to(ROOT).as_posix();digest=sha(p)
        if path in baseline and digest==baseline[path]['sha256']:continue
        assert p.suffix.lower() not in ['.apk','.aab','.zip','.png','.jpg','.jpeg','.mp4','.wav','.jks','.keystore','.bin','.db']
        assert not any(x in path for x in ['google-services.json','local.properties','evidence_optional/','/build/','__pycache__'])
        rows.append({'path':path,'action':'MODIFY' if path in baseline else 'ADD','bytes':p.stat().st_size,'sha256':digest,'reason':'Authorized PHASE 08B-R1 source, resource, test or concise required audit/handover'})
    with MANIFEST.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['path','action','bytes','sha256','reason']);w.writeheader();w.writerows(rows)
    with zipfile.ZipFile(ZIP,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for row in rows:z.write(ROOT/row['path'],row['path'])
        z.write(MANIFEST,MANIFEST.relative_to(ROOT).as_posix())
    expected={row['path'] for row in rows}|{MANIFEST.relative_to(ROOT).as_posix()}
    with zipfile.ZipFile(ZIP) as z:
        names=z.namelist();assert len(names)==len(set(n.casefold() for n in names))
        assert set(names)==expected
        assert z.testzip() is None
        for name in names:
            path=PurePosixPath(name);assert not path.is_absolute() and '..' not in path.parts and ':' not in name and '\\' not in name
            assert hashlib.sha256(z.read(name)).hexdigest()==sha(ROOT/name)
        for row in rows:
            assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
            assert len(z.read(row['path']))==row['bytes']
    evidence=[]
    for p in sorted(E.rglob('*')):
        if p.is_file() and 'baseline' not in p.relative_to(E).parts and p.name!='packaging_result.txt':
            evidence.append({'path':p.relative_to(ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
    index=OUT/'EVIDENCE_INDEX.csv'
    with index.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['path','bytes','sha256']);w.writeheader();w.writerows(evidence)
    # Independent implementation (.NET via PowerShell) verifies the exported APK hash.
    independent=subprocess.check_output(['powershell','-NoProfile','-Command',f"(Get-FileHash -LiteralPath '{APK}' -Algorithm SHA256).Hash"],text=True).strip().lower()
    assert independent==sha(APK)
    integrity={'phase':'08B-R1','status':'PARTIAL_OWNER_UAT_PENDING','apk':metadata(APK),'zip':metadata(ZIP),
        'manifest':metadata(MANIFEST),'evidence_index':metadata(index),'actions':dict(Counter(row['action'] for row in rows)),
        'deletions':[],'zip_crc_all_members':'PASS','zip_crc32':f'{zlib.crc32(ZIP.read_bytes())&0xffffffff:08x}',
        'casefold_duplicates':False,'path_traversal':False,'manifest_membership':'PASS',
        'per_file_sha256_and_bytes':'PASS','independent_apk_sha256':'PASS_POWERSHELL_DOTNET',
        'protected_baseline_files':len(protection),'protected_baseline_hashes':'PASS',
        'baseline_original_files':len(baseline),'baseline_original_deletions':0,
        'manifest_self_row':'Excluded to avoid recursive self-hash; manifest independently hashed here',
        'integrity_json_location':'Outside ZIP to avoid recursive archive hash',
        'git':'NO_GIT_REPO; no init/commit/push/reset/clean',
        'sensitive_configs_and_raw_evidence_in_delta':False}
    (OUT/'DELIVERY_INTEGRITY.json').write_text(json.dumps(integrity,indent=2),encoding='utf-8')
    print(json.dumps(integrity,indent=2))

if __name__=='__main__':main()
