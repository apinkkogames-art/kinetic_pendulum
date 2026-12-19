"""Exact R3 disk delta with protected baseline checks and safe relative ZIP paths.
Usage: py -3 docs/reports/phase_01a_r3/package_delta.py [--verify]
APK is delivered separately; manifest excludes its own recursive hash.
"""
from pathlib import Path,PurePosixPath
import json,hashlib,csv,zipfile,sys,io,collections
root=Path.cwd().resolve();report=Path('docs/reports/phase_01a_r3');handover=Path('handover/phase_01a_r3')
manifest=report/'DELTA_MANIFEST.csv';archive=handover/'PHASE_01A_R3_PREMIUM_UIUX_DELTA.zip'
apk=handover/'Kinetic_Music_Pendulum_01A_R3_debug.apk'
before={r['path']:r for r in json.loads((report/'BASELINE_INVENTORY.json').read_text())['files']}
modified={'app/build.gradle.kts','app/src/main/java/com/kineticmusic/pendulum/ui/PendulumApp.kt','app/src/main/java/com/kineticmusic/pendulum/gl/PendulumSurface.kt'}
def sha(data):return hashlib.sha256(data).hexdigest()
def current_files():
 return {p.relative_to(root).as_posix():p for p in root.rglob('*') if p.is_file()
  and not any(v in {'.gradle','.kotlin','build','__pycache__','.git'} for v in p.relative_to(root).parts)
  and not p.is_relative_to(root/handover)}
def allowed_new(name):
 return name.startswith((report.as_posix()+'/', 'design/export/webp/phase_01a_r3/','app/src/main/assets/information/')) or name in {
  'docs/drafts/v1_1/ADR_01A_R3_PREMIUM_UIUX.md',
  'app/src/main/java/com/kineticmusic/pendulum/ui/PremiumComponents.kt','app/src/main/java/com/kineticmusic/pendulum/ui/SettingsScreen.kt'} or (
  name.startswith('app/src/main/res/') and (name.endswith('/strings_r3.xml') or '/r3_' in name))
def changes():
 current=current_files();rows=[]
 for name,original in before.items():
  assert name in current,'Baseline deletion: '+name
  if sha(current[name].read_bytes())!=original['sha256']:assert name in modified,'Protected modification: '+name
 for name,p in sorted(current.items()):
  if name==manifest.as_posix():continue
  data=p.read_bytes();digest=sha(data)
  if name not in before or digest!=before[name]['sha256']:
   if name not in before:assert allowed_new(name),'Unexpected new file: '+name
   rows.append(dict(path=name,action='MODIFY' if name in before else 'ADD',sha256=digest,bytes=len(data),reason='R3 native UI/UX, original WebP, notices, report or executed evidence'))
 return rows
def verify():
 rows=list(csv.DictReader(manifest.open(encoding='utf-8',newline='')))
 assert [{**r,'bytes':int(r['bytes'])} for r in rows]==changes(),'Manifest differs from final disk delta'
 expected={r['path'] for r in rows}|{manifest.as_posix()}
 with zipfile.ZipFile(archive) as z:
  assert z.testzip() is None
  names=z.namelist();assert len(names)==len(set(n.casefold() for n in names));assert set(names)==expected
  for name in names:
   p=PurePosixPath(name)
   assert not p.is_absolute() and '..' not in p.parts and ':' not in name and '\\' not in name
   assert not name.endswith(('.apk','.apks','.ogg','.keystore','.jks')) and not name.startswith('design/reference/')
   assert z.read(name)==(root/name).read_bytes(),name
  for row in rows:
   data=z.read(row['path']);assert len(data)==int(row['bytes']) and sha(data)==row['sha256']
 assert apk.read_bytes()==Path('app/build/outputs/apk/debug/app-debug.apk').read_bytes()
 with zipfile.ZipFile(apk) as z:
  assert z.testzip() is None
  assert all(z.read(next(p for p in z.namelist() if p.endswith('/'+name+'.webp')))==Path('app/src/main/res/drawable-nodpi',name+'.webp').read_bytes() for name in ['r3_home_hero','r3_library_atmosphere','r3_settings_atmosphere'])
  assert not any(n.endswith('.ogg') for n in z.namelist())
 return dict(phase='01A-R3',status='DELIVERY_INTEGRITY_PASS; OWNER_UAT_PENDING',baselineFiles=len(before),
  protectedBaselineUnchanged=len(before)-sum(r['action']=='MODIFY' for r in rows),actions=dict(collections.Counter(r['action'] for r in rows)),
  zipEntries=len(expected),apk=dict(path=str((root/apk)),bytes=apk.stat().st_size,sha256=sha(apk.read_bytes())),
  delta=dict(path=str((root/archive)),bytes=archive.stat().st_size,sha256=sha(archive.read_bytes())))
if '--verify' not in sys.argv:
 handover.mkdir(parents=True,exist_ok=True)
 # Record baseline preservation before calculating exact new/changed file membership.
 lines=['path,status,baseline_sha256,current_sha256']
 for name,original in sorted(before.items()):
  p=root/name;digest=sha(p.read_bytes()) if p.exists() else 'MISSING'
  lines.append(','.join([name,'UNCHANGED' if digest==original['sha256'] else 'R3_MODIFIED' if name in modified else 'UNEXPECTED',original['sha256'],digest]))
 (report/'PROTECTED_HASH_COMPARISON.csv').write_text('\n'.join(lines)+'\n',encoding='utf-8')
 rows=changes()
 with manifest.open('w',encoding='utf-8',newline='') as f:
  writer=csv.DictWriter(f,fieldnames=['path','action','sha256','bytes','reason']);writer.writeheader();writer.writerows(rows)
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for name in [r['path'] for r in rows]+[manifest.as_posix()]:z.write(root/name,name)
result=verify()
if '--verify' not in sys.argv:(handover/'DELIVERY_INTEGRITY.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
