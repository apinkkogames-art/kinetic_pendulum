"""Capture current isolated QA UI; preserve owner installation and known QA records."""
from pathlib import Path
import json,subprocess,hashlib,re,sys
R=Path(__file__).resolve().parents[2];E=R/'handover/store_listing_violet_20261119/evidence_optional'
ADB=['adb','-s','df286ab3'];PKG='com.akrh.mlb_guide.consentqa'
def run(name,args,timeout=180):
    p=subprocess.run(ADB+args,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=timeout)
    (E/(name+'.txt')).write_text(p.stdout+p.stderr,encoding='utf-8')
    assert p.returncode==0,(name,p.stdout+p.stderr)
    return p.stdout+p.stderr
def owner(name):
    s=run(name,['shell','dumpsys','package','com.akrh.mlb_guide'])
    return [x.strip() for x in s.splitlines() if re.search(r'versionCode=|versionName=|lastUpdateTime=|firstInstallTime=',x)]
def main():
    assert run('device',['shell','getprop','ro.product.model']).strip()=='24069PC21G'
    before=owner('owner_before')
    meta=run('qa_identity',['shell','dumpsys','package',PKG])
    assert 'versionCode=39 ' in meta and 'DEBUGGABLE' in meta and 'TEST_ONLY' in meta
    test=R/'app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk'
    run('install_capture_runner',['install','-r','-t',str(test)])
    camera_was_granted='android.permission.CAMERA: granted=true' in meta
    if not camera_was_granted:run('grant_qa_camera',['shell','pm','grant',PKG,'android.permission.CAMERA'])
    try:
        args=['shell','am','instrument','-w','-r']
        if '--camera-only' in sys.argv:args+=['-e','mode','camera']
        body=run('capture_runner',args+[PKG+'.test/com.kineticmusic.pendulum.ListingVioletCapture'])
    finally:
        # Revoking a permission kills its process; do this only after instrumentation ends.
        if not camera_was_granted:run('restore_qa_camera',['shell','pm','revoke',PKG,'android.permission.CAMERA'])
    match=re.search(r'INSTRUMENTATION_RESULT: stream=(\{.*\})',body);assert match,body[-1000:]
    result=json.loads(match[1]);(E/'native_capture_result.json').write_text(json.dumps(result,indent=2))
    # Retain partial UI capture evidence for diagnosis, never substitute for a PASS.
    for row in result.get('captures',[]):
        name=row['name'];p=subprocess.run(ADB+['exec-out','run-as',PKG,'cat','cache/listing_violet/'+name+'.png'],capture_output=True)
        assert p.returncode==0 and p.stdout.startswith(b'\x89PNG')
        (E/(name+'.png')).write_bytes(p.stdout)
    assert before==owner('owner_after')
    assert result['status']=='PASS',result
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
