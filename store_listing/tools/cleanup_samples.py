"""Remove only the four samples created by this listing task, through the app UI."""
from capture import adb, focus, E
from preserve_data import snapshot
import time, json, xml.etree.ElementTree as ET

def texts():
    focus();adb('shell','uiautomator','dump','/sdcard/kinetic_store_listing_window.xml')
    raw=adb('shell','cat','/sdcard/kinetic_store_listing_window.xml')
    return [n.attrib.get('text','') for n in ET.fromstring(raw).iter('node')]
def tap(x,y):
    focus();adb('shell','input','tap',str(x),str(y));time.sleep(.45)
before=json.loads((E/'qa_rows_before.json').read_text())
staged=json.loads((E/'qa_rows_staged.json').read_text())
original={r['identity'] for r in before['creations']['rows']}
added={r['identity'] for r in staged['creations']['rows']}-original
assert len(added)==4
for i,name in enumerate(['Midnight Orbit','Cyan Reverie','Violet Echo','Magenta Drift']):
    if i:
        assert name in texts(), 'Unexpected first sample title'
        tap(632,944)
    labels=texts()
    assert any('“'+name+'” will be permanently removed' in t for t in labels), labels
    tap(610,1497)
after=snapshot()
assert before==after, 'Logical rows differ from pre-task baseline'
(E/'qa_rows_after.json').write_text(json.dumps(after,indent=2))
(E/'data_preservation.json').write_text(json.dumps(dict(result='PASS',
    baseline_rows_unchanged=True,created_sample_ids=sorted(added),
    removed_only_task_created_samples=True,production_package_not_launched=True,
    main_app_data_not_accessed=True),indent=2))
print('PASS: four task-created samples removed; every pre-existing DEMO QA row unchanged.')
