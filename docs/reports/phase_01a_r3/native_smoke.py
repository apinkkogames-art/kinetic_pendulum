"""Native R3 ADB helpers. Screenshots are raw emulator pixels; no mock screenshots."""
from pathlib import Path
import subprocess,xml.etree.ElementTree as ET,re,time,json,sqlite3,tempfile
OUT=Path('docs/reports/phase_01a_r3/evidence');OUT.mkdir(exist_ok=True)
PACKAGE='com.kineticmusic.pendulum.debug'
def adb(*args):
 with (OUT/'ADB_COMMANDS.log').open('a',encoding='utf-8') as log: log.write('adb '+' '.join(map(str,args))+'\n')
 return subprocess.check_output(['adb',*map(str,args)],stderr=subprocess.STDOUT)
def nodes():
 for attempt in range(4):
  try:
   adb('shell','uiautomator','dump','/sdcard/kinetic_r3_window.xml')
   return ET.fromstring(adb('shell','cat','/sdcard/kinetic_r3_window.xml'))
  except (subprocess.CalledProcessError,ET.ParseError):
   if attempt==3: raise
   time.sleep(.5)
def bounds(n): return list(map(int,re.findall(r'\d+',n.get('bounds'))))
def click(text,contains=False):
 for n in nodes().iter('node'):
  if any((text in v if contains else text==v) for v in (n.get('text',''),n.get('content-desc',''))):
   x,y,r,b=bounds(n);adb('shell','input','tap',(x+r)//2,(y+b)//2);time.sleep(.3);return
 raise AssertionError('Visible action missing: '+text)
def texts(): return [n.get('text') or n.get('content-desc') for n in nodes().iter('node') if n.get('text') or n.get('content-desc')]
def shot(name):
 tree=nodes();OUT.joinpath(name+'.png').write_bytes(adb('exec-out','screencap','-p'))
 ET.ElementTree(tree).write(OUT/(name+'.xml'),encoding='utf-8')
def back(): adb('shell','input','keyevent',4);time.sleep(.3)
def scroll(up=True):
 adb('shell','input','swipe',390,1350 if up else 500,390,500 if up else 1350,400);time.sleep(.2)
def find_click(text,contains=False):
 for _ in range(7):
  try: click(text,contains);return
  except AssertionError: scroll()
 raise AssertionError('Action not found by scrolling: '+text)
def fill_title(value):
 for n in nodes().iter('node'):
  if n.get('class')=='android.widget.EditText':
   x,y,r,b=bounds(n);adb('shell','input','tap',(x+r)//2,(y+b)//2)
   adb('shell','input','keyevent',123)
   if n.get('text'): adb('shell','input','keyevent',*([67]*len(n.get('text'))))
   adb('shell','input','text',value);back();return
 raise AssertionError('Name field missing')
def dbrows():
 temp=Path(tempfile.mkdtemp(prefix='kinetic-r3-db-'))
 for name in ['creations.db','creations.db-wal','creations.db-shm']:
  r=subprocess.run(['adb','exec-out','run-as',PACKAGE,'cat','databases/'+name],capture_output=True)
  if r.returncode==0: (temp/name).write_bytes(r.stdout)
 with sqlite3.connect(temp/'creations.db') as conn: return conn.execute('select * from creations order by id').fetchall()
def start(): adb('shell','am','start','-W','-n',PACKAGE+'/com.kineticmusic.pendulum.MainActivity');time.sleep(.4)
if __name__=='__main__': print(json.dumps(texts(),ensure_ascii=True,indent=2))
