"""POCO UI checks. Restores display/font settings; never writes Room or changes volume."""
from pathlib import Path
import subprocess,time,json,re,xml.etree.ElementTree as ET
OUT=Path(__file__).parent/'evidence';PKG='com.kineticmusic.pendulum.debug';SERIAL='emulator-5554'
def adb(*args):
    with (OUT/'UI_ADB_COMMANDS.log').open('a',encoding='utf8') as f:f.write('adb -s '+SERIAL+' '+' '.join(map(str,args))+'\n')
    return subprocess.check_output(['adb','-s',SERIAL,*map(str,args)],stderr=subprocess.STDOUT)
def nodes():
    for attempt in range(5):
        try:
            adb('shell','uiautomator','dump','/sdcard/kinetic_02b_window.xml')
            return ET.fromstring(adb('shell','cat','/sdcard/kinetic_02b_window.xml'))
        except (subprocess.CalledProcessError,ET.ParseError):time.sleep(.3)
    raise AssertionError('UI hierarchy unavailable')
def texts():return [n.get('text') or n.get('content-desc') for n in nodes().iter('node') if n.get('text') or n.get('content-desc')]
def bounds(n):return list(map(int,re.findall(r'\d+',n.get('bounds'))))
def find(text,tree=None):
    for n in (nodes() if tree is None else tree).iter('node'):
        if text in [n.get('text',''),n.get('content-desc','')]:return n
def wait(text,seconds=180):
    deadline=time.monotonic()+seconds
    while time.monotonic()<deadline:
        n=find(text)
        if n is not None:return n
        time.sleep(.3)
    raise AssertionError((text,texts()))
def tap_node(n):
    x,y,r,b=bounds(n);assert r>x and b>y
    adb('shell','input','tap',(x+r)//2,(y+b)//2);time.sleep(.3)
def click(text):tap_node(wait(text,30))
def scroll(up=True):
    areas=[bounds(n) for n in nodes().iter('node') if n.get('scrollable')=='true']
    assert areas,'No scroll area';x,y,r,b=max(areas,key=lambda a:a[3]-a[1]);mid=(x+r)//2
    hi=y+(b-y)//5;lo=b-(b-y)//5
    adb('shell','input','swipe',mid,lo if up else hi,mid,hi if up else lo,300);time.sleep(.3)
def reach(text):
    for attempt in range(14):
        n=find(text)
        if n is not None and bounds(n)[3]-bounds(n)[1]>20:tap_node(n);return
        scroll()
    raise AssertionError(('Unreachable',text,texts()))
def back():adb('shell','input','keyevent',4);time.sleep(.4)
def shot(name):
    (OUT/(name+'.png')).write_bytes(adb('exec-out','screencap','-p'))
    ET.ElementTree(nodes()).write(OUT/(name+'.xml'),encoding='utf-8')
def launch():adb('shell','am','start','-W','-n',PKG+'/com.kineticmusic.pendulum.MainActivity');time.sleep(1)
def fill(value):
    n=next(n for n in nodes().iter('node') if n.get('class')=='android.widget.EditText')
    tap_node(n);adb('shell','input','keyevent',123)
    if n.get('text'):adb('shell','input','keyevent',*([67]*len(n.get('text'))))
    adb('shell','input','text',value);back()
def video_rows():
    raw=adb('shell','content','query','--uri','content://media/external_primary/video/media','--projection','_id:_display_name:is_pending:owner_package_name').decode(errors='replace')
    return [line for line in raw.splitlines() if '02B_UI_' in line]
def run():
    assert b'POCO_F5_PRO' in adb('emu','avd','name')
    original={'size':adb('shell','wm','size').decode(),'density':adb('shell','wm','density').decode(),
              'font':adb('shell','settings','get','system','font_scale').decode().strip()}
    (OUT/'UI_DEVICE_BASELINE.json').write_text(json.dumps(original,indent=2))
    result={'layout':[]}
    try:
        adb('shell','am','force-stop',PKG);launch()
        click('Home');click('Templates');reach('Magenta Current')
        tree=nodes()
        bpm=next(n for n in tree.iter('node') if n.get('content-desc')=='BPM')
        x,y,r,b=bounds(bpm);adb('shell','input','tap',x+int((r-x)*.62),(y+b)//2);time.sleep(.4)
        shot('ui_unsaved_edited_composer');result['unsavedBpmEdit']=True
        result['composerTextsAfterEdit']=texts()
        click('Export');click('Video (MP4)');wait('Export MP4')
        fill('02B_UI_Long_filename_1234567890123456789012345678901234567890')
        for width,size in [(360,'1080x2400'),(393,'1179x2556')]:
            adb('shell','wm','size',size);adb('shell','wm','density','480')
            for font in ['1.0','1.3']:
                adb('shell','settings','put','system','font_scale',font);time.sleep(.8)
                wait('Export MP4');shot(f'ui_setup_{width}_{font.replace(".","_")}')
                assert find('Export MP4').get('enabled')=='true'
                result['layout'].append({'state':'setup','widthDp':width,'fontScale':font,'primaryVisible':True})
        adb('shell','settings','put','system','font_scale','1.0');time.sleep(.6)
        click('15 s');click('Export MP4');time.sleep(.5)
        # Raw capture is immediate; waiting for UI idle could miss a fast completed render.
        (OUT/'ui_rendering_393.png').write_bytes(adb('exec-out','screencap','-p'))
        wait('MP4 SAVED');shot('ui_success_393')
        result['uiCreatedMediaRows']=video_rows();assert result['uiCreatedMediaRows']
        for width,size in [(360,'1080x2400'),(393,'1179x2556')]:
            adb('shell','wm','size',size)
            for font in ['1.0','1.3']:
                adb('shell','settings','put','system','font_scale',font);time.sleep(.7)
                wait('MP4 SAVED');shot(f'ui_success_{width}_{font.replace(".","_")}')
                reach('Share');time.sleep(.7);shot(f'ui_share_{width}_{font.replace(".","_")}');back()
                wait('MP4 SAVED');result['layout'].append({'state':'success','widthDp':width,'fontScale':font,'shareReachable':True})
        adb('shell','settings','put','system','font_scale','1.0');time.sleep(.5)
        reach('Play / Open');time.sleep(1);shot('ui_external_video_player');back();wait('MP4 SAVED')
        result['externalVideoOpen']=True;click('Done');click('Export');wait('Export WAV')
        result['wavStillDiscoverable']=True;click('Video (MP4)');fill('02B_UI_lifecycle');click('120 s');click('Export MP4')
        for width,size in [(360,'1080x2400'),(393,'1179x2556')]:
            adb('shell','wm','size',size)
            for font in ['1.0','1.3']:
                adb('shell','settings','put','system','font_scale',font);time.sleep(.5)
                wait('Cancel');shot(f'ui_progress_{width}_{font.replace(".","_")}')
                result['layout'].append({'state':'progress','widthDp':width,'fontScale':font,'cancelVisible':True})
        result['configurationRecreationRetainsJob']=True
        time.sleep(.4);click('Cancel');wait('Export cancelled');shot('ui_cancelled');click('Try again');wait('Export MP4')
        result['cancelRetry']=True;click('Export MP4');time.sleep(.5)
        adb('shell','input','keyevent',3);time.sleep(1.5);launch();wait('Export cancelled');shot('ui_background_cancelled')
        result['backgroundCancellation']=True;click('Try again');wait('Export MP4')
        back();click('Export');wait('Export WAV');click('15 s');click('Export WAV')
        wait('Your music is ready.');shot('ui_wav_regression_success')
        reach('Share');time.sleep(.5);shot('ui_wav_share');back();wait('Your music is ready.')
        reach('Play / Open');time.sleep(.8);shot('ui_wav_external_player');back();wait('Your music is ready.')
        result['wavPlayAndShareAfterGateRefactor']=True
        result['status']='PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING'
    finally:
        adb('shell','settings','put','system','font_scale',original['font'])
        # Restore exact pre-QA settings, including any existing override.
        for key in ['size','density']:
            match=re.search(r'Override '+key+r':\s*(\S+)',original[key],re.I)
            adb('shell','wm',key,match.group(1) if match else 'reset')
        result['displayRestored']=True;(OUT/'NATIVE_UI_RESULTS.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':run()
