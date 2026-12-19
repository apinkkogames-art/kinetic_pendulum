"""Verify the signed bundle itself against the old Mythic Coach artifact."""
from pathlib import Path
import hashlib, json, os, re, shutil, struct, subprocess, zipfile
import xml.etree.ElementTree as ET

R=Path(__file__).resolve().parents[2]
H=R/'handover/title_music_r5'; E=H/'evidence_optional'
J=Path(os.environ['JAVA_HOME'])/'bin'
SDK=Path(os.environ['ANDROID_HOME'])/'build-tools/36.0.0'
BT=R/'handover/arkhdev_r5/evidence_optional/bundletool-all-1.18.3.jar'
OLD=Path('D:/flutter_project/mlb_guide/build/app/outputs/bundle/release/mlbb-ver-4.5-37.aab')
FP='52819E58489FE24933EAB1655C905A9B4777635F72B4D7FC2B37B032C9EF27A3'
APP_ID='ca-app-pub-2977279147214946~6595928004'
UNITS={'NATIVE':'ca-app-pub-2977279147214946/6698919370',
       'APP_OPEN':'ca-app-pub-2977279147214946/8113457565',
       'INTERSTITIAL':'ca-app-pub-2977279147214946/7887445489'}
STALE=['ca-app-pub-2977279147214946~7758690533',
       'ca-app-pub-2977279147214946/2201231191',
       'ca-app-pub-2977279147214946/4288338489',
       'ca-app-pub-2977279147214946/9477085987',
       'ca-app-pub-3940256099942544/','ca-app-pub-3940256099942544~']
COMMANDS=[]
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(name,args,allowed=(0,)):
    p=subprocess.run(list(map(str,args)),capture_output=True,text=True,encoding='utf-8',errors='replace')
    (E/name).write_text(p.stdout+p.stderr,encoding='utf-8')
    COMMANDS.append({'args':list(map(str,args)),'exit_code':p.returncode,'log':name})
    (E/'verification_commands.json').write_text(json.dumps(COMMANDS,indent=2),encoding='utf-8')
    assert p.returncode in allowed,(name,p.returncode)
    return p.stdout+p.stderr,p.returncode
def native(z):
    rows=[]
    for name in z.namelist():
        if not name.endswith('.so'):continue
        b=z.read(name);wide=b[4]==2;end='<' if b[5]==1 else '>'
        off=struct.unpack_from(end+('Q' if wide else 'I'),b,32 if wide else 28)[0]
        size,count=struct.unpack_from(end+'HH',b,54 if wide else 42);loads=[]
        for i in range(count):
            h=struct.unpack_from(end+('IIQQQQQQ' if wide else 'IIIIIIII'),b,off+i*size)
            if wide:t,flags,o,v,pa,fs,ms,a=h
            else:t,o,v,pa,fs,ms,flags,a=h
            if t==1:loads.append({'align':a,'offset':o,'vaddr':v})
        rows.append({'path':name,'sha256':hashlib.sha256(b).hexdigest(),
                     'elf_16k':bool(loads) and all(x['align']>=16384 and (x['vaddr']-x['offset'])%16384==0 for x in loads)})
    return rows

def main():
    assert sha(BT)=='a099cfa1543f55593bc2ed16a70a7c67fe54b1747bb7301f37fdfd6d91028e29'
    artifacts={}
    for source,target in [
        ('app/build/outputs/bundle/release/app-release.aab','Kinetic_Pendulum_Music_2.4.9_41_RELEASE.aab'),
        ('app/build/outputs/apk/release/app-release.apk','Kinetic_Pendulum_Music_2.4.9_41_RELEASE.apk')]:
        p=H/target;shutil.copy2(R/source,p)
        artifacts[p.suffix[1:]]={'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
    aab=Path(artifacts['aab']['path']);apk=Path(artifacts['apk']['path'])
    signing,_=run('original_key_public_metadata.json',[J/'java.exe',R/'scripts/repack_mythic/InspectSigning.java',
                    'D:/flutter_project/mlb_guide/android/key.properties'])
    assert json.loads(signing)['certificate_sha256']==FP
    for label,path in [('old_v37',OLD),('new_v41',aab)]:
        signed,_=run(label+'_payload_signature.json',[J/'java.exe',R/'scripts/arkhdev_r5/VerifyBundle.java',path,FP])
        assert json.loads(signed)['jarfile_all_payload_signed']
    run('bundletool_validate.txt',[J/'java.exe','-jar',BT,'validate','--bundle='+str(aab)])
    _,normal=run('jarsigner_verify.txt',[J/'jarsigner.exe','-verify','-verbose','-certs',aab])
    strict,strict_code=run('jarsigner_strict.txt',[J/'jarsigner.exe','-verify','-strict',aab],(0,4,16,20))
    manifest,_=run('bundle_manifest.xml',[J/'java.exe','-jar',BT,'dump','manifest','--bundle='+str(aab)])
    oldmanifest,_=run('old_bundle_manifest.xml',[J/'java.exe','-jar',BT,'dump','manifest','--bundle='+str(OLD)])
    config,_=run('bundle_config.json',[J/'java.exe','-jar',BT,'dump','config','--bundle='+str(aab)])
    apk_signature,_=run('release_apk_signature.txt',[SDK/'apksigner.bat','verify','--verbose','--print-certs',apk])
    assert FP.lower() in apk_signature.replace(':','').lower()
    run('release_zipalign_16k.txt',[SDK/'zipalign.exe','-c','-P','16','-v','4',apk])
    n='{http://schemas.android.com/apk/res/android}';root=ET.fromstring(manifest);app=root.find('application')
    oldroot=ET.fromstring(oldmanifest)
    assert root.get('package')==oldroot.get('package')=='com.akrh.mlb_guide'
    assert int(root.get(n+'versionCode'))==41>40>39>int(oldroot.get(n+'versionCode'))==37
    assert root.get(n+'versionName')=='2.4.9'
    assert root.find('uses-sdk').get(n+'minSdkVersion')=='29'
    assert root.find('uses-sdk').get(n+'targetSdkVersion')=='36'
    assert app.get(n+'debuggable','false')=='false' and app.get(n+'testOnly','false')=='false'
    assert app.get(n+'allowBackup')=='false'
    metadata={x.get(n+'name'):x.get(n+'value') for x in app.findall('meta-data')}
    assert metadata['com.google.android.gms.ads.APPLICATION_ID']==APP_ID
    assert 'firebase' not in manifest.lower() and 'google_analytics_' not in manifest.lower()
    assert any(x.get(n+'authorities')=='com.akrh.mlb_guide.recordings' for x in app.findall('provider'))
    assert not (R/'app/google-services.json').exists()
    cfg=(R/'app/build/generated/source/buildConfig/release/com/kineticmusic/pendulum/BuildConfig.java').read_text()
    assert 'ADMOB_DEMO_ONLY = false' in cfg and 'ADS_QA_DIAGNOSTICS = false' in cfg
    assert 'UMP_DEBUG_GEOGRAPHY = "NONE"' in cfg and 'UMP_TEST_DEVICES = ""' in cfg
    assert all(x in cfg for x in UNITS.values()) and not any(x in cfg for x in STALE)
    with zipfile.ZipFile(aab) as z:
        assert z.testzip() is None
        names=z.namelist();assert len(names)==len(set(x.casefold() for x in names))
        assert all(not x.startswith(('/','\\')) and '..' not in Path(x).parts and ':' not in x for x in names)
        assert not any('google-services.json' in x or x.endswith(('.jks','.keystore')) for x in names)
        dex=b''.join(z.read(x) for x in names if x.endswith('.dex'))
        assert all(x.encode() in dex for x in UNITS.values())
        assert not any(x.encode() in dex for x in STALE)
        assert b'Lcom/google/firebase/' not in dex, 'Unexpected Firebase classes in actual release DEX'
        resources=b''.join(z.read(x) for x in names if x.endswith('.pb'))
        assert not any(x.encode() in resources for x in STALE)
        assert b'google_app_id' not in resources and b'firebase_database_url' not in resources
        rows=native(z);assert rows and all(x['elf_16k'] for x in rows)
        assert 'PAGE_ALIGNMENT_16K' in config
        (E/'native_16k.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
        for name in names:
            if name.startswith('base/assets/information/') and not name.endswith('open_source_notices.txt'):
                assert b'firebase' not in z.read(name).lower(),name
    res,_=run('release_resources.txt',[SDK/'aapt2.exe','dump','resources',apk])
    assert 'Kinetic: Pendulum Music' in res and 'Kinetic: Pendulum Melody' not in res and 'Kinetic Music: Pendulum' not in res
    assert 'https://sites.google.com/view/kineticmelody' in res
    assert 'privacypolicykineticmusicpendu' not in res
    assert 'Rate us' in res
    settings=(R/'app/src/main/java/com/kineticmusic/pendulum/ui/SettingsScreen.kt').read_text(encoding='utf-8')
    assert 'R.string.rate_app' in settings and 'R.string.developer_contact' not in settings and 'mailto:' not in settings
    locale_names=['values','values-de-rDE','values-fr-rFR','values-es-rES',
                  'values-ja-rJP','values-ko-rKR','values-pt-rBR','values-b+zh+Hant']
    expected=['Rate us','Bewerte uns','Évaluez-nous','Valóranos','アプリを評価','평가하기','Avalie-nos','為我們評分']
    for folder,label in zip(locale_names,expected):
        strings={x.get('name'):x.text for x in ET.parse(R/'app/src/main/res'/folder/'strings_r3.xml').getroot()}
        assert strings['rate_app']==label and '?' not in strings['rate_app']
        assert strings['rate_unavailable'] and '?' not in strings['rate_unavailable']
    assert not any(x in res for x in ['google_app_id','firebase_database_url'])
    deps=json.loads((E/'runtime_dependencies.json').read_text())
    # MediaPipe's DataTransport depends on local serialization helpers. They do
    # not initialize Firebase, contain FirebaseApp, or provide reporting services.
    encoder_helpers={'firebase-encoders','firebase-encoders-json','firebase-encoders-proto'}
    firebase_artifacts=[x for x in deps if x['group']=='com.google.firebase']
    assert all(x['name'] in encoder_helpers for x in firebase_artifacts)
    assert (R/'app/build/outputs/mapping/release/mapping.txt').stat().st_size>1000
    baseline=json.loads((E/'baseline.json').read_text())
    for path,v in baseline['external_read_only'].items():assert sha(Path(path))==v['sha256'],path
    result={'status':'TECHNICAL_AAB_PASS','owner_uat':'PENDING','play_uploaded':False,
            'application_id':'com.akrh.mlb_guide','title':'Kinetic: Pendulum Music','version_name':'2.4.9','version_code':41,
            'privacy_url':'https://sites.google.com/view/kineticmelody','rate_us_locales_verified':8,
            'prior_local_version_code':37,'min_sdk':29,'target_sdk':36,
            'certificate_sha256':FP,'old_and_new_payload_signatures_match':True,
            'admob_app_id':APP_ID,'production_ad_units':UNITS,'demo_or_previous_ad_ids_in_release':False,
            'firebase_service_sdks_manifest_config_removed':True,'google_services_json_deleted':True,
            'mediapipe_transitive_local_encoder_helpers':firebase_artifacts,
            'bundletool_validation':'PASS','jarsigner_verify_exit':normal,'jarsigner_strict_exit':strict_code,
            'self_signed_certificate_warning':'self-signed' in strict,
            'native_16k_static_libraries':len(rows),'native_16k_runtime':'NOT_RUN',
            'external_mythic_inputs_unchanged':True,'artifacts':artifacts}
    (H/'AAB_VERIFICATION.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
