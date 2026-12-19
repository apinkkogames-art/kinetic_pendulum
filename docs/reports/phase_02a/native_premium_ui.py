"""Owner-directed final UI: actual native Lottie motion, real export, layouts and share."""
from native_lifecycle import *
from PIL import Image,ImageChops

def home():
    # Begin a settled cold launch after instrumentation/package replacement;
    # old window snapshots can otherwise outlive the target process briefly.
    adb('shell','am','force-stop',PACKAGE);launch();time.sleep(1)
    click('Home');until_text('Create your melody')
def frame(name):
    (OUT/(name+'.png')).write_bytes(adb('exec-out','screencap','-p'))
def run():
    home();shot('premium_home_white_text');click('Templates');find_click('Magenta Current');click('Export')
    until_text('Export WAV')
    original_font=adb('shell','settings','get','system','font_scale').decode().strip()
    remote=adb('shell','pm','path',PACKAGE).decode().strip().split(':',1)[1]
    result={'readyMatrix':[],'successMatrix':[],'installedApkSha256':adb('shell','sha256sum',remote).decode().split()[0]}
    try:
        adb('shell','wm','size','1080x2400')
        for width,density in [(360,480),(393,440)]:
            adb('shell','wm','density',density)
            for font in ['1.0','1.3']:
                adb('shell','settings','put','system','font_scale',font);time.sleep(.7)
                until_text('Export WAV');shot(f'premium_ready_{width}_{font.replace(".","_")}')
                result['readyMatrix'].append({'widthDp':width,'fontScale':font,'primaryVisible':True})
        adb('shell','settings','put','system','font_scale','1.0')
        click('15 s')
        before={r['_id'] for r in media_rows()};click('Export WAV');time.sleep(1)
        frame('premium_loading_frame_a');time.sleep(1.3);frame('premium_loading_frame_b')
        for name in ['premium_loading_frame_a','premium_loading_frame_b']:
            check_image=Image.open(OUT/(name+'.png')).convert('RGB')
            area=check_image.crop((int(check_image.width*.12),int(check_image.height*.04),int(check_image.width*.75),int(check_image.height*.085)))
            light=sum(min(pixel)>150 for pixel in area.getdata())
            assert light>100,(name,'Static header disappeared',light)
        device_video='/sdcard/kinetic_02a_premium_lottie.mp4'
        process=subprocess.Popen([str(ADB),'-s',SERIAL,'shell','screenrecord','--bit-rate','2000000','--time-limit','8',device_video],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        process.communicate(timeout=25);assert process.returncode==0
        (OUT/'PREMIUM_NATIVE_LOTTIE_MOTION.mp4').write_bytes(adb('exec-out','cat',device_video))
        deadline=time.monotonic()+240
        while True:
            new=[r for r in media_rows() if r['_id'] not in before and r['is_pending']=='0']
            if new:break
            assert time.monotonic()<deadline;time.sleep(2)
        until_text('Your music is ready.');shot('premium_success_393')
        result['export']=capture_result(new[-1],'premium_magenta',15)
        prior=json.loads((OUT/'NATIVE_SAF_LAYOUT_RESULTS.json').read_text())['saf']
        assert result['export']['sha256']==prior['sha256']
        result['wavBytesUnchangedByUiRevision']=True
        for width,density in [(360,480),(393,440)]:
            adb('shell','wm','density',density)
            for font in ['1.0','1.3']:
                adb('shell','settings','put','system','font_scale',font);time.sleep(.7)
                until_text('Your music is ready.');shot(f'premium_success_{width}_{font.replace(".","_")}')
                # Result content must scroll to any lower action at large type.
                find_click('Share')
                until_text('Sharing 1 file');frame(f'premium_share_{width}_{font.replace(".","_")}');back()
                until_text('Your music is ready.')
                result['successMatrix'].append({'widthDp':width,'fontScale':font,'shareReachableAndChooserOpens':True})
        adb('shell','settings','put','system','font_scale','1.0')
        until_text('Play / Open');find_click('Play / Open');time.sleep(.7);shot('premium_external_player');back()
        until_text('Your music is ready.')
        click('Done');click('Export');click('120 s');click('Export WAV');time.sleep(.5)
        # Cancel using real native button; verify publication set stays unchanged.
        before_cancel={r['_id'] for r in media_rows()};click('Cancel');until_text('Export cancelled')
        shot('premium_cancelled');assert {r['_id'] for r in media_rows()}==before_cancel
        result['cancelStillCleansAfterMotionRevision']=True
    finally:
        adb('shell','settings','put','system','font_scale',original_font)
        adb('shell','wm','size','reset');adb('shell','wm','density','reset')
    a=Image.open(OUT/'premium_loading_frame_a.png');b=Image.open(OUT/'premium_loading_frame_b.png')
    # Crop only the hero region; avoid counting percentage/status text as motion.
    region=(0,int(a.height*.12),a.width,int(a.height*.42))
    diff=ImageChops.difference(a.crop(region).convert('RGB'),b.crop(region).convert('RGB'))
    changed=sum(any(v>12 for v in p) for p in diff.getdata());assert changed>1000
    def header_ink(im):
        crop=im.crop((int(im.width*.12),int(im.height*.04),int(im.width*.75),int(im.height*.085))).convert('RGB')
        return sum(min(pixel)>150 for pixel in crop.getdata())
    result['headerLightPixelsFrameA']=header_ink(a);result['headerLightPixelsFrameB']=header_ink(b)
    assert min(result['headerLightPixelsFrameA'],result['headerLightPixelsFrameB'])>100
    result['nativeHeroChangedPixels']=changed;result['displayRestored']=True
    result['preservation']=preserved()
    (OUT/'PREMIUM_UI_RESULTS.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
if __name__=='__main__':run()
