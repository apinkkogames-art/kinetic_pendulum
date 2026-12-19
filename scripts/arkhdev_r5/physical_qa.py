"""Bounded QA of the exact DEMO APK on the explicitly verified USB device.
No uninstall/clear, reset consent, volume/network/display mutation, or other app
operation. Existing instrumentation is reused. No creative is clicked.
"""
from pathlib import Path
import subprocess,json,datetime,hashlib,os,re,sys
R=Path(__file__).resolve().parents[2];E=R/'handover/arkhdev_r5/evidence_optional'
SERIAL='df286ab3';PKG='com.arkhdev.kineticpendulum'
rows=[]
def run(name,args,timeout=420):
    start=datetime.datetime.now(datetime.timezone.utc).isoformat()
    cmd=['adb','-s',SERIAL]+args
    try:
        p=subprocess.run(cmd,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=timeout)
        body=p.stdout+p.stderr;code=p.returncode
    except subprocess.TimeoutExpired as ex:
        body='HOST_TIMEOUT '+str(ex.timeout);code=-1
    (E/(name+'.txt')).write_text(body,encoding='utf-8')
    row={'name':name,'command':cmd,'exit_code':code,'utc':start,'log':name+'.txt'}
    if 'INSTRUMENTATION_RESULT' in body:
        row['result_lines']=[x for x in body.splitlines() if x.startswith(('INSTRUMENTATION_RESULT:','INSTRUMENTATION_FAILED','INSTRUMENTATION_CODE:'))]
        row['reported_failure']=bool(re.search(r'"(?:status|result)"\s*:\s*"FAIL',body)) or 'INSTRUMENTATION_FAILED' in body
    rows.append(row);(E/'physical_commands.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
    print(name,code,body[-350:].replace('\n',' '),flush=True)
    return body,code
def instrument(name,runner,mode=None,timeout=420):
    args=['shell','am','instrument','-w','-r']
    if mode:args+=['-e','mode',mode]
    return run(name,args+[PKG+'.test/com.kineticmusic.pendulum.'+runner],timeout)
if __name__=='__main__':
    _,code=run('device_identity',['shell','getprop','ro.product.model']);assert code==0
    run('device_sdk',['shell','getprop','ro.build.version.sdk'])
    run('device_page_size',['shell','getconf','PAGE_SIZE'])
    qa=R/'handover/arkhdev_r5/Kinetic_ARKHDEV_R5_DEMO_QA.apk';assert qa.is_file()
    cfg=(R/'app/build/generated/source/buildConfig/debug/com/kineticmusic/pendulum/BuildConfig.java').read_text()
    assert 'ADMOB_DEMO_ONLY = true' in cfg and all(x in cfg for x in ['3940256099942544/2247696110','3940256099942544/1033173712','3940256099942544/9257395921'])
    _,code=run('install_demo',['install','-r','-t',str(qa)],180);assert code==0
    _,code=run('install_instrumentation',['install','-r','-t',str(R/'app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk')],180);assert code==0
    instrument('data_snapshot_after_update','OptimizedUiVerification','snapshot')
    instrument('identity_core_provider','IdentityMigrationVerification')
    for mode in ['identity_links','settings','locales','layouts','camera']:
        instrument('ui_'+mode,'OptimizedUiVerification',mode)
    instrument('native_audio_wav_mp4','PrivacyRegressionVerification',timeout=420)
    instrument('recordings_pipeline','FinalMonetizationVerification','face_pairs',timeout=600)
    instrument('data_snapshot_after_qa','OptimizedUiVerification','snapshot')
    run('recent_runtime_logs',['logcat','-d','-v','epoch','-t','10000','Ads08BR1:I','Ads08B:D','AndroidRuntime:E','*:S'],60)
    run('device_metadata_after',['shell','dumpsys','package',PKG],60)
    print('QA sequence finished. Inspect assertion JSON, skips and failures; shell exit alone is not PASS.',flush=True)
