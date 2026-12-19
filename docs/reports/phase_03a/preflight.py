"""Read-only source inventory and private-data digests; never deliver a database."""
from pathlib import Path
import hashlib, json, os, sqlite3, subprocess, tempfile, sys

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).parent
ADB = Path(os.environ['LOCALAPPDATA']) / 'Android/Sdk/platform-tools/adb.exe'
PACKAGE = 'com.kineticmusic.pendulum.debug'
SERIAL = 'emulator-5554'
def digest(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1024*1024), b''): h.update(b)
    return h.hexdigest()
def inventory():
    rows=[]
    for base, dirs, names in os.walk(ROOT):
        dirs[:] = sorted(d for d in dirs if d not in {'.git','.gradle','.kotlin','.idea','build','__pycache__'})
        for name in sorted(names):
            p=Path(base)/name; rel=p.relative_to(ROOT).as_posix()
            if rel.startswith(('docs/reports/phase_03a/','handover/phase_03a/')): continue
            rows.append({'path':rel,'bytes':p.stat().st_size,'sha256':digest(p)})
    (OUT/'BASELINE_INVENTORY.json').write_text(json.dumps({'git':'NO_GIT_REPO','files':rows},indent=2),encoding='utf-8')
    print('Baseline:',len(rows),'files')
def owner(stage):
    def adb(*args, check=True):
        return subprocess.run([str(ADB),'-s',SERIAL,*args],capture_output=True,check=check)
    assert b'POCO_F5_PRO' in adb('emu','avd','name').stdout
    with tempfile.TemporaryDirectory(prefix='kinetic_03a_readonly_') as temp:
        folder=Path(temp)
        for name in ['creations.db','creations.db-wal']:
            r=adb('exec-out','run-as',PACKAGE,'cat','databases/'+name,check=False)
            if r.returncode==0: (folder/name).write_bytes(r.stdout)
            elif name=='creations.db': raise RuntimeError(r.stderr.decode())
        db=sqlite3.connect('file:'+str(folder/'creations.db')+'?mode=ro',uri=True)
        rows=db.execute('SELECT * FROM creations ORDER BY id').fetchall()
        result={'rowCount':len(rows),'rows':[{'id':row[0],'sha256':hashlib.sha256(json.dumps(row,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()} for row in rows],
                'userVersion':db.execute('PRAGMA user_version').fetchone()[0]}
        db.close()
    if stage!='before':
        before=json.loads((OUT/'evidence/OWNER_DATA_BEFORE.json').read_text())
        actual={r['id']:r['sha256'] for r in result['rows']}
        result['originalRowsUnchanged']=all(actual.get(r['id'])==r['sha256'] for r in before['rows'])
        assert result['originalRowsUnchanged'], 'Protected owner row changed/missing'
    (OUT/'evidence').mkdir(exist_ok=True)
    (OUT/f'evidence/OWNER_DATA_{stage.upper()}.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result))
if __name__=='__main__':
    if sys.argv[-1]=='baseline': inventory(); owner('before')
    else: owner(sys.argv[-1])
