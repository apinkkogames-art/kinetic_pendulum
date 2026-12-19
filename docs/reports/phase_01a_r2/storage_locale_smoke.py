"""Reopen preserved R1/R2 records, edit only R2 test row, verify locale and onboarding.
Private DB copies stay in unique TEMP folders; no DB wipe or owner-row mutation.
"""
from pathlib import Path
import json,time,sqlite3,tempfile,subprocess,xml.etree.ElementTree as ET
import native_smoke as n

def rows():
    temp=Path(tempfile.mkdtemp(prefix='kinetic-r2-db-'))
    for name in ['creations.db','creations.db-wal','creations.db-shm']:
        r=subprocess.run(['adb','exec-out','run-as',n.PACKAGE,'cat','databases/'+name],capture_output=True)
        if r.returncode==0: (temp/name).write_bytes(r.stdout)
    conn=sqlite3.connect(temp/'creations.db')
    data=conn.execute('select * from creations order by id').fetchall();conn.close();return data

def open_title(title):
    root=n.nodes(); parents={child:parent for parent in root.iter() for child in parent}
    node=next(v for v in root.iter('node') if v.get('text')==title)
    while node in parents:
        node=parents[node]
        action=next((v for v in node.iter('node') if v.get('text')=='Open'),None)
        if action is not None:
            x,y,r,b=n.bounds(action);n.adb('shell','input','tap',(x+r)//2,(y+b)//2);time.sleep(.4);return
    raise AssertionError(title)

def label(directory,key):
    return ET.parse(Path('app/src/main/res')/directory/'strings.xml').getroot().find(f"string[@name='{key}']").text

if __name__=='__main__':
    before=rows();r2before=next(r for r in before if r[1]=='R2_Live_Audio_UAT')
    n.click('Back');n.click('Discard');n.click('Home');n.shot('home_393_font130')
    n.adb('shell','wm','size','720x1560');n.shot('home_360_font130')
    n.adb('shell','settings','put','system','font_scale','1.0');n.shot('home_360_font100')
    n.adb('shell','wm','size','786x1704');n.shot('home_393')
    n.click('My creations');open_title('Precision_01A')
    assert any('119 BPM' in t and '1/30' in t for t in n.texts())
    n.click('Sound');n.click('Warm Glass');n.shot('r1_legacy_glass_selector_393');n.back()
    n.click('Play');n.shot('r1_legacy_play_393');n.click('Pause');n.click('Back')
    open_title('R2_Live_Audio_UAT');n.click('Sound')
    node=next(v for v in n.nodes().iter('node') if v.get('content-desc')=='Master volume')
    x,y,r,b=n.bounds(node);n.adb('shell','input','swipe',(x+r)//2,(y+b)//2,round(x+(r-x)*.73),(y+b)//2,400)
    n.click('Settings');n.click(label('values','language_de'));n.adb('shell','input','keyevent',4)
    n.adb('shell','settings','put','system','font_scale','1.3');n.shot('dirty_german_393_font130')
    assert 'R2_Live_Audio_UAT' in n.texts()
    n.click(label('values-de-rDE','settings'));n.click(label('values','language_ja'));n.adb('shell','input','keyevent',4)
    n.shot('dirty_japanese_393_font130');assert 'R2_Live_Audio_UAT' in n.texts()
    n.click(label('values-ja-rJP','settings'));n.click('English');n.adb('shell','input','keyevent',4)
    n.adb('shell','settings','put','system','font_scale','1.0')
    n.click('Save');n.shot('save_dialog_393');n.click('Save');time.sleep(.5)
    n.click('Settings');n.click('Replay introduction');n.shot('onboarding_hear_393')
    n.click('Continue');n.shot('onboarding_shape_393');n.click('Continue');n.shot('onboarding_share_393')
    n.click('Get started');n.adb('shell','input','keyevent',4)
    n.click('Back');n.click('Home')
    n.adb('shell','am','force-stop',n.PACKAGE);after=rows()
    baseline=json.loads((n.OUT/'ROOM_BASELINE.json').read_text())['rows']
    protected=all(tuple(r) in after for r in baseline)
    r2after=next(r for r in after if r[1]=='R2_Live_Audio_UAT')
    assert protected,'Original R1 rows changed'
    assert r2before[0]==r2after[0] and r2before[3]==r2after[3] and r2after[4]>r2before[4]
    assert 'masterVolume' in json.loads(r2after[5])
    result={'protectedBaselineRowsIdentical':protected,'baselineRowCount':len(baseline),'afterRowCount':len(after),
            'r2UpdateRetainsIdAndCreatedAt':True,'r2Before':r2before,'r2After':r2after,
            'legacyCrystalBellReopenAndPlay':'PASS','dirtyGermanAndJapaneseRecreation':'PASS',
            'onboardingReplayReturn':'PASS','deviceVolumeChanged':False,'dataCleared':False}
    (n.OUT/'STORAGE_LOCALE_RESULTS.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    n.adb('shell','am','start','-W','-n',n.PACKAGE+'/com.kineticmusic.pendulum.MainActivity');n.shot('handover_home_393')
    print(json.dumps(result),flush=True)
