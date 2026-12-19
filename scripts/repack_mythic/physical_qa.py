"""Install only isolated DEMO QA; preserve the owner's real Mythic Coach package."""
from pathlib import Path
import hashlib, json, os, re, shutil, subprocess

R=Path(__file__).resolve().parents[2];H=R/'handover/repack_mythic';E=H/'evidence_optional'
SERIAL='df286ab3';PKG='com.akrh.mlb_guide.monetizationqa';OWNER='com.akrh.mlb_guide'
SDK=Path(os.environ['ANDROID_HOME'])/'build-tools/36.0.0'
commands=[]
def call(name,args,timeout=180):
    p=subprocess.run(['adb','-s',SERIAL]+args,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=timeout)
    text=p.stdout+p.stderr;(E/(name+'.txt')).write_text(text,encoding='utf-8')
    commands.append({'name':name,'command':['adb','-s',SERIAL]+args,'exit_code':p.returncode})
    (E/'physical_commands.json').write_text(json.dumps(commands,indent=2),encoding='utf-8')
    assert p.returncode==0,(name,p.returncode)
    return text
def owner_identity(name):
    s=call(name,['shell','dumpsys','package',OWNER])
    return [line.strip() for line in s.splitlines() if re.search(r'versionCode=|versionName=|firstInstallTime=|lastUpdateTime=',line)]
def main():
    assert call('device_model',['shell','getprop','ro.product.model']).strip()=='24069PC21G'
    api=call('device_api',['shell','getprop','ro.build.version.sdk']).strip()
    pages=call('device_pages',['shell','getconf','PAGE_SIZE']).strip()
    before=owner_identity('owner_package_before_qa')
    assert any('versionCode=37 ' in x for x in before)
    apk=R/'app/build/outputs/apk/debug/app-debug.apk'
    test=R/'app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk'
    cfg=(R/'app/build/generated/source/buildConfig/debug/com/kineticmusic/pendulum/BuildConfig.java').read_text()
    assert f'APPLICATION_ID = "{PKG}"' in cfg
    assert 'ADMOB_DEMO_ONLY = true' in cfg
    assert 'ca-app-pub-2977279147214946/' not in cfg
    info=subprocess.run([str(SDK/'aapt2.exe'),'dump','badging',str(apk)],capture_output=True,text=True,encoding='utf-8')
    assert info.returncode==0 and f"package: name='{PKG}'" in info.stdout
    testinfo=subprocess.run([str(SDK/'aapt2.exe'),'dump','badging',str(test)],capture_output=True,text=True,encoding='utf-8')
    assert testinfo.returncode==0
    testpkg=re.search(r"package: name='([^']+)'",testinfo.stdout)[1]
    # Do not overwrite existing real app. Both inputs are independently checked QA packages.
    assert testpkg not in [OWNER,PKG] and testpkg.startswith(PKG)
    call('install_isolated_demo',['install','-r','-t',str(apk)])
    call('install_qa_runner',['install','-r','-t',str(test)])
    results={}
    for runner in ['IdentityMigrationVerification','PrivacyVerification']:
        body=call(runner,['shell','am','instrument','-w','-r',testpkg+'/com.kineticmusic.pendulum.'+runner],timeout=180)
        assert 'INSTRUMENTATION_FAILED' not in body and '"FAIL"' not in body,body[-1200:]
        assert ('PASS_EXECUTED_IDENTITY_ASSERTIONS' if runner.startswith('Identity') else '"result":"PASS"') in body,body[-1200:]
        results[runner]='PASS'
    for width in [360,393]:
        for scale in ['1.0','1.3']:
            name=f'privacy_{width}_{scale}.png'
            p=subprocess.run(['adb','-s',SERIAL,'exec-out','run-as',PKG,'cat','cache/'+name],capture_output=True)
            assert p.returncode==0 and p.stdout.startswith(b'\x89PNG')
            (E/name).write_bytes(p.stdout)
    after=owner_identity('owner_package_after_qa');assert before==after
    target=H/'Kinetic_Pendulum_Melody_2.4.6_38_ISOLATED_DEMO_QA.apk';shutil.copy2(apk,target)
    with target.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    result={'status':'PASS_EXECUTED_ISOLATED_NATIVE_QA','device_serial':SERIAL,'model':'24069PC21G',
            'physical':True,'api':api,'page_size_bytes':int(pages),'qa_package':PKG,
            'owner_package_version_install_times_unchanged':True,'tests':results,
            'ui_cases':[{'width_dp':w,'font_scale':s} for w in [360,393] for s in [1.0,1.3]],
            'owner_data_read_or_modified':False,'production_ads_executed':False,
            'apk':{'path':str(target),'bytes':target.stat().st_size,'sha256':digest}}
    (H/'NATIVE_QA_VERIFICATION.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
