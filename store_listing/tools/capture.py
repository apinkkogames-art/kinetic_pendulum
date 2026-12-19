"""ADB-only capture helper. Never installs, clears data, or touches ad controls."""
from pathlib import Path
import subprocess, os, json, hashlib, sys, time, xml.etree.ElementTree as ET
sys.stdout.reconfigure(encoding='utf-8')

ROOT = Path(__file__).resolve().parents[2]
E = ROOT / 'handover/store_listing/evidence_optional'
E.mkdir(parents=True, exist_ok=True)
ADB = str(Path(os.environ['ANDROID_HOME']) / 'platform-tools/adb.exe')
SERIAL = 'df286ab3'
PACKAGE = 'com.kineticmusic.pendulum.monetizationqa'
def adb(*args):
    return subprocess.check_output([ADB, '-s', SERIAL, *map(str,args)])
def focus():
    raw = adb('shell','dumpsys','window').decode(errors='replace')
    line = next((x.strip() for x in raw.splitlines() if 'mCurrentFocus=' in x), '')
    assert PACKAGE+'/' in line and 'AdActivity' not in line, line
    return line
def capture(name):
    active=focus()
    data=adb('exec-out','screencap','-p')
    assert data.startswith(b'\x89PNG\r\n\x1a\n')
    path=E/(name+'.png'); assert not path.exists(), str(path)
    path.write_bytes(data)
    log=E/'capture_log.json'; entries=json.loads(log.read_text()) if log.exists() else []
    entries.append(dict(file=path.relative_to(ROOT).as_posix(),serial=SERIAL,package=PACKAGE,
        command='adb -s '+SERIAL+' exec-out screencap -p',focus=active,
        timestamp_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
    log.write_text(json.dumps(entries,indent=2))
    print(str(path))
def dump():
    focus(); adb('shell','uiautomator','dump','/sdcard/kinetic_store_listing_window.xml')
    data=adb('shell','cat','/sdcard/kinetic_store_listing_window.xml')
    (E/'current_window.xml').write_bytes(data)
    for n in ET.fromstring(data).iter('node'):
        t=n.attrib.get('text') or n.attrib.get('content-desc')
        if t: print(t[:150],n.attrib.get('bounds'))
if __name__=='__main__':
    command=sys.argv[1]
    if command=='capture': capture(sys.argv[2])
    elif command=='dump': dump()
    elif command=='tap':
        focus(); adb('shell','input','tap',sys.argv[2],sys.argv[3]); time.sleep(.6)
    elif command=='swipe':
        focus(); adb('shell','input','swipe',*sys.argv[2:])
    elif command=='back':
        focus(); adb('shell','input','keyevent','4')
