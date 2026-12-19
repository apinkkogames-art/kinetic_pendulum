"""Authentic POCO UI automation. No owner-row deletion or device reset."""
from pathlib import Path
import subprocess,time,json,re,xml.etree.ElementTree as ET,sys
OUT=Path(__file__).parent/'evidence';PKG='com.kineticmusic.pendulum.debug';SERIAL='emulator-5554'
def adb(*args):
    with (OUT/'UI_ADB_COMMANDS.log').open('a',encoding='utf-8') as f: f.write('adb -s '+SERIAL+' '+' '.join(map(str,args))+'\n')
    return subprocess.check_output(['adb','-s',SERIAL,*map(str,args)],stderr=subprocess.STDOUT)
def nodes():
    for _ in range(6):
        try:
            adb('shell','uiautomator','dump','/sdcard/kinetic_03a_window.xml')
            return ET.fromstring(adb('shell','cat','/sdcard/kinetic_03a_window.xml'))
        except (subprocess.CalledProcessError,ET.ParseError):time.sleep(.3)
    raise RuntimeError('UI hierarchy unavailable')
def texts(): return [n.get('text') or n.get('content-desc') for n in nodes().iter('node') if n.get('text') or n.get('content-desc')]
def find(text,tree=None):
    return next((n for n in (nodes() if tree is None else tree).iter('node') if text in (n.get('text'),n.get('content-desc'))),None)
def bounds(n): return list(map(int,re.findall(r'\d+',n.get('bounds'))))
def tap(n):
    x,y,r,b=bounds(n);assert r>x and b>y
    adb('shell','input','tap',(x+r)//2,(y+b)//2);time.sleep(.25)
def click(text):
    until=time.monotonic()+15
    while time.monotonic()<until:
        n=find(text)
        if n is not None:tap(n);return
    raise AssertionError((text,texts()))
def scroll():
    areas=[bounds(n) for n in nodes().iter('node') if n.get('scrollable')=='true']
    assert areas,'No scroll area';x,y,r,b=max(areas,key=lambda a:a[3]-a[1])
    adb('shell','input','swipe',(x+r)//2,b-(b-y)//5,(x+r)//2,y+(b-y)//5,300);time.sleep(.3)
def reach(text):
    for _ in range(18):
        n=find(text)
        if n is not None and bounds(n)[3]-bounds(n)[1]>22:tap(n);return
        scroll()
    raise AssertionError(('Unreachable',text,texts()))
def back():adb('shell','input','keyevent',4);time.sleep(.35)
def shot(name):
    tree=nodes() # Wait for UI idle before taking the actual frame.
    (OUT/(name+'.png')).write_bytes(adb('exec-out','screencap','-p'))
    ET.ElementTree(tree).write(OUT/(name+'.xml'),encoding='utf-8')
def launch():adb('shell','am','start','-W','-n',PKG+'/com.kineticmusic.pendulum.MainActivity');time.sleep(.8)
def fill(value):
    n=next(n for n in nodes().iter('node') if n.get('class')=='android.widget.EditText')
    tap(n);adb('shell','input','keyevent',123)
    if n.get('text'):adb('shell','input','keyevent',*([67]*len(n.get('text'))))
    if value:adb('shell','input','text',value)
    back()
def open_songs():
    adb('shell','am','force-stop',PKG);launch()
    if find('Songs') is None:
        if find('Home') is not None:click('Home')
    reach('Songs')
def run():
    result={}
    open_songs();shot('ui_songs_first')
    result['initialTexts']=texts()
    fill('Neon');assert find('Neon Nocturne') is not None;shot('ui_search_neon')
    fill('zzz_no_song');assert find('No songs match. Try another search or category.') is not None;shot('ui_no_results')
    fill('');click('Open');shot('ui_neon_detail')
    click('Preview');time.sleep(2);assert find('Pause') is not None;shot('ui_real_preview')
    click('Pause');click('Use This Song');assert find('Composer') is not None;shot('ui_song_composer')
    click('Play');time.sleep(1);assert find('Pause') is not None;click('Pause')
    result['searchZeroResultPreviewUseComposer']=True
    back();click('Discard');shot('ui_return_from_composer')
    (OUT/'UI_FIRST_RESULTS.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result),flush=True)
if __name__=='__main__':run()
