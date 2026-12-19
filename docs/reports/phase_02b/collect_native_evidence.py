from pathlib import Path
import subprocess,json,hashlib
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).parent/'evidence'
DEST=ROOT/'handover/phase_02b/evidence';DEST.mkdir(parents=True,exist_ok=True)
def read(name):
    assert '/' not in name and '\\' not in name and '..' not in name
    return subprocess.check_output(['adb','-s','emulator-5554','exec-out','run-as','com.kineticmusic.pendulum.debug','cat','files/02b_qa/'+name])
report=json.loads(read('MP4_VALIDATION.json'))
assert report['status']=='PASS_EXECUTED_ASSERTIONS_OWNER_UAT_PENDING',report.get('error')
(OUT/'MP4_VALIDATION.json').write_text(json.dumps(report,indent=2),encoding='utf8')
frames=OUT/'frames';frames.mkdir(exist_ok=True);index=[]
for result in report['renders']:
    label=result['label']
    for f in result['frames']:
        data=read(f['file']);assert hashlib.sha256(data).hexdigest()==f['sha256']
        (frames/f['file']).write_bytes(data)
    if label.startswith('production_') and result['selectedSeconds']<=30:
        data=read(label+'.mp4');assert len(data)==result['bytes'] and hashlib.sha256(data).hexdigest()==result['sha256']
        p=DEST/(label+'.mp4');p.write_bytes(data)
        index.append({'path':p.relative_to(ROOT).as_posix(),'bytes':len(data),'sha256':result['sha256']})
    elif label=='development_3s':
        data=read(label+'.mp4');assert hashlib.sha256(data).hexdigest()==result['sha256'];(OUT/(label+'.mp4')).write_bytes(data)
(OUT/'EXTERNAL_EVIDENCE_INDEX.json').write_text(json.dumps(index,indent=2))
print('Collected',len(report['renders']),'measured renders;',len(index),'separate full MP4s')
