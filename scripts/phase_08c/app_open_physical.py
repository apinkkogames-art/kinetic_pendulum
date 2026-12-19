"""Real POCO re-entry observations. No consent/history/clock/creative injection."""
from pathlib import Path
import argparse,subprocess,time,json,re,xml.etree.ElementTree as ET,hashlib,csv
ROOT=Path(__file__).resolve().parents[2]
P=argparse.ArgumentParser();P.add_argument('--apk',required=True);P.add_argument('--label',required=True);P.add_argument('--fresh-install',action='store_true');P.add_argument('--standby',action='store_true');P.add_argument('--verified-close-bounds',help='Only bounds inspected on this exact POCO official Continue-to-app arrow');args=P.parse_args()
apk=ROOT/args.apk;sha=hashlib.sha256(apk.read_bytes()).hexdigest()
out=ROOT/'handover/phase_08c/evidence_optional'/args.label;out.mkdir(exist_ok=True)
ADB=['adb','-s','df286ab3'];package='com.kineticmusic.pendulum';component=package+'/.MainActivity'
assert subprocess.check_output(ADB+['shell','getprop','ro.product.model'],text=True).strip()=='24069PC21G'
def adb(*items):
 return subprocess.check_output(ADB+list(items),text=True,errors='replace')
def focus():
 return next((l for l in adb('shell','dumpsys','window').splitlines() if 'mCurrentFocus=' in l),'')
def capture(name):
 if package+'/' in focus():(out/(name+'.png')).write_bytes(subprocess.check_output(ADB+['exec-out','screencap','-p']))
def dump():
 subprocess.run(ADB+['shell','rm','-f','/sdcard/phase08c_window.xml'],stdout=subprocess.DEVNULL)
 p=subprocess.run(ADB+['shell','uiautomator','dump','/sdcard/phase08c_window.xml'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=20)
 if b'ERROR' in p.stdout+p.stderr or p.returncode:return ET.Element('hierarchy')
 try:return ET.fromstring(subprocess.check_output(ADB+['exec-out','cat','/sdcard/phase08c_window.xml']))
 except ET.ParseError:return ET.Element('hierarchy')
def click(value):
 if package+'/' not in focus():return False
 for n in dump().iter('node'):
  if n.get('text')==value or n.get('content-desc')==value:
   b=list(map(int,re.findall(r'\d+',n.get('bounds',''))))
   if len(b)==4:adb('shell','input','tap',str((b[0]+b[2])//2),str((b[1]+b[3])//2));time.sleep(.7);return True
 return False
def dismiss_ad(label):
 if 'AdActivity' not in focus():return False
 capture(label+'_demo')
 closed=False
 if args.verified_close_bounds:
  bounds=list(map(int,args.verified_close_bounds.split(',')))
  import struct
  width,height=struct.unpack('>II',(out/(label+'_demo.png')).read_bytes()[16:24])
  assert (width,height)==(1220,2712) and len(bounds)==4,'Reinspect official close control after any display change'
  x,y=(bounds[0]+bounds[2])//2,(bounds[1]+bounds[3])//2
  assert x>width*.85 and height*.02<y<height*.1,'Expected inspected official header arrow, never creative CTA'
  adb('shell','input','tap',str(x),str(y));closed=True
 root=ET.Element('hierarchy') if closed else dump()
 for node in root.iter('node'):
  if node.get('resource-id')=='close-button' and any(c.get('text')=='Continue to app' for c in node.iter('node')):
   images=[c for c in node.iter('node') if c.get('class') in ('android.widget.Image','android.widget.ImageView')]
   bounds=list(map(int,re.findall(r'\d+',(images[-1] if images else node).get('bounds',''))))
   if len(bounds)==4:
    adb('shell','input','tap',str((bounds[0]+bounds[2])//2),str((bounds[1]+bounds[3])//2));closed=True;break
 if not closed:
  # Back is an official dismissal attempt; never tap the creative/Install CTA.
  adb('shell','input','keyevent','4');time.sleep(.8)
 until=time.time()+10
 while time.time()<until:
  if 'AdActivity' not in focus():return True
  time.sleep(.3)
 return False
def launch():return adb('shell','am','start','-W','-a','android.intent.action.MAIN','-c','android.intent.category.LAUNCHER','-n',component)
def logs():
 p=subprocess.run(ADB+['shell','pidof',package],capture_output=True,text=True)
 if not p.stdout.strip():return ''
 return adb('logcat','-d','--pid='+p.stdout.strip(),'-v','epoch','-s','Ads08B','Ads08BR1','Privacy08A','PendulumAudio','AndroidRuntime')
def ready(timeout=50):
 end=time.time()+timeout
 while time.time()<end:
  s=logs();loaded=[l for l in s.splitlines() if 'LOADED_APP_OPEN;' in l];shown=[l for l in s.splitlines() if 'PRESENTED_APP_OPEN;' in l]
  if loaded and (not shown or float(loaded[-1].split()[0])>float(shown[-1].split()[0])):return True
  time.sleep(.5)
 return False
def ledger(s):
 rows=[]
 for line in s.splitlines():
  if 'Ads08BR1:' not in line:continue
  try:rows.append(json.loads(line.split('Ads08BR1:',1)[1].strip()))
  except json.JSONDecodeError:pass
 return rows
rows=[];start=time.time();(out/'startup.txt').write_text(launch(),encoding='utf-8');time.sleep(4)
click('Skip');time.sleep(2)
first=ledger(logs());rows.append(dict(case='initial_entry',apk_sha256=sha,fresh_install=args.fresh_install,
 opportunities=[x for x in first if x.get('placement_id','').startswith('AO-') and x.get('event')=='OPPORTUNITY']))
try:
 for name,away in [('home_return_1s',1.0),('home_return_again_1s',1.0),('templates_return_1s',1.0)]:
  if name.startswith('templates'):assert click('Templates'),'Templates navigation'
  cached=ready();before=time.time()*1000
  adb('shell','input','keyevent','3');time.sleep(away)
  (out/(name+'_launch.txt')).write_text(launch(),encoding='utf-8');time.sleep(2)
  after=ledger(logs());observed=[x for x in after if x.get('timestamp',0)>=before]
  shown='AdActivity' in focus();dismissed=dismiss_ad(name) if shown else False
  time.sleep(1)
  observed=[x for x in ledger(logs()) if x.get('timestamp',0)>=before]
  shows=[x for x in observed if x.get('event')=='PRESENTED' and x.get('placement_id','').startswith('AO-')]
  impressions=[x for x in observed if x.get('event')=='SDK_IMPRESSION' and x.get('placement_id','').startswith('AO-')]
  row=dict(case=name,apk_sha256=sha,cached_callback_before_departure=cached,real_away_requested_s=away,
   sdk_shows=len(shows),sdk_impressions=len(impressions),official_dismissed=dismissed,
   opportunities=[x for x in observed if x.get('event')=='OPPORTUNITY'],status='PASS' if shows and impressions and dismissed else 'BLOCKED_OR_FAIL')
  rows.append(row);(out/'results.json').write_text(json.dumps(rows,indent=2))
  if shown and not dismissed:raise RuntimeError('Official ad dismissal not observed')
 if args.standby:
  click('Home');ready();before=time.time()*1000
  adb('shell','input','keyevent','223');time.sleep(1.2);adb('shell','input','keyevent','224');time.sleep(2)
  shown='AdActivity' in focus();dismissed=dismiss_ad('standby_return') if shown else False
  observed=[x for x in ledger(logs()) if x.get('timestamp',0)>=before]
  impressions=[x for x in observed if x.get('event')=='SDK_IMPRESSION' and x.get('placement_id','').startswith('AO-')]
  rows.append(dict(case='standby_return',apk_sha256=sha,sdk_impressions=len(impressions),official_dismissed=dismissed,
   status='PASS' if impressions and dismissed else 'BLOCKED_OR_FAIL',opportunities=[x for x in observed if x.get('event')=='OPPORTUNITY']))
 click('Home');cached=ready();assert click('Create your melody');assert click('Play');time.sleep(1.5)
 before=time.time()*1000;adb('shell','input','keyevent','3');time.sleep(1);launch();time.sleep(2)
 observed=[x for x in ledger(logs()) if x.get('timestamp',0)>=before]
 shows=[x for x in observed if x.get('event')=='PRESENTED' and x.get('placement_id','').startswith('AO-')]
 rows.append(dict(case='active_composer_protected_return',apk_sha256=sha,cached_callback_before_departure=cached,
  sdk_shows=len(shows),status='PASS' if not shows and 'AdActivity' not in focus() else 'FAIL',events=observed))
 capture('protected_editor_return')
finally:
 s=logs();(out/'callbacks.txt').write_text(s,encoding='utf-8')
 (out/'ledger.json').write_text(json.dumps(ledger(s),indent=2))
 (out/'results.json').write_text(json.dumps(rows,indent=2))
 (out/'context.json').write_text(json.dumps({'device':'POCO 24069PC21G','api':36,'apk_sha256':sha,'start_epoch':start,'end_epoch':time.time(),'no_live_units':True,'no_state_injection':True},indent=2))
print(json.dumps([{k:v for k,v in x.items() if k not in ['opportunities']} for x in rows],indent=2))
