"""Read-only baseline; private bytes stay in .local, never in DELTA."""
from pathlib import Path
import hashlib, json, subprocess, shutil, sqlite3
R=Path.cwd(); P=R/'.local/phase_07_private'; P.mkdir(parents=True,exist_ok=True)
def adb(*a): return subprocess.check_output(['adb','-s','df286ab3',*a])
def sha(b): return hashlib.sha256(b).hexdigest()
paths=subprocess.check_output(['rg','--files','--hidden','-g','!**/build/**','-g','!.gradle/**','-g','!.kotlin/**','-g','!.local/**','-g','!handover/**','-g','!**/evidence/**','-g','!**/evidence_optional/**']).decode().splitlines()
assert not (P/'baseline.json').exists(), 'Never overwrite baseline'
rows={p.replace('\\','/'):sha((R/p).read_bytes()) for p in paths}
(P/'baseline.json').write_text(json.dumps(rows,indent=2))
for p in paths:
 if p.startswith(('app','music')) or p=='AGENTS.md':
  d=P/'source'/p; d.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(R/p,d)
shutil.copyfile(r'C:\Users\apinkkoo\Downloads\CODEX_PHASE_07_FACE_MUSIC_EXPRESSION_DJ_10_PRESETS_FINAL.md',P/'INVOKED_PROMPT.md')
apk=adb('shell','pm','path','com.kineticmusic.pendulum.debug').decode().strip().removeprefix('package:')
subprocess.run(['adb','-s','df286ab3','pull',apk,str(P/'baseline.apk')],check=True,capture_output=True)
for n in ['creations.db','creations.db-wal','creations.db-shm']:
 try: (P/n).write_bytes(adb('exec-out','run-as','com.kineticmusic.pendulum.debug','cat','databases/'+n))
 except subprocess.CalledProcessError: pass
def rowproof(folder):
 c=sqlite3.connect(folder/'creations.db'); rows=c.execute('SELECT id,title,schemaVersion,createdAt,updatedAt,compositionJson FROM creations ORDER BY id').fetchall(); c.close()
 return {'count':len(rows),'fullRowsSha256':sha(json.dumps(rows,ensure_ascii=False,separators=(',',':')).encode()),'rowHashes':[sha(json.dumps(r,ensure_ascii=False,separators=(',',':')).encode()) for r in rows]}
proof=rowproof(P)
media=adb('shell','content','query','--uri','content://media/external/video/media','--projection','_id:relative_path:display_name:duration','--where',"\"relative_path='Movies/Kinetic Music/Hand Music/'\"")
(P/'hand_media_before.txt').write_bytes(media)
proof['handMediaManifestSha256']=sha(media);proof['installedApkSha256']=sha((P/'baseline.apk').read_bytes())
(P/'data_before.json').write_text(json.dumps(proof,indent=2))
print(json.dumps({'baselineFiles':len(paths),'data':proof,'git':'NO_GIT_REPO'}))
