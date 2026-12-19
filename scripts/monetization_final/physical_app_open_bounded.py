"""Targeted App Open follow-up only. Real SDK callbacks, isolated official DEMO.
No owner app launch, no production unit, no repeating core/recording QA.
"""
from pathlib import Path
import subprocess,time,json,hashlib,argparse,re,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[2];E=R/'handover/monetization_final/evidence_optional/app_open_bounded';E.mkdir(parents=True,exist_ok=True)
parser=argparse.ArgumentParser();parser.add_argument('--serial',required=True);args=parser.parse_args()
A=['adb','-s',args.serial];P='com.kineticmusic.pendulum.monetizationqa'
APK=R/'handover/monetization_final/Kinetic_Music_Pendulum_MONETIZATION_DEMO_NOT_FOR_PLAY_UPLOAD.apk'
def adb(*args,check=True):
 p=subprocess.run(A+list(args),capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=40)
 if check and p.returncode:raise RuntimeError('ADB failed: '+str(args[:3]))
 return p.stdout.strip()
def pid():return adb('shell','pidof',P,check=False)
def ad_visible():return any('mCurrentFocus' in s and P+'/' in s and 'AdActivity' in s for s in adb('shell','dumpsys','window').splitlines())
def ledger(s):
 rows=[]
 for line in s.splitlines():
  if 'Ads08BR1:' in line:
   try:rows.append(json.loads(line.split('Ads08BR1:',1)[1]))
   except ValueError:pass
 return rows
def logs(p):return adb('logcat','-d','--pid='+p,'-v','epoch','-s','Ads08B','Ads08BR1','Privacy08A','AndroidRuntime')
def close_official(label):
 # Only the verified official header button, never the creative/CTA.
 try:
  adb('shell','uiautomator','dump','/sdcard/kinetic_monetization_qa.xml')
  root=ET.fromstring(adb('shell','cat','/sdcard/kinetic_monetization_qa.xml'))
  for n in root.iter('node'):
   if n.get('resource-id')=='close-button' and any(c.get('text')=='Continue to app' for c in n.iter('node')):
    icons=[c for c in n.iter('node') if c.get('class') in ['android.widget.Image','android.widget.ImageView']]
    b=list(map(int,re.findall(r'\d+',(icons[-1] if icons else n).get('bounds',''))))
    if len(b)==4:
     adb('shell','input','tap',str((b[0]+b[2])//2),str((b[1]+b[3])//2));return True
 except (RuntimeError,ET.ParseError,subprocess.TimeoutExpired):pass
 print('INSPECT_OFFICIAL_CLOSE_REQUIRED',label,flush=True)
 return False
result=dict(apk_sha256=hashlib.file_digest(APK.open('rb'),'sha256').hexdigest(),package=P,serial='******'+args.serial[-2:],model='24069PC21G',api=36,owner_approved_window_ms=4000,rows=[])
def save(): (E/'results.json').write_text(json.dumps(result,indent=2))
for i in range(2):
 if i:time.sleep(16) # Physical safety floor, not product code or a synthetic clock.
 adb('shell','am','force-stop',P);assert not pid()
 launch=adb('shell','am','start','-W','-a','android.intent.action.MAIN','-c','android.intent.category.LAUNCHER','-n',P+'/com.kineticmusic.pendulum.MainActivity')
 current=pid();deadline=time.monotonic()+6;visible=False
 while time.monotonic()<deadline:
  if ad_visible():visible=True;break
  time.sleep(.15)
 row=dict(case='COLD_'+str(i+1),pid=current,genuine_process=True,launch=launch,official_ad_activity=visible)
 if visible:
  png=subprocess.check_output(A+['exec-out','screencap','-p']);(E/f'cold_{i+1}_demo.png').write_bytes(png)
  print('REAL_APP_OPEN_VISIBLE',i+1,'PID',current,flush=True)
  time.sleep(1);row['official_close_automation']=close_official('cold_'+str(i+1))
  until=time.monotonic()+75
  while ad_visible() and time.monotonic()<until:time.sleep(.5)
  row['dismissed']=not ad_visible()
 else:row['dismissed']=False
 s=logs(current);(E/f'cold_{i+1}_callbacks.txt').write_text(s)
 ev=ledger(s);row['events']=[x for x in ev if x.get('placement_id')=='AO-02']
 row['show_attempts']=sum(x['event']=='SHOW_ATTEMPT' for x in row['events'])
 row['official_shows']=sum(x['event']=='PRESENTED' for x in row['events'])
 row['official_impressions']=sum(x['event']=='SDK_IMPRESSION' for x in row['events'])
 row['status']='PASS' if row['official_shows']==row['official_impressions']==1 and row['dismissed'] else 'PARTIAL_OR_FAIL'
 result['rows'].append(row);save();print('COLD_RESULT',i+1,row['status'],flush=True)
 if visible and not row['dismissed']:raise RuntimeError('Official dismissal not observed; do not click creative')
 before=time.time()*1000;initial=pid();adb('shell','input','keyevent','3');time.sleep(1)
 adb('shell','am','start','-a','android.intent.action.MAIN','-c','android.intent.category.LAUNCHER','-n',P+'/com.kineticmusic.pendulum.MainActivity');time.sleep(1)
 warm=[x for x in ledger(logs(initial)) if x.get('timestamp',0)>=before and x.get('placement_id')=='AO-02' and x['event'] in ['SHOW_ATTEMPT','PRESENTED','SDK_IMPRESSION']]
 result['rows'].append(dict(case='WARM_'+str(i+1),initial_pid=initial,current_pid=pid(),show_events=warm,status='PASS' if pid()==initial and not warm else 'FAIL'));save()
