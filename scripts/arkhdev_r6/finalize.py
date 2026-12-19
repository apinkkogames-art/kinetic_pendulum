from pathlib import Path
import sys,json,hashlib,csv,io,zipfile,re,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[2];H=R/'handover/arkhdev_r6_fast_ads';E=H/'evidence_optional';D=R/'docs/reports/arkhdev_r6'
sys.path.insert(0,str(R/'scripts/arkhdev_r5'))
from preflight import inventory,sha
def read(p):
    b=p.read_bytes();return b.decode('utf-16') if b.startswith((b'\xff\xfe',b'\xfe\xff')) else b.decode('utf-8-sig')
def write(p,s): p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding='utf-8')
def csvwrite(p,rows,fields):
    stream=io.StringIO(newline='');w=csv.DictWriter(stream,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows);write(p,stream.getvalue())
def trace(body):
    out=[]
    for line in body.splitlines():
        m=re.search(r'Ads08BR1\s*:\s*(\{.*)',line)
        if m:
            try:out.append(json.loads(m[1]))
            except ValueError:pass
    return out
def snapshot(p):return json.loads(re.search(r'INSTRUMENTATION_RESULT: stream=(\{.*)',read(p))[1])['snapshot']
def line(path,needle):return next(i for i,s in enumerate((R/path).read_text(encoding='utf-8').splitlines(),1) if needle in s)
a=json.loads((H/'AAB_VERIFICATION.json').read_text());q=json.loads((E/'sdk_demo_results.json').read_text())
debug=json.loads(read(E/'debug_build_status.json'));release=json.loads(read(E/'final_release_command.json'))
assert debug['exit_code']==release['exit_code']==0
tests={}
for variant in ['Debug','Release']:
    sums={k:0 for k in ['tests','failures','errors','skipped']}
    for p in (R/f'app/build/test-results/test{variant}UnitTest').glob('TEST-*.xml'):
        node=ET.parse(p).getroot()
        for k in sums:sums[k]+=int(node.get(k,0))
    assert sums['tests']>0 and sums['failures']==sums['errors']==sums['skipped']==0
    lint=ET.parse(R/f'app/build/reports/lint-results-{variant.lower()}.xml').getroot()
    sums['lint_errors']=sum(n.get('severity') in ('Error','Fatal') for n in lint)
    sums['lint_warnings']=sum(n.get('severity')=='Warning' for n in lint)
    assert sums['lint_errors']==0
    tests[variant]=sums
write(E/'test_lint_summary.json',json.dumps(tests,indent=2))
baseline=json.loads((E/'active_before.json').read_text());protected=json.loads((E/'protected_before.json').read_text())
protected_now=inventory(Path(r'D:\PROJECT\KINETIC_PENDULUM'))
assert protected==protected_now,'Protected original workspace changed'
before=snapshot(E/'data_before.txt');after=snapshot(E/'data_after.txt')
installed=json.loads(re.search(r'INSTRUMENTATION_RESULT: stream=(\{.*)',read(E/'data_after.txt'))[1])
assert installed['installed_apk_sha256']==q['apk_sha256']==a['artifacts']['qa_apk']['sha256']
assert before==after,'Existing creations/preferences changed; investigate before delivery'
preservation={'protected_original_files':len(protected),'protected_original_sizes_and_sha256':'PASS',
              'owner_creation_count':after['count'],'owner_creations_digest_unchanged':True,'preferences_raw_hash_unchanged':True,
              'existing_old_app_three_creations':'NOT_INSPECTED_OR_TOUCHED','owner_snapshot_before':before,'owner_snapshot_after':after,
              'git':'NO_GIT_REPO','git_operations':[],'data_clear_or_uninstall':False,'history_or_consent_reset':False}
write(E/'preservation_result.json',json.dumps(preservation,indent=2))
events=[]
events.append({'scenario':'R6_FIRST_EVER_NATIVE','apk_sha256':q['apk_sha256'],
               'placement_id':'AO-02','event':'NOT_RUN','reason':'PRESERVE_EXISTING_OWNER_DATA;JVM_EXCLUSION_TEST_PASS'})
for label,name in [('BASELINE_COLD','baseline_cold_callbacks.txt'),('BASELINE_HAND','baseline_hand_callbacks.txt')]:
    for ev in trace(read(E/name)):
        if ev.get('placement_id') in ('AO-02','IN-05','IN-06'):
            events.append(dict(ev,scenario=label,apk_sha256='df53fcfd9dba9748712c37b93f1659bc84394568b92483799313c0df0f3e1e64'))
for case in q['cases']:
    for ev in case.get('events',[]):events.append(dict(ev,scenario=case['case'],apk_sha256=q['apk_sha256']))
    if case['case'].startswith('WARM'):
        events.append({'scenario':case['case'],'apk_sha256':q['apk_sha256'],'pid':case['pid_after'],
                       'placement_id':'AO-02','event':'WARM_RETURN_ZERO_FULLSCREEN' if case['status']=='PASS' else 'WARM_RETURN_FAIL',
                       'reason':'SAME_PID_NO_SHOW_ATTEMPT_SHOW_OR_IMPRESSION' if case['status']=='PASS' else 'SEE_SDK_RESULTS'})
for ev in q.get('recording_events',[]):
    if ev.get('placement_id') in ('AO-02','IN-05','IN-06','INVENTORY'):
        events.append(dict(ev,scenario='R6_RECORDINGS',apk_sha256=q['apk_sha256']))
fields=['scenario','apk_sha256','pid','timestamp','elapsed_ms','placement_id','event','reason','route','eligible','foreground','safe_surface',
        'ad_age_ms','since_last_fullscreen_ms','interstitial_impressions_last_hour','clock_block_remaining_ms','journal_same_boot','startup_remaining_ms','opportunity_id']
csvwrite(H/'R6_ADS_EVENT_MATRIX.csv',events,fields)
callbacks=q.get('recording_events',[])
recordings=q.get('recordings',{}).get('cases',[])
proof={}
for module,placement in [('hand','IN-05'),('face','IN-06')]:
    ev=[x for x in callbacks if x.get('placement_id')==placement]
    proof[module]={k:sum(x['event']==event for x in ev) for k,event in [('verified','VERIFIED_RECORDING'),('shows','PRESENTED'),('impressions','SDK_IMPRESSION'),('dismissals','SDK_DISMISSED')]}
    proof[module]['skips']=[x['reason'] for x in ev if x['event']=='OPPORTUNITY' and x['reason']!='NONE']
cold=[x for x in q['cases'] if x['case'].startswith('COLD')]
warm=[x for x in q['cases'] if x['case'].startswith('WARM')]
skip=next((x for x in recordings if x.get('controlled_no_ready')),None)
eligible_pass=(len(cold)==2 and all(x['status']=='PASS' for x in cold+warm) and
               all(proof[m]['shows']>=1 and proof[m]['impressions']>=1 and proof[m]['dismissals']>=1 for m in proof) and
               skip is not None and skip.get('save_share_destination_available') and not skip.get('fullscreen_observed') and
               skip.get('sdk_impression_delta')==0 and 'NOT_READY' in proof['hand']['skips'])
adstatus='ADS_DEMO_PASS' if eligible_pass else 'ADS_PARTIAL'
write(E/'callback_verdict.json',json.dumps({'status':adstatus,'proof':proof,'native_first_ever':q['first_ever_native'],
      'controlled_skip':skip,'overall':'PARTIAL_OWNER_AND_NATIVE_FIRST_EVER_PENDING'},indent=2))
ap='app/src/main/java/com/kineticmusic/pendulum/ads/AdPolicy.kt'
ao='app/src/main/java/com/kineticmusic/pendulum/ads/AdsOrchestrator.kt'
qa='app/src/androidTest/java/com/kineticmusic/pendulum/FinalMonetizationVerification.kt'
sig=a['signature'];ind=sig['independent_verifier']
artifact_lines='\n'.join(f"- {k}: `{v['path']}` | {v['bytes']:,} bytes | SHA-256 `{v['sha256']}`" for k,v in a['artifacts'].items())
summary=f'''# R6 FAST ADS — PARTIAL · OWNER UAT PENDING

18 November 2026, Asia/Jakarta. **{a['status']} · {adstatus}**.
One final signed production release build; DEMO QA only installed on physical POCO.
`PLAY_UPLOAD_AUTHORIZED=false`. Account eligibility remains unresolved.

## Diagnosis and bounded change

- **CONFIRMED App Open suppression on baseline R5:** cold PID25812, creative ready
  within approximately2.55s, official consent eligible, opportunity `CLOCK`, zero
  SDK show/impression. Baseline Hand PID17250: real verified CameraX/mux output,
  preloaded creative age10828ms, opportunity `CLOCK`, destination available.
  Both are supported by the new baseline callback captures, not inference from
  unit-test totals. Face used the same policy, but its individual pre-patch skip
  is **LIKELY**, not newly measured in R6 baseline.
- **CONFIRMED persisted guard:** baseline boot55 matches current boot55;
  elapsed monotonic time advanced from153956576ms to154530490ms; no rollback or
  reboot was observed. `inFlight=false` at R6 entry; prior recovery deadline
  `blockedUntil=1794941397188` is retained. The initial journal summary and live
  CLOCK callback agree. Source {ap}:{line(ap,'private val rollbackUntil')}
  and {ap}:{line(ap,'if (now < rollbackUntil)')} apply that deadline.
  A previous interrupted fullscreen **or boot/clock recovery** can create it;
  the exact original trigger is **LIKELY prior interrupted SDK fullscreen**,
  not conclusively reconstructed. The R5 report records a real App Open covering
  its first Settings test. No claim of a current clock rollback is made.
- **CONFIRMED QA lifecycle defect:** the former recording runner waited only15s
  for startup/Home without dismissing an App Open. Finishing a runner in-flight
  can create legitimate recovery on its next process. The runner now observes
  SDK fullscreen and dismisses it before recording work at
  {qa}:{line(qa,'finalizeWait { vm.state.value.route')}.
  That fixes test sequencing; it does not establish the exact historical guard trigger.
- **No production ads behavior defect was confirmed.** The seven compared startup/
  ads classes were byte identical to the pre-migration baseline. R6 retains
  production policy, cache/preload, consent, first-ever exclusion, cold-only4s,
  15s impression floor, cap8/h and output deduplication. No90s recording clock
  is added. The existing recovery expired by real time; no history was erased,
  guard disabled or preference reset. Production code changes are QA-only event
  diagnostics and official SDK show-failure code propagation, including
  {ao}:{line(ao,'clock_block_remaining_ms')}.

## Actual SDK evidence on exact R6 QA binary

Physical POCO model24069PC21G, API36; not an emulator. Exact QA SHA-256
`{q['apk_sha256']}`. PID, process launch, monotonic and wall timestamps and
official show/impression/dismiss callbacks are in `R6_ADS_EVENT_MATRIX.csv` and
external `sdk_demo_results.json`/callback logs.

- Cold processes: {json.dumps([{'case':c['case'],'pid':c['pid'],'status':c['status'],'show_ms':c['prepare_to_show_ms'],'shows':c['sdk_shows'],'impressions':c['sdk_impressions']} for c in cold])}.
- Warm returns: {json.dumps([{'case':c['case'],'status':c['status'],'events':len(c['fullscreen_events'])} for c in warm])}.
- Official recording callbacks: `{json.dumps(proof)}`.
- Controlled no-ready: `{json.dumps(skip)}`. Only the QA-loaded DEMO cache was
  destroyed for that case, after recording started; consent/history/cap/clocks
  were unchanged. Destination remains available and no late show is requested.
- Native first-ever fresh install: **NOT RUN**, preserving owner data.
  First-ever exclusion has executed JVM coverage; no native first-ever PASS is
  claimed. Real optical gesture correctness and owner listening are outside this
  synthetic-control QA; CameraX/video/audio/mux verification actually executed.
  In the matrix `safe_surface` describes passive preload/Native safety; a verified
  recording uses its separately checked natural completion boundary for fullscreen.
  A false passive-surface flag on a verified recording is not itself an UNSAFE skip.
- QA wrapper initially encountered UiAutomator exit137 while instrumentation owned
  accessibility. The inspected official SDK header was used for dismissal and the
  same instrumentation run continued to completion; cold/recording tests were not
  repeated. Its retained wrapper error is not an app failure or SDK impression.
  An initial static-verifier assertion incorrectly looked for manifest App ID in
  resources.pb; it was corrected to use the actual parsed bundle manifest, which
  already contained the required App ID. The same signed bundle was reverified;
  no artifact byte edits or second release build occurred.

## Build, identity and signing

- Debug targeted ads/privacy tests: {tests['Debug']['tests']}; release regression
  tests: {tests['Release']['tests']}. Both zero failures/errors/skips. Debug and
  release lint0 errors, warnings{tests['Debug']['lint_warnings']}/{tests['Release']['lint_warnings']}.
  Exact commands and exits0 in optional evidence; no full UI/music re-audit.
- Package `com.arkhdev.kineticpendulum`, version0.1.0/code2, min29/target36.
  Existing Firebase JSON hash unchanged and generated IDs match. Manifest
  permissions/provider unchanged. Release `debuggable=false`, `testOnly=false`,
  R8 minify/resource shrink ON. Actual release DEX has all three production units;
  final DEX/resources contain no DEMO unit. App ID `{a['admob_app_id']}`;
  units `{json.dumps(a['production_units'])}`. Native placement unchanged.
- Official bundletool1.18.3 validate PASS, ZIP CRC/duplicate/unsafe-path PASS,
  jarsigner verify exit{sig['jarsigner_verify_exit']}; strict exit{sig['jarsigner_strict_exit']}.
  Self-signed/untrusted-chain/no trusted timestamp notices remain. Streaming
  JarInputStream ordering limitation is separately recorded. Independent JarFile
  payload verification: `{json.dumps(ind)}`. Bundle bytes were never reordered.
- Existing upload certificate SHA-256 `{a['signing_fingerprint']}` — MATCH.
  Owner entered credentials only through hidden terminal input; transient
  environment cleared by helper. No new/reset/rotated key.
-20 actual native libraries pass static ELF16KB alignment; bundle PAGE_ALIGNMENT_16K
  and release APK zipalign16KB PASS. **16KB runtime NOT_TESTED**.

## Preservation, delivery and remaining gates

Protected original workspace: {len(protected)} files match before/after sizes
and SHA-256. Existing new-package owner creation count{after['count']}, full
creation digest and raw preferences hash unchanged. Historical three creations
in old application were not inspected or touched. No schema/music/camera/mux/
export/design/locale/permission/Native change. No unrelated app operation.

{artifact_lines}

Lean DELTA: `handover/arkhdev_r6_fast_ads/Kinetic_ARKHDEV_R6_LEAN_DELTA.zip`.
Exact bytes/SHA-256/CRC/membership/per-file hashes in `DELIVERY_INTEGRITY.json`;
manifest `docs/reports/arkhdev_r6/DELTA_MANIFEST.csv`. No deletions; only listed
changed/new source, QA helpers and concise reports. APK/AAB/keys/Firebase JSON/
databases/cache/raw media/logs excluded. Optional evidence remains at
`handover/arkhdev_r6_fast_ads/evidence_optional/`, indexed outside DELTA.

Owner checklist `docs/reports/arkhdev_r6/07_OWNER_UAT_CHECKLIST_ID.md`.
Remaining: owner cold/Hand/Face ad UAT, native first-ever, production serving/
consent regions, real optical/listening and runtime16KB. No guarantee of ad fill.
Git **NO_GIT_REPO**, no init/commit/push/reset/clean. No Play/dashboard/upload.
**STOP — AWAIT OWNER REVIEW.**

Official integration reference checked for SDK callback/consent semantics:
[App Open single-load](https://developers.google.com/admob/android/next-gen/app-open/single-load),
[UMP eligibility](https://developers.google.com/admob/android/next-gen/privacy).
'''
write(D/'R6_ADS_FIX_SUMMARY.md',summary);write(H/'R6_ADS_FIX_SUMMARY.md',summary)
write(H/'SHA256SUMS.txt','\n'.join(f"{v['sha256']}  {Path(v['path']).name}  {v['bytes']} bytes" for v in a['artifacts'].values())+'\n')
now=inventory(R)
changes=[]
for path,meta in now.items():
    if path.startswith('scripts/arkhdev_r6/') or path.startswith('docs/reports/arkhdev_r6/'):
        if path.endswith('DELTA_MANIFEST.csv'):continue
        changes.append(dict(path=path,action='ADD',reason='R6 QA, diagnosis, handover',**meta))
    elif path not in baseline or baseline[path]!=meta:
        changes.append(dict(path=path,action='ADD' if path not in baseline else 'MODIFY',reason='R6 bounded ads diagnostics or targeted QA',**meta))
deleted=[p for p in baseline if p not in now]
assert not deleted,deleted
allowed_main={'app/src/main/java/com/kineticmusic/pendulum/ads/AdsOrchestrator.kt','app/src/main/java/com/kineticmusic/pendulum/ads/GoogleDemoAds.kt',
              'app/src/test/java/com/kineticmusic/pendulum/ads/AdPolicyTest.kt','app/src/androidTest/java/com/kineticmusic/pendulum/FinalMonetizationVerification.kt'}
assert all(x['path'] in allowed_main or x['path'].startswith(('scripts/arkhdev_r6/','docs/reports/arkhdev_r6/')) for x in changes),changes
for p in [H/'R6_ADS_FIX_SUMMARY.md',H/'R6_ADS_EVENT_MATRIX.csv',H/'AAB_VERIFICATION.json',H/'SHA256SUMS.txt']:
    changes.append(dict(path=p.relative_to(R).as_posix(),action='ADD',reason='R6 concise delivery metadata',bytes=p.stat().st_size,sha256=sha(p)))
changes.sort(key=lambda x:x['path'])
manifest=D/'DELTA_MANIFEST.csv';csvwrite(manifest,changes,['path','action','bytes','sha256','reason'])
target=H/'Kinetic_ARKHDEV_R6_LEAN_DELTA.zip'
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
    for row in changes:z.write(R/row['path'],row['path'])
    z.write(manifest,manifest.relative_to(R).as_posix())
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None
    paths=z.namelist();assert len(paths)==len(set(x.casefold() for x in paths))
    assert all('..' not in Path(p).parts and not p.startswith(('/','\\')) and ':' not in p for p in paths)
    assert set(paths)=={x['path'] for x in changes}|{manifest.relative_to(R).as_posix()}
    for row in changes:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
integrity={'status':'PASS','zip_crc':'PASS','duplicate_path_traversal':'PASS','manifest_membership':'PASS','per_payload_hashes':'PASS',
           'manifest_self_hash_separate':sha(manifest),'zip':{'path':str(target),'bytes':target.stat().st_size,'sha256':sha(target)},
           'add':sum(x['action']=='ADD' for x in changes),'modify':sum(x['action']=='MODIFY' for x in changes),'delete':0,
           'preservation':preservation,'technical_status':a['status'],'ads_status':adstatus,'owner_uat':'PENDING'}
write(H/'DELIVERY_INTEGRITY.json',json.dumps(integrity,indent=2))
evidence=[{'path':p.relative_to(H).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in E.rglob('*') if p.is_file()]
csvwrite(H/'EVIDENCE_INDEX.csv',evidence,['path','bytes','sha256'])
print(json.dumps({'technical':a['status'],'ads':adstatus,'tests':tests,'delta':integrity['zip'],'counts':{k:integrity[k] for k in ['add','modify','delete']}},indent=2))
