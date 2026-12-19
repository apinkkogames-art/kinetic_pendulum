"""Read-only baseline/after row digests. Private SQLite files are transient, never delivered."""
from pathlib import Path
import hashlib,json,subprocess,sqlite3,tempfile,sys
out=Path(__file__).parent/'evidence'
serial='emulator-5554'; package='com.kineticmusic.pendulum.debug'
def adb(*args):return subprocess.run(['adb','-s',serial,*args],capture_output=True,check=True).stdout
with tempfile.TemporaryDirectory(prefix='kinetic_02b_readonly_') as temp:
    folder=Path(temp)
    for name in ['creations.db','creations.db-wal']:
        data=adb('exec-out','run-as',package,'cat','databases/'+name)
        (folder/name).write_bytes(data)
    db=sqlite3.connect('file:'+str(folder/'creations.db')+'?mode=ro',uri=True)
    rows=db.execute('SELECT * FROM creations ORDER BY id').fetchall()
    result={'rowCount':len(rows),'rows':[{'id':row[0],'sha256':hashlib.sha256(json.dumps(row,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()} for row in rows],
            'userVersion':db.execute('PRAGMA user_version').fetchone()[0]}
    db.close()
stage=sys.argv[1]
if stage!='before':
    before=json.loads((out/'OWNER_DATA_BEFORE.json').read_text())
    result['unchanged']=result==before
    assert result['unchanged'], 'Owner row digest changed'
(out/f'OWNER_DATA_{stage.upper()}.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result))
