from pathlib import Path
import sys, json, subprocess, hashlib, xml.etree.ElementTree as ET
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'arkhdev_r5'))
from preflight import inventory
R=Path(__file__).resolve().parents[2]
E=R/'handover/arkhdev_r6_fast_ads/evidence_optional'
E.mkdir(parents=True,exist_ok=True)
for label,root in [('active',R),('protected',Path(r'D:\PROJECT\KINETIC_PENDULUM'))]:
    target=E/(label+'_before.json')
    assert not target.exists(), 'Never overwrite initial baseline'
    target.write_text(json.dumps(inventory(root),indent=2),encoding='utf-8')
    print(label, 'baseline captured')
A=['adb','-s','df286ab3']
def adb(*args):
    p=subprocess.run(A+list(args),capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=40)
    assert p.returncode==0
    return p.stdout
prefs=ET.fromstring(adb('shell','run-as','com.arkhdev.kineticpendulum','cat','shared_prefs/ads_08b_safety.xml'))
values={n.get('name'):n.get('value',n.text) for n in prefs}
h=json.loads(values['history'])
# No consumed output IDs, consent strings or private media in the journal summary.
row={k:v for k,v in h.items() if k!='consumed'}
row['consumed_count']=len(h.get('consumed',[]))
row.update({k:values[k] for k in ['boot','elapsed','checkpoint','entries','seen']})
row['current_boot']=adb('shell','settings','get','global','boot_count').strip()
row['uptime_seconds']=adb('shell','cat','/proc/uptime').split()[0]
row['device_epoch_seconds']=adb('shell','date','+%s').strip()
(E/'journal_before_summary.json').write_text(json.dumps(row,indent=2),encoding='utf-8')
for name,args in [('package_before',['shell','dumpsys','package','com.arkhdev.kineticpendulum']),('device_model',['shell','getprop','ro.product.model']),('device_api',['shell','getprop','ro.build.version.sdk'])]:
    (E/(name+'.txt')).write_text(adb(*args),encoding='utf-8')
print('Preflight complete; journal read only; no history reset.')
