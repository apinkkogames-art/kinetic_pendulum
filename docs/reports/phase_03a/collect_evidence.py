"""Copy only this phase's actual native renders, frames and diagnostics."""
from pathlib import Path
import subprocess,hashlib,json
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).parent/'evidence'
DEST=ROOT/'handover/phase_03a/evidence';DEST.mkdir(parents=True,exist_ok=True)
items=[]
for song in ['neon_nocturne','electric_bloom','legacy']:
    files=[song+'_15s.mp4']
    if song!='legacy':files+=[song+'_30s.wav']
    for name in files:
        target=DEST/name
        with target.open('wb') as f:
            subprocess.run(['adb','-s','emulator-5554','exec-out','run-as','com.kineticmusic.pendulum.debug','cat','files/03a_qa/'+name],stdout=f,check=True)
        items.append({'path':target.relative_to(ROOT).as_posix(),'bytes':target.stat().st_size,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()})
    if song!='legacy':
        for time in ['0','7500000','14000000']:
            name=song+'_frame_'+time+'.png'
            with (OUT/name).open('wb') as f:
                subprocess.run(['adb','-s','emulator-5554','exec-out','run-as','com.kineticmusic.pendulum.debug','cat','files/03a_qa/'+name],stdout=f,check=True)
(OUT/'NATIVE_RENDER_ARTIFACTS.json').write_text(json.dumps(items,indent=2),encoding='utf-8')
baseline=json.loads((OUT.parent/'BASELINE_INVENTORY.json').read_text())['files']
changed=[];missing=[]
for row in baseline:
    p=ROOT/row['path']
    if not p.exists():missing.append(row['path'])
    elif hashlib.sha256(p.read_bytes()).hexdigest()!=row['sha256']:changed.append(row['path'])
assert not missing,missing
expected={'music/src/main/kotlin/com/kineticmusic/pendulum/music/Music.kt','music/src/main/kotlin/com/kineticmusic/pendulum/music/InstrumentPrograms.kt',
'app/src/main/java/com/kineticmusic/pendulum/data/Storage.kt','app/src/main/java/com/kineticmusic/pendulum/ui/PendulumViewModel.kt',
'app/src/main/java/com/kineticmusic/pendulum/audio/AudioEngine.kt','app/src/main/java/com/kineticmusic/pendulum/ui/PendulumApp.kt',
'app/src/main/java/com/kineticmusic/pendulum/gl/KineticGlScene.kt','app/src/main/java/com/kineticmusic/pendulum/gl/PendulumSurface.kt',
'app/src/main/java/com/kineticmusic/pendulum/video/NativeMp4Renderer.kt'}
assert set(changed)==expected,changed
(OUT/'PROTECTED_BASELINE_VALIDATION.json').write_text(json.dumps({'baselineFiles':len(baseline),'missing':missing,'changedExisting':changed,
'allOtherBaselineFilesUnchanged':True,'git':'NO_GIT_REPO'},indent=2),encoding='utf-8')
print('Collected',len(items),'native renders. Protected baseline OK:',len(baseline)-len(changed),'unchanged files.')
