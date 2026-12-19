"""Small ADB smoke helper, no instrumentation app. Run from workspace root.
Only drives com.kineticmusic.pendulum.debug. Stored XML/screens are actual emulator evidence.
"""
from pathlib import Path
import subprocess,xml.etree.ElementTree as ET,re,time,json

OUT=Path('docs/reports/phase_01a_r2/evidence')
OUT.mkdir(exist_ok=True)
PACKAGE='com.kineticmusic.pendulum.debug'

def adb(*args):
    with (OUT/'ADB_COMMANDS.log').open('a',encoding='utf-8') as log:
        log.write('adb '+' '.join(map(str,args))+'\n')
    return subprocess.check_output(['adb',*map(str,args)],stderr=subprocess.STDOUT)

def nodes():
    for attempt in range(3):
        try:
            adb('shell','uiautomator','dump','/sdcard/kinetic_window.xml')
            return ET.fromstring(adb('shell','cat','/sdcard/kinetic_window.xml'))
        except (subprocess.CalledProcessError,ET.ParseError):
            if attempt==2: raise
            time.sleep(.5)

def bounds(n): return list(map(int,re.findall(r'\d+',n.get('bounds'))))

def click(text,contains=False):
    for n in nodes().iter('node'):
        candidates=(n.get('text',''),n.get('content-desc',''))
        if any((text in v if contains else text==v) for v in candidates):
            x,y,r,b=bounds(n); adb('shell','input','tap',(x+r)//2,(y+b)//2); time.sleep(.35); return
    raise AssertionError(f'Visible action missing: {text}')

def shot(name):
    tree=nodes() # Wait for route/configuration idle before capturing pixels.
    OUT.joinpath(name+'.png').write_bytes(adb('exec-out','screencap','-p'))
    ET.ElementTree(tree).write(OUT/(name+'.xml'),encoding='utf-8')

def texts():
    return [n.get('text') or n.get('content-desc') for n in nodes().iter('node') if n.get('text') or n.get('content-desc')]

def back(): adb('shell','input','keyevent',4); time.sleep(.3)

def fill_title(value):
    for n in nodes().iter('node'):
        if n.get('class')=='android.widget.EditText':
            x,y,r,b=bounds(n); adb('shell','input','tap',(x+r)//2,(y+b)//2)
            adb('shell','input','keyevent',123)
            if n.get('text'): adb('shell','input','keyevent',*([67]*len(n.get('text'))))
            adb('shell','input','text',value); back(); return
    raise AssertionError('Name field missing')

if __name__=='__main__':
    print(json.dumps(texts(),ensure_ascii=False,indent=2))
