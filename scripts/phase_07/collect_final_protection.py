"""Final read-only protection evidence. Private databases never enter handover/DELTA."""
from pathlib import Path
import subprocess,json,hashlib,sqlite3
R=Path.cwd();P=R/'.local/phase_07_private';E=R/'handover/phase_07/evidence_optional';E.mkdir(parents=True,exist_ok=True)
def adb(*a):return subprocess.check_output(['adb','-s','df286ab3',*a],stderr=subprocess.STDOUT)
sha=lambda b:hashlib.sha256(b).hexdigest()
def filehash(p):
 d=hashlib.sha256()
 with p.open('rb') as f:
  while b:=f.read(1024*1024):d.update(b)
 return d.hexdigest()
after=P/'after';after.mkdir(exist_ok=True)
for n in ['creations.db','creations.db-wal','creations.db-shm']:
 try:(after/n).write_bytes(adb('exec-out','run-as','com.kineticmusic.pendulum.debug','cat','databases/'+n))
 except subprocess.CalledProcessError:pass
def rows(folder):
 c=sqlite3.connect(folder/'creations.db');data=c.execute('SELECT id,title,schemaVersion,createdAt,updatedAt,compositionJson FROM creations ORDER BY id').fetchall();c.close();return data
before_rows=rows(P);after_rows=rows(after)
old={r[0]:r for r in before_rows};now={r[0]:r for r in after_rows}
assert all(now.get(k)==r for k,r in old.items())
raw=adb('shell','content','query','--uri','content://media/external/video/media','--projection','_id:relative_path:_display_name:duration')
selected='\n'.join(line.split(' ',2)[2] for line in raw.decode().splitlines() if 'relative_path=Movies/Kinetic Music/Hand Music/,' in line)
media_before=(P/'hand_media_before.txt').read_text(encoding='utf-8')
assert set(selected.splitlines())==set(media_before.splitlines())
baseline=json.loads((P/'baseline.json').read_text(encoding='utf-8'));changed=[];protected=[]
for name,expected in baseline.items():
 p=R/name;assert p.is_file(),f'Unapproved baseline removal {name}'
 actual=filehash(p)
 if actual==expected:protected.append(name)
 else:changed.append(name)
allowed={'app/build.gradle.kts','app/src/main/java/com/kineticmusic/pendulum/audio/AudioEngine.kt',
 'app/src/main/java/com/kineticmusic/pendulum/ui/PendulumApp.kt','app/src/main/java/com/kineticmusic/pendulum/ui/HandMusicScreen.kt'}
assert set(changed)<=allowed,changed
assert 'AGENTS.md' in protected
data={'ownerRowsBefore':len(before_rows),'ownerRowsAfter':len(after_rows),'allPriorRowsByteExact':True,'allPhysicalRowsExact':before_rows==after_rows,
 'priorFullRowsSha256':sha(json.dumps(before_rows,ensure_ascii=False,separators=(',',':')).encode()),
 'afterFullRowsSha256':sha(json.dumps(after_rows,ensure_ascii=False,separators=(',',':')).encode()),
 'priorRowHashes':[sha(json.dumps(r,ensure_ascii=False,separators=(',',':')).encode()) for r in before_rows],
 'handPathRecordingCount':len(selected.splitlines()),'handPathUriRowsExact':True,'handPathManifestSha256':sha(selected.encode()),
 'historicalThreeCreations':'NOT_PRESENT_ON_PHYSICAL_BASELINE_NO_EMULATOR_DATA_MUTATED',
 'baselineFiles':len(baseline),'unchangedBaselineFiles':len(protected),'intentionalModifiedBaselinePaths':changed,
 'rootAgentsExact':True,'unchangedPaths':protected,'physicalPageSize':adb('shell','getconf','PAGESIZE').decode().strip(),
 'privateDatabasesExcluded':True,'git':'NO_GIT_REPO','destructiveOperations':'NONE; only known QA-created public recording URIs removed by tests'}
(E/'DATA_PROTECTION.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in data.items() if k not in ['unchangedPaths','priorRowHashes']}))
