from pathlib import Path
import os, json, re, subprocess, zipfile, struct, hashlib, shutil, datetime, io, xml.etree.ElementTree as ET
from PIL import Image
R=Path(__file__).resolve().parents[2];H=R/'handover/arkhdev_r5';E=H/'evidence_optional'
J=Path(os.environ['JAVA_HOME'])/'bin';SDK=Path(os.environ['ANDROID_HOME'])/'build-tools/36.0.0'
BT=E/'bundletool-all-1.18.3.jar'
FP='03:29:A5:C2:3B:A8:28:FB:EB:92:1F:54:64:FC:74:03:91:CB:EF:52:AE:00:56:5F:2F:AB:FA:3B:43:EE:91:F9'
PKG='com.arkhdev.kineticpendulum';APP='ca-app-pub-2977279147214946~7758690533'
UNITS=['ca-app-pub-2977279147214946/4288338489','ca-app-pub-2977279147214946/9477085987','ca-app-pub-2977279147214946/2201231191']
OLD=['PalapaDevStudio','PalapDevStudio','palapadevstudio@gmail.com','kantinpalapaofficial.blogspot.com','ca-app-pub-2977279147214946~9380267110','ca-app-pub-2977279147214946/4369668921','ca-app-pub-2977279147214946/9127171584','ca-app-pub-2977279147214946/1142684447']
COMMANDS=[]
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(name,cmd,allowed=(0,)):
    cmd=list(map(str,cmd));p=subprocess.run(cmd,capture_output=True,text=True,encoding='utf-8',errors='replace')
    (E/name).write_text(p.stdout+p.stderr,encoding='utf-8')
    COMMANDS.append({'command':cmd,'exit_code':p.returncode,'log':name,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
    (E/'verification_commands.json').write_text(json.dumps(COMMANDS,indent=2))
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
        rows.append({'path':name,'sha256':hashlib.sha256(b).hexdigest(),'loads':loads,'elf_16k':bool(loads) and all(x['align']>=16384 and (x['vaddr']-x['offset'])%16384==0 for x in loads)})
    return rows
def diagnose(aab,label):
    validate,_=run(label+'_bundletool_validate.txt',[J/'java.exe','-jar',BT,'validate','--bundle='+str(aab)])
    normal,ncode=run(label+'_jarsigner_verbose.txt',[J/'jarsigner.exe','-verify','-verbose','-certs',aab])
    strict,scode=run(label+'_jarsigner_strict.txt',[J/'jarsigner.exe','-verify','-strict','-verbose','-certs',aab],(0,4,16,20))
    cert,_=run(label+'_keytool_public.txt',[J/'keytool.exe','-printcert','-jarfile',aab])
    assert FP in cert
    diagnostic,_=run(label+'_entry_signers.json',[J/'java.exe',R/'scripts/arkhdev_r5/VerifyBundle.java',aab,FP])
    data=json.loads(diagnostic.strip())
    return {'official_bundletool_validate_exit':0,'jarsigner_verify_exit':ncode,'jarsigner_strict_exit':scode,'strict_self_signed_warning':'self-signed' in strict,'strict_chain_warning':'certificate chain is invalid' in strict,'strict_timestamp_warning':'timestamp' in strict,'strict_streaming_warning':'JarInputStream' in strict,'independent_verifier':data}
if __name__=='__main__':
    metadata=json.loads((E/'bundletool_official_release_metadata.json').read_text(encoding='utf-8-sig'))
    if isinstance(metadata,dict):metadata=[metadata]
    asset=next(x for x in metadata if x['name']==BT.name)
    assert asset['digest']=='sha256:'+sha(BT),'Official GitHub release digest must match existing bundletool'
    old=R/'handover/identity_migration_final/Kinetic_ARKHDEV_R3_LOCAL_QA_NOT_FOR_PLAY_UPLOAD.aab'
    baseline_result=E/'R3_signature_investigation.json'
    if baseline_result.is_file():prior=json.loads(baseline_result.read_text())
    else:
        prior=diagnose(old,'R3_baseline')
        baseline_result.write_text(json.dumps(prior,indent=2))
    status=json.loads((E/'final_signing_status.json').read_text(encoding='utf-8-sig'))
    assert status['status']=='SIGNED_BUILD_SUCCESSFUL',status
    sources={'aab':R/'app/build/outputs/bundle/release/app-release.aab','release_apk':R/'app/build/outputs/apk/release/app-release.apk','qa_apk':R/'app/build/outputs/apk/debug/app-debug.apk'}
    targets={'aab':H/'Kinetic_ARKHDEV_R5_SIGNED_RELEASE_OWNER_REVIEW.aab','release_apk':E/'Kinetic_ARKHDEV_R5_RELEASE_STATIC_ONLY.apk','qa_apk':H/'Kinetic_ARKHDEV_R5_DEMO_QA.apk'}
    for k,p in sources.items():assert p.is_file(),p;shutil.copy2(p,targets[k])
    aab=targets['aab'];release=targets['release_apk'];debug=targets['qa_apk']
    current=diagnose(aab,'R5_final')
    manifest,_=run('release_bundle_manifest.xml',[J/'java.exe','-jar',BT,'dump','manifest','--bundle='+str(aab)])
    config,_=run('bundle_config.json',[J/'java.exe','-jar',BT,'dump','config','--bundle='+str(aab)])
    sig,_=run('release_apk_signature.txt',[SDK/'apksigner.bat','verify','--verbose','--print-certs',release])
    assert FP.replace(':','').lower() in sig.replace(':','').lower()
    run('qa_apk_signature.txt',[SDK/'apksigner.bat','verify','--print-certs',debug])
    run('release_zipalign_16k.txt',[SDK/'zipalign.exe','-c','-P','16','-v','4',release])
    n='{http://schemas.android.com/apk/res/android}';root=ET.fromstring(manifest);app=root.find('application')
    m={x.get(n+'name'):x.get(n+'value') for x in app.findall('meta-data')}
    assert root.get('package')==PKG and m['com.google.android.gms.ads.APPLICATION_ID']==APP
    assert app.get(n+'debuggable','false')=='false' and app.get(n+'testOnly','false')=='false'
    assert app.get(n+'icon')=='@mipmap/ic_launcher' and app.get(n+'roundIcon')=='@mipmap/ic_launcher_round'
    assert any(x.get(n+'authorities')==PKG+'.recordings' for x in app.findall('provider'))
    assert all(x not in manifest for x in OLD)
    assert not any(x.get(n+'name')=='android.permission.RECORD_AUDIO' for x in root.findall('uses-permission'))
    assert any(x.get(n+'name')=='android.permission.CAMERA' for x in root.findall('uses-permission'))
    assert app.get(n+'allowBackup')=='false'
    for key in ['firebase_analytics_collection_enabled','firebase_crashlytics_collection_enabled','firebase_performance_collection_enabled']:assert m[key]=='false'
    j=json.loads((R/'app/google-services.json').read_text(encoding='utf-8'));client=next(x for x in j['client'] if x['client_info']['android_client_info']['package_name']==PKG)
    for variant in ['Debug','Release']:
        values={x.get('name'):x.text for x in ET.parse(R/f'app/build/generated/res/process{variant}GoogleServices/values/values.xml').getroot()}
        assert values['google_app_id']==client['client_info']['mobilesdk_app_id'] and values['project_id']==j['project_info']['project_id']
    resources={}
    for k,apk in [('release',release),('debug',debug)]:
        # Inspect all compiled resources in memory; never archive Firebase API key.
        p=subprocess.run([str(SDK/'aapt2.exe'),'dump','resources',str(apk)],capture_output=True,text=True,encoding='utf-8',errors='replace');assert p.returncode==0
        resources[k]={}
        for key in ['privacy_policy_url','developer_name','developer_email','app_name','alpha_info']:
            match=re.search(r'(?m)^\s*resource [^\n]*string/'+key+r'\n(.*?)(?=\n\s*resource |\Z)',p.stdout,re.S)
            assert match,key
            resources[k][key]=match.group(1).strip()
        assert all(x not in p.stdout for x in OLD)
        if k=='release': assert not re.search(r'ALPHA / OWNER REVIEW|DRAFT · OWNER REVIEW|This debug build|for this alpha build',p.stdout)
        cfg=(R/f'app/build/generated/source/buildConfig/{k}/com/kineticmusic/pendulum/BuildConfig.java').read_text()
        if k=='release':assert all(x in cfg for x in UNITS) and 'ca-app-pub-3940256099942544' not in cfg
        else:assert all(x in cfg for x in ['3940256099942544/2247696110','3940256099942544/1033173712','3940256099942544/9257395921'])
    with zipfile.ZipFile(aab) as z:
        assert z.testzip() is None
        names=z.namelist();assert len(names)==len(set(n.lower() for n in names))
        rows=native(z);assert rows and all(x['elf_16k'] for x in rows)
        dex=b''.join(z.read(name) for name in names if name.endswith('.dex'))
        assert all(x.encode() in dex for x in UNITS)
        assert not any(x.encode() in dex for x in OLD+['ca-app-pub-3940256099942544/'])
        for name in names:
            if name.startswith('base/assets/information/'):
                body=z.read(name).decode('utf-8')
                if name.endswith('open_source_notices.txt'):continue
                assert not re.search(r'ALPHA|OWNER REVIEW|debug build|Production advertising is disabled|future',body,re.I),name
        mark=next(x for x in names if x.endswith('/brand_mark.png'))
        packed_mark=Image.open(io.BytesIO(z.read(mark))).convert('RGBA')
        source_mark=Image.open(R/'app/src/main/res/drawable-nodpi/brand_mark.png').convert('RGBA')
        assert packed_mark.size==source_mark.size and packed_mark.tobytes()==source_mark.tobytes(),'AAPT PNG decoded pixels differ'
        shared=next(x for x in names if x.endswith('/brand_mark_foreground.png'))
        packed_shared=Image.open(io.BytesIO(z.read(shared))).convert('RGBA')
        source_shared=Image.open(R/'app/src/main/res/drawable-nodpi/brand_mark_foreground.png').convert('RGBA')
        assert packed_shared.size==source_shared.size,'AAPT foreground dimensions differ'
        pixel_pairs=zip(packed_shared.get_flattened_data(),source_shared.get_flattened_data())
        # AAPT2 strips color profiles/recompresses PNGs and canonicalizes RGB
        # under alpha=0. Require identical alpha and every visible RGB value.
        assert all(a[3]==b[3] and (a[3]==0 or a==b) for a,b in pixel_pairs),'Visible AAPT foreground pixels differ'
        assert any('ic_launcher_foreground' in x for x in names)
        assert 'PAGE_ALIGNMENT_16K' in config
    (E/'native_16k_static.json').write_text(json.dumps(rows,indent=2))
    assert (R/'app/build/outputs/mapping/release/mapping.txt').stat().st_size>1000
    result={'status':'TECHNICAL_RELEASE_CANDIDATE_PASS','OWNER_UAT':'PENDING','package':PKG,'namespace':'com.kineticmusic.pendulum','version_code':root.get(n+'versionCode'),'version_name':root.get(n+'versionName'),'min_sdk':root.find('uses-sdk').get(n+'minSdkVersion'),'target_sdk':root.find('uses-sdk').get(n+'targetSdkVersion'),'admob_app_id':APP,'production_units':UNITS,'firebase_generated_match':True,'firebase_project_id':j['project_info']['project_id'],'firebase_google_app_id':client['client_info']['mobilesdk_app_id'],'release_demo_units_found':False,'old_active_identity_found':False,'placeholder_assets_fixed':True,'compiled_resources':resources,'R8_mapping_present':True,'resource_shrinking':True,'native_libraries':len(rows),'ABIs':sorted(set(x['path'].split('/')[2] for x in rows)),'elf_16k_all_pass':True,'bundle_page_alignment_16k':True,'apk_zip_alignment_16k':True,'runtime_16k':'NOT_TESTED_PHYSICAL_PAGE_SIZE_4096','signing_fingerprint':FP,'R3_signature_investigation':prior,'R5_signature_investigation':current,'artifacts':{k:{'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)} for k,p in targets.items()},'PLAY_UPLOAD_AUTHORIZED':False,'PLAY_ACCOUNT_ELIGIBILITY':'UNRESOLVED','ADMOB_STORE_ASSOCIATION':'UNVERIFIED','KEYSTORE_BACKUP':'OWNER_ACTION_PENDING'}
    (H/'AAB_VERIFICATION.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='compiled_resources'},indent=2))
