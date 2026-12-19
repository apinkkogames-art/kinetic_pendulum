"""Exact R6 DEMO APK, official SDK callbacks only. No guard/history reset.
Waits for the existing recovery deadline using real elapsed time. No ad click.
"""
from pathlib import Path
import subprocess,time,json,hashlib,re,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[2];H=R/'handover/arkhdev_r6_fast_ads';E=H/'evidence_optional'
A=['adb','-s','df286ab3'];P='com.arkhdev.kineticpendulum'
APK=H/'Kinetic_ARKHDEV_R6_ADS_DEMO_QA.apk'
results={'apk_sha256':hashlib.file_digest(APK.open('rb'),'sha256').hexdigest(),
         'model':'24069PC21G','api':36,'first_ever_native':'NOT_RUN_PRESERVE_EXISTING_OWNER_DATA','cases':[]}
def adb(*args,check=True,timeout=45):
    p=subprocess.run(A+list(args),capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=timeout)
    if check: assert p.returncode==0,(args[:3],p.returncode)
    return p.stdout.strip()
def save(): (E/'sdk_demo_results.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
def pid(): return adb('shell','pidof',P,check=False)
def visible(): return any('mCurrentFocus' in s and P+'/' in s and 'AdActivity' in s for s in adb('shell','dumpsys','window').splitlines())
def logs(process): return adb('logcat','-d','--pid='+str(process),'-v','epoch','-s','Ads08BR1','Ads08B','AdsR6','Privacy08A','AndroidRuntime')
def events(body):
    rows=[]
    for line in body.splitlines():
        m=re.search(r'Ads08BR1\s*:\s*(\{.*)',line)
        if m:
            try: rows.append(json.loads(m[1]))
            except ValueError: pass
    return rows
def guard_remaining():
    root=ET.fromstring(adb('shell','run-as',P,'cat','shared_prefs/ads_08b_safety.xml'))
    v={n.get('name'):n.get('value',n.text) for n in root};h=json.loads(v['history'])
    assert not h.get('inFlight'), 'Never kill a live fullscreen or erase its journal'
    now=int(v['checkpoint'])+int(float(adb('shell','cat','/proc/uptime').split()[0])*1000)-int(v['elapsed'])
    return max(0,h.get('blockedUntil',0)-now)
def dismiss_official():
    # Header accessibility nodes only, never creative/CTA content.
    if not visible():return True
    try:
        adb('shell','uiautomator','dump','/sdcard/kinetic_r6_ad_close.xml')
    except (AssertionError,subprocess.TimeoutExpired):
        # An instrumentation UiAutomation can own the accessibility connection.
        # Only an exact inspected SDK header match permits coordinate dismissal.
        from PIL import Image,ImageChops,ImageStat
        import io
        reference=E/'sdk_ad_close_only.png'
        if reference.exists():
            expected=Image.open(reference).convert('RGB')
            current=Image.open(io.BytesIO(subprocess.check_output(A+['exec-out','screencap','-p']))).convert('RGB')
            box=(850,150,1190,240)
            if current.size==expected.size and max(ImageStat.Stat(ImageChops.difference(current.crop(box),expected.crop(box))).mean)<1:
                adb('shell','input','tap','1148','192');return True
        adb('shell','input','keyevent','4');return False
    try: tree=ET.fromstring(adb('shell','cat','/sdcard/kinetic_r6_ad_close.xml'))
    except ET.ParseError:return False
    for n in tree.iter('node'):
        official=(n.get('resource-id')=='close-button' and any(c.get('text')=='Continue to app' for c in n.iter('node')))
        official=official or n.get('content-desc','').lower() in ('close ad','close interstitial ad')
        if official:
            icons=[c for c in n.iter('node') if c.get('class') in ('android.widget.Image','android.widget.ImageView')]
            b=list(map(int,re.findall(r'\d+',(icons[-1] if icons else n).get('bounds',''))))
            if len(b)==4:
                adb('shell','input','tap',str((b[0]+b[2])//2),str((b[1]+b[3])//2));return True
    adb('shell','input','keyevent','4') # SDK Back only; never click an unrecognized node.
    return False
def cold(index):
    assert not visible(), 'Dismiss SDK fullscreen before process stop'
    adb('shell','am','force-stop',P);assert not pid()
    launch=adb('shell','am','start','-W','-a','android.intent.action.MAIN','-c','android.intent.category.LAUNCHER','-n',P+'/com.kineticmusic.pendulum.MainActivity')
    process=pid();time.sleep(5)
    if visible():
        time.sleep(3);dismiss_official()
        deadline=time.monotonic()+60
        while visible() and time.monotonic()<deadline:
            time.sleep(2);dismiss_official()
        assert not visible(), 'Official dismissal pending; do not kill in-flight process'
    body=logs(process);(E/f'cold_{index}_callbacks.txt').write_text(body,encoding='utf-8')
    ev=[e for e in events(body) if e.get('placement_id')=='AO-02']
    shows=[e for e in ev if e['event']=='PRESENTED'];impressions=[e for e in ev if e['event']=='SDK_IMPRESSION']
    prepared=next((e['elapsed_ms'] for e in ev if e['event']=='COLD_ELIGIBLE'),None)
    attempt=next((e['elapsed_ms'] for e in ev if e['event']=='SHOW_ATTEMPT'),None)
    row={'case':f'COLD_{index}','pid':process,'launch':launch,'genuine_process':True,'events':ev,
         'sdk_shows':len(shows),'sdk_impressions':len(impressions),'prepare_to_show_ms':None if attempt is None or prepared is None else attempt-prepared}
    row['status']='PASS' if len(shows)==len(impressions)==1 and attempt-prepared<4000 else 'PARTIAL'
    results['cases'].append(row);save();print('COLD',index,row['status'],flush=True)
    before=int(time.time()*1000);initial=pid()
    adb('shell','input','keyevent','3');time.sleep(1)
    adb('shell','am','start','-n',P+'/com.kineticmusic.pendulum.MainActivity');time.sleep(2)
    warm=[e for e in events(logs(initial)) if e.get('timestamp',0)>=before and e.get('placement_id')=='AO-02' and e['event'] in ('SHOW_ATTEMPT','PRESENTED','SDK_IMPRESSION')]
    row={'case':f'WARM_{index}','pid_before':initial,'pid_after':pid(),'fullscreen_events':warm,'status':'PASS' if pid()==initial and not warm and not visible() else 'FAIL'}
    results['cases'].append(row);save();print('WARM',index,row['status'],flush=True)
if __name__=='__main__':
    assert adb('shell','getprop','ro.product.model')=='24069PC21G'
    cfg=(R/'app/build/generated/source/buildConfig/debug/com/kineticmusic/pendulum/BuildConfig.java').read_text()
    assert 'ADMOB_DEMO_ONLY = true' in cfg and '2977279147214946~7758690533' in cfg
    assert all(s in cfg for s in ['3940256099942544/9257395921','3940256099942544/1033173712','3940256099942544/2247696110'])
    while (remaining:=guard_remaining())>0:
        print('Existing legitimate recovery remaining seconds:',round(remaining/1000),flush=True)
        time.sleep(min(30,remaining/1000+.5))
    print('Recovery deadline naturally expired; no history mutation.',flush=True)
    cold(1);time.sleep(16);cold(2)
    assert not visible()
    cmd=A+['shell','am','instrument','-w','-r','-e','mode','r6_minimal',P+'.test/com.kineticmusic.pendulum.FinalMonetizationVerification']
    with (E/'recordings_pipeline.txt').open('w',encoding='utf-8') as out:
        proc=subprocess.Popen(cmd,stdout=out,stderr=subprocess.STDOUT,text=True)
        deadline=time.monotonic()+420;ad_since=None
        while proc.poll() is None:
            assert time.monotonic()<deadline,'Recording QA timeout; inspect device before ending process'
            if visible():
                if ad_since is None:ad_since=time.monotonic()
                if time.monotonic()-ad_since>8:dismiss_official()
            else:ad_since=None
            time.sleep(2)
    body=(E/'recordings_pipeline.txt').read_text(encoding='utf-8')
    match=re.search(r'INSTRUMENTATION_RESULT: stream=(\{.*)',body)
    assert match,'No instrumentation result'
    data=json.loads(match[1]);results['recordings']=data
    (E/'recordings_callbacks.txt').write_text(logs(data['pid']),encoding='utf-8')
    results['recording_events']=events((E/'recordings_callbacks.txt').read_text())
    save();print('RECORDINGS',data.get('status'),flush=True)
    assert not visible(),'No process end with live fullscreen'
    snapshot=adb('shell','am','instrument','-w','-r','-e','mode','snapshot',P+'.test/com.kineticmusic.pendulum.OptimizedUiVerification',timeout=90)
    (E/'data_after.txt').write_text(snapshot,encoding='utf-8')
    adb('shell','rm','-f','/sdcard/kinetic_r6_ad_close.xml') # This QA-created hierarchy only.
    print('Exact DEMO QA completed. Inspect official callback matrix; no owner UAT inferred.',flush=True)
