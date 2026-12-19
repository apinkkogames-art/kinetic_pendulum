"""Detached Windows-safe QA runner. Checkpoints survive a disconnected client."""
from pathlib import Path
import subprocess,sys,time,json,hashlib
OUT=Path(__file__).parent/'evidence';ROOT=Path(__file__).resolve().parents[3]
def run(name,cmd):
    with (OUT/(name+'.log')).open('w',encoding='utf-8') as log:
        start=time.monotonic();r=subprocess.run(cmd,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
    record=dict(stage=name,exitCode=r.returncode,seconds=round(time.monotonic()-start,2))
    print(json.dumps(record),flush=True)
    (OUT/'DELIVERY_QA_STAGE.json').write_text(json.dumps(record,indent=2))
    if r.returncode:sys.exit(r.returncode)
resume=sys.argv[1] if len(sys.argv)>1 else 'run_native'
stages=[('run_native',[]),('capture_ui',['after']),('layout_qa',[]),('export_ui',[]),('talkback_qa',[])]
assert resume in [x[0] for x in stages]
for name,args in stages[[x[0] for x in stages].index(resume):]:
    run(name+'_DELIVERY_FINAL',[sys.executable,'-X','utf8',str(Path(__file__).parent/(name+'.py')),*args])
run('BUILD_LEGACY_DELIVERY_FINAL',[str(ROOT/'gradlew.bat'),':app:assembleDebugAndroidTest',':app:lintDebug','-PkineticTestRunner=com.kineticmusic.pendulum.LegacyVerification','--console=plain'])
run('INSTALL_LEGACY_TEST',['adb','-s','emulator-5554','install','-r','-t',str(ROOT/'app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk')])
run('NATIVE_LEGACY_DELIVERY_FINAL',['adb','-s','emulator-5554','shell','am','instrument','-w','com.kineticmusic.pendulum.debug.test/com.kineticmusic.pendulum.LegacyVerification'])
with (OUT/'LEGACY_VALIDATION.json').open('wb') as f:
    subprocess.run(['adb','-s','emulator-5554','exec-out','run-as','com.kineticmusic.pendulum.debug','cat','files/03b_r1_legacy/VALIDATION.json'],stdout=f,check=True)
result=json.loads((OUT/'LEGACY_VALIDATION.json').read_text());assert result['status'].startswith('PASS'),result
(OUT/'DELIVERY_QA_COMPLETE.json').write_text(json.dumps(dict(status='COMPLETE_EXECUTED_QA_OWNER_UAT_PENDING',apkSha256=hashlib.sha256((ROOT/'app/build/outputs/apk/debug/app-debug.apk').read_bytes()).hexdigest()),indent=2))
print('COMPLETE_EXECUTED_QA_OWNER_UAT_PENDING',flush=True)
