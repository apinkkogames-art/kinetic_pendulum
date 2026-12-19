"""Repeat actual final-APK UI screenshots and a full 15s unsaved-edit export after header correction."""
from native_ui_qa import *
import hashlib
def raw(name):
    (OUT/(name+'.png')).write_bytes(adb('exec-out','screencap','-p'))
def pending():
    tree=ET.fromstring(adb('exec-out','run-as',PKG,'cat','shared_prefs/mp4_export_pending_v1.xml'))
    return [n.text for n in tree.findall("./set[@name='uris']/string")]
def run_final():
    original={'size':adb('shell','wm','size').decode(),'density':adb('shell','wm','density').decode(),
      'font':adb('shell','settings','get','system','font_scale').decode().strip(),
      'accel':adb('shell','settings','get','system','accelerometer_rotation').decode().strip(),
      'rotation':adb('shell','settings','get','system','user_rotation').decode().strip()}
    result={'matrix':[]}
    apk_path=adb('shell','pm','path',PKG).decode().strip().split(':',1)[1]
    result['installedApkSha256']=adb('shell','sha256sum',apk_path).decode().split()[0]
    def matrix(state):
        for width,size in [(360,'1080x2400'),(393,'1179x2556')]:
            adb('shell','wm','size',size);adb('shell','wm','density','480')
            for font in ['1.0','1.3']:
                adb('shell','settings','put','system','font_scale',font);time.sleep(.8)
                raw(f'final_{state}_{width}_{font.replace(".","_")}')
                result['matrix'].append({'state':state,'widthDp':width,'fontScale':font})
    try:
        adb('shell','am','force-stop',PKG);launch();click('Home');click('Templates');reach('Magenta Current')
        n=next(n for n in nodes().iter('node') if n.get('content-desc')=='BPM')
        x,y,r,b=bounds(n);adb('shell','input','tap',x+int((r-x)*.62),(y+b)//2);time.sleep(.4)
        result['composerTexts']=texts();click('Export');click('Video (MP4)');wait('Export MP4')
        fill('02B_UI_FINAL_Long_filename_123456789012345678901234567890')
        matrix('setup');adb('shell','settings','put','system','font_scale','1.0');time.sleep(.5)
        click('15 s');click('Export MP4');raw('final_rendering_393');wait('MP4 SAVED')
        result['publishedRows']=[line for line in video_rows() if '02B_UI_FINAL_' in line]
        assert result['publishedRows'];matrix('success')
        adb('shell','settings','put','system','font_scale','1.0');time.sleep(.6)
        reach('Share');time.sleep(.5);shot('final_share_chooser');back();wait('MP4 SAVED')
        reach('Play / Open');time.sleep(.8);shot('final_external_video_player');back();wait('MP4 SAVED');click('Done')
        click('Export');click('Video (MP4)');fill('02B_UI_FINAL_rotation');click('120 s');click('Export MP4')
        before=pending();assert len(before)==1
        adb('shell','settings','put','system','accelerometer_rotation','0');adb('shell','settings','put','system','user_rotation','1');time.sleep(1)
        raw('final_rotation_landscape');assert pending()==before
        adb('shell','settings','put','system','user_rotation','0');time.sleep(1)
        result['rotationSamePendingJob']=True;matrix('progress')
        click('Cancel');wait('Export cancelled');raw('final_cancelled');click('Try again');wait('Export MP4')
        result['cancelRetry']=True;result['status']='PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING'
    finally:
        for key in ['accel','rotation']:
            adb('shell','settings','put','system','accelerometer_rotation' if key=='accel' else 'user_rotation',original[key])
        adb('shell','settings','put','system','font_scale',original['font'])
        for key in ['size','density']:
            match=re.search(r'Override '+key+r':\s*(\S+)',original[key],re.I)
            adb('shell','wm',key,match.group(1) if match else 'reset')
        result['displayRestored']=True;(OUT/'FINAL_UI_RESULTS.json').write_text(json.dumps(result,indent=2))
def finish_lifecycle():
    from PIL import Image
    result=json.loads((OUT/'FINAL_UI_RESULTS.json').read_text())
    accel=adb('shell','settings','get','system','accelerometer_rotation').decode().strip()
    rotation=adb('shell','settings','get','system','user_rotation').decode().strip()
    try:
        before=pending();assert len(before)==1
        adb('shell','settings','put','system','accelerometer_rotation','0')
        adb('shell','settings','put','system','user_rotation','1');time.sleep(1)
        raw('final_rotation_landscape');assert pending()==before
        with Image.open(OUT/'final_rotation_landscape.png') as im:assert im.width>im.height
        result['rotationSamePendingJob']=before
        adb('shell','settings','put','system','user_rotation','0');time.sleep(.7)
        for width,size in [(360,'1080x2400'),(393,'1179x2556')]:
            adb('shell','wm','size',size);adb('shell','wm','density','480')
            for font in ['1.0','1.3']:
                adb('shell','settings','put','system','font_scale',font);time.sleep(.8)
                raw(f'final_progress_{width}_{font.replace(".","_")}')
                result['matrix'].append({'state':'progress','widthDp':width,'fontScale':font})
        click('Cancel');wait('Export cancelled');raw('final_cancelled');click('Try again');wait('Export MP4')
        result['cancelRetry']=True;result['status']='PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING'
    finally:
        adb('shell','settings','put','system','accelerometer_rotation',accel)
        adb('shell','settings','put','system','user_rotation',rotation)
        adb('shell','settings','put','system','font_scale','1.0')
        adb('shell','wm','size','reset');adb('shell','wm','density','reset')
        result['displayRestored']=True;(OUT/'FINAL_UI_RESULTS.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':
    import sys
    if '--finish-lifecycle' in sys.argv:finish_lifecycle()
    else:run_final()
