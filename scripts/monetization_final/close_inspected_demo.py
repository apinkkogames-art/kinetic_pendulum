"""Dismiss only a visually inspected official SDK close control; never ad content.
Requires the separately retained inspected screenshot. No camera screenshots saved.
"""
from pathlib import Path
import subprocess,time,io,json,argparse,os
from PIL import Image,ImageChops,ImageStat
R=Path(__file__).resolve().parents[2];E=R/'handover/monetization_final/evidence_optional'
parser=argparse.ArgumentParser();parser.add_argument('--seconds',type=int,default=300);parser.add_argument('--serial',default=os.environ.get('KINETIC_QA_SERIAL'));args=parser.parse_args()
assert args.serial, 'Pass --serial from adb devices -l'
A=['adb','-s',args.serial];P='com.kineticmusic.pendulum.monetizationqa'
box=(1110,160,1185,235)
reference=Image.open(E/'interstitial_demo_only.png').convert('RGB')
assert reference.size==(1220,2712)
expected=reference.crop(box);events=[];end=time.monotonic()+args.seconds
while time.monotonic()<end:
    focus=subprocess.check_output(A+['shell','dumpsys','window'],text=True,encoding='utf-8',errors='replace')
    if any('mCurrentFocus' in line and P+'/' in line and 'AdActivity' in line for line in focus.splitlines()):
        im=Image.open(io.BytesIO(subprocess.check_output(A+['exec-out','screencap','-p']))).convert('RGB')
        if im.size==(1220,2712):
            delta=ImageStat.Stat(ImageChops.difference(expected,im.crop(box)))
            # Small display quantization differences only; require the same circle/X.
            if max(delta.mean)<1 and max(v[1] for v in delta.extrema)<5:
                subprocess.run(A+['shell','input','tap','1148','198'],check=True,capture_output=True)
                events.append(dict(timestamp=time.time(),action='OFFICIAL_CLOSE_ONLY',verified_control='INSPECTED_X_PIXEL_MATCH'))
                (E/'official_close_actions_final.json').write_text(json.dumps(events,indent=2))
                print('Inspected official close:',len(events),flush=True);time.sleep(1)
    time.sleep(.6)
