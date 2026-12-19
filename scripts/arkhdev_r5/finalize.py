from pathlib import Path
import json,hashlib,csv,zipfile,collections,xml.etree.ElementTree as ET,datetime,re,subprocess,sys
from preflight import inventory,sha
from preferences_integrity import stream
R=Path(__file__).resolve().parents[2];H=R/'handover/arkhdev_r5';E=H/'evidence_optional';D=R/'docs/reports/arkhdev_r5'
def dump(path,data):path.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf-8')
def writecsv(path,rows,fields):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def load(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def result(name):return stream(E/(name+'.txt'))
if __name__=='__main__':
    a=load(H/'AAB_VERIFICATION.json');assert a['status']=='TECHNICAL_RELEASE_CANDIDATE_PASS'
    builds=load(E/'final_signed_commands.json');builds=[builds] if isinstance(builds,dict) else builds
    assert all(x['exit_code']==0 for x in builds)
    tests=[];unique=set()
    for module in ['app','music']:
        for p in sorted((R/module/'build/test-results').glob('*/TEST-*.xml')):
            root=ET.parse(p).getroot();tests.append({'module':module,'task':p.parent.name,'suite':root.get('name'),**{k:int(root.get(k,'0')) for k in ['tests','failures','errors','skipped']}})
            for t in root.findall('testcase'):unique.add((module,t.get('classname'),t.get('name')))
    assert len(unique)==227 and sum(x['failures']+x['errors']+x['skipped'] for x in tests)==0
    lint={}
    for variant in ['debug','release']:
        issues=ET.parse(R/f'app/build/reports/lint-results-{variant}.xml').getroot().findall('issue')
        lint[variant]={'errors':sum(x.get('severity') in ['Error','Fatal'] for x in issues),'warnings':sum(x.get('severity')=='Warning' for x in issues),'warning_ids':dict(collections.Counter(x.get('id') for x in issues))}
        assert lint[variant]['errors']==0
    summary={'unique_test_cases':len(unique),'test_invocations':sum(x['tests'] for x in tests),'unique_suite_classes':len(set((x['module'],x['suite']) for x in tests)),'suite_invocations':len(tests),'failures':0,'errors':0,'skips':0,'suites':tests,'lint':lint}
    dump(E/'test_lint_summary.json',summary)
    qa=load(E/'physical_commands.json');assert all(x['exit_code']==0 and not x.get('reported_failure',False) for x in qa)
    qa_hash=a['artifacts']['qa_apk']['sha256']
    for name in ['ui_identity_links','ui_settings','ui_locales','ui_layouts','ui_camera']:
        assert result(name)['installed_apk_sha256']==qa_hash and result(name)['status'].startswith('PASS')
    assert result('identity_core_provider')['status'].startswith('PASS')
    raw=(E/'native_audio_wav_mp4.txt').read_text(encoding='utf-8-sig')
    regression=json.loads(next(x.split('privacy_regression=',1)[1] for x in raw.splitlines() if 'INSTRUMENTATION_RESULT: privacy_regression=' in x))
    assert regression['result']=='PASS' and regression['qa_exports_created']==regression['qa_exports_removed']==2
    recordings=result('recordings_pipeline');assert recordings['status'].startswith('PASS') and len(recordings['cases'])==4
    before=result('data_snapshot_before')['snapshot'];after=result('data_snapshot_after_qa')['snapshot']
    assert before['count']==after['count'] and before['creations_digest']==after['creations_digest']
    preferences=load(E/'preferences_integrity.json');assert preferences['all_nonlanguage_preferences_identical_to_baseline_proven']
    protected_before=load(E/'protected_before.json');protected_after=inventory(Path(r'D:\PROJECT\KINETIC_PENDULUM'))
    assert protected_before==protected_after,'Protected source changed'
    privacy_before=(E/'privacy_filter_metadata_before.txt').read_text(encoding='utf-8-sig')
    privacy_after=(E/'privacy_filter_metadata_after.txt').read_text(encoding='utf-8-sig')
    assert privacy_before==privacy_after,'Protected Privacy Filter metadata changed'
    protection={'protected_root':r'D:\PROJECT\KINETIC_PENDULUM','source_files':len(protected_before),'all_before_after_sizes_and_sha256_equal':True,'source_before_inventory_sha256':sha(E/'protected_before.json'),'creations_before':before['count'],'creations_after':after['count'],'creations_digest_unchanged':True,'nonlanguage_preferences_identical_proven':True,'language_note':'Baseline stored zh-Hant; framework locale is system default []. Existing API33+ MainActivity mirrors framework locale to stored empty tag. Read-only full-message hash proof verifies every nonlanguage preference unchanged.','privacy_filter_metadata_unchanged':True,'privacy_filter_source_key_install_data_listing_operations':False,'git':'NO_GIT_REPO; read-only git status failed as expected; no init/commit/push/reset/clean'}
    dump(E/'preservation_verification.json',protection)
    # Only genuine SDK ledger rows from this FINAL exact-APK run. Generic SDK
    # impressions are not assigned a format without an explicit placement_id.
    start=int(datetime.datetime.fromisoformat(qa[0]['utc']).timestamp()*1000)
    ledger=[]
    for line in (E/'recent_runtime_logs.txt').read_text(encoding='utf-8-sig').splitlines():
        if 'Ads08BR1' not in line or '{' not in line:continue
        try:row=json.loads(line[line.index('{'):])
        except json.JSONDecodeError:continue
        if row.get('timestamp',0)>=start:ledger.append(row)
    dump(E/'ads_callback_ledger_final.json',ledger)
    counts=collections.Counter((x.get('placement_id',''),x['event']) for x in ledger)
    adrows=[]
    for (p,event),count in sorted(counts.items()):
        observations=[x for x in ledger if x.get('placement_id','')==p and x['event']==event]
        def stamp(value):return datetime.datetime.fromtimestamp(value/1000,datetime.timezone(datetime.timedelta(hours=7))).isoformat()
        adrows.append({'placement':p or 'UNATTRIBUTED_DIAGNOSTIC','event':event,'count':count,'first_timestamp_jakarta':stamp(min(x['timestamp'] for x in observations)),'last_timestamp_jakarta':stamp(max(x['timestamp'] for x in observations)),'reasons':' | '.join(sorted(set(x.get('reason','') for x in observations))),'device':'df286ab3 / 24069PC21G / API36','build':'FINAL DEBUG / DEMO UNITS','consent_eligible_values':str(sorted(set(bool(x.get('eligible')) for x in observations))),'no_fill':'Callback error code retained verbatim; absence is not inferred as no-fill','evidence':'evidence_optional/ads_callback_ledger_final.json'})
    writecsv(D/'04_ADS_QA_MATRIX.csv',adrows,['placement','event','count','first_timestamp_jakarta','last_timestamp_jakarta','reasons','device','build','consent_eligible_values','no_fill','evidence'])
    callbacks={p:{ev:count for (pl,ev),count in counts.items() if pl==p} for p in sorted(set(x[0] for x in counts)) if p}
    dump(E/'ads_summary_final.json',callbacks)
    ui=load(E/'ui_smoke_result.json') if (E/'ui_smoke_result.json').is_file() else {'status':'NOT_TESTED'}
    play=H/'icon/Kinetic_ARKHDEV_PLAY_ICON_512.png';icon={'path':str(play),'bytes':play.stat().st_size,'sha256':sha(play)}
    def artifact(k):
        x=a['artifacts'][k];return f"`{x['path']}` | {x['bytes']:,} bytes | SHA-256 `{x['sha256']}`"
    signature=a['R5_signature_investigation'];signer=signature['independent_verifier']
    report=f'''# FINAL R5 — PARTIAL · OWNER UAT PENDING

**TECHNICAL_RELEASE_CANDIDATE_PASS; OWNER_UAT_PENDING.** 18 November 2026, Asia/Jakarta. Local source finalization, signed release and official bundle validation pass. No Google Play upload or account/listing/dashboard change was performed. This is a signed technical release candidate, not Google Play approval. No build/signature/bundle-validation blocker remains; the separate owner/runtime/serving gates below remain open.

## Implementation and identity

Workspace: `D:\\PROJECT\\KINETIC_PENDULUM_ARKHDEV_NEW_APP`. Application ID `{a['package']}`; internal namespace `{a['namespace']}`; developer **Arkh Dev**; support `akrh.dev08@gmail.com`; policy `https://sites.google.com/view/privacypolicykineticmusicpendu`. Version `{a['version_name']}` / code `{a['version_code']}`, min SDK {a['min_sdk']}, target/compile SDK {a['target_sdk']}. Code was not increased merely for a local rebuild; Play uniqueness was not checked without Console access.

The two packaged informational assets now describe actual Composer/Songs, optional on-device Hand/Face cameras, recordings, WAV/MP4, UMP/ads and optional telemetry. Current Settings reads open-source notices and native Privacy & Data; compatibility assets are retained without invented Terms. Unreferenced draft/legal-review labels were removed from eight locale sets. Fresh source/compiled release/asset audits find zero targeted old identity/demo-unit/placeholder values. Technical resource IDs such as `alpha_info`, graphics alpha values, translation-review comments and historical documents are explicitly outside that user-facing-text count.

Firebase JSON was kept local and validated against the package and generated debug/release resources. Project `{a['firebase_project_id']}`, public Android app ID `{a['firebase_google_app_id']}`. The full JSON/API key was never printed or put in DELTA. AdMob App ID `{a['admob_app_id']}`; Native `{a['production_units'][0]}`, Interstitial `{a['production_units'][1]}`, App Open `{a['production_units'][2]}`. Actual optimized release DEX has all three production units and no demo units/old IDs. Physical QA uses demo units only and retains the owner App ID for UMP; production release was not installed for ad QA. No banner was added.

R8 minify/resource shrink remain enabled with actual release mapping/resources. Release is non-debuggable, not testOnly, backup disabled; correct FileProvider authority `{a['package']}.recordings`; camera optional, no microphone permission. Live UMP eligibility, privacy-generation/lifecycle/unsafe-route guards, cold-only App Open, recording completion, 15-second fullscreen floor and interstitial cap8/hour were retained. Save/Share never depends on an ad impression. Music, camera, export, Room schema, preference schemas and pinned dependencies were not redesigned.

## Icon

Edited the existing first-party SVG using the owner's supplied PNG as reference. Upper-right gap, raised halo pivot, refined weight/highlight, magenta/violet left arc and cyan right arc preserve the pendulum identity. One SVG derives the shared Home/onboarding mark, real adaptive launcher foreground/black background, correct legacy density silhouettes and opaque sRGB 512 Play icon. API33 monochrome has corresponding vector geometry in separate variants. Core radius32.025dp is inside the guaranteed33dp adaptive safe zone; 48/72/192/512 previews and circle/squircle/rounded masks were inspected. No text/watermark or competitor/Privacy Filter art was added.

Play icon: `{icon['path']}` | {icon['bytes']:,} bytes | SHA-256 `{icon['sha256']}`.

Master/before-after/size/mask previews: `handover/arkhdev_r5/icon/`. `store_listing/assets/app_icon_512.png` also updated. **Existing feature graphic and all eight historical listing screenshots still show the old small header logo**; audited only, intentionally not rewritten/published per scope. They need a future listing consistency refresh before use. Existing screenshots are not claimed as R5 native captures.

## Executed validation

- Initial clean build exit0; initial task set exit0 in16m42s. It was superseded after physical inspection found the separate Home Canvas logo and legacy launcher shape warnings. Final task set exit0 in4m20s: `gradlew.bat --no-daemon --console=plain :music:test testDebugUnitTest :app:testReleaseUnitTest lintDebug lintRelease assembleDebug assembleDebugAndroidTest assembleRelease bundleRelease -PkineticAdmobDemoOnly=false`. Every requested task is recorded in the command log; a task set shares process exit0, not fabricated independent command exits.
- {summary['unique_test_cases']} unique cases, {summary['test_invocations']} final suite invocations of test cases (96 app debug +96 app release +131 music), {summary['unique_suite_classes']} unique suite classes;0 failures/errors/skips. Historical R3 results are not used as fresh R5 passes.
- Lint debug/release:0 errors each; {lint['debug']['warnings']}/{lint['release']['warnings']} warnings. Detailed IDs in optional `test_lint_summary.json`. No suppression/baseline change. Two legacy API26 monochrome notices remain although API33 variants supply monochrome; other warnings include preexisting unused resources, API/dependency/style/storage suggestions. SDK XML-version and existing Kotlin/deprecation notices are retained. Dependencies were not upgraded to silence them.
- Official bundletool validate exit0; final merged bundle manifest/config/resources inspected; ZIP CRC/duplicate/path checks pass. `{a['native_libraries']}` native libraries across {', '.join(a['ABIs'])}: ELF16KB static alignment PASS; bundle PAGE_ALIGNMENT_16K PASS; release APK zipalign16KB PASS. **Runtime16KB NOT_TESTED**: physical POCO page size4096.
- Actual final debug APK installed with `adb -s df286ab3 install -r -t`: POCO model24069PC21G, API36. Identity/Firebase/provider/save-reopen-rename-delete, Settings policy/About/contact,8 locale switches,360/393dp ×font1.0/1.3, Hand/Face real-camera/model readiness, AudioTrack, WAV30s ({regression['wav_frames']:,} frames) and MP415s (720×1280/30fps,450 video frames, AVC/AAC48k stereo) pass bounded assertions. Two native regression exports were created and only those exact URIs removed.
- Four final CameraX/mux recordings (Face first/second, Hand first/second) passed with synthetic musical controls, real camera frames and nonzero audio; optical gesture correctness remains NOT_TESTED. Fullscreen observations: {sum(bool(x['fullscreen_observed']) for x in recordings['cases'])}; recorded SDK impression deltas: {sum(x['sdk_impression_delta'] for x in recordings['cases'])}. Actual guard outcomes are in the callback matrix; a CLOCK skip is not an impression.
- Additional actual UI smoke: `{ui['status']}`; detail `evidence_optional/ui_smoke_result.json`. External Play/Open dispatch is distinguished from owner listening/complete playback. Sharesheets are opened without selecting a recipient or sending content.
- Final native bounded audio sample: writeErrors={regression['audio']['writeErrors']}, underruns={regression['audio']['underruns']}, observed peak={regression['audio']['peak']:.6f}; no acoustic listening/latency/no-distortion guarantee. Live FPS is not re-certified by this branding phase.

## Signing investigation

Existing JKS `D:\\PROJECT\\KEYSTORES\\kinetic_arkhdev_upload.jks`, alias `kinetic_arkhdev_upload`; no key regenerated. Hidden owner input used only transient process environment and was cleared. Final AAB certificate SHA-256 **{a['signing_fingerprint']}**, EXACT MATCH.

`jarsigner -verify -verbose -certs` exit{signature['jarsigner_verify_exit']}; strict exit{signature['jarsigner_strict_exit']}, explicitly not a clean strict exit0. Self-signed/untrusted JDK certificate-chain and absent trusted timestamp warnings remain. Separately, AGP puts MANIFEST.MF at index{signer['manifest_entry_index']} of{signer['total_entries']}: streaming JarInputStream sees no initial manifest and verifies0 payloads; random-access JarFile verifies **all{signer['signed_payload_entries']} payloads**, each pinned to the owner certificate. Official bundletool validates the unmodified AAB. No signed ZIP reorder/rezip/byte editing. Full distinction and official provenance: `02_SIGNING_INVESTIGATION.md`; commands/exit codes/public certificate output and independent verifier are external evidence.

## Preservation, limits and gates

Protected original `D:\\PROJECT\\KINETIC_PENDULUM`: all{len(protected_before)} source files match captured sizes/SHA-256 before/after. Privacy Filter installed-package code/version/install timestamps match exactly; no source/key/install/data/listing operation targeted it. Existing new-package creation count{before['count']} and full row digest remain identical. The older three creations from prior phases are not newly claimed as inspected in this package; no old-app data was touched.

DataStore's raw byte hash changed from baseline because existing API33+ MainActivity mirrors the framework system-default language into storage. A read-only, exact full-message baseline hash match proves baseline stored `zh-Hant` while final stored tag is empty/system default; every other preference value is identical. This was disclosed, not mislabeled as byte-identical or silently restored from an unrelated backup. Framework app locale was restored to system default; favorites/FPS/onboarding were not reset.

One initial Settings harness assertion failed while a genuine demo App Open covered the UI. The test helper now uses SDK Back dismissal only; exact-final-APK rerun passed. Initial failed/superseded logs are preserved. An initial icon audit assumed PNG byte equality; AAPT2 recompression/profile stripping and RGB canonicalization under26 fully transparent pixels invalidate that assumption. Corrected validation requires identical decoded opaque pixels, exact alpha and every visible foreground RGB value; it passes. No app/bundle bytes were patched to satisfy a test.

Owner optical Hand/Face, subjective icon approval/listening, long WAV/MP4 playback, camera denial/revoke matrix where not executed, actual offline/reconnect, full regional UMP/serving, all-language proofreading, accessibility, runtime16KB and encrypted keystore backup/restore remain separate gates. No global volume/display/network setting was mutated. AVD preflight started briefly then exited before QA; all claimed runtime tests are physical USB, not emulator evidence.

`PLAY_UPLOAD_AUTHORIZED=false`; `PLAY_ACCOUNT_ELIGIBILITY=UNRESOLVED`; `ADMOB_STORE_ASSOCIATION=UNVERIFIED`; `KEYSTORE_BACKUP=OWNER_ACTION_PENDING`. Developer eligibility requires official resolution; icon changes do not fix eligibility. No Play/Console/login/track/listing/upload operation occurred.

## Deliverables and integrity

AAB: {artifact('aab')}

DEMO QA APK: {artifact('qa_apk')}

Release APK (static evidence only; do not install for ad QA): {artifact('release_apk')}

Lean changed/new-only source ZIP: `handover/arkhdev_r5/Kinetic_ARKHDEV_R5_LEAN_DELTA.zip`. Byte size/SHA-256, CRC, duplicate/traversal, exact manifest membership and every payload hash are in external `handover/arkhdev_r5/DELIVERY_INTEGRITY.json` to avoid circular hashes. DELTA contains source/resources/production icon, concise reports and verification JSON; no APK/AAB/JKS/password/Firebase JSON/user database/cache/raw media or bulk evidence. No file deletions. Per-file inventory: `DELTA_MANIFEST.csv`; full scoped source diff: `ALL_CHANGES.csv`; optional evidence: `EVIDENCE_INDEX.csv`. The payload manifest excludes its own self-hash, which is checked separately by integrity JSON.

Indonesian owner checklist: `07_OWNER_UAT_CHECKLIST_ID.md`. Git: NO_GIT_REPO; no init/commit/push/reset/clean. **STOP — AWAIT OWNER REVIEW.**
'''
    (D/'R5_FINAL_OWNER_HANDOVER.md').write_text(report,encoding='utf-8')
    (H/'R5_FINAL_OWNER_HANDOVER.md').write_text(report,encoding='utf-8')
    # Capture only essential optional evidence, not isolated browser caches.
    evidence=[]
    for p in sorted(E.rglob('*')):
        if p.is_file() and not any(x in p.parts for x in ['chrome_icon_profile','__pycache__']):evidence.append({'path':p.relative_to(R).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
    for p in sorted((H/'icon').glob('*.png')):
        evidence.append({'path':p.relative_to(R).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
    writecsv(D/'EVIDENCE_INDEX.csv',evidence,['path','bytes','sha256'])
    before_files=load(E/'active_before.json');now=inventory(R)
    skip_report_names={'DELTA_MANIFEST.csv','ALL_CHANGES.csv'}
    changes=[]
    for path,meta in sorted(now.items()):
        if path.startswith('docs/reports/arkhdev_r5/') and Path(path).name in skip_report_names:continue
        if path not in before_files or before_files[path]!=meta or path=='scripts/arkhdev_r5/preflight.py':
            changes.append({'path':path,'action':'ADD' if path not in before_files or path=='scripts/arkhdev_r5/preflight.py' else 'MODIFY',**meta,'reason':'R5 authorized source/icon/report/tooling'})
    for path in before_files:
        if path not in now:changes.append({'path':path,'action':'DELETE','bytes':0,'sha256':'','reason':'Deletion detected'})
    assert not any(x['action']=='DELETE' for x in changes),'No source file deletions authorized'
    assert not any(x['path'].endswith(('google-services.json','.jks','.keystore','local.properties')) for x in changes),'Sensitive/local file entered source delta'
    for p in [H/'AAB_VERIFICATION.json',H/'R5_FINAL_OWNER_HANDOVER.md',play,H/'icon/kinetic_music_mark_master.svg']:
        changes.append({'path':p.relative_to(R).as_posix(),'action':'ADD','bytes':p.stat().st_size,'sha256':sha(p),'reason':'Required concise R5 handover / production icon'})
    fields=['path','action','bytes','sha256','reason']
    writecsv(D/'ALL_CHANGES.csv',changes,fields)
    payload=changes+[{'path':(D/'ALL_CHANGES.csv').relative_to(R).as_posix(),'action':'ADD','bytes':(D/'ALL_CHANGES.csv').stat().st_size,'sha256':sha(D/'ALL_CHANGES.csv'),'reason':'Scoped source diff index'}]
    writecsv(D/'DELTA_MANIFEST.csv',payload,fields)
    manifest_path=(D/'DELTA_MANIFEST.csv').relative_to(R).as_posix()
    archive=H/'Kinetic_ARKHDEV_R5_LEAN_DELTA.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for row in payload:z.write(R/row['path'],row['path'])
        z.write(D/'DELTA_MANIFEST.csv',manifest_path)
    with zipfile.ZipFile(archive) as z:
        names=z.namelist();assert z.testzip() is None
        assert len(names)==len(set(n.lower() for n in names))
        assert all(not n.startswith(('/','\\')) and ':' not in n and '..' not in Path(n).parts and '\\' not in n for n in names)
        assert set(names)==set(x['path'] for x in payload)|{manifest_path}
        for row in payload:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256'] and len(z.read(row['path']))==row['bytes']
        assert hashlib.sha256(z.read(manifest_path)).hexdigest()==sha(D/'DELTA_MANIFEST.csv')
    integrity={'zip':str(archive),'bytes':archive.stat().st_size,'sha256':sha(archive),'crc':'PASS','duplicates':'PASS','path_traversal':'PASS','manifest_membership':'PASS','per_payload_size_sha256':'PASS','manifest_self_hash_external':sha(D/'DELTA_MANIFEST.csv'),'entries':len(payload)+1,'actions':dict(collections.Counter(x['action'] for x in payload)),'removals':[],'protected_baseline':protection,'artifacts':a['artifacts'],'play_icon':icon,'owner_gate':'PENDING','git':'NO_GIT_REPO; NO UNAUTHORIZED GIT OPERATIONS'}
    dump(H/'DELIVERY_INTEGRITY.json',integrity)
    print(json.dumps({k:v for k,v in integrity.items() if k not in ['protected_baseline','artifacts']},indent=2))
