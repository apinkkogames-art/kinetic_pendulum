"""Assemble changed-files-only title handover and validate every delivery hash."""
from pathlib import Path,PurePosixPath
from collections import Counter
import csv,hashlib,json,os,shutil,subprocess,zipfile
import xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[2];H=R/'handover/title_music_r5';E=H/'evidence_optional';D=R/'docs/reports/title_music_r5'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def info(p):return dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p))
def write(p,v):p.write_text(json.dumps(v,indent=2),encoding='utf-8')
def checkzip(p,members):
    with zipfile.ZipFile(p) as z:
        assert z.testzip() is None and set(z.namelist())==set(members)
        assert len(z.namelist())==len(set(x.casefold() for x in z.namelist()))
        for n in z.namelist():
            assert not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and ':' not in n and '\\' not in n
            assert hashlib.sha256(z.read(n)).hexdigest()==members[n]
def main():
    subprocess.run(['py','-3',str(R/'scripts/title_music_r5/verify_scope.py')],check=True,capture_output=True)
    scope=json.loads((H/'SCOPE_VERIFICATION.json').read_text());assert scope['status']=='PASS_EXACT_TITLE_ONLY_SCOPE'
    listing=json.loads((H/'LISTING_VALIDATION.json').read_text());assert listing['status']=='PASS_TITLE_ONLY_PIXELS'
    aab=json.loads((H/'AAB_VERIFICATION.json').read_text());assert aab['status']=='TECHNICAL_AAB_PASS'
    tests={}
    for module,task,minimum in [('app','testDebugUnitTest',103),('app','testReleaseUnitTest',103),('music','test',137)]:
        count=Counter()
        for p in (R/f'{module}/build/test-results/{task}').glob('TEST-*.xml'):
            root=ET.parse(p).getroot()
            for k in ['tests','errors','failures','skipped']:count[k]+=int(root.get(k,'0'))
        assert count['tests']>=minimum and count['errors']==count['failures']==0,(module,task,count)
        tests[module+'_'+task]=dict(count)
    for variant in ['debug','release']:
        issues=Counter(x.get('severity') for x in ET.parse(R/f'app/build/reports/lint-results-{variant}.xml').getroot().findall('issue'))
        assert issues['Error']==issues['Fatal']==0,issues
        tests['lint_'+variant]=dict(issues)
    tests['music_execution']='UP-TO-DATE: unchanged sources; 137 existing results, not a fresh run'
    for name in ['watermark_native_result.json','layouts_native_result.json','title_about_native_result.json']:
        p=E/name
        tests[name]=json.loads(p.read_text()) if p.exists() else {'status':'NOT_RUN'}
        assert tests[name]['status'].startswith('PASS'),(name,tests[name])
    tests['initial_native_attempts']={'layouts_native.log':'FAIL: old 3.5s timing raced four-second startup/demo ad',
        'layouts_r7_native.log':'PARTIAL: old visual runner waited for demo dismissal; final corrected title layout workflow PASS'}
    tests['prior_R4_limits']='Legacy Hand readiness and API30 Pause remain owner/device UAT pending; no fixes in title scope.'
    write(H/'TEST_SUMMARY.json',tests)
    qa=H/'Kinetic_Pendulum_Music_2.4.9_41_QA.apk'
    shutil.copy2(R/'app/build/outputs/apk/debug/app-debug.apk',qa)
    meta=json.loads((R/'app/build/outputs/apk/debug/output-metadata.json').read_text())
    assert meta['applicationId']=='com.akrh.mlb_guide.fixr3qa' and meta['elements'][0]['versionCode']==41
    assert sha(qa)==tests['layouts_native_result.json']['installed_apk_sha256']
    sdk=Path(os.environ['LOCALAPPDATA'])/'Android/Sdk/build-tools/36.0.0'
    for executable,args,log in [('apksigner.bat',['verify','--verbose','--print-certs'],'qa_signature.log'),
                                ('zipalign.exe',['-c','-P','16','4'],'qa_alignment.log')]:
        run=subprocess.run([str(sdk/executable),*args,str(qa)],capture_output=True,text=True,encoding='utf-8',errors='replace')
        assert run.returncode==0,run.stderr
        (E/log).write_text(run.stdout+run.stderr,encoding='utf-8')
    artifacts=aab['artifacts'].copy()
    for row in artifacts.values():assert info(Path(row['path']))==row
    artifacts['qa_debug_apk']=info(qa)
    assetszip=H/'Kinetic_Pendulum_Music_STORE_9_PNG.zip'
    checkzip(assetszip,{r['path']:r['sha256'] for r in listing['assets']})
    artifacts['store_9_png']=info(assetszip)
    write(D/'ARTIFACTS.json',artifacts)
    with (D/'STORE_ASSETS.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=['path','width','height','bytes','sha256']);w.writeheader()
        for row in listing['assets']:w.writerow({k:row[k] for k in w.fieldnames})
    with (D/'EVIDENCE_INDEX.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=['path','bytes','sha256']);w.writeheader()
        for p in sorted(E.rglob('*')):
            if p.is_file() and not any(x in p.relative_to(E).parts for x in ['chrome_listing_profile','private_backup']):
                w.writerow(dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)))
    before=json.loads((E/'baseline.json').read_text())['workspace']
    modified=scope['changed_existing'];added=[];manifest=D/'DELTA_MANIFEST.csv'
    for current,dirs,files in os.walk(R):
        dirs[:]=[d for d in dirs if d not in {'build','.gradle','.kotlin','__pycache__','.git','handover'}]
        for name in files:
            p=Path(current)/name;rel=p.relative_to(R).as_posix()
            if rel not in before and p!=manifest:added.append(rel)
    helper='scripts/title_music_r5/preflight.py'
    if helper not in added:added.append(helper)
    paths=sorted(set(modified+added))
    assert all(p.startswith(('app/','scripts/title_music_r5/','docs/reports/title_music_r5/','store_title_music_r5/')) for p in paths),paths
    with manifest.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=['path','action','classification','bytes','sha256']);w.writeheader()
        for rel in paths:
            kind='SOURCE' if rel.startswith('app/') else 'REPORT' if rel.startswith('docs/') else 'EDITABLE_STORE_LAYOUT' if rel.startswith('store_') else 'REPRODUCTION_SCRIPT'
            w.writerow(dict(path=rel,action='MODIFY' if rel in modified else 'ADD',classification=kind,bytes=(R/rel).stat().st_size,sha256=sha(R/rel)))
    archive=H/'Kinetic_Pendulum_Music_2.4.9_41_LEAN_DELTA.zip'
    members={p:sha(R/p) for p in paths+[manifest.relative_to(R).as_posix()]}
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in members:z.write(R/p,p)
    checkzip(archive,members)
    integrity=dict(status='PASS_DELIVERY_INTEGRITY',title_scope='PASS',owner_gate='PENDING',production_runtime_acceptance='PENDING_EXISTING_R4_LIMITS',
        artifacts=artifacts,delta=info(archive),manifest=info(manifest),changes=dict(ADD=len(set(added)),MODIFY=len(set(modified)),DELETE=0),
        zip_crc='PASS',duplicate_and_path_traversal='PASS',manifest_membership_and_hashes='PASS',
        unchanged_baseline_files=scope['preserved_baseline_files']-1,previous_release_and_listing_unchanged=True,original_key_unchanged=True,
        store_non_title_pixels='IDENTICAL',git='NO_GIT_REPO',git_operations='NONE',play_uploaded=False)
    write(H/'DELIVERY_INTEGRITY.json',integrity)
    print(json.dumps(integrity,indent=2))
if __name__=='__main__':main()
