"""Owner-authorized temporary radio-off QA; original Wi-Fi/mobile-data state restored in finally."""
from pathlib import Path
import json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[2]
E=ROOT/'handover/phase_08b_r2/evidence_optional'
devices=subprocess.check_output(['adb','devices','-l'],text=True)
serial=next(l.split()[0] for l in devices.splitlines() if 'model:24069PC21G' in l)
adb=['adb','-s',serial]
def shell(*args):return subprocess.check_output(adb+['shell',*args],text=True).strip()
state={'wifi':shell('settings','get','global','wifi_on'),'data':shell('settings','get','global','mobile_data')}
assert state['wifi'] in ['0','1'] and state['data'] in ['0','1']
try:
    shell('svc','wifi','disable');shell('svc','data','disable');time.sleep(3)
    state['disabled_observed']={'wifi':shell('settings','get','global','wifi_on'),'data':shell('settings','get','global','mobile_data')}
    subprocess.run([sys.executable,str(ROOT/'scripts/phase_08b_r2/device_case.py'),'UMP-R2-E07-OFFLINE','ump','inspect'],check=True)
finally:
    shell('svc','wifi','enable' if state['wifi']=='1' else 'disable')
    shell('svc','data','enable' if state['data']=='1' else 'disable')
    time.sleep(3)
    state['restored_observed']={'wifi':shell('settings','get','global','wifi_on'),'data':shell('settings','get','global','mobile_data')}
    state['restored_exactly']=state['restored_observed']=={'wifi':state['wifi'],'data':state['data']}
    (E/'network_restoration.json').write_text(json.dumps(state,indent=2))
    print('Original radio states restored:',state['restored_exactly'])
