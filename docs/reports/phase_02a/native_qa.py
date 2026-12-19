"""UI QA bound to verified POCO. Never changes volume, clears data, or deletes owner files.
Private SQLite snapshots stay in TEMP; only irreversible row digests enter evidence.
"""
from pathlib import Path
import subprocess, xml.etree.ElementTree as ET, re, time, json, hashlib, sqlite3, tempfile, os

ROOT=Path(__file__).resolve().parents[3]; OUT=Path(__file__).parent/'evidence'
ADB=Path(os.environ['LOCALAPPDATA'])/'Android/Sdk/platform-tools/adb.exe'
SERIAL='emulator-5554'; PACKAGE='com.kineticmusic.pendulum.debug'
def adb(*args):
    with (OUT/'ADB_COMMANDS.log').open('a',encoding='utf8') as f: f.write('adb -s '+SERIAL+' '+' '.join(map(str,args))+'\n')
    return subprocess.check_output([str(ADB),'-s',SERIAL,*map(str,args)],stderr=subprocess.STDOUT)
def rows():
    tmp=Path(tempfile.mkdtemp(prefix='kinetic-02a-private-'))
    for name in ['creations.db','creations.db-wal','creations.db-shm']:
        p=subprocess.run([str(ADB),'-s',SERIAL,'exec-out','run-as',PACKAGE,'cat','databases/'+name],capture_output=True)
        if p.returncode==0: (tmp/name).write_bytes(p.stdout)
    if not (tmp/'creations.db').exists(): return []
    with sqlite3.connect(tmp/'creations.db') as c: return c.execute('select * from creations order by id').fetchall()
def digests(rs):
    return [{'idSha256':hashlib.sha256(r[0].encode()).hexdigest(),'rowSha256':hashlib.sha256(json.dumps(r,ensure_ascii=True).encode()).hexdigest()} for r in rs]
def nodes():
    for _ in range(5):
        try:
            adb('shell','uiautomator','dump','/sdcard/kinetic_02a_window.xml')
            return ET.fromstring(adb('shell','cat','/sdcard/kinetic_02a_window.xml'))
        except (subprocess.CalledProcessError,ET.ParseError):time.sleep(.3)
    raise AssertionError('UI dump failed')
def bounds(n):return list(map(int,re.findall(r'\d+',n.get('bounds'))))
def texts(tree=None):return [n.get('text') or n.get('content-desc') for n in (nodes() if tree is None else tree).iter('node') if n.get('text') or n.get('content-desc')]
def find(text,tree=None,contains=False):
    for n in (nodes() if tree is None else tree).iter('node'):
        if any((text in v if contains else text==v) for v in (n.get('text',''),n.get('content-desc',''))):return n
    return None
def click(text,contains=False):
    deadline=time.monotonic()+30
    tree=nodes(); n=find(text,tree,contains)
    while n is None and time.monotonic()<deadline:
        time.sleep(.4);tree=nodes();n=find(text,tree,contains)
    assert n is not None,('Missing',text,texts(tree))
    x,y,r,b=bounds(n); adb('shell','input','tap',(x+r)//2,(y+b)//2);time.sleep(.25)
def shot(name):
    tree=nodes();(OUT/(name+'.png')).write_bytes(adb('exec-out','screencap','-p'))
    ET.ElementTree(tree).write(OUT/(name+'.xml'),encoding='utf-8')
def back():adb('shell','input','keyevent',4);time.sleep(.25)
def scroll(up=True):
    candidates=[bounds(n) for n in nodes().iter('node') if n.get('scrollable')=='true']
    assert candidates,'No scrollable area'; x,y,r,b=max(candidates,key=lambda a:a[3]-a[1])
    mid=(x+r)//2; hi=y+(b-y)//5;lo=b-(b-y)//5
    adb('shell','input','swipe',mid,lo if up else hi,mid,hi if up else lo,350);time.sleep(.2)
def find_click(text,contains=False,limit=20):
    for _ in range(limit):
        tree=nodes();n=find(text,tree,contains)
        if n is not None and bounds(n)[3]-bounds(n)[1]>12:
            x,y,r,b=bounds(n);adb('shell','input','tap',(x+r)//2,(y+b)//2);time.sleep(.25);return
        if any(n.get('scrollable')=='true' for n in tree.iter('node')):scroll()
        else:time.sleep(.4) # Allow an external chooser/activity transition to settle.
    raise AssertionError(('Not found',text))
def fill(value):
    deadline=time.monotonic()+30
    tree=nodes()
    while not any(n.get('class')=='android.widget.EditText' for n in tree.iter('node')) and time.monotonic()<deadline:
        time.sleep(.4);tree=nodes()
    for n in tree.iter('node'):
        if n.get('class')=='android.widget.EditText':
            x,y,r,b=bounds(n);adb('shell','input','tap',(x+r)//2,(y+b)//2);time.sleep(.4);adb('shell','input','keyevent',123)
            if n.get('text'):adb('shell','input','keyevent',*([67]*len(n.get('text'))))
            adb('shell','input','text',value);back();return
    raise AssertionError('No input')
def media():
    raw=adb('shell','dumpsys','audio').decode(errors='replace')
    block=raw.split('- STREAM_MUSIC:',1)[1].split('- STREAM_',1)[0]
    return {'current':int(re.search(r'streamVolume:(\d+)',block).group(1)), 'max':15}
def launch():adb('shell','am','start','-W','-n',PACKAGE+'/com.kineticmusic.pendulum.MainActivity');time.sleep(.5)
def baseline():
    assert b'POCO_F5_PRO' in adb('emu','avd','name')
    record={'avd':'POCO_F5_PRO','serial':SERIAL,'api':adb('shell','getprop','ro.build.version.sdk').decode().strip(),
        'rowDigests':digests(rows()),'mediaVolume':media(),
        'density':adb('shell','wm','density').decode(),'size':adb('shell','wm','size').decode(),
        'fontScale':adb('shell','settings','get','system','font_scale').decode().strip()}
    path=OUT/'DEVICE_BASELINE.json';assert not path.exists();path.write_text(json.dumps(record,indent=2))
    print(json.dumps({k:v for k,v in record.items() if k!='rowDigests'}),flush=True)
def preserved():
    old=json.loads((OUT/'DEVICE_BASELINE.json').read_text()); new=digests(rows())
    result={'baselineCount':len(old['rowDigests']),'currentCount':len(new),'allOriginalRowsUnchanged':all(r in new for r in old['rowDigests']),
        'sameRows':old['rowDigests']==new,'mediaVolumeBefore':old['mediaVolume'],'mediaVolumeNow':media()}
    resumed=OUT/'RESUMED_AVD_BASELINE.json'
    if resumed.exists():
        active=json.loads(resumed.read_text())
        result['resumedSnapshotBaselineCount']=len(active['currentRowDigests'])
        result['allActiveSessionRowsUnchanged']=all(r in new for r in active['currentRowDigests'])
        result['snapshotDiffersFromEarlierSession']=old['rowDigests']!=active['currentRowDigests']
        result['activeSessionVolumeBefore']=active['volumeNow']
        assert result['allActiveSessionRowsUnchanged']
    else:assert result['allOriginalRowsUnchanged']
    (OUT/'DEVICE_PRESERVATION.json').write_text(json.dumps(result,indent=2));return result
if __name__=='__main__':
    import sys
    if '--baseline' in sys.argv:baseline()
    elif '--install' in sys.argv:
        assert b'POCO_F5_PRO' in adb('emu','avd','name')
        print(adb('install','-r',ROOT/'app/build/outputs/apk/debug/app-debug.apk').decode());launch();print(json.dumps(texts()))
    else:print(json.dumps({'texts':texts(),'preservation':preserved()}),flush=True)
