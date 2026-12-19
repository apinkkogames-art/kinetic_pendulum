"""Capture genuine startup frames, without altering timers or ad policy."""
from pathlib import Path
import subprocess, time, json
from capture import A, E, PACKAGE

assert subprocess.check_output(A+['shell','getprop','ro.product.model']).strip() == b'24069PC21G'
start = time.monotonic()
launch = subprocess.Popen(A+['shell','am','start','-W','-n',PACKAGE+'/com.kineticmusic.pendulum.MainActivity'],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
rows=[]
for index,at in enumerate((.6,1.2,2.0,3.0)):
    time.sleep(max(0,start+at-time.monotonic()))
    path=E/f'after_startup_{index}.png'
    path.write_bytes(subprocess.check_output(A+['exec-out','screencap','-p']))
    rows.append({'path':path.name,'seconds_after_launch':round(time.monotonic()-start,3)})
out,err=launch.communicate(timeout=15)
(E/'startup_capture.json').write_text(json.dumps({'frames':rows,'launch':out.decode(errors='replace'),'stderr':err.decode(errors='replace')},indent=2),encoding='utf-8')
print(json.dumps(rows))
