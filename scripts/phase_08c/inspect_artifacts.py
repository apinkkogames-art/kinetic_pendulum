from pathlib import Path
import os,subprocess,hashlib,json,xml.etree.ElementTree as ET,zipfile,argparse
r=Path(__file__).resolve().parents[2];h=r/'handover/phase_08c';e=h/'evidence_optional'
parser=argparse.ArgumentParser();parser.add_argument('--signed',action='store_true');args=parser.parse_args()
java=str(Path(os.environ['JAVA_HOME'])/'bin/java.exe')
bt=e/'bundletool-all-1.18.3.jar'
apk=h/('Kinetic_Music_Pendulum_08C_UPLOAD_SIGNED_NOT_UPLOAD_DEMO.apk' if args.signed else 'Kinetic_Music_Pendulum_08C_NOT_UPLOAD_DEMO_QA_DEBUG_CERT.apk')
assert apk.is_file(),'Wait for prepareOptimizedQaApk to complete'
aab=h/('Kinetic_Music_Pendulum_08C_UPLOAD_SIGNED_NOT_UPLOAD_DEMO.aab' if args.signed else 'Kinetic_Music_Pendulum_08C_UNSIGNED_NOT_UPLOAD_DEMO.aab')
debug=h/'Kinetic_Music_Pendulum_08C_debug_testOnly.apk'
prefix='upload_' if args.signed else ''
def run(name,cmd):
 p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
 (e/(prefix+name)).write_text(p.stdout,encoding='utf-8');return p
config=run('bundle_config.json',[java,'-jar',str(bt),'dump','config','--bundle='+str(aab)])
manifest=run('bundle_manifest.xml',[java,'-jar',str(bt),'dump','manifest','--bundle='+str(aab)])
validate=run('bundle_validation.txt',[java,'-jar',str(bt),'validate','--bundle='+str(aab)])
z=run('zipalign_final.txt',[str(Path(os.environ['ANDROID_HOME'])/'build-tools/36.0.0/zipalign.exe'),'-c','-P','16','-v','4',str(apk)])
aapt=str(Path(os.environ['ANDROID_HOME'])/'build-tools/36.0.0/aapt2.exe')
badging=run('apk_badging.txt',[aapt,'dump','badging',str(apk)])
axml=run('apk_manifest_tree.txt',[aapt,'dump','xmltree','--file','AndroidManifest.xml',str(apk)])
assert all(p.returncode==0 for p in [config,manifest,validate,z,badging,axml])
ns='{http://schemas.android.com/apk/res/android}'
root=ET.fromstring(manifest.stdout);app=root.find('application');sdk=root.find('uses-sdk')
summary={'package':root.get('package'),'versionCode':root.get(ns+'versionCode'),'versionName':root.get(ns+'versionName'),
 'minSdk':sdk.get(ns+'minSdkVersion'),'targetSdk':sdk.get(ns+'targetSdkVersion'),
 'debuggable':app.get(ns+'debuggable','false'),'testOnly':app.get(ns+'testOnly','false'),
 'permissions':[p.get(ns+'name') for p in root.findall('uses-permission')],
 'admob_app_id_present':any(x.get(ns+'name')=='com.google.android.gms.ads.APPLICATION_ID' and bool(x.get(ns+'value')) for x in app.findall('meta-data')),
 'firebase_generated_options':(r/'app/build/generated/res/processReleaseGoogleServices/values/values.xml').is_file(),
 'bundle_alignment_16k':'PAGE_ALIGNMENT_16K' in config.stdout,'zipalign_exit':z.returncode,
 'aab_signed':any(p.startswith('META-INF/') and p.upper().endswith(('.RSA','.DSA','.EC')) for p in zipfile.ZipFile(aab).namelist()),
 'upload_signing_status':'SIGNED_PENDING_SIGNATURE_CHECK' if args.signed else 'NOT_APPLICABLE_TO_HISTORICAL_UNSIGNED_ARTIFACT',
 'qa_certificate_role':'OWNER_UPLOAD_KEY' if args.signed else 'EXISTING_DEVELOPMENT_CERTIFICATE_INSTALL_ONLY',
 'artifacts':{p.name:{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in [apk,aab,debug]}}
assert summary['package']=='com.kineticmusic.pendulum'
assert summary['debuggable']=='false' and summary['testOnly']=='false'
assert summary['aab_signed']==args.signed,'Archive signing status does not match its label'
(e/(prefix+'artifact_summary.json')).write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2))
