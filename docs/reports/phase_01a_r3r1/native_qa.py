"""Native UI evidence via ADB, explicitly bound to verified POCO; no data reset."""
from pathlib import Path
import subprocess,xml.etree.ElementTree as ET,re,time,json,hashlib
from diagnostics import SERIAL,PACKAGE,rows,digests
OUT=Path(__file__).parent/'evidence'
_last_tree=None
def adb(*args):
    with (OUT/'ADB_COMMANDS.log').open('a',encoding='utf8') as log:log.write('adb -s '+SERIAL+' '+' '.join(map(str,args))+'\n')
    return subprocess.check_output(['adb','-s',SERIAL,*map(str,args)],stderr=subprocess.STDOUT)
def nodes():
    global _last_tree
    for attempt in range(4):
        try:
            adb('shell','uiautomator','dump','/sdcard/kinetic_r3r1_window.xml')
            _last_tree=ET.fromstring(adb('shell','cat','/sdcard/kinetic_r3r1_window.xml'))
            return _last_tree
        except (subprocess.CalledProcessError,ET.ParseError):
            if attempt==3:raise
            time.sleep(.3)
def bounds(n):return list(map(int,re.findall(r'\d+',n.get('bounds'))))
def find(text,tree=None,contains=False):
    for n in (tree if tree is not None else nodes()).iter('node'):
        if any((text in v if contains else text==v) for v in (n.get('text',''),n.get('content-desc',''))):return n
    return None
def click(text,contains=False):
    n=find(text,contains=contains)
    if n is None:raise AssertionError('Visible action missing: '+text+'; '+str(texts()))
    x,y,r,b=bounds(n);adb('shell','input','tap',(x+r)//2,(y+b)//2);time.sleep(.25)
def texts():return [n.get('text') or n.get('content-desc') for n in nodes().iter('node') if n.get('text') or n.get('content-desc')]
def shot(name):
    tree=nodes();(OUT/(name+'.png')).write_bytes(adb('exec-out','screencap','-p'));ET.ElementTree(tree).write(OUT/(name+'.xml'),encoding='utf-8')
def back():adb('shell','input','keyevent',4);time.sleep(.3)
def scroll(area=None,up=True):
    if area is None:
        tree=_last_tree if _last_tree is not None else nodes()
        candidates=[n for n in tree.iter('node') if n.get('scrollable')=='true']
        if not candidates:raise AssertionError('No scrollable region')
        # Category chips also scroll horizontally; choose the tallest vertical region.
        area=max((bounds(n) for n in candidates),key=lambda b:b[3]-b[1])
    x,y,r,b=area;mid=(x+r)//2;hi=y+int((b-y)*.20);lo=y+int((b-y)*.80)
    adb('shell','input','swipe',mid,lo if up else hi,mid,hi if up else lo,350);time.sleep(.2)
def find_click(text,contains=False,limit=18):
    for _ in range(limit):
        n=find(text,contains=contains)
        if n is not None:
            x,y,r,b=bounds(n)
            if b-y>12:
                adb('shell','input','tap',(x+r)//2,(y+b)//2);time.sleep(.25);return
        scroll()
    raise AssertionError('Scrolling action missing: '+text)
def choose_visual(kind,name):
    click('Visual');find_click(kind);find_click(name,contains=True)
def fill_title(value):
    for n in nodes().iter('node'):
        if n.get('class')=='android.widget.EditText':
            x,y,r,b=bounds(n);adb('shell','input','tap',(x+r)//2,(y+b)//2);adb('shell','input','keyevent',123)
            if n.get('text'):adb('shell','input','keyevent',*([67]*len(n.get('text'))))
            adb('shell','input','text',value);back();return
    raise AssertionError('Name field missing')
def record(name,seconds=5):
    path='/sdcard/kinetic_r3r1_'+name+'.mp4'
    p=subprocess.Popen(['adb','-s',SERIAL,'shell','screenrecord','--bit-rate','2000000','--time-limit',str(seconds),path],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    time.sleep(seconds+.5);out,err=p.communicate(timeout=15)
    assert p.returncode==0,(out,err)
    (OUT/(name+'.mp4')).write_bytes(adb('exec-out','cat',path))
def preserved():
    old=json.loads((OUT/'BASELINE_ROW_DIGESTS.json').read_text());new=digests(rows())
    result={'oldCount':len(old),'currentCount':len(new),'allOriginalRowsByteIdentical':all(r in new for r in old)}
    (OUT/'ROW_PRESERVATION.json').write_text(json.dumps(result,indent=2));assert result['allOriginalRowsByteIdentical'];return result
if __name__=='__main__':
    assert b'POCO_F5_PRO' in adb('emu','avd','name')
    print(json.dumps({'texts':texts(),'preservation':preserved()}))
