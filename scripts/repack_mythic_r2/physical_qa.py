"""Official UMP and rating tests only in the isolated consent sandbox."""
from pathlib import Path
import hashlib, json, re, shutil, subprocess, sys

R=Path(__file__).resolve().parents[2];H=R/'handover/repack_mythic_r2';E=H/'evidence_optional'
PKG='com.akrh.mlb_guide.consentqa';OWNER='com.akrh.mlb_guide';ADB=['adb','-s','df286ab3']
rows=[]
def run(name,args,timeout=180):
    p=subprocess.run(ADB+args,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=timeout)
    (E/(name+'.txt')).write_text(p.stdout+p.stderr,encoding='utf-8')
    rows.append({'case':name,'exit_code':p.returncode})
    (E/'physical_commands.json').write_text(json.dumps(rows,indent=2))
    assert p.returncode==0,(name,p.returncode)
    return p.stdout+p.stderr
def identity(name):
    s=run(name,['shell','dumpsys','package',OWNER])
    return [x.strip() for x in s.splitlines() if re.search(r'versionCode=|versionName=|lastUpdateTime=|firstInstallTime=',x)]
def main():
    assert run('device_model',['shell','getprop','ro.product.model']).strip()=='24069PC21G'
    before=identity('owner_before')
    cfg=(R/'app/build/generated/source/buildConfig/debug/com/kineticmusic/pendulum/BuildConfig.java').read_text()
    assert f'APPLICATION_ID = "{PKG}"' in cfg
    assert 'ADMOB_APP_ID = "ca-app-pub-2977279147214946~6595928004"' in cfg
    assert 'ADMOB_DEMO_ONLY = true' in cfg and 'ca-app-pub-2977279147214946/' not in cfg
    apk=R/'app/build/outputs/apk/debug/app-debug.apk'
    test=R/'app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk'
    ump_only='--ump-only' in sys.argv
    if not ump_only:run('install_consent_qa',['install','-r','-t',str(apk)])
    run('install_runner',['install','-r','-t',str(test)])
    private=E/'ump_device_private.json'
    if not private.exists():
        run('inspect_ump',['shell','am','instrument','-w','-r','-e','mode','inspect',
                PKG+'.test/com.kineticmusic.pendulum.RepackR2Verification'])
        logs=subprocess.check_output(ADB+['logcat','-d','-s','UserMessagingPlatform'],text=True,encoding='utf-8',errors='replace')
        hashes=re.findall(r'addTestDeviceHashedId\("([A-Fa-f0-9]{32})"\)',logs)
        assert hashes,'Official test-device registration not observed'
        private.write_text(json.dumps({'testDeviceHash':hashes[-1]}),encoding='utf-8')
    device_hash=json.loads(private.read_text())['testDeviceHash']
    results=json.loads((H/'NATIVE_QA_VERIFICATION.json').read_text(encoding='utf-8'))['results'] if ump_only else {}
    for mode in (['ump'] if ump_only else ['ump','ui']):
        args=['shell','am','instrument','-w','-r','-e','mode',mode]
        if mode=='ump':args+=['-e','testDeviceHash',device_hash]
        args+=[PKG+'.test/com.kineticmusic.pendulum.RepackR2Verification']
        body=run(mode,args)
        assert 'INSTRUMENTATION_FAILED' not in body,body[-500:]
        match=re.search(r'INSTRUMENTATION_RESULT: stream=(\{.*\})',body)
        assert match,body[-500:]
        result=json.loads(match[1]);results[mode]=result
        assert result['status']!='FAIL',result
    assert results['ui']['status']=='PASS_UI_RATE_AND_LOCALES'
    after=identity('owner_after');assert before==after
    names=run('qa_cache_files',['shell','run-as',PKG,'ls','cache'])
    for name in names.splitlines():
        if name.startswith('repack_r2_') and name.endswith('.png'):
            p=subprocess.run(ADB+['exec-out','run-as',PKG,'cat','cache/'+name],capture_output=True)
            assert p.returncode==0;(E/name).write_bytes(p.stdout)
    target=H/'Kinetic_Pendulum_Melody_2.4.7_39_CONSENT_DEMO_QA.apk';shutil.copy2(apk,target)
    with target.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    out={'status':'PASS' if results['ump']['status']=='PASS_OFFICIAL_UMP_FORM' else 'PARTIAL_UMP_EXTERNAL_OR_NETWORK',
         'results':results,'owner_install_unchanged':True,'owner_uat':'PENDING',
         'no_uninstall_clear_reset_or_production_ad_requests':True,'qa_package':PKG,
         'apk':{'path':str(target),'bytes':target.stat().st_size,'sha256':digest}}
    (H/'NATIVE_QA_VERIFICATION.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps(out,indent=2,ensure_ascii=True))
if __name__=='__main__':main()
