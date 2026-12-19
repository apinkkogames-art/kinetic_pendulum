"""Official DEMO isolated sandbox only; never launches the main/production package."""
from pathlib import Path
import subprocess,time,json,hashlib,xml.etree.ElementTree as ET,re,argparse,os
parser=argparse.ArgumentParser();parser.add_argument("--existing",action="store_true");parser.add_argument("--serial",default=os.environ.get("KINETIC_QA_SERIAL"));args=parser.parse_args()
R=Path(__file__).resolve().parents[2]
E=R/'handover/monetization_final/evidence_optional/cold_process'
E.mkdir(parents=True,exist_ok=True)
P='com.kineticmusic.pendulum.monetizationqa'
APK=R/'handover/monetization_final/Kinetic_Music_Pendulum_MONETIZATION_DEMO_NOT_FOR_PLAY_UPLOAD.apk'
assert args.serial, 'Pass --serial from adb devices -l'
ADB=['adb','-s',args.serial]
def adb(*args):
 p=subprocess.run(ADB+list(args),capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=40)
 if p.returncode and args[:2] != ('shell','pidof'): raise RuntimeError('ADB command failed: '+str(args[:3]))
 return p.stdout.strip()
def pid(): return adb('shell','pidof',P)
def logs(): return adb('logcat','-d','--pid='+pid(),'-v','epoch','-s','Ads08B','Ads08BR1','Privacy08A','AndroidRuntime')
def ledger(s):
 rows=[]
 for line in s.splitlines():
  if 'Ads08BR1:' in line:
   try: rows.append(json.loads(line.split('Ads08BR1:',1)[1].strip()))
   except ValueError: pass
 return rows
def launch():
 start=time.monotonic()
 result=adb('shell','am','start','-W','-a','android.intent.action.MAIN','-c','android.intent.category.LAUNCHER','-n',P+'/com.kineticmusic.pendulum.MainActivity')
 return dict(am_result=result,host_elapsed_ms=round((time.monotonic()-start)*1000),pid=pid())
def skip():
 adb('shell','uiautomator','dump','/sdcard/kinetic_monetization_qa.xml')
 xml=adb('shell','cat','/sdcard/kinetic_monetization_qa.xml')
 try: root=ET.fromstring(xml)
 except ET.ParseError:return False
 for n in root.iter('node'):
  if n.get('text')=='Skip':
   v=list(map(int,re.findall(r'\d+',n.get('bounds',''))))
   adb('shell','input','tap',str((v[0]+v[2])//2),str((v[1]+v[3])//2));return True
 return False
rows=[]
def save(): (E/'results.json').write_text(json.dumps(dict(apk_sha256=hashlib.file_digest(APK.open('rb'),'sha256').hexdigest(),model='24069PC21G',api=36,serial='******b3',package=P,rows=rows),indent=2))
for index in range(1,5):
 adb('shell','am','force-stop',P)
 assert not pid()
 row=dict(scenario=('AO-03' if args.existing else 'AO-'+str(index)),kind='GENUINE_COLD_PROCESS',**launch())
 time.sleep(2)
 if index==1:row['onboarding_skip_clicked']=skip();time.sleep(2)
 s=logs();ev=ledger(s)
 row.update(disposable_fresh_state=not args.existing,sdk_app_open_shows=sum(x['event']=='PRESENTED' and x.get('placement_id','').startswith('AO-') for x in ev),
            sdk_app_open_impressions=sum(x['event']=='SDK_IMPRESSION' and x.get('placement_id','').startswith('AO-') for x in ev),
            startup_events=[x for x in ev if x['event'] in ['ENTRY','SKIPPED','LOADING_CLOSED','INTERACTIVE','OPPORTUNITY']],
            ump_events=[l.split('Privacy08A:',1)[-1] for l in s.splitlines() if 'Privacy08A:' in l])
 rows.append(row);save();(E/f'cold_{index}_callbacks.txt').write_text(s)
 print(json.dumps(dict(index=index,pid=row['pid'],shows=row['sdk_app_open_shows'])),flush=True)
 for x in ev:
  if x['event']=='PRESENTED' and x.get('placement_id','').startswith('AO-'):
   time.sleep(8);adb('shell','input','keyevent','4')
 if index<4:time.sleep(1)
for seconds in [1,3,10,30,60,120]:
 initial=pid();before=time.time()*1000
 adb('shell','input','keyevent','3');time.sleep(seconds);res=launch();time.sleep(1)
 ev=[x for x in ledger(logs()) if x.get('timestamp',0)>=before]
 shows=[x for x in ev if x['event'] in ['SHOW_ATTEMPT','PRESENTED','SDK_IMPRESSION'] and x.get('placement_id','').startswith('AO-')]
 row=dict(scenario='AO-05',away_seconds=seconds,initial_pid=initial,current_pid=pid(),same_pid=initial==pid(),sdk_app_open_events=shows,
          status='PASS' if initial==pid() and not shows else 'FAIL_OR_PROCESS_RESTART')
 rows.append(row);save();print(json.dumps(row),flush=True)
(E/'warm_callbacks.txt').write_text(logs())
