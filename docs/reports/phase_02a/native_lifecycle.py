"""Foreground, rotation, SAF and cancellation checks via native UI; no system volume edits."""
from native_exports import *

def pending():
    raw=adb('shell','run-as',PACKAGE,'cat','shared_prefs/wav_export_pending_v1.xml')
    root=ET.fromstring(raw)
    return [n.text for n in root.findall("./set[@name='uris']/string")]
def until_text(text,seconds=90):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        if find(text) is not None:return
        time.sleep(.3)
    raise AssertionError(('Timed out',text,texts()))
def begin(label,seconds=120):
    before={r['_id'] for r in media_rows()}
    click('Export');fill(label);click(str(seconds)+' s');click('Export WAV')
    (OUT/(label+'_render.png')).write_bytes(adb('exec-out','screencap','-p'))
    end=time.monotonic()+10
    while not pending() and time.monotonic()<end:time.sleep(.1)
    uris=pending();assert len(uris)==1
    return before,uris[0]
def assert_cancelled(before,uri,label):
    until_text('Export cancelled');shot(label+'_cancelled')
    assert not pending(),'Pending journal must clear only after delete'
    assert {r['_id'] for r in media_rows()}==before,'No broken published WAV'
    (OUT/(label+'_deleted_uri.txt')).write_bytes(adb('shell','content','query','--uri',uri))
    click('Try again');back()
def run():
    result={};launch()
    if find('Your music is ready.') is not None:click('Done')
    # The previous workflow leaves Glass Garden open. No Save action is invoked.
    before,uri=begin('02A_QA_cancel')
    click('Cancel');assert_cancelled(before,uri,'native_cancel')
    result['uiCancelCleanedPendingAndPublishedSetUnchanged']=True
    # Retry succeeds through the same primary UI route.
    result['retry']=export_current('retry_after_cancel',15);click('Done')
    before,uri=begin('02A_QA_background')
    # Let the Home transition reach actual Activity.onStop; a subsecond Home/return
    # can abort that transition without ever stopping the Activity.
    adb('shell','input','keyevent',3);time.sleep(3);launch()
    assert_cancelled(before,uri,'native_background');result['backgroundCancelledTransparently']=True
    before,uri=begin('02A_QA_rotate')
    rotation=adb('shell','settings','get','system','user_rotation').decode().strip()
    sensor=adb('shell','settings','get','system','accelerometer_rotation').decode().strip()
    try:
        adb('shell','settings','put','system','accelerometer_rotation',0)
        adb('shell','settings','put','system','user_rotation',1);time.sleep(1)
        (OUT/'native_rotation_landscape.png').write_bytes(adb('exec-out','screencap','-p'))
        assert pending()==[uri], 'Rotation must not duplicate/cancel/restart the export'
        result['rotationKeepsSameSinglePendingUri']=True
    finally:
        for key,value in [('user_rotation',rotation),('accelerometer_rotation',sensor)]:
            if value=='null':adb('shell','settings','delete','system',key)
            else:adb('shell','settings','put','system',key,value)
        time.sleep(.6)
    click('Cancel');assert_cancelled(before,uri,'native_rotation')
    result['rotationThenCancelCleaned']=True
    # Process death: cooperative finally cannot execute; initialization must recover
    # only the URI this run just created. No owner creation/export is targeted.
    before,uri=begin('02A_QA_process_death')
    adb('shell','am','force-stop',PACKAGE);launch()
    until_text('Export cancelled');shot('native_process_death_recovery')
    assert not pending() and {r['_id'] for r in media_rows()}==before
    result['processDeathPendingRecovery']=True
    click('Done')
    (OUT/'NATIVE_LIFECYCLE_RESULTS.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result),flush=True)
if __name__=='__main__':run()
