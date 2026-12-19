"""Read-only logical digest of pre-existing rows in isolated DEMO QA storage."""
from capture import adb, PACKAGE, E
from pathlib import Path
import sqlite3, tempfile, hashlib, json, sys

def snapshot():
    with tempfile.TemporaryDirectory(prefix='listing_readonly_') as t:
        db=Path(t)/'creations.db'
        for name in ['creations.db','creations.db-wal','creations.db-shm']:
            try: (Path(t)/name).write_bytes(adb('exec-out','run-as',PACKAGE,'cat','databases/'+name))
            except Exception:
                if name=='creations.db': raise
        c=sqlite3.connect(f'file:{db.as_posix()}?mode=ro',uri=True)
        tables={}
        for (name,) in c.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%'"):
            rows=c.execute('SELECT * FROM "'+name.replace('"','""')+'" ORDER BY 1').fetchall()
            cols=[x[1] for x in c.execute('PRAGMA table_info("'+name+'")')]
            tables[name]=dict(columns=cols,rows=[dict(identity=str(row[0]),sha256=hashlib.sha256(repr(row).encode()).hexdigest()) for row in rows])
        c.close()
        return tables
if __name__=='__main__':
    out=E/('qa_rows_'+sys.argv[1]+'.json')
    out.write_text(json.dumps(snapshot(),indent=2))
    print(out)
