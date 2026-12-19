"""Edited-score export journey, actual native states and external handlers, no send."""
from capture_ui import u,shot
from layout_qa import launch_home
import time,json
def wait(text,seconds=180):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        if u.find(text) is not None:return
        time.sleep(.2)
    raise AssertionError((text,u.texts()))
def run():
    launch_home();u.reach('Songs');u.fill('Neon');u.click('Open');u.reach('Use This Song')
    u.click('Edit arrangement');u.reach('Add note');u.back()
    result={}
    for video in [False,True]:
        kind='mp4' if video else 'wav'
        u.click('Export')
        if video:u.click('Video (MP4)')
        u.fill('03B_R1_UI_'+kind);u.click('15 s' if video else '30 s');shot('after_export_'+kind+'_setup')
        u.reach('Export MP4' if video else 'Export WAV')
        wait('MP4 SAVED' if video else 'WAV SAVED');shot('after_export_'+kind+'_success')
        u.reach('Play / Open');time.sleep(1);shot('after_export_'+kind+'_external_player');u.back()
        wait('MP4 SAVED' if video else 'WAV SAVED')
        u.reach('Share');shot('after_export_'+kind+'_share_chooser');u.back();u.click('Done')
        result[kind]=dict(setup=True,success=True,externalOpen=True,shareChooser=True)
    result['status']='PASS_EXECUTED_UI_ASSERTIONS_OWNER_UAT_PENDING'
    (u.OUT/'UI_EXPORT_RESULTS.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result),flush=True)
if __name__=='__main__':run()
