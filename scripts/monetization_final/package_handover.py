"""Generate final reports and a lean, hash-verified DELTA. No Git/device/publishing."""
from pathlib import Path
import json,csv,hashlib,zipfile,xml.etree.ElementTree as ET,re
R=Path(__file__).resolve().parents[2];H=R/'handover/monetization_final';E=H/'evidence_optional';D=R/'docs/reports/monetization_final'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def info(p):return dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p))
def write(name,text): (D/name).write_text(text,encoding='utf-8')
audit=json.loads((H/'PRODUCTION_AAB_INTEGRITY.json').read_text())
assert audit['technical_aab_valid'] and audit['runtime_ad_callsite_review']=='PASS_STATIC_DEX_AND_MAPPING'
aab=audit['artifact'];apk=audit['optional_static_only_apk'];qa=json.loads((E/'qa_isolation_audit.json').read_text())
bounded=json.loads((E/'app_open_bounded/results.json').read_text());assert all(x['status']=='PASS' for x in bounded['rows'])
bar=json.loads((E/'loading_bar_smoke.json').read_text());assert bar['visual'].startswith('PASS')
tests=audit['tests'];lint=audit['lint'];sig=audit['signature'];native=audit['native_16k']
write('05_FULL_REGRESSION_SECURITY_AND_RELEASE_TESTS.md',f'''# Build, regression and release checks

Final release: {tests['tests']} app+music cases, {tests['failures']} failures, {tests['errors']} errors. Execution provenance is in PRODUCTION_AAB_INTEGRITY.json: app release checks are fresh for this final source; music results are reused UP_TO_DATE with unchanged music source, after successful execution earlier in this task. A failed/cancelled intermediate build is not final validation. The pre-4s candidate was cancelled when the owner changed policy; the later signed pre-bar candidate was superseded when the owner requested the loading bar.

Final lint: {lint['Error']} errors, {lint['Fatal']} fatal, {lint['Warning']} warnings. Historical baseline had113 warnings; old warnings are not concealed. The external lint comparison identifies changes relative to the preserved pre-final report. The APK/AAB were built with actual R8/minify and resource shrinking, current mapping/configuration/resources, embedded mapping equality and Firebase upload tasks disabled. Pinned JDK17/Gradle8.14.3/AGP8.13.2/GMA1.6.0/UMP4.0.0/FirebaseBoM35.2.0 are retained.

POCO24069PC21G/API36 actual physical checks: Play/Pause, Save/Reopen, WAV30s and MP415s UI success; MP4 controller performs native inspection before SUCCESS. Four actual360/393dp x1.0/1.3 configurations and eight locale switches passed before the narrow startup-only follow-ups. Five CameraX/synth/mux fixture recordings produced five real SDK Interstitial shows/impressions/dismissals; all four pairings were33-36s. At persisted8/hour a further verified Hand MP4 returned CAP with zero impression. Final bounded startup produced real cold App Open callbacks on two new PIDs and no same-PID warm events; the loading-bar APK produced an additional real cold show/impression and a visually inspected Lottie/bar screenshot. Exact build hashes are kept separate per scenario. Owner instructed completed core/recording POCO checks be retained without repeated broad QA.

Camera/music fixture inputs are synthetic; actual optical hand/face performance and speaker/headphone acceptance are NOT inferred. Bounded fixture audio diagnostics had0 underruns/0 write errors, render p95 about4.54ms and nonzero safe PCM peaks; this is not a listening verdict. Full regional EEA/US forms, forced no-fill/show-failure/revoke/auto-limit, long exports, all-screen proofreading/accessibility and actual16KB runtime remain limited/not tested as stated in CSV. Physical page size4096.

Main installed owner package was never uninstalled, cleared, updated, launched for production advertising or read through run-as. QA used `.monetizationqa`, verified debug certificate and official demo units. The later owner dummy-data permission was not used to erase main data. No Room/composition/media schema change, destructive migration, owner composition/favorite overwrite, Firebase JSON change, production SDK QA request/click, global device setting change or Git command was performed. Private main records were not logically inspected; preservation is based on untouched main sandbox and baseline source/asset hashes, not an invented database snapshot. QA-created data remains confined to known QA scope. Existing first-party assets/synth/renderer/export profile are preserved.

The thin magenta loading bar is indeterminate, with a preparation label in the eight existing locales; no fabricated percentage. Its relative width/wrapping/height was inspected for360/393dp and1.0/1.3 font, with one actual final loading screenshot. Earlier four-configuration runs were not rerun or relabeled as final-bar screenshots. Translations are new draft UI copy, not professional proofreading.

Static16KB: {native['native_library_count']} actual libraries, PT_LOAD alignment/congruence and PAGE_ALIGNMENT_16K; equivalent APK DEX/native and zipalign passed.16KB_RUNTIME_NOT_TESTED. No Play/AdMob/Firebase account update or upload occurred.
''')
write('06_PRODUCTION_AAB_INDEPENDENT_AUDIT.md',f'''# Production AAB independent static audit

PRODUCTION AAB TECHNICAL: PASS. This is a new signed binary from the final4s startup plus loading-bar source, not the old baseline relabeled. Not installed/launched for production ad QA.

- AAB: `{aab['path']}` | {aab['bytes']} bytes | SHA256 `{aab['sha256']}`.
- Static-only APK: `{apk['path']}` | {apk['bytes']} bytes | SHA256 `{apk['sha256']}`. DO NOT INSTALL for QA.
- Package com.kineticmusic.pendulum; versionCode2/versionName0.1.0; min29/target36; debuggable=false/testOnly=false.
- Upload certificate `{sig['certificate_sha256']}`; existing pendulum_upload JKS only. Independent verifying JarFile reads every {sig['signed_payload_entries']} signed payload entry; certificate pinned. ZIP CRC/casefold/path check, bundletool validate, jarsigner, APK apksigner and16KB zipalign pass. Self-signed/no trust-chain/timestamp warnings are disclosed, not trust approval.
- Actual manifest/initialization App ID: ca-app-pub-2977279147214946~9380267110.

| Actual optimized active loader | Production unit |
|---|---|
|AppOpenAd / AdRequest|ca-app-pub-2977279147214946/4369668921|
|NativeAdLoader / NativeAdRequest|ca-app-pub-2977279147214946/9127171584|
|InterstitialAd / AdRequest|ca-app-pub-2977279147214946/1142684447|

Actual DEX register/constructor/format mapping proof is external `production_runtime_path_review.json`, `production_dex_callsite_windows.json` and mapping excerpts. Generated BuildConfig alone was not treated as callsite proof. Production flags: ADS_TEST_ENABLED=false, ADS_QA_DIAGNOSTICS=false, ADS_ENABLED=true, FIREBASE_CONFIGURED=true, ADMOB_DEMO_ONLY=false, UMP_DEBUG_GEOGRAPHY=NONE, no app-configured test-device IDs. QA DEX uses official demo units and contains zero occurrences of these three production units. Main local Firebase config was only read; generated/compiled resource comparison retains booleans, no secret values in delivery.

All20 native libraries pass static16KB headers and match the corresponding APK;64-bit ABI retained.16KB runtime not proven on4096-page POCO. R8 mapping embedded in AAB equals local mapping; resource shrinking is enabled. Final APK/AAB DEX/native payload equality passes.

VERSION_CODE_CONSOLE_UNVERIFIED: code2 retained per owner prompt; check all Play tracks before upload. If already used, rebuild with a supported higher code based on actual Console evidence. Upload certificate is not a claim about Google's distribution certificate. Console association, actual published messages, app-ads.txt crawler, listing/Data Safety/legal readiness and owner release acceptance are external gates. PLAY_UPLOAD_NOT_PERFORMED; READY_TO_PUBLISH_NOT_CLAIMED.
''')
write('08_IMPLEMENTATION_AND_DELIVERY_REPORT.md',f'''# FINAL MONETIZATION - PARTIAL overall / technical AAB PASS

15 November2026, Asia/Jakarta. Owner authorized the complete master task, then approved the4s maximum cold startup window, requested an indeterminate loading bar and stopped repeated broad POCO QA. Those instructions were followed. No next phase or Play publication was started.

| Independent gate | Result |
|---|---|
|IMPLEMENTATION|PASS: cold process-only App Open with approved4s ceiling; every verified recording evaluated once; no90s recording gate; loading bar|
|POCO PHYSICAL DEMO ADS QA|PASS for actual official SDK callbacks/core scope; PARTIAL for full optical/regional matrix|
|COOLDOWN REMOVAL|PASS: all4 recording pairings at33-36s, ready creatives, official impressions; persisted8/hour CAP proven|
|APP OPEN COLD PROCESS ONLY|PASS: two cold PIDs one show/impression each, same-PID warm zero; extra final-bar cold callback|
|PRODUCTION AAB TECHNICAL|PASS: new signed binary, exact owner units/flags/certificate, independent payload/DEX/native verification|
|PLAY CONSOLE EXTERNAL READINESS|OWNER_ACTION_REQUIRED; versionCode2 uniqueness unverified|
|OWNER UAT / UPLOAD|Completed POCO core scope retained per owner; broader owner/release review pending; PLAY_UPLOAD_NOT_PERFORMED|

Actual changes: process-scoped deadline/dedup, readiness/error/consent fallback, independent Interstitial preload, impression-only pacing/cap, recording exception to90s clocks, exact production/QA build guards, isolated QA sandbox, metadata checks, a Face preset refresh concurrency fix and the localized loading bar. Unit/physical negative evidence and intermediate candidates remain identified; no earlier failed/no-impression startup was retroactively passed.

Preserved: main package/data sandbox, Room v1/composition IDs/favorites,19 animations,20 instruments,8 palettes,12Songs/editor/mixer3layer, synth/renderer, WAV/MP4 profile, all accepted assets and pinned dependencies. Baseline hashes and no-deletion result are in DELIVERY_INTEGRITY.json. No Git commands, init, commit or push.

Final AAB: `{aab['path']}` | {aab['bytes']} bytes | SHA256 `{aab['sha256']}`.
Final DEMO APK: `{qa['path']}` | {qa['bytes']} bytes | SHA256 `{qa['sha256']}`.
Source DELTA, ADD/MODIFY/DELETE, per-file sizes/hashes, ZIP size/hash/CRC/membership and external evidence index are in DELTA_MANIFEST.csv / DELIVERY_INTEGRITY.json. APK/AAB, user data, private config/keys, caches and bulk evidence are excluded from DELTA. Manifest itself is hash-covered externally to avoid a circular self-hash.

Remaining limits are explicit: real optical gestures/listening, full EEA/US/revoke/offline and all-screen/locale/accessibility review, long media and16KB runtime. No production ad display guarantee. Exact owner checklist:07_OWNER_UAT_AND_PLAY_UPLOAD_GATES_ID.md. STOP - AWAIT OWNER REVIEW.
''')
baseline=json.loads((E/'baseline_files.json').read_text());changed=[];missing=[];unchanged=0
cache_path=E/'baseline_verified_cache.json'
cache=json.loads(cache_path.read_text()) if cache_path.exists() else None
if cache and cache['baseline_sha256']==sha(E/'baseline_files.json') and all((R/n).is_file() and [(R/n).stat().st_size,(R/n).stat().st_mtime_ns]==s for n,s in cache['stats'].items()):
 changed=cache['changed'];missing=cache['missing'];unchanged=cache['unchanged']
else:
 for name,old in baseline.items():
  p=R/name
  if not p.is_file():missing.append(name)
  elif sha(p)!=old['sha256']:changed.append(name)
  else:unchanged+=1
assert not missing,missing
expected={
 'app/build.gradle.kts','app/src/androidTest/AndroidManifest.xml',
 *['app/src/main/java/com/kineticmusic/pendulum/'+x for x in ['PendulumApplication.kt','ads/AdPolicy.kt','ads/AdsOrchestrator.kt','ads/AppEntryBoundary.kt','face/FaceStudioController.kt','hand/HandStudioController.kt','ui/PendulumViewModel.kt','ui/PendulumApp.kt']],
 *['app/src/test/java/com/kineticmusic/pendulum/'+x for x in ['ads/AdPolicyTest.kt','ads/AppEntryBoundaryTest.kt','ads/RevisionOpportunityTest.kt','privacy/Phase08aContractTest.kt']]}
assert set(changed)==expected,(set(changed)-expected,expected-set(changed))
payload=set(changed)
for root in ['app/src','music/src','docs','scripts']:
 for p in (R/root).rglob('*'):
  if p.is_file() and '__pycache__' not in p.parts:
   name=p.relative_to(R).as_posix()
   if name not in baseline and name!='docs/reports/monetization_final/DELTA_MANIFEST.csv':payload.add(name)
payload.add('handover/monetization_final/PRODUCTION_AAB_INTEGRITY.json')
for name in payload:
 assert not name.endswith(('.apk','.aab','.zip','.jks','.pem','.p12')) and not any(x in Path(name).parts for x in ['build','.gradle','evidence_optional'])
 assert 'google-services.json' not in name and 'local.properties' not in name
rows=[]
for name in sorted(payload):
 p=R/name;category='REPORT'
 if name.endswith('.kt'):category='TEST' if '/test/' in name or '/androidTest/' in name else 'PRODUCTION_KOTLIN'
 elif name.startswith('scripts/'):category='BUILD_QA_DELIVERY_TOOL'
 elif name.endswith('.gradle.kts'):category='BUILD_CONFIGURATION'
 elif '/res/' in name:category='PRODUCTION_RESOURCE'
 elif name.endswith('AndroidManifest.xml'):category='TEST_MANIFEST'
 rows.append(dict(path=name,action='MODIFY' if name in baseline else 'ADD',classification=category,bytes=p.stat().st_size,sha256=sha(p),reason='Owner-authorized final monetization scope and follow-ups'))
manifest=D/'DELTA_MANIFEST.csv'
with manifest.open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=['path','action','classification','bytes','sha256','reason']);w.writeheader();w.writerows(rows)
manifest_name=manifest.relative_to(R).as_posix();zip_path=H/'Kinetic_Music_Pendulum_MONETIZATION_FINAL_MINIMAL_DELTA.zip'
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for name in sorted(payload|{manifest_name}):z.write(R/name,name)
with zipfile.ZipFile(zip_path) as z:
 assert z.testzip() is None
 names=z.namelist();assert len(names)==len(set(n.casefold() for n in names))
 assert set(names)==payload|{manifest_name}
 assert all(not n.startswith(('/','\\')) and ':' not in n and '..' not in Path(n).parts for n in names)
 for row in rows:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
 assert hashlib.sha256(z.read(manifest_name)).hexdigest()==sha(manifest)
duplicate_basenames=sorted({Path(n).name for n in names if sum(Path(x).name.casefold()==Path(n).name.casefold() for x in names)>1})
evidence=[]
for p in E.rglob('*'):
 if p.is_file() and p.suffix.lower() in ['.json','.txt','.log','.xml','.png'] and 'baseline_red' not in p.parts and 'dex' not in p.parts and '__pycache__' not in p.parts and '_private' not in p.name and p.name!='EVIDENCE_INDEX.json':
  evidence.append(dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)))
(E/'EVIDENCE_INDEX.json').write_text(json.dumps(evidence,indent=2))
integrity=dict(status='PASS_DELIVERY_INTEGRITY',overall='PARTIAL_EXTERNAL_AND_UNTESTED_GATES_EXPLICIT',zip=info(zip_path),manifest=info(manifest),
 counts={a:sum(r['action']==a for r in rows) for a in ['ADD','MODIFY','DELETE']},zip_crc='PASS',duplicate_casefold='PASS',path_traversal='PASS',duplicate_basenames=duplicate_basenames,
 duplicate_basename_note='Locale strings_startup.xml intentionally has one same basename per unique resource directory; no duplicate archive path',manifest_membership='PASS',per_file_hashes='PASS',
 baseline=dict(captured=len(baseline),unchanged=unchanged,authorized_modified=len(changed),deleted=missing,protected_authority_assets_schemas='ALL_HASH_MATCH'),
 production_aab=aab,qa_apk=info(Path(qa['path'])),evidence_index=info(E/'EVIDENCE_INDEX.json'),
 git='NO_GIT_REPO; NO_GIT_COMMANDS',owner_review='PENDING_BROADER_RELEASE_REVIEW_COMPLETED_POCO_SCOPE_RETAINED',play_upload=False,ready_to_publish=False)
(H/'DELIVERY_INTEGRITY.json').write_text(json.dumps(integrity,indent=2))
print(json.dumps({k:integrity[k] for k in ['zip','counts','baseline']},indent=2))
