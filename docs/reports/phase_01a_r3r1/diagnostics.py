"""Read-only diagnostics for the explicitly selected POCO. Private rows remain in TEMP."""
from pathlib import Path
import subprocess, json, hashlib, sqlite3, tempfile, zipfile, io, os
OUT=Path(__file__).parent; E=OUT/'evidence';E.mkdir(exist_ok=True)
SERIAL='emulator-5556'; PACKAGE='com.kineticmusic.pendulum.debug'
def adb(*a): return subprocess.check_output(['adb','-s',SERIAL,*a],stderr=subprocess.STDOUT)
def rows():
    tmp=Path(tempfile.mkdtemp(prefix='kinetic-r3r1-private-'))
    for name in ['creations.db','creations.db-wal','creations.db-shm']:
        p=subprocess.run(['adb','-s',SERIAL,'exec-out','run-as',PACKAGE,'cat','databases/'+name],capture_output=True)
        if p.returncode==0: (tmp/name).write_bytes(p.stdout)
    if not (tmp/'creations.db').exists(): return []
    with sqlite3.connect(tmp/'creations.db') as conn:
        return conn.execute('select * from creations order by id').fetchall()
def digests(rs):
    return [{'idSha256':hashlib.sha256(r[0].encode()).hexdigest(),
        'rowSha256':hashlib.sha256(json.dumps(r,ensure_ascii=True).encode()).hexdigest()} for r in rs]
if __name__=='__main__':
    assert b'POCO_F5_PRO' in adb('emu','avd','name')
    for name,cmd in {'baseline_audio':['shell','dumpsys','audio'],
        'baseline_audio_flinger':['shell','dumpsys','media.audio_flinger'],
        'baseline_package':['shell','dumpsys','package',PACKAGE],
        'poco_properties':['shell','getprop']}.items():
        (E/(name+'.txt')).write_bytes(adb(*cmd))
    (E/'BASELINE_ROW_DIGESTS.json').write_text(json.dumps(digests(rows()),indent=2))
    apks=Path('C:/Users/apinkkoo/Downloads/Kinetic-Melody-Pendulum_1.0.9_apkcube.apks')
    inventory=[]
    if apks.exists():
        with zipfile.ZipFile(apks) as bundle:
            for entry in bundle.namelist():
                if entry.endswith('.apk'):
                    with zipfile.ZipFile(io.BytesIO(bundle.read(entry))) as apk:
                        sounds=[x for x in apk.infolist() if x.filename.endswith('.ogg')]
                        inventory.append({'apk':entry,'oggCount':len(sounds),'directories':sorted(set(str(Path(x.filename).parent) for x in sounds))})
    (E/'COMPETITOR_METADATA_ONLY.json').write_text(json.dumps(inventory,indent=2))
    print(json.dumps({'avd':'POCO_F5_PRO','serial':SERIAL,'preservedRows':len(rows()),'competitorMetadata':inventory}))
