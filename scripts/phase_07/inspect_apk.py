"""APK size, model/native continuity, manifest, signer and 16 KB structural evidence."""
from pathlib import Path
import zipfile,hashlib,json,struct,subprocess,os
R=Path.cwd();P=R/'.local/phase_07_private';E=R/'handover/phase_07/evidence_optional';E.mkdir(parents=True,exist_ok=True)
A=R/'app/build/outputs/apk/debug/app-debug.apk';B=P/'baseline.apk'
sha=lambda b:hashlib.sha256(b).hexdigest()
def entries(path):
 with zipfile.ZipFile(path) as z:return {i.filename:{'bytes':i.file_size,'compressedBytes':i.compress_size,'sha256':sha(z.read(i))} for i in z.infolist()}
before=entries(B);after=entries(A)
native=[]
with zipfile.ZipFile(A) as z:
 for name in z.namelist():
  if name.startswith('lib/') and name.endswith('.so'):
   d=z.read(name);end='<' if d[5]==1 else '>'
   if d[4]==2:
    off=struct.unpack_from(end+'Q',d,32)[0];size,num=struct.unpack_from(end+'HH',d,54);fmt=end+'IIQQQQQQ'
   else:
    off=struct.unpack_from(end+'I',d,28)[0];size,num=struct.unpack_from(end+'HH',d,42);fmt=end+'IIIIIIII'
   align=[t[-1] for t in [struct.unpack_from(fmt,d,off+i*size) for i in range(num)] if t[0]==1]
   native.append({'path':name,**after[name],'loadAlignments':align,'elf16kb':all(a>=16384 for a in align),'baselineExact':before.get(name,{}).get('sha256')==after[name]['sha256']})
assert all(n['baselineExact'] for n in native)
assert before['assets/hand_landmarker.task']['sha256']==after['assets/hand_landmarker.task']['sha256']
assert after['assets/face_landmarker.task']['sha256']=='64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff'
sdk=Path(os.environ['ANDROID_SDK_ROOT'])/'build-tools/36.0.0'
def cmd(args):return subprocess.check_output(args,stderr=subprocess.STDOUT,shell=False).decode(errors='replace')
signer={}
for label,path in [('baseline',B),('after',A)]:
 # cmd /c invokes only apksigner's provided batch entrypoint, never filesystem mutation.
 signer[label]=cmd(['cmd','/c',str(sdk/'apksigner.bat'),'verify','--print-certs',str(path)])
assert [l for l in signer['baseline'].splitlines() if 'SHA-256 digest' in l]==[l for l in signer['after'].splitlines() if 'SHA-256 digest' in l]
alignment=cmd([str(sdk/'zipalign.exe'),'-c','-P','16','4',str(A)])
manifest=cmd([str(sdk/'aapt2.exe'),'dump','permissions',str(A)])
assert 'android.permission.CAMERA' in manifest
assert all(s not in manifest for s in ['android.permission.INTERNET','android.permission.RECORD_AUDIO','android.permission.ACCESS_NETWORK_STATE'])
groups={}
for n,info in after.items():
 group='JNI/'+n.split('/')[1] if n.startswith('lib/') else 'models' if n.endswith('.task') else 'DEX' if n.endswith('.dex') else 'other'
 d=groups.setdefault(group,{'bytes':0,'compressedBytes':0,'baselineBytes':0,'baselineCompressedBytes':0})
 d['bytes']+=info['bytes'];d['compressedBytes']+=info['compressedBytes'];d['baselineBytes']+=before.get(n,{}).get('bytes',0);d['baselineCompressedBytes']+=before.get(n,{}).get('compressedBytes',0)
data={'apk':{'bytes':A.stat().st_size,'sha256':sha(A.read_bytes())},'baselineApk':{'bytes':B.stat().st_size,'sha256':sha(B.read_bytes())},
 'deltaBytes':A.stat().st_size-B.stat().st_size,'groups':groups,'faceModel':after['assets/face_landmarker.task'],'native':native,'signers':signer,
 'signingContinuity':True,'zipalign16kbPassed':True,'zipalignOutput':alignment,'permissions':manifest,'handModelUnchanged':True,
 'runtime16kbPageDevice':'NOT_RUN_PHYSICAL_DEVICE_PAGE_SIZE_REPORTED_SEPARATELY','aabSplitImpact':'No AAB built; each delivery split would need the Face model, JNI is unchanged. No ABI removed.'}
(E/'APK_STRUCTURE.json').write_text(json.dumps(data,indent=2))
print(json.dumps({'deltaBytes':data['deltaBytes'],'nativeLibraries':len(native),'allNativeExact':True,'allElf16kb':all(n['elf16kb'] for n in native),'signerExact':True,'permissions':manifest}))
