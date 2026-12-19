"""Run on the 393dp/2x isolated emulator with Simple tab open and playing.
ADB input swipe holds its finger for 4 seconds; captures occur before it exits.
Native screenshot/video bytes are unmodified. No DB operation or device volume change.
"""
from pathlib import Path
import subprocess,time,json
import native_smoke as n

out=n.OUT
pid=n.adb('shell','pidof',n.PACKAGE).decode().strip()
before=n.adb('logcat','-d','--pid='+pid,'-s','PendulumAudio:I','PendulumLive:D').decode()
record=subprocess.Popen(['adb','shell','screenrecord','--size','392x852','--bit-rate','1500000',
                         '--time-limit','20','/sdcard/kinetic_r2_live.mp4'],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
results=[]
for label,y,a,b in [('balls',1266,458,650),('bpm',1410,300,650),('delta',1554,346,150)]:
    started=time.monotonic()
    drag=subprocess.Popen(['adb','shell','input','swipe',str(a),str(y),str(b),str(y),'4000'])
    for j in range(2):
        time.sleep(1.1)
        active=drag.poll() is None
        name=f'live_{label}_finger_down_{j+1}_393.png'
        (out/name).write_bytes(n.adb('exec-out','screencap','-p'))
        results.append({'control':label,'screenshot':name,'swipe_process_still_running':active,
                        'elapsedSeconds':round(time.monotonic()-started,3)})
        assert active,'Capture occurred after gesture release'
    assert drag.wait(timeout=8)==0
time.sleep(.5)
n.shot('live_drag_committed_393')
after=n.adb('logcat','-d','--pid='+pid,'-s','PendulumAudio:I','PendulumLive:D').decode()
(out/'LIVE_TRACE.txt').write_text(after,encoding='utf-8')
new=after[len(before):] if after.startswith(before) else after
results.append({'extraTrackStartsDuringDrag':new.count('PCM started'),
                'appliedSnapshots':new.count('apply frame='),'commits':new.count('commit balls='),
                'finalTexts':n.texts()})
record.wait(timeout=25)
assert record.returncode==0,record.stderr.read().decode()
(out/'live_drag_393.mp4').write_bytes(n.adb('exec-out','cat','/sdcard/kinetic_r2_live.mp4'))
(out/'LIVE_DRAG_RESULTS.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
print(json.dumps(results,ensure_ascii=True),flush=True)
