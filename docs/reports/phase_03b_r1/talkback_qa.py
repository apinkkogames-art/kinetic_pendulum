"""Service binding, labels and injected native actions; manual TalkBack gestures pending."""
from capture_ui import u
from layout_qa import launch_home
import time,json,re

def notification_permission():
    raw=u.adb('shell','dumpsys','package','com.google.android.marvin.talkback').decode(errors='replace')
    return next(line.strip() for line in raw.splitlines() if 'android.permission.POST_NOTIFICATIONS: granted=' in line)
def setting(key):return u.adb('shell','settings','get','secure',key).decode().strip()
def activate(n):
    x,y,r,b=u.bounds(n)
    # Injected adb taps can bypass touch exploration; repeated taps can dismiss
    # a newly opened modal. Do not represent these as TalkBack gesture validation.
    u.adb('shell','input','tap',(x+r)//2,(y+b)//2)
    time.sleep(1)
def run():
    original={key:setting(key) for key in ['enabled_accessibility_services','accessibility_enabled']}
    permission_before=notification_permission();temporary_fixed=False
    result=dict(original=original,originalNotificationPermission=permission_before,
        scope='TalkBack service binding, principal labels and native input actions while enabled',
        inputMethod='Single adb-injected tap; not a TalkBack explore-by-touch/double-tap certification',
        manualSpeechAndGestureUat='NOT_RUN_OWNER_PENDING')
    try:
        # Its system permission prompt occluded the prior attempt. Do not grant
        # notifications: temporarily suppress that prompt, then restore its flags.
        if 'granted=false' in permission_before and 'USER_FIXED' not in permission_before:
            u.adb('shell','pm','set-permission-flags','com.google.android.marvin.talkback','android.permission.POST_NOTIFICATIONS','user-fixed')
            temporary_fixed=True
        result['notificationPromptSuppressedForQa']=temporary_fixed
        launch_home();u.reach('Songs');u.fill('Neon');u.click('Open');u.reach('Use This Song');u.click('Edit arrangement')
        targets={label:u.find(label) for label in ['Save','Undo','Redo','Audition','Back']}
        assert all(n is not None for n in targets.values())
        result['principalActionsNamed']=list(targets)
        service='com.google.android.marvin.talkback/com.google.android.marvin.talkback.TalkBackService'
        prior=original['enabled_accessibility_services']
        services=[] if prior in ['null',''] else prior.split(':')
        if service not in services:services.append(service)
        u.adb('shell','settings','put','secure','enabled_accessibility_services',':'.join(services))
        u.adb('shell','settings','put','secure','accessibility_enabled','1');time.sleep(3)
        dump=u.adb('shell','dumpsys','accessibility').decode(errors='replace')
        result['talkBackServicePresent']='TalkBackService' in dump
        assert result['talkBackServicePresent']
        (u.OUT/'talkback_editor.png').write_bytes(u.adb('exec-out','screencap','-p'))
        activate(targets['Audition']);result['auditionActivated']=u.find('Pause') is not None
        if result['auditionActivated']:
            activate(targets['Audition']);result['pauseActivated']=u.find('Audition') is not None
        activate(targets['Save']);result['saveDialogOpened']=u.find('Cancel') is not None
        (u.OUT/'talkback_save_dialog.png').write_bytes(u.adb('exec-out','screencap','-p'))
        u.back()
        result['status']='PASS_SERVICE_BOUND_LABELS_AND_NATIVE_ACTIONS_GESTURES_PENDING' if result.get('auditionActivated') and result.get('pauseActivated') and result.get('saveDialogOpened') else 'PARTIAL'
    except BaseException as e: result.update(status='PARTIAL',error=repr(e))
    finally:
        for key,value in original.items():
            if value=='null':u.adb('shell','settings','delete','secure',key)
            else:u.adb('shell','settings','put','secure',key,value)
        result['settingsRestored']=all(setting(k)==v for k,v in original.items())
        if temporary_fixed:
            u.adb('shell','pm','clear-permission-flags','com.google.android.marvin.talkback','android.permission.POST_NOTIFICATIONS','user-fixed')
        result['finalNotificationPermission']=notification_permission()
        result['notificationPermissionRestored']=result['finalNotificationPermission']==permission_before
        if not result['settingsRestored'] or not result['notificationPermissionRestored']:result['status']='PARTIAL'
        (u.OUT/'TALKBACK_RESULTS.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result),flush=True)
if __name__=='__main__':run()
