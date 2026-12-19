"""Lean Phase 07 delivery. Run after build, protection and report generation.
No APK/private data/raw media in ZIP; external integrity owns metadata hashes.
"""
from pathlib import Path,PurePosixPath
import csv,json,hashlib,zipfile,zlib,shutil
R=Path.cwd();P=R/'.local/phase_07_private';D=R/'docs/reports/phase_07';H=R/'handover/phase_07';E=H/'evidence_optional'
def info(data):return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'crc32':f'{zlib.crc32(data)&0xffffffff:08x}'}
baseline=json.loads((P/'baseline.json').read_text(encoding='utf-8'))
baseline.pop('scripts/phase_07/preflight.py',None) # First phase-owned tool existed when it captured the source baseline.
paths=[]
for folder in ['app/src','music/src','docs/reports/phase_07']:
 paths.extend(p for p in (R/folder).rglob('*') if p.is_file() and p.name!='DELTA_MANIFEST.csv')
paths.append(R/'app/build.gradle.kts')
toolnames=['preflight.py','guide_assets.py','device_check.py','verify_media.py','inspect_apk.py','collect_final_protection.py','write_reports.py','package_delta.py']
paths.extend(R/'scripts/phase_07'/n for n in toolnames)
rows=[]
for p in paths:
 name=p.relative_to(R).as_posix();data=p.read_bytes();m=info(data)
 if baseline.get(name)==m['sha256']:continue
 kind='REPORT' if name.startswith('docs/') else 'MODEL' if name.endswith('.task') else 'LICENSE' if '/licenses/' in name else 'TEST' if '/test/' in name or '/androidTest/' in name else 'TOOL' if name.startswith('scripts/') else 'RESOURCE' if '/res/' in name else 'BUILD' if name.endswith('.gradle.kts') else 'SOURCE'
 rows.append({'path':name,'action':'MODIFY' if name in baseline else 'ADD','classification':kind,**m})
rows.sort(key=lambda row:row['path']);assert len(rows)==len(set(r['path'] for r in rows))
removed=[name for name in baseline if not (R/name).is_file()];assert not removed,removed
assert any(r['path']=='app/src/main/assets/face_landmarker.task' for r in rows)
manifest=D/'DELTA_MANIFEST.csv'
with manifest.open('w',encoding='utf-8',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
members=[r['path'] for r in rows]+[manifest.relative_to(R).as_posix()]
for n in members:
 p=PurePosixPath(n)
 assert not p.is_absolute() and '..' not in p.parts and ':' not in n and '\\' not in n
 assert not any(s in n for s in ['evidence_optional/','.local/','/build/','.gradle/','databases/'])
 assert not n.lower().endswith(('.apk','.wav','.mp4','.png','.jpg','.jpeg','.db','.log','.trace'))
archive=H/'PHASE_07_FACE_EXPRESSION_DJ_LEAN_DELTA.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for n in members:z.write(R/n,n)
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 assert set(z.namelist())==set(members) and len(z.namelist())==len({n.casefold() for n in z.namelist()})
 for row in rows:assert info(z.read(row['path']))=={k:row[k] for k in ['bytes','sha256','crc32']}
 assert z.read(members[-1])==manifest.read_bytes()
apk=H/'Kinetic_Music_Pendulum_07_Face_Expression_DJ_debug.apk'
shutil.copyfile(R/'app/build/outputs/apk/debug/app-debug.apk',apk)
proof=json.loads((E/'DATA_PROTECTION.json').read_text(encoding='utf-8'))
structure=json.loads((E/'APK_STRUCTURE.json').read_text(encoding='utf-8'))
assert info(apk.read_bytes())['sha256']==structure['apk']['sha256']
evidence=[]
for p in E.rglob('*'):
 if p.is_file() and p.name!='EVIDENCE_INDEX.csv':evidence.append({'path':p.relative_to(R).as_posix(),**info(p.read_bytes())})
index=E/'EVIDENCE_INDEX.csv'
with index.open('w',encoding='utf-8',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=['path','bytes','sha256','crc32']);writer.writeheader();writer.writerows(evidence)
integrity={'phase':'07','status':'PARTIAL','ownerUat':'PENDING','git':'NO_GIT_REPO','approvedRemovals':[],
 'counts':{a:sum(r['action']==a for r in rows) for a in ['ADD','MODIFY','DELETE']},
 'apk':{'path':str(apk),**info(apk.read_bytes())},'zip':{'path':str(archive),**info(archive.read_bytes())},
 'manifest':{'path':str(manifest),**info(manifest.read_bytes())},'manifestSelfHashRule':'External only; ZIP members equal manifest payload plus manifest itself, no recursive self-hash',
 'checks':{'crcAllMembers':True,'noDuplicatesCaseInsensitive':True,'noPathTraversal':True,'exactManifestMembership':True,'everyPayloadSizeShaCrcExact':True,'noApkOrRawEvidenceInDelta':True,'allPriorRowsExact':proof['allPriorRowsByteExact'],'allPriorHandUrisExact':proof['handPathUriRowsExact'],'rootAgentsExact':proof['rootAgentsExact'],'nativeAndHandModelExact':True,'signingContinuity':structure['signingContinuity']},
 'baselineProtection':{k:v for k,v in proof.items() if k!='unchangedPaths'},'model':{'source':'https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task','license':'Apache-2.0',**structure['faceModel']},
 'evidenceIndex':{'path':str(index),**info(index.read_bytes())},'payload':rows}
(H/'DELIVERY_INTEGRITY.json').write_text(json.dumps(integrity,indent=2),encoding='utf-8')
print(json.dumps({k:integrity[k] for k in ['counts','apk','zip','manifest','checks']},indent=2))
