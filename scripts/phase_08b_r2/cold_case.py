"""Real force-stop cold launch: no cached creative and no delayed Home overlay."""
from pathlib import Path
from datetime import datetime,timezone,timedelta
import subprocess,time,json,hashlib,sys,msvcrt
ROOT=Path(__file__).resolve().parents[2];E=ROOT/'handover/phase_08b_r2/evidence_optional'
lock=(E/'physical_runner.lock').open('a+b');lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
serial=next(l.split()[0] for l in subprocess.check_output(['adb','devices','-l'],text=True).splitlines() if 'model:24069PC21G' in l)
adb=['adb','-s',serial];p=E/(sys.argv[1] if len(sys.argv)>1 else 'AO-R2-05-FINAL');p.mkdir(exist_ok=True)
row={'id':p.name,'timestamp_jakarta':datetime.now(timezone(timedelta(hours=7))).isoformat(),'start_epoch':time.time(),'serial':serial,'model':'24069PC21G','api':36,'applicationId':'com.kineticmusic.pendulum','apk_sha256':hashlib.sha256((ROOT/'handover/phase_08b_r2/Kinetic_Music_Pendulum_08B_R2_testOnly.apk').read_bytes()).hexdigest(),'scenario':'real_force_stop_cold_no_cache','region':'NONE','debug_geography':False}
subprocess.run(adb+['shell','am','force-stop',row['applicationId']],check=True)
r=subprocess.check_output(adb+['shell','am','start','-W','-n',row['applicationId']+'/.MainActivity'],text=True)
(p/'native_launch.txt').write_text(r)
time.sleep(12)
subprocess.run([sys.executable,str(ROOT/'scripts/phase_08b_r2/capture.py'),p.name,'home_after_twelve_seconds'],check=True)
logs=subprocess.check_output(adb+['logcat','-d','-v','epoch','-s','Ads08B','Ads08BR1','Privacy08A','AndroidRuntime'],text=True,errors='replace');lines=[]
for l in logs.splitlines():
    try:
        if float(l.split()[0])>=row['start_epoch']:lines.append(l)
    except (ValueError,IndexError):pass
(p/'logcat.txt').write_text('\n'.join(lines),encoding='utf-8')
row['end_epoch']=time.time();(p/'case.json').write_text(json.dumps(row,indent=2))
events=[json.loads(l.split('Ads08BR1:',1)[1]) for l in lines if 'Ads08BR1:' in l]
assert not any(e['event']=='PRESENTED' and e['placement_id'].startswith('AO-') for e in events)
assert any(e['event']=='INTERACTIVE' for e in events)
print(r.strip(),'PASS_EXPECTED_SKIP; no App Open SDK_SHOW during 12s Home observation',sep='\n')
