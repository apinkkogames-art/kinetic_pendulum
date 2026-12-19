from pathlib import Path
import os, json, hashlib, datetime
R=Path(__file__).resolve().parents[2]
E=R/'handover/arkhdev_r5/evidence_optional'
E.mkdir(parents=True,exist_ok=True)
SKIP={'.gradle','.kotlin','.idea','build','__pycache__','.git','.local','handover'}
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def inventory(root):
    out={}
    for base,dirs,files in os.walk(root):
        dirs[:]=[d for d in dirs if d not in SKIP]
        for n in files:
            p=Path(base)/n
            out[p.relative_to(root).as_posix()]={'bytes':p.stat().st_size,'sha256':sha(p)}
    return out
if __name__=='__main__':
    for name,root in [('active',R),('protected',Path(r'D:\PROJECT\KINETIC_PENDULUM'))]:
        target=E/(name+'_before.json')
        assert not target.exists(), 'Do not overwrite initial snapshot'
        data=inventory(root)
        target.write_text(json.dumps(data,indent=2),encoding='utf-8')
        print(name,len(data),sha(target))
    print('NO_GIT_REPO; no initialize/commit/push/reset/clean. No devices attached at preflight.')
