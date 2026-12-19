"""Restore the recorded owner display/accessibility configuration after QA."""
from capture_ui import u,shot,expect
from layout_qa import launch_home
import json,time

original=json.loads((u.OUT/'LAYOUT_ORIGINAL.json').read_text())
assert original['font']=='1.0' and original['rotation']=='free'
assert 'Override' not in original['size'] and 'Override' not in original['density']
u.adb('shell','wm','size','reset');u.adb('shell','wm','density','reset')
u.adb('shell','settings','put','system','font_scale',original['font'])
u.adb('shell','wm','user-rotation','free')
# BEFORE_UI_AUDIT.md records the initial owner value1 and temporary QA value0.
u.adb('shell','settings','put','secure','accessibility_sticky_keys','1')
time.sleep(1);launch_home();expect('Home');shot('owner_ready_home')
result={key:u.adb('shell','wm',key).decode().strip() for key in ['size','density','user-rotation']}
for scope,key in [('system','font_scale'),('secure','accessibility_sticky_keys'),('secure','enabled_accessibility_services'),('secure','accessibility_enabled')]:
    result[key]=u.adb('shell','settings','get',scope,key).decode().strip()
assert result['size']==original['size'].strip() and result['density']==original['density'].strip()
assert result['user-rotation']=='free' and result['font_scale']=='1.0' and result['accessibility_sticky_keys']=='1'
talk=json.loads((u.OUT/'TALKBACK_RESULTS.json').read_text())
assert all(result[key]==value for key,value in talk['original'].items())
from talkback_qa import notification_permission
result['talkBackNotificationPermission']=notification_permission()
assert talk['notificationPermissionRestored'] and result['talkBackNotificationPermission']==talk['originalNotificationPermission']
result.update(status='PASS_RESTORED_RECORDED_OWNER_SETTINGS',foreground='Home')
(u.OUT/'FINAL_DEVICE_RESTORE.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
