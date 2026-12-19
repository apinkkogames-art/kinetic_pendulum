"""Sequential physical cases. Only official test SDK parameters; raw evidence stays outside DELTA."""
from pathlib import Path
from datetime import datetime,timezone,timedelta
import argparse,hashlib,json,subprocess,time,msvcrt

ROOT=Path(__file__).resolve().parents[2]
E=ROOT/'handover/phase_08b_r2/evidence_optional'
runner_lock=(E/'physical_runner.lock').open('a+b')
runner_lock.seek(0)
msvcrt.locking(runner_lock.fileno(),msvcrt.LK_NBLCK,1)
p=argparse.ArgumentParser();p.add_argument('id');p.add_argument('runner');p.add_argument('scenario');p.add_argument('--region',default='NONE');p.add_argument('--reset',action='store_true');a=p.parse_args()
devices=subprocess.check_output(['adb','devices','-l'],text=True)
lines=[line for line in devices.splitlines() if 'model:24069PC21G' in line and '\tunauthorized' not in line]
assert len(lines)==1,'Expected one authorized owner POCO'
serial=lines[0].split()[0];adb=['adb','-s',serial]
assert subprocess.check_output(adb+['shell','getprop','ro.build.version.sdk'],text=True).strip()=='36'
start=time.time();apk=ROOT/'handover/phase_08b_r2/Kinetic_Music_Pendulum_08B_R2_testOnly.apk'
row={'id':a.id,'timestamp_jakarta':datetime.now(timezone(timedelta(hours=7))).isoformat(),'start_epoch':start,'serial':serial,'model':'24069PC21G','api':36,'applicationId':'com.kineticmusic.pendulum','apk_sha256':hashlib.sha256(apk.read_bytes()).hexdigest(),'scenario':a.scenario,'region':a.region,'debug_geography':a.region!='NONE','controlled_qa_reset':a.reset}
cmd=adb+['shell','am','instrument','-w']
if a.runner=='ump':
    private=json.loads((ROOT/'handover/phase_08b_r1/evidence_optional/ump_device_private.json').read_text())
    cmd+=['-e','scenario',a.scenario,'-e','geography',a.region,'-e','testDeviceHash',private['testDeviceHash']]
    if a.reset:cmd+=['-e','resetTestConsent','true']
    runner='UmpRuntimeVerification'
else:
    runner={'entry':'ReentryPhysicalVerification','native':'NativePlacementVerification','r1':'RevisionPhysicalVerification','snapshot':'RevisionDataSnapshot'}[a.runner]
    cmd+=['-e','label' if a.runner=='snapshot' else 'mode',a.scenario]
cmd+=['com.kineticmusic.pendulum.firebaseqatest/com.kineticmusic.pendulum.'+runner]
path=E/a.id;path.mkdir(exist_ok=True)
(path/'case.json').write_text(json.dumps(row,indent=2))
try:
    with (path/'instrumentation.txt').open('w',encoding='utf-8') as f:
        r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=900 if a.runner=='native' else 260)
    row['adb_exit']=r.returncode
finally:
    logs=subprocess.check_output(adb+['logcat','-d','-v','epoch','-s','Ads08B','Ads08BR1','Privacy08A','UserMessagingPlatform','AndroidRuntime','PendulumAudio'],text=True,errors='replace')
    filtered=[]
    for line in logs.splitlines():
        try:
            if float(line.split()[0])>=start:filtered.append(line)
        except (ValueError,IndexError):pass
    (path/'logcat.txt').write_text('\n'.join(filtered),encoding='utf-8')
    row['end_epoch']=time.time();(path/'case.json').write_text(json.dumps(row,indent=2))
    subprocess.run(adb+['pull','/sdcard/Android/data/com.kineticmusic.pendulum/files/phase08b_ump',str(path/'ump_screens')],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    subprocess.run(adb+['pull','/sdcard/Android/data/com.kineticmusic.pendulum/files/phase08br2',str(path/'entry_screens')],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    if a.runner=='native':subprocess.run(adb+['pull','/sdcard/Android/data/com.kineticmusic.pendulum/files/phase08br2_native',str(path/'native_screens')],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
print(a.id,(path/'instrumentation.txt').read_text(encoding='utf-8')[-2200:])
