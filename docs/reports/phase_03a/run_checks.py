"""Reproducible Windows commands; output/exit code retained without PowerShell argument coercion."""
from pathlib import Path
import subprocess,sys,json,time
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).parent/'evidence'
def run(name,cmd):
    start=time.monotonic()
    with (OUT/(name+'.log')).open('w',encoding='utf-8') as f:
        f.write(json.dumps(cmd)+'\n');f.flush()
        r=subprocess.run(cmd,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT)
    result={'command':cmd,'exitCode':r.returncode,'elapsedSeconds':round(time.monotonic()-start,2)}
    (OUT/(name+'_COMMAND.json')).write_text(json.dumps(result,indent=2))
    print(json.dumps(result),flush=True)
    if r.returncode: print((OUT/(name+'.log')).read_text(encoding='utf-8',errors='replace')[-7000:]);sys.exit(r.returncode)
if sys.argv[1]=='build':
    run('BUILD_'+sys.argv[2],[str(ROOT/'gradlew.bat'),':music:test',':app:assembleDebug',':app:assembleDebugAndroidTest',':app:lintDebug','-PkineticTestRunner=com.kineticmusic.pendulum.SongVerification','--console=plain'])
elif sys.argv[1]=='native':
    song=sys.argv[2]
    run('INSTALL_'+song,['adb','-s','emulator-5554','install','-r',str(ROOT/'app/build/outputs/apk/debug/app-debug.apk')])
    run('INSTALL_TEST_'+song,['adb','-s','emulator-5554','install','-r','-t',str(ROOT/'app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk')])
    run('NATIVE_'+song,['adb','-s','emulator-5554','shell','am','instrument','-w','-e','song',song,'com.kineticmusic.pendulum.debug.test/com.kineticmusic.pendulum.SongVerification'])
    subprocess.run(['adb','-s','emulator-5554','exec-out','run-as','com.kineticmusic.pendulum.debug','cat','files/03a_qa/'+song+'_VALIDATION.json'],stdout=(OUT/(song+'_VALIDATION.json')).open('wb'),check=True)
    result=json.loads((OUT/(song+'_VALIDATION.json')).read_text())
    print(result['status'],result.get('error',''),flush=True)
    sys.exit(0 if result['status'].startswith('PASS') else 1)
