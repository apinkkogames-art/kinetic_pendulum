"""Read-only QA isolation/DEX audit. Does not initialize any SDK."""
from pathlib import Path
from collections import deque
import zipfile,tempfile,subprocess,os,json,hashlib,re
R=Path(__file__).resolve().parents[2];E=R/'handover/monetization_final/evidence_optional'
P=R/'handover/monetization_final/Kinetic_Music_Pendulum_MONETIZATION_DEMO_NOT_FOR_PLAY_UPLOAD.apk'
SDK=Path(os.environ['ANDROID_HOME'])/'build-tools/36.0.0'
units=['ca-app-pub-3940256099942544/9257395921','ca-app-pub-3940256099942544/1033173712','ca-app-pub-3940256099942544/2247696110']
production=['ca-app-pub-2977279147214946/4369668921','ca-app-pub-2977279147214946/9127171584','ca-app-pub-2977279147214946/1142684447']
def run(*args):
 p=subprocess.run(list(map(str,args)),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace');assert p.returncode==0;p.stdout
 return p.stdout
badging=run(SDK/'aapt2.exe','dump','badging',P)
assert "name='com.kineticmusic.pendulum.monetizationqa'" in badging
manifest=run(SDK/'aapt2.exe','dump','xmltree',P,'--file','AndroidManifest.xml')
assert re.search(r'debuggable.*=true',manifest) and re.search(r'testOnly.*=true',manifest)
signer=run(SDK/'apksigner.bat','verify','--print-certs',P)
assert '3fccc7d6cdf548cb3338f66d8b637438da565cb9e256fd002be91e9c61af3ba7' in signer.lower()
windows=[];live_production=[]
with zipfile.ZipFile(P) as z:
 assert z.testzip() is None
 names=z.namelist();assert len(names)==len(set(n.casefold() for n in names))
 assert all(not n.startswith(('/','\\')) and '..' not in Path(n).parts and ':' not in n for n in names)
 with tempfile.TemporaryDirectory(prefix='qa_dex_',dir=E) as tmp:
  assert Path(tmp).resolve().is_relative_to(E.resolve())
  for name in names:
   if not re.fullmatch(r'classes\d*\.dex',name):continue
   path=Path(tmp)/name;path.write_bytes(z.read(name))
   dump=subprocess.Popen([str(SDK/'dexdump.exe'),'-d',str(path)],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,encoding='utf-8',errors='replace')
   previous=deque(maxlen=10);pending=[];class_name='';member=''
   for line in dump.stdout:
    line=line.rstrip()
    if 'Class descriptor' in line:class_name=line
    if re.match(r'\s+name\s+:',line):member=line
    for w,count in pending:w['text']+='\n'+line
    pending=[(w,count-1) for w,count in pending if count>1]
    if any(x in line for x in production):live_production.append(dict(dex=name,clazz=class_name,member=member,line=line))
    if any(x in line for x in units) and 'com/kineticmusic/pendulum' in class_name:
     w=dict(dex=name,clazz=class_name,member=member,text='\n'.join([*previous,line]));windows.append(w);pending.append((w,24))
    previous.append(line)
   assert dump.wait()==0
assert not live_production,live_production
assert all(any(u in w['text'] for w in windows) for u in units)
result=dict(path=str(P),bytes=P.stat().st_size,sha256=hashlib.file_digest(P.open('rb'),'sha256').hexdigest(),
 package='com.kineticmusic.pendulum.monetizationqa',debuggable=True,testOnly=True,certificate_sha256='3fccc7d6cdf548cb3338f66d8b637438da565cb9e256fd002be91e9c61af3ba7',
 official_demo_units=units,production_unit_occurrences=live_production,crc='PASS',callsite_windows=windows,
 firebase='DISABLED_IN_ISOLATED_QA; PRODUCTION_FIREBASE_NOT_MODIFIED')
(E/'qa_isolation_audit.json').write_text(json.dumps(result,indent=2))
print(json.dumps({k:v for k,v in result.items() if k!='callsite_windows'},indent=2))
