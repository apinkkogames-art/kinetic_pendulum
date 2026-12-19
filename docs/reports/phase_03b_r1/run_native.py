"""Final APK native verification; no data wipe, uninstall, or historical row deletion."""
from pathlib import Path
import subprocess,time,json,sys,importlib.util
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).parent/'evidence'
def run(name,cmd):
    start=time.monotonic()
    with (OUT/(name+'.log')).open('w',encoding='utf-8') as f:
        f.write(json.dumps(cmd)+'\n');f.flush()
        r=subprocess.run(cmd,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT)
    result=dict(command=cmd,exitCode=r.returncode,elapsedSeconds=round(time.monotonic()-start,2))
    (OUT/(name+'_COMMAND.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result),flush=True)
    if r.returncode:raise RuntimeError(name)
if __name__=='__main__':
    run('INSTALL_FINAL',['adb','-s','emulator-5554','install','-r',str(ROOT/'app/build/outputs/apk/debug/app-debug.apk')])
    run('INSTALL_TEST',['adb','-s','emulator-5554','install','-r','-t',str(ROOT/'app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk')])
    run('NATIVE_EDITOR',['adb','-s','emulator-5554','shell','am','instrument','-w','com.kineticmusic.pendulum.debug.test/com.kineticmusic.pendulum.EditorVerification'])
    for name in ['VALIDATION.json','edited_30s.wav','edited_15s.mp4']:
        with (OUT/name).open('wb') as f:
            subprocess.run(['adb','-s','emulator-5554','exec-out','run-as','com.kineticmusic.pendulum.debug','cat','files/03b_r1_qa/'+name],stdout=f,check=True)
    result=json.loads((OUT/'VALIDATION.json').read_text())
    print(result['status'],result.get('error',''),flush=True)
    if not result['status'].startswith('PASS'):sys.exit(1)
