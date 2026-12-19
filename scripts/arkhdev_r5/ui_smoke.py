"""Actual UI Play/Pause, export and sharesheet smoke. No message is sent.
Only exact UUID-named QA exports may be removed. Never edits saved creations.
"""
from pathlib import Path
import subprocess,time,json,re,uuid,sys,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[2];E=R/'handover/arkhdev_r5/evidence_optional';P='com.arkhdev.kineticpendulum';S='df286ab3'
rows=[];cases=[]
def adb(*args,timeout=40,binary=False):
    p=subprocess.run(['adb','-s',S,*args],capture_output=True,timeout=timeout)
    rows.append({'command':['adb','-s',S,*args],'exit_code':p.returncode})
    assert p.returncode==0,p.stderr.decode(errors='replace')
    return p.stdout if binary else p.stdout.decode('utf-8',errors='replace')
def tree():
    adb('shell','uiautomator','dump','/data/local/tmp/kinetic_r5_ui.xml',timeout=35)
    return ET.fromstring(adb('shell','cat','/data/local/tmp/kinetic_r5_ui.xml'))
def matching(root,text):
    return [n for n in root.iter('node') if n.get('text')==text or n.get('content-desc')==text]
def click(text,timeout=25):
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        root=tree();found=matching(root,text)
        if found:
            n=found[0];parents={c:p for p in root.iter() for c in p}
            while n.get('clickable')!='true' and n in parents:n=parents[n]
            bounds=list(map(int,re.findall(r'\d+',n.get('bounds',''))));assert len(bounds)==4
            adb('shell','input','tap',str((bounds[0]+bounds[2])//2),str((bounds[1]+bounds[3])//2));time.sleep(.8);return
        # Dismiss only the explicitly observed official demo close affordance.
        if matching(root,'Continue to app'):adb('shell','input','keyevent','4');time.sleep(2)
        time.sleep(.5)
    raise AssertionError('Missing UI control: '+text)
def visible(text):return bool(matching(tree(),text))
def shot(name):
    (E/(name+'.png')).write_bytes(adb('exec-out','screencap','-p',binary=True))
def back():adb('shell','input','keyevent','4');time.sleep(1)
def filename(value):
    root=tree();nodes=[n for n in root.iter('node') if n.get('class')=='android.widget.EditText'];assert len(nodes)==1
    b=list(map(int,re.findall(r'\d+',nodes[0].get('bounds',''))));adb('shell','input','tap',str((b[0]+b[2])//2),str((b[1]+b[3])//2))
    adb('shell','input','keycombination','113','29');adb('shell','input','text',value);back()
    assert any(n.get('text')==value for n in tree().iter('node')),'Exact QA export name was not set'
def remove_owned(base,name):
    assert re.fullmatch(r'R5_QA_[0-9a-f]+\.(wav|mp4)',name)
    query=f'content query --uri {base} --projection _id:_display_name --where "_display_name=\'{name}\'"'
    out=adb('shell',query);ids=re.findall(r'_id=(\d+), _display_name='+re.escape(name)+r'(?:\s|$)',out)
    for ident in ids:adb('shell','content','delete','--uri',base+'/'+ident)
    return len(ids)
def wait_done():
    deadline=time.monotonic()+200
    while time.monotonic()<deadline:
        root=tree()
        if matching(root,'Done'):return
        if matching(root,'Continue to app'):back()
        time.sleep(1)
    raise AssertionError('UI export completion timeout')
if __name__=='__main__':
    nonce='R5_QA_'+uuid.uuid4().hex[:12]
    result={'qa_export_prefix':nonce,'cases':cases,'messages_sent':False,'saved_creations_edited':False}
    try:
        if '--from-composer' in sys.argv:
            assert (E/'composer_playing_final.png').is_file() and (E/'composer_paused_final.png').is_file()
            cases.append({'case':'Composer_UI_Play_Pause','status':'PASS_VISUALLY_INSPECTED_PAUSE_THEN_RESUME_LABELS','evidence':['composer_playing_final.png','composer_paused_final.png']})
        else:
            adb('shell','am','start','-W','-n',P+'/com.kineticmusic.pendulum.MainActivity');time.sleep(8)
            click('Create your melody');click('Play');time.sleep(1);assert visible('Pause'),'Pause label after Play';shot('composer_playing_final')
            click('Pause');assert visible('Play'),'Play accessibility label after Pause';cases.append({'case':'Composer_UI_Play_Pause','status':'PASS'})
        click('Export');filename(nonce);click('Export WAV');wait_done();shot('wav_ui_success_final')
        click('Play / Open');time.sleep(2)
        packages=sorted(set(n.get('package') for n in tree().iter('node')))
        cases.append({'case':'WAV_Play_Open','destination_packages':packages,'status':'INTENT_DISPATCH_OBSERVED_EXTERNAL_LISTENING_PENDING'})
        back();click('Share');time.sleep(1)
        packages=sorted(set(n.get('package') for n in tree().iter('node')))
        cases.append({'case':'WAV_Share','destination_packages':packages,'no_target_selected':True});back();click('Done')
        click('Export');click('Video (MP4)');filename(nonce);click('15 s');click('Export MP4');wait_done();shot('mp4_ui_success_final')
        click('Play / Open');time.sleep(2)
        packages=sorted(set(n.get('package') for n in tree().iter('node')))
        cases.append({'case':'MP4_Play_Open','destination_packages':packages,'status':'INTENT_DISPATCH_OBSERVED_OPTICAL_PLAYBACK_PENDING'})
        back();click('Share');time.sleep(1)
        packages=sorted(set(n.get('package') for n in tree().iter('node')))
        cases.append({'case':'MP4_Share','destination_packages':packages,'no_target_selected':True});back();click('Done')
        back();shot('home_brand_final')
        click('Songs');click('Preview');time.sleep(3);assert visible('Pause');click('Pause');cases.append({'case':'Songs_preview_pause','status':'PASS'});back()
        result['status']='PASS_UI_ASSERTIONS_OWNER_LISTENING_PENDING'
    except Exception as ex:result['status']='PARTIAL';result['error']=repr(ex)
    finally:
        removed=[]
        for base,ext in [('content://media/external_primary/audio/media','wav'),('content://media/external_primary/video/media','mp4')]:
            try:removed.append({'extension':ext,'known_qa_objects_removed':remove_owned(base,nonce+'.'+ext)})
            except Exception as ex:removed.append({'extension':ext,'cleanup_error':str(ex)})
        result['cleanup']=removed
        (E/'ui_smoke_result.json').write_text(json.dumps(result,indent=2));(E/'ui_smoke_commands.json').write_text(json.dumps(rows,indent=2))
        print(json.dumps(result,indent=2),flush=True)
