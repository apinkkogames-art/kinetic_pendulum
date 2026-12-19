"""Capture only the target app/its SDK UI, never the owner's launcher or other applications."""
from pathlib import Path
import subprocess,sys
ROOT=Path(__file__).resolve().parents[2]
serial=next(l.split()[0] for l in subprocess.check_output(['adb','devices','-l'],text=True).splitlines() if 'model:24069PC21G' in l)
adb=['adb','-s',serial]
windows=subprocess.check_output(adb+['shell','dumpsys','window'],text=True,errors='replace')
focus=[l for l in windows.splitlines() if 'mCurrentFocus=' in l]
assert focus and 'com.kineticmusic.pendulum/' in focus[0],'Capture skipped: target app is not focused'
p=ROOT/'handover/phase_08b_r2/evidence_optional'/sys.argv[1]/(sys.argv[2]+'.png');p.parent.mkdir(exist_ok=True)
p.write_bytes(subprocess.check_output(adb+['exec-out','screencap','-p']))
print(p)

