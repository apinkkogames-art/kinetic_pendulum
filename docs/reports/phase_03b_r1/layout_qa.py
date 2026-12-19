"""Native layout matrix with original display/font restoration in finally."""
from capture_ui import u,shot,expect
import json,time,re,hashlib
OUT=u.OUT
def top():
    areas=[u.bounds(n) for n in u.nodes().iter('node') if n.get('scrollable')=='true']
    if not areas:return
    x,y,r,b=max(areas,key=lambda a:a[3]-a[1])
    for _ in range(3):u.adb('shell','input','swipe',(x+r)//2,y+80,(x+r)//2,b-80,250)

def launch_home():
    u.adb('shell','am','force-stop',u.PKG);u.launch()
    if u.find('Home') is not None:u.click('Home')

def closed(label):
    end=time.monotonic()+15
    while time.monotonic()<end:
        if u.find(label) is None:
            time.sleep(.8);return
    raise AssertionError(('Dialog did not close',label))

def finish_case(prefix):
    launch_home();expect('Home');u.reach('Settings');shot(prefix+'_settings')
    u.reach('App language');shot(prefix+'_language_sheet');u.back();time.sleep(.8);u.click('Back');expect('Home')
    u.click('My creations');shot(prefix+'_creations');u.click('Templates');shot(prefix+'_templates')

def run():
    original=dict(size=u.adb('shell','wm','size').decode(),density=u.adb('shell','wm','density').decode(),font=u.adb('shell','settings','get','system','font_scale').decode().strip(),rotation=u.adb('shell','wm','user-rotation').decode().strip())
    (OUT/'LAYOUT_ORIGINAL.json').write_text(json.dumps(original,indent=2))
    apk=OUT.parents[3]/'app/build/outputs/apk/debug/app-debug.apk'
    apk_sha=hashlib.sha256(apk.read_bytes()).hexdigest()
    prior=OUT/'LAYOUT_RESULTS.json'
    results=[x for x in json.loads(prior.read_text()) if x.get('status')=='EXECUTED' and x.get('apkSha256')==apk_sha] if prior.exists() else []
    try:
        for width,size in [(360,'1080x2400'),(393,'1179x2556')]:
            u.adb('shell','wm','size',size);u.adb('shell','wm','density',480)
            for font in ['1.0','1.3']:
                if any(x.get('widthDp')==width and x.get('fontScale')==font for x in results):continue
                u.adb('shell','settings','put','system','font_scale',font);time.sleep(.4)
                prefix=f'qa_{width}_{font.replace(".","")}'
                launch_home();shot(prefix+'_home');u.reach('Songs');shot(prefix+'_songs')
                u.fill('Neon');u.click('Open');shot(prefix+'_detail');u.reach('Use This Song');shot(prefix+'_composer')
                u.click('Export');shot(prefix+'_wav_setup');u.click('Video (MP4)');shot(prefix+'_mp4_setup');u.back()
                u.click('Save');shot(prefix+'_save_dialog')
                field=next(n for n in u.nodes().iter('node') if n.get('class')=='android.widget.EditText')
                u.tap(field);shot(prefix+'_name_keyboard');u.back();u.click('Cancel')
                u.click('Edit arrangement');expect('MY VERSION · SCORE STUDIO');shot(prefix+'_editor');u.reach('Add note');shot(prefix+'_note_added')
                assert u.find('Undo').get('enabled')=='true'
                u.click('Undo');u.click('Redo');u.reach('Duration · beats +');shot(prefix+'_duration_edited')
                top();u.reach('Phrase');u.reach('Copy bar');u.reach('Paste here');shot(prefix+'_phrase_collision')
                u.reach('Replace range');shot(prefix+'_replace_dialog');u.click('Cancel')
                u.back();u.click('Expand canvas');shot(prefix+'_player');u.click('Show controls')
                u.click('Save');expect('Cancel');u.fill('03B_R1_layout_draft');shot(prefix+'_name_ime_closed');u.click('Cancel');closed('Cancel')
                u.click('Back');expect('Discard');u.click('Discard');closed('Discard');finish_case(prefix)
                results.append(dict(widthDp=width,fontScale=font,status='EXECUTED',noteUndoRedoDurationAndPhraseValidation=True,apkSha256=apk_sha))
                (OUT/'LAYOUT_RESULTS.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
                print(json.dumps(results[-1]),flush=True)
        # Landscape uses the actual emulator rotation; no persistent orientation setting change.
        u.adb('shell','wm','user-rotation','lock','1');time.sleep(1);launch_home();shot('qa_landscape_home')
        u.adb('shell','wm','user-rotation','free');time.sleep(1)
    except BaseException as e:
        results.append(dict(status='FAIL',error=repr(e)));shot('qa_failure');raise
    finally:
        rotation=original['rotation'].split();u.adb('shell','wm','user-rotation',*rotation)
        for setting in ['size','density']:
            value=re.search(r'Override '+setting+r':\s*(\S+)',original[setting],re.I)
            u.adb('shell','wm',setting,value.group(1) if value else 'reset')
        u.adb('shell','settings','put','system','font_scale',original['font'])
        (OUT/'LAYOUT_RESULTS.json').write_text(json.dumps(results,indent=2),encoding='utf-8')

if __name__=='__main__':run()
