"""Host UI evidence for the isolated demo QA; never change device settings."""
from pathlib import Path
import json,os,re,subprocess,sys,time
import xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[2];E=R/'handover/title_music_r5/evidence_optional'
ADB=Path(os.environ['LOCALAPPDATA'])/'Android/Sdk/platform-tools/adb.exe'
P='com.akrh.mlb_guide.fixr3qa'
def adb(*args):return subprocess.check_output([str(ADB),'-s','emulator-5556',*args],timeout=20)
def nodes():
    adb('shell','uiautomator','dump','/data/local/tmp/title_music_r5_ui.xml')
    return list(ET.fromstring(adb('shell','cat','/data/local/tmp/title_music_r5_ui.xml')).iter('node'))
def tap(node):
    b=[int(x) for x in re.findall(r'\d+',node.get('bounds',''))]
    assert len(b)==4 and b[2]>b[0] and b[3]>b[1]
    adb('shell','input','tap',str((b[0]+b[2])//2),str((b[1]+b[3])//2));time.sleep(.6)
def dismiss_demo():
    found=nodes()
    if any(n.get('text')=='Test Ad' for n in found):
        for n in found:
            if n.get('text')=='Continue to app' or n.get('content-desc') in ['Close ad','Close']:
                tap(n);return True
    return False
def click(label):
    for n in nodes():
        if n.get('package')==P and label in [n.get('text'),n.get('content-desc')]:tap(n);return
    raise AssertionError('Missing QA control: '+label)
def main():
    if '--dismiss-demo-only' in sys.argv:
        print(json.dumps({'official_demo_dismissed':dismiss_demo()}));return
    dismiss_demo();click('Settings');time.sleep(.5)
    for attempt in range(7):
        try:click('About');break
        except AssertionError:
            # Scroll only the verified target QA settings screen.
            tree=nodes();assert any(n.get('package')==P for n in tree)
            adb('shell','input','swipe','700','2200','700','700','350');time.sleep(.4)
    found=nodes();labels=[n.get('text','') for n in found if n.get('package')==P]
    assert 'Kinetic: Pendulum Music' in labels,labels
    assert not any('Kinetic: Pendulum Melody' in t for t in labels)
    (E/'about_native.png').write_bytes(adb('exec-out','screencap','-p'))
    result=dict(status='PASS_NATIVE_ABOUT_CURRENT_TITLE',package=P,title='Kinetic: Pendulum Music',
        apk_tested='Debug QA 2.4.9 (41)',global_settings_changed=False,owner_production_accessed=False,visible_labels=labels)
    (E/'title_about_native_result.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
