"""Hash-protected, changed-files-only delivery. Run after QA/report completion."""
from pathlib import Path, PurePosixPath
from collections import Counter
import csv, hashlib, json, os, shutil, subprocess, zipfile
import xml.etree.ElementTree as ET

R=Path(__file__).resolve().parents[2]
H=R/'handover/fix_r3'; E=H/'evidence_optional'; D=R/'docs/reports/fix_r3'
SDK=Path(os.environ['LOCALAPPDATA'])/'Android/Sdk/build-tools/36.0.0'
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def info(p): return dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p))
def read(p):
    b=p.read_bytes()
    return b.decode('utf-16' if b.startswith((b'\xff\xfe',b'\xfe\xff')) else 'utf-8-sig',errors='replace')
def result(name):
    for line in read(E/name).splitlines():
        if line.startswith('{'): return json.loads(line)
    raise AssertionError('Missing instrumented result: '+name)
def main():
    tests={}
    for variant in ['Debug','Release']:
        count=Counter()
        for p in (R/f'app/build/test-results/test{variant}UnitTest').glob('TEST-*.xml'):
            root=ET.parse(p).getroot()
            for k in ['tests','failures','errors','skipped']:count[k]+=int(root.get(k,'0'))
        assert count['tests']>=102 and count['failures']==count['errors']==0
        tests[variant.lower()+'_jvm']=dict(count)
        issues=Counter(x.get('severity') for x in ET.parse(R/f'app/build/reports/lint-results-{variant.lower()}.xml').getroot().findall('issue'))
        assert not issues['Error'] and not issues['Fatal']
        tests[variant.lower()+'_lint']=dict(issues)
    names=['optimized_camera_final.txt','optimized_camera_compact_final.txt','optimized_core_final.txt','owner_debug_camera_final.txt']
    for width in [320,360,393]:
        for font in ['1.0','1.3']:
            names.append(f'compact_{width}_{font}'+('_retry' if width==360 and font=='1.0' else '')+'.txt')
    for name in names:
        row=result(name);assert row['status']=='PASS_EXECUTED_UI_ASSERTIONS',(name,row)
        tests[name]=row
    tests['ump']=result('ump_official_form_test.txt')
    assert tests['ump']['status']=='PASS_OFFICIAL_UMP_FORM'
    assert tests['ump']['qa_refusal_clicked'] and tests['ump']['privacy_options_reopened_from_settings']
    tests['ads']=result('owner_ads_final_test.txt')
    assert tests['ads']['status'] in ['PARTIAL_NATIVE_NOT_SERVED','PASS_EXECUTED_SDK_AND_UI_ASSERTIONS']
    assert any(c['case']=='navigation_third_back_and_90s_skip' for c in tests['ads']['cases'])
    (H/'TEST_SUMMARY.json').write_text(json.dumps(tests,indent=2),encoding='utf-8')
    apk=H/'Kinetic_Pendulum_Melody_FIX_R3_DEBUG.apk'
    shutil.copy2(R/'app/build/outputs/apk/debug/app-debug.apk',apk)
    assert tests['owner_debug_camera_final.txt']['installed_apk_sha256']==sha(apk)
    badging=subprocess.check_output([str(SDK/'aapt2.exe'),'dump','badging',str(apk)],text=True,encoding='utf-8',errors='replace')
    xml=subprocess.check_output([str(SDK/'aapt2.exe'),'dump','xmltree',str(apk),'--file','AndroidManifest.xml'],text=True,encoding='utf-8',errors='replace')
    assert "name='com.akrh.mlb_guide.fixr3qa'" in badging
    assert 'testOnly(0x01010272)=false' in xml and 'debuggable(0x0101000f)=true' in xml
    assert 'ca-app-pub-2977279147214946~6595928004' in xml
    with zipfile.ZipFile(apk) as z:
        assert z.testzip() is None
        dex=b''.join(z.read(n) for n in z.namelist() if n.endswith('.dex'))
        for unit in ['9257395921','2247696110','1033173712']:
            assert ('ca-app-pub-3940256099942544/'+unit).encode() in dex
        for unit in ['6698919370','8113457565','7887445489']:
            assert ('ca-app-pub-2977279147214946/'+unit).encode() not in dex
        for model in ['face_landmarker.task','hand_landmarker.task']:
            assert hashlib.sha256(z.read('assets/'+model)).hexdigest()==sha(R/'app/src/main/assets'/model)
    for args in [[str(SDK/'apksigner.bat'),'verify','--verbose','--print-certs',str(apk)],
                 [str(SDK/'zipalign.exe'),'-c','-P','16','4',str(apk)]]:
        run=subprocess.run(args,capture_output=True,text=True,encoding='utf-8',errors='replace')
        assert run.returncode==0,run.stderr
        (E/('apk_signature.txt' if 'apksigner' in args[0] else 'apk_alignment.txt')).write_text(run.stdout+run.stderr,encoding='utf-8')
    baseline=json.loads((E/'baseline.json').read_text()); before=baseline['workspace']
    modified=[]; preserved=0
    for relative,data in before.items():
        p=R/relative
        assert p.is_file(),'Unapproved deletion: '+relative
        if sha(p)!=data['sha256']:modified.append(relative)
        else:preserved+=1
    for p,data in baseline['external_read_only'].items():assert sha(Path(p))==data['sha256'],p
    prior=R/'handover/repack_mythic_r2/Kinetic_Pendulum_Melody_2.4.7_39_RELEASE.aab'
    assert sha(prior)=='1b1cf8bfece031f77f21249ac9e6aa43b1e70f022878382f93dadb12ba13863a'
    (D/'APK_HASHES.json').write_text(json.dumps(info(apk),indent=2),encoding='utf-8')
    with (D/'EVIDENCE_INDEX.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=['path','bytes','sha256']);writer.writeheader()
        for p in sorted(E.rglob('*')):
            if p.is_file() and p.name not in ['ump_device_private.json','delivery_run.log']:
                writer.writerow(dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)))
    ignored={'build','.gradle','.kotlin','__pycache__','.git','handover'};added=[]
    manifest=D/'DELTA_MANIFEST.csv'
    for current,dirs,files in os.walk(R):
        dirs[:]=[d for d in dirs if d not in ignored]
        for name in files:
            p=Path(current)/name;rel=p.relative_to(R).as_posix()
            if rel not in before and p!=manifest:added.append(rel)
    helper='scripts/fix_r3/preflight.py'
    if helper not in added:added.append(helper);preserved-=1
    paths=sorted(set(modified+added))
    assert all(p.startswith(('app/','scripts/fix_r3/','docs/reports/fix_r3/')) for p in paths),paths
    with manifest.open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=['path','action','bytes','sha256']);writer.writeheader()
        for p in paths:writer.writerow(dict(path=p,action='MODIFY' if p in modified else 'ADD',bytes=(R/p).stat().st_size,sha256=sha(R/p)))
    archive=H/'Kinetic_FIX_R3_LEAN_DELTA.zip'; members=paths+[manifest.relative_to(R).as_posix()]
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in members:z.write(R/p,p)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and set(z.namelist())==set(members)
        assert not any(v>1 for v in Counter(n.casefold() for n in z.namelist()).values())
        for p in z.namelist():
            q=PurePosixPath(p);assert not q.is_absolute() and '..' not in q.parts and ':' not in p and '\\' not in p
            assert hashlib.sha256(z.read(p)).hexdigest()==sha(R/p)
    integrity=dict(status='PASS_DELIVERY_INTEGRITY',technical_status='PARTIAL_NATIVE_SERVING_AND_DEVICE_UAT_PENDING',
        apk=info(apk),delta=info(archive),manifest=info(manifest),changes=dict(ADD=len(added),MODIFY=len(modified),DELETE=0),
        zip_crc='PASS',duplicate_and_traversal='PASS',manifest_membership_and_hashes='PASS',
        preserved_baseline_files=preserved,external_inputs_unchanged=True,old_release_aab_unchanged=True,git='NO_GIT_REPO')
    (H/'DELIVERY_INTEGRITY.json').write_text(json.dumps(integrity,indent=2),encoding='utf-8')
    print(json.dumps(integrity,indent=2))
if __name__=='__main__':main()
