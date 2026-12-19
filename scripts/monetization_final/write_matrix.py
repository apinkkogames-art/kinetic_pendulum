"""Build an honest scenario matrix from captured evidence; never drives a device."""
from pathlib import Path
import json,csv
R=Path(__file__).resolve().parents[2];E=R/'handover/monetization_final/evidence_optional';D=R/'docs/reports/monetization_final'
qa=json.loads((E/'qa_isolation_audit_pre4s.json').read_text());cold=json.loads((E/'cold_process/results.json').read_text())
recordings=json.loads((E/'recordings_final.json').read_text());ledger=json.loads((E/'recording_callback_ledger.json').read_text())
columns=['scenario','status','evidence_type','apk_sha256','serial_masked','model_api','package','signer_sha256','initial_pid','current_pid','cold_warm','ump_geography','eligible','request_load_ready','show_attempt','official_show','official_impression','dismiss_fail','since_last_fullscreen_ms','recording_id_pseudonym','duration_us','bytes','expected_actual_reason','evidence','logical_coverage']
rows=[]
def row(scenario,status='NOT_TESTED',evidence_type='PHYSICAL_NOT_EXECUTED',**kw):
 x=dict(scenario=scenario,status=status,evidence_type=evidence_type,apk_sha256=qa['sha256'],serial_masked='******b3',model_api='POCO 24069PC21G / API36 / arm64 / page4096',package=qa['package'],signer_sha256=qa['certificate_sha256'],ump_geography='NONE',expected_actual_reason='No physical result inferred from logical/source evidence',logical_coverage='See fresh JVM results; not physical impression proof')
 x.update(kw);rows.append(x)
early=json.loads((E/'cold_pre_timeout_candidate/results.json').read_text())
first=early['rows'][0]
row('AO-01','PASS','EARLIER_CANDIDATE_FRESH_SANDBOX',apk_sha256=early['apk_sha256'],initial_pid=first['pid'],current_pid=first['pid'],cold_warm='GENUINE_NEW_PID',official_show=0,official_impression=0,expected_actual_reason='Fresh disposable QA first-ever; FIRST_LAUNCH; owner package untouched',evidence='cold_pre_timeout_candidate/results.json')
row('AO-02','PASS','EARLIER_CANDIDATE_FRESH_SANDBOX',apk_sha256=early['apk_sha256'],initial_pid=first['pid'],current_pid=first['pid'],official_show=0,official_impression=0,expected_actual_reason='Onboarding skip then same process; no App Open',evidence='cold_pre_timeout_candidate/results.json')
for i,c in enumerate(x for x in cold['rows'] if x.get('kind')):
 skips=[z['reason'] for z in c['startup_events'] if z['event']=='SKIPPED']
 row('AO-03' if i<2 else 'AO-04','SUPERSEDED_PRE4S','PRE4S_REAL_PROCESS_CALLBACKS',initial_pid='',current_pid=c['pid'],cold_warm='GENUINE_NEW_PID',eligible='actual UMP in event ledger',official_show=c['sdk_app_open_shows'],official_impression=c['sdk_app_open_impressions'],expected_actual_reason='Cold opportunity implemented; no positive impression; '+','.join(skips),evidence=f'cold_process/cold_{i+1}_callbacks.txt')
for c in cold['rows']:
 if 'away_seconds' in c:
  row('AO-05',c['status'],'FINAL_APK_REAL_PROCESS_CALLBACKS',initial_pid=c['initial_pid'],current_pid=c['current_pid'],cold_warm='SAME_PID_WARM',official_show=0,official_impression=0,expected_actual_reason=f"Return after {c['away_seconds']}s; zero App Open events",evidence='cold_process/results.json')
row('AO-06');row('AO-07','PARTIAL','FINAL_APK_ACTIVITY_RECREATION',expected_actual_reason='Actual 8 app-locale switches/recreation; no rotation/standby proof',evidence='locales_result.json')
for case in ['AO-08','AO-09','AO-10','AO-11','AO-12']:
 row(case,'PARTIAL' if case in ['AO-09','AO-12'] else 'NOT_TESTED',expected_actual_reason={'AO-08':'Logical close/late-load tests; no actual late App Open creative returned','AO-09':'4 distinct final cold PIDs vs 6 same-PID warm returns; no OS-kill simulation','AO-10':'No forced physical offline/no-fill; no blocked UI in observed startup','AO-11':'Full EEA/US/revoke not executed; actual NONE-region UMP eligible','AO-12':'Coordinator TTI 440/509/517/551ms; no matched fresh baseline; no false ad wait'}[case],evidence='cold_process/results.json')
ops=[x for x in ledger if x['event']=='OPPORTUNITY' and str(x.get('opportunity_id','')).startswith('recording:')]
scenario_ids=[['IN-H1'],['IN-H2'],['IN-F1','IN-HF'],['IN-F2'],['IN-FH']]
for i,(op,media) in enumerate(zip(ops,recordings['cases'])):
 events=[x for x in ledger if x.get('opportunity_id')==op['opportunity_id']]
 verified=[x for x in ledger if x['event']=='MEDIA_VERIFIED' and x['timestamp']<=op['timestamp']]
 import re
 size=re.search(r'bytes=(\d+)',verified[-1]['reason']).group(1) if verified else ''
 loads=[x for x in ledger if x['event']=='LOADED_INTERSTITIAL' and x['timestamp']<=op['timestamp']]
 for case in scenario_ids[i]:
  row(case,'PASS_FIXTURE','REAL_CAMERA_MUX_AND_OFFICIAL_SDK_SYNTHETIC_MUSICAL_INPUT',initial_pid=6147,current_pid=6147,cold_warm='SAME_PROCESS_RECORDING',eligible=op['eligible'],request_load_ready=f"Actual SDK loaded @{loads[-1]['elapsed_ms'] if loads else 'see ledger'}; age={op['ad_age_ms']}ms",show_attempt=sum(x['event']=='SHOW_ATTEMPT' for x in events),official_show=sum(x['event']=='PRESENTED' for x in events),official_impression=sum(x['event']=='SDK_IMPRESSION' for x in events),dismiss_fail='SDK_DISMISSED',since_last_fullscreen_ms=op['since_last_fullscreen_ms'],recording_id_pseudonym=op['opportunity_id'],duration_us=media['duration_us'],bytes=size,expected_actual_reason='NONE; actual valid new MP4. Synthetic controls; NOT optical. First Hand of final run retained 2 earlier impressions.',evidence='recordings_final.json; recording_callback_ledger.json')
def read_ledger(p):
 raw=p.read_bytes();text=raw.decode('utf-16') if raw[:2] in [b'\xff\xfe',b'\xfe\xff'] else raw.decode('utf-8-sig');out=[]
 for line in text.splitlines():
  if 'Ads08BR1:' in line:
   try:out.append(json.loads(line.split('Ads08BR1:',1)[1]))
   except ValueError:pass
 return out
cap=read_ledger(E/'recording_cap_callbacks.txt');(E/'recording_cap_callback_ledger.json').write_text(json.dumps(cap,indent=2))
cap_ops=[x for x in cap if x['event']=='OPPORTUNITY' and str(x.get('opportunity_id','')).startswith('recording:')]
if cap_ops:
 c=cap_ops[-1];assert c['reason']=='CAP' and c['interstitial_impressions_last_hour']==8
 row('IN-CAP','PASS_FIXTURE','REAL_VERIFIED_RECORDING_PERSISTED_8_IMPRESSIONS',current_pid=c['pid'],eligible=c['eligible'],show_attempt=0,official_show=0,official_impression=0,since_last_fullscreen_ms=c['since_last_fullscreen_ms'],recording_id_pseudonym=c['opportunity_id'],expected_actual_reason='CAP=8 survived process/app-update/module changes; valid output preserved; no 9th impression',evidence='recording_cap_result.json; recording_cap_callback_ledger.json')
for case in ['IN-AO','IN-15','IN-NOFILL','IN-RETRY','IN-AUTO','IN-FAIL','IN-DUP','IN-PROTECT','IN-REVOKE','IN-EARLY','IN-POLICY']:
 row(case,expected_actual_reason={'IN-AO':'Logical App Open→recording16/89 passed; no physical cold App Open impression available','IN-15':'All-format <15/exact15 tests passed; physical <15 case not forced','IN-NOFILL':'Unit missing-creative case; no forced SDK no-fill','IN-RETRY':'Unit next-file recovery; no forced physical load failure','IN-AUTO':'Unit valid auto-stop eligibility; physical duration-limit not rerun','IN-FAIL':'Unit nonnatural/unsafe events; physical canceled/empty not rerun','IN-DUP':'Unit persistent dedup; real 5 unique event IDs; same-file UI callbacks not rerun','IN-PROTECT':'No show before MEDIA_VERIFIED in successful fixture trace; not every editor/dialog/permission state exercised','IN-REVOKE':'Consent generation tests passed; no physical UMP revoke form execution','IN-EARLY':'Logical closed window/dedup; no physical missing-creative late arrival','IN-POLICY':'5 final genuine SDK impressions at ~33–36s pairing intervals; cap8 physically blocks next recording. Optical repeated-user journey not reviewed'}[case])
for case,file in [('REG-CORE','core_result.json'),('REG-LAYOUTS','layouts_result.json'),('REG-LOCALES','locales_result.json')]:
 x=json.loads((E/file).read_text());assert x['status'].startswith('PASS')
 row(case,'PASS','FINAL_APK_UI_ASSERTIONS',expected_actual_reason=json.dumps(x['cases'],ensure_ascii=False),evidence=file)
bounded=json.loads((E/'app_open_bounded/results.json').read_text())
for b in bounded['rows']:
 if b['case'].startswith('COLD'):
  row('AO-03' if b['case']=='COLD_1' else 'AO-04',b['status'],'FINAL_4S_APK_OFFICIAL_SDK_COLD',apk_sha256=bounded['apk_sha256'],current_pid=b['pid'],cold_warm='GENUINE_NEW_PID',eligible=True,show_attempt=b['show_attempts'],official_show=b['official_shows'],official_impression=b['official_impressions'],dismiss_fail='OFFICIAL_DISMISSED',expected_actual_reason='Owner-approved <=4s readiness window; one show/impression before interactive Home',evidence='app_open_bounded/results.json')
 else:
  row('AO-05',b['status'],'FINAL_4S_APK_SAME_PID_WARM',apk_sha256=bounded['apk_sha256'],initial_pid=b['initial_pid'],current_pid=b['current_pid'],cold_warm='SAME_PID_WARM',official_show=0,official_impression=0,expected_actual_reason='Warm return1s: no new App Open',evidence='app_open_bounded/results.json')
bar=json.loads((E/'loading_bar_smoke.json').read_text())
row('AO-FINAL-LOADING-BAR','PASS','FINAL_BAR_APK_REAL_UI_AND_OFFICIAL_SDK',apk_sha256=bar['apk_sha256'],current_pid=bar['pid'],cold_warm='GENUINE_NEW_PID',eligible=True,official_show=bar['official_show'],official_impression=bar['official_impression'],expected_actual_reason='Real Lottie + indeterminate magenta bar visually inspected; additional real App Open show/impression; official header arrow dismissed',evidence='loading_bar_smoke.json; loading_bar_startup.png; loading_bar_callbacks.txt')
row('REG-16KB-RUNTIME' ,expected_actual_reason='Physical PAGE_SIZE4096; no verified16KB runtime environment')
row('REG-OPTICAL-AND-LISTENING',expected_actual_reason='Owner genuine optical/musical and speaker/headphone listening decisions are not inferred from fixtures')
with (D/'04_POCO_USB_DEMO_QA_MATRIX.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=columns);w.writeheader();w.writerows(rows)
print('Wrote',len(rows),'scenario rows; unknown physical scenarios remain explicit')
