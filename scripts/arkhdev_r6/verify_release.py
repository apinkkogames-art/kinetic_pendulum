"""Static verification of the single final R6 signed production candidate."""
from pathlib import Path
import sys,os,json,shutil,zipfile,hashlib,subprocess,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[2];H=R/'handover/arkhdev_r6_fast_ads';E=H/'evidence_optional'
sys.path.insert(0,str(R/'scripts/arkhdev_r5'))
import audit_release as audit
audit.E=E
audit.BT=R/'handover/arkhdev_r5/evidence_optional/bundletool-all-1.18.3.jar'
assert audit.sha(audit.BT)=='a099cfa1543f55593bc2ed16a70a7c67fe54b1747bb7301f37fdfd6d91028e29'
assert json.loads((E/'signing_status.json').read_text(encoding='utf-8-sig'))['status']=='SIGNED_BUILD_SUCCESSFUL'
AAB=H/'Kinetic_ARKHDEV_R6_SIGNED_RELEASE_OWNER_REVIEW.aab'
APK=E/'Kinetic_ARKHDEV_R6_RELEASE_STATIC_ONLY.apk'
shutil.copy2(R/'app/build/outputs/bundle/release/app-release.aab',AAB)
shutil.copy2(R/'app/build/outputs/apk/release/app-release.apk',APK)
sig=audit.diagnose(AAB,'R6_final')
manifest,_=audit.run('release_manifest.xml',[audit.J/'java.exe','-jar',audit.BT,'dump','manifest','--bundle='+str(AAB)])
config,_=audit.run('release_bundle_config.json',[audit.J/'java.exe','-jar',audit.BT,'dump','config','--bundle='+str(AAB)])
apksig,_=audit.run('release_apk_signature.txt',[audit.SDK/'apksigner.bat','verify','--verbose','--print-certs',APK])
assert audit.FP.replace(':','').lower() in apksig.replace(':','').lower()
audit.run('release_zipalign_16k.txt',[audit.SDK/'zipalign.exe','-c','-P','16','-v','4',APK])
qa=H/'Kinetic_ARKHDEV_R6_ADS_DEMO_QA.apk'
audit.run('qa_apk_signature.txt',[audit.SDK/'apksigner.bat','verify','--print-certs',qa])
n='{http://schemas.android.com/apk/res/android}'
root=ET.fromstring(manifest);app=root.find('application')
assert root.get('package')==audit.PKG and root.get(n+'versionCode')=='2'
assert app.get(n+'debuggable','false')=='false' and app.get(n+'testOnly','false')=='false'
metadata={x.get(n+'name'):x.get(n+'value') for x in app.findall('meta-data')}
assert metadata['com.google.android.gms.ads.APPLICATION_ID']==audit.APP
assert any(x.get(n+'authorities')==audit.PKG+'.recordings' for x in app.findall('provider'))
# Compare finalized manifest permissions with R5, not a guessed permission list.
oldmanifest=(R/'handover/arkhdev_r5/evidence_optional/release_bundle_manifest.xml').read_text(encoding='utf-8-sig')
oldroot=ET.fromstring(oldmanifest)
permissions=lambda rt: sorted(ET.tostring(x,encoding='unicode') for x in rt.findall('uses-permission'))
assert permissions(root)==permissions(oldroot),'R6 must not change permissions'
assert 'PAGE_ALIGNMENT_16K' in config
with zipfile.ZipFile(AAB) as z:
    assert z.testzip() is None
    names=z.namelist();assert len(names)==len(set(x.casefold() for x in names))
    assert all(not x.startswith(('/','\\')) and '..' not in Path(x).parts and ':' not in x for x in names)
    dex=b''.join(z.read(x) for x in names if x.endswith('.dex'))
    assert all(x.encode() in dex for x in audit.UNITS)
    assert not any(x.encode() in dex for x in audit.OLD+['ca-app-pub-3940256099942544/'])
    rows=audit.native(z);assert len(rows)==20 and all(x['elf_16k'] for x in rows)
    # Inspect actual compiled bundle resources too, not only BuildConfig source.
    resources=b''.join(z.read(x) for x in names if x.endswith('.pb'))
    assert b'ca-app-pub-3940256099942544/' not in resources
    # App ID is manifest metadata (validated above), not a resources.pb entry.
    baseline=json.loads((E/'active_before.json').read_text())
    assert audit.sha(R/'app/google-services.json')==baseline['app/google-services.json']['sha256']
    cfg=(R/'app/build/generated/source/buildConfig/release/com/kineticmusic/pendulum/BuildConfig.java').read_text()
    assert 'ADMOB_DEMO_ONLY = false' in cfg and 'ADS_QA_DIAGNOSTICS = false' in cfg
    assert all(x in cfg for x in audit.UNITS) and 'ca-app-pub-3940256099942544' not in cfg
    assert (R/'app/build/outputs/mapping/release/mapping.txt').stat().st_size>1000
    gradle=(R/'app/build.gradle.kts').read_text()
    assert 'isMinifyEnabled = true' in gradle and 'isShrinkResources = true' in gradle
    for variant in ['Debug','Release']:
        values={x.get('name'):x.text for x in ET.parse(R/f'app/build/generated/res/process{variant}GoogleServices/values/values.xml').getroot()}
        j=json.loads((R/'app/google-services.json').read_text())
        client=next(x for x in j['client'] if x['client_info']['android_client_info']['package_name']==audit.PKG)
        assert values['google_app_id']==client['client_info']['mobilesdk_app_id']
(E/'native_16k_static.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
result={'status':'TECHNICAL_AAB_PASS','OWNER_UAT':'PENDING','PLAY_UPLOAD_AUTHORIZED':False,
        'package':audit.PKG,'version_code':2,'admob_app_id':audit.APP,'production_units':audit.UNITS,
        'production_demo_units_in_dex_or_resources':False,'qa_uses_demo_units':True,
        'permissions_unchanged_from_R5':True,'firebase_json_unchanged':True,'firebase_generated_match':True,
        'minify':True,'shrink_resources':True,'debuggable':False,'test_only':False,
        'bundle_crc_duplicate_path_check':'PASS','signature':sig,'signing_fingerprint':audit.FP,
        'native_16k_static':'PASS_20_LIBRARIES','runtime_16k':'NOT_TESTED',
        'artifacts':{k:{'path':str(p),'bytes':p.stat().st_size,'sha256':audit.sha(p)} for k,p in [('aab',AAB),('qa_apk',qa),('release_static_apk',APK)]}}
(H/'AAB_VERIFICATION.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps({'status':result['status'],'signature':sig,'artifacts':result['artifacts']},indent=2))
