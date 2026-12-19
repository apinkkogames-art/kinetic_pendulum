"""Read-only checks on freshly built production artifacts. Never installs or initializes SDKs."""
from pathlib import Path
from collections import deque
import hashlib, json, os, re, struct, subprocess, xml.etree.ElementTree as ET, zipfile

R = Path(__file__).resolve().parents[2]
H = R / 'handover/monetization_final'
E = H / 'evidence_optional'
JAVA = str(Path(os.environ['JAVA_HOME']) / 'bin/java.exe')
SDK = Path(os.environ['ANDROID_HOME']) / 'build-tools/36.0.0'
BT = R / 'handover/phase_08c/evidence_optional/bundletool-all-1.18.3.jar'
AAB = H / 'Kinetic_Music_Pendulum_FINAL_MONETIZATION_PRODUCTION_UPLOAD_SIGNED_OWNER_REVIEW.aab'
APK = H / 'Kinetic_Music_Pendulum_FINAL_MONETIZATION_PRODUCTION_STATIC_ONLY.apk'
APP_ID = 'ca-app-pub-2977279147214946~9380267110'
UNITS = dict(APP_OPEN='ca-app-pub-2977279147214946/4369668921',
             NATIVE='ca-app-pub-2977279147214946/9127171584',
             INTERSTITIAL='ca-app-pub-2977279147214946/1142684447')
CERT = '0E90424C7C9BD44548EF35B81A3143F5FECB8AB6D4B9D88E6627EE2C1CC95562'

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def file_info(p):
    return dict(path=str(p), bytes=p.stat().st_size, sha256=sha(p))

def run(name, command):
    result = subprocess.run(command, cwd=R, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding='utf-8', errors='replace')
    (E / name).write_text(result.stdout, encoding='utf-8')
    if result.returncode:
        raise RuntimeError(f'{name}: exit {result.returncode}, inspect evidence')
    return result.stdout

def elf_rows(z):
    rows = []
    for info in z.infolist():
        if not info.filename.endswith('.so'):
            continue
        b = z.read(info)
        assert b[:4] == b'\x7fELF'
        endian = '<' if b[5] == 1 else '>'
        wide = b[4] == 2
        phoff = struct.unpack_from(endian + ('Q' if wide else 'I'), b, 32 if wide else 28)[0]
        size, count = struct.unpack_from(endian + 'HH', b, 54 if wide else 42)
        loads = []
        for i in range(count):
            h = struct.unpack_from(endian + ('IIQQQQQQ' if wide else 'IIIIIIII'), b, phoff+i*size)
            if wide:
                t, flags, off, va, pa, fs, ms, align = h
            else:
                t, off, va, pa, fs, ms, flags, align = h
            if t == 1:
                loads.append(dict(offset=off, vaddr=va, align=align))
        rows.append(dict(path=info.filename, sha256=hashlib.sha256(b).hexdigest(), loads=loads,
                         elf_16k=bool(loads) and all(x['align'] >= 16384 and
                         (x['vaddr']-x['offset']) % 16384 == 0 for x in loads)))
    return rows

def main():
    assert AAB.is_file() and APK.is_file(), 'Wait for secure production build'
    validation = run('bundle_validation.txt', [JAVA, '-jar', str(BT), 'validate', '--bundle='+str(AAB)])
    manifest = run('bundle_manifest.xml', [JAVA, '-jar', str(BT), 'dump', 'manifest', '--bundle='+str(AAB)])
    config = run('bundle_config.json', [JAVA, '-jar', str(BT), 'dump', 'config', '--bundle='+str(AAB)])
    signature = json.loads(run('aab_all_entries_signature.json', [JAVA, str(R/'scripts/final_integration/VerifyBundleSignature.java'), str(AAB)]))
    run('jarsigner_verify.txt', [str(Path(os.environ['JAVA_HOME'])/'bin/jarsigner.exe'), '-verify', str(AAB)])
    apk_signature = run('apk_signature.txt', [str(SDK/'apksigner.bat'), 'verify', '--verbose', '--print-certs', str(APK)])
    assert CERT.lower() in apk_signature.replace(':', '').lower()
    run('apk_zipalign.txt', [str(SDK/'zipalign.exe'), '-c', '-P', '16', '-v', '4', str(APK)])
    run('apk_badging.txt', [str(SDK/'aapt2.exe'), 'dump', 'badging', str(APK)])
    ns = '{http://schemas.android.com/apk/res/android}'
    root = ET.fromstring(manifest); app = root.find('application'); sdk = root.find('uses-sdk')
    metadata = {x.get(ns+'name'): x.get(ns+'value') for x in app.findall('meta-data')}
    identity = dict(package=root.get('package'), versionCode=int(root.get(ns+'versionCode')),
                    versionName=root.get(ns+'versionName'), minSdk=int(sdk.get(ns+'minSdkVersion')),
                    targetSdk=int(sdk.get(ns+'targetSdkVersion')), debuggable=app.get(ns+'debuggable', 'false'),
                    testOnly=app.get(ns+'testOnly', 'false'))
    assert identity == dict(package='com.kineticmusic.pendulum', versionCode=2, versionName='0.1.0',
                            minSdk=29, targetSdk=36, debuggable='false', testOnly='false')
    assert metadata['com.google.android.gms.ads.APPLICATION_ID'] == APP_ID
    for key in ['firebase_analytics_collection_enabled','firebase_crashlytics_collection_enabled',
                'firebase_performance_collection_enabled','google_analytics_adid_collection_enabled']:
        assert metadata[key] == 'false', key
    assert not any('FirebaseInitProvider' in x.get(ns+'name', '') for x in app.findall('provider'))
    bc = R/'app/build/generated/source/buildConfig/release/com/kineticmusic/pendulum/BuildConfig.java'
    text = bc.read_text()
    values = dict(re.findall(r'public static final \w+ (\w+) = (.*);', text))
    assert values['DEBUG'] == 'false'
    expected = dict(ADS_TEST_ENABLED='false', ADS_QA_DIAGNOSTICS='false', FIREBASE_CONFIGURED='true',
                    ADS_ENABLED='true', ADMOB_DEMO_ONLY='false', ADS_AUDIENCE='"GENERAL"',
                    UMP_DEBUG_GEOGRAPHY='"NONE"', UMP_TEST_DEVICES='""', ADMOB_APP_ID='"'+APP_ID+'"')
    for key, value in expected.items():
        assert values[key] == value, (key, values.get(key))
    for key, value in UNITS.items():
        assert values['AD_UNIT_'+key] == '"'+value+'"'
    (E/'release_buildconfig.txt').write_text(text, encoding='utf-8')
    firebase = json.loads((R/'app/google-services.json').read_text(encoding='utf-8'))
    client = next(x for x in firebase['client'] if x['client_info']['android_client_info']['package_name'] == identity['package'])
    generated = ET.parse(R/'app/build/generated/res/processReleaseGoogleServices/values/values.xml').getroot()
    generated = {x.get('name'): x.text for x in generated.findall('string')}
    firebase_expected = dict(google_app_id=client['client_info']['mobilesdk_app_id'],
                             project_id=firebase['project_info']['project_id'],
                             gcm_defaultSenderId=firebase['project_info']['project_number'],
                             google_api_key=client['api_key'][0]['current_key'])
    resources = subprocess.run([str(SDK/'aapt2.exe'), 'dump', 'resources', str(APK)],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8', errors='replace')
    assert resources.returncode == 0
    firebase_checks = {key: dict(generated_matches_owner_config=generated.get(key) == value,
                                compiled_apk_contains_value=value in resources.stdout) for key, value in firebase_expected.items()}
    assert all(all(row.values()) for row in firebase_checks.values())
    (E/'firebase_static_verification.json').write_text(json.dumps(firebase_checks, indent=2))
    mapping = R/'app/build/outputs/mapping/release/mapping.txt'
    configuration = R/'app/build/outputs/mapping/release/configuration.txt'
    resource_usage = R/'app/build/outputs/mapping/release/resources.txt'
    assert mapping.stat().st_size > 0 and configuration.stat().st_size > 0 and resource_usage.stat().st_size > 0
    assert '-dontobfuscate' not in configuration.read_text()
    log = (E/'production_build.log').read_text(encoding='utf-8-sig', errors='replace')
    # Windows PowerShell redirection uses UTF-16; normalize locally for evidence inspection.
    if '\x00' in log:
        log = (E/'production_build.log').read_text(encoding='utf-16', errors='replace')
        (E/'production_build.log').write_text(log, encoding='utf-8')
    recovered=E/'gradle_completed_build_excerpt.txt'
    if recovered.is_file():
        log+='\n'+recovered.read_text(encoding='utf-8')
    assert 'BUILD SUCCESSFUL' in log
    # R8/shrink output timestamps and embedded mapping prove this build when client logging is incomplete.
    assert mapping.stat().st_mtime > (E/'baseline_files.json').stat().st_mtime
    assert resource_usage.stat().st_mtime > (E/'baseline_files.json').stat().st_mtime
    build_script=(R/'app/build.gradle.kts').read_text()
    assert 'name.contains("Crashlytics", ignoreCase = true)' in build_script and ') enabled = false' in build_script
    with zipfile.ZipFile(AAB) as z:
        assert z.testzip() is None
        aab_native = elf_rows(z)
        embedded_mapping = z.read('BUNDLE-METADATA/com.android.tools.build.obfuscation/proguard.map')
        assert hashlib.sha256(embedded_mapping).hexdigest() == sha(mapping)
        dex_names = [x for x in z.namelist() if x.startswith('base/dex/') and x.endswith('.dex')]
        extracted = E/'dex'; extracted.mkdir(exist_ok=True)
        for name in dex_names:
            (extracted/Path(name).name).write_bytes(z.read(name))
    with zipfile.ZipFile(APK) as z:
        assert z.testzip() is None
        apk_native = elf_rows(z)
        assert {Path(x['path']).as_posix().removeprefix('base/'): x['sha256'] for x in aab_native} == {x['path']: x['sha256'] for x in apk_native}
        assert {Path(n).name: hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist() if re.fullmatch(r'classes\d*\.dex', n)} == {p.name: sha(p) for p in extracted.glob('*.dex')}
    assert aab_native and all(x['elf_16k'] for x in aab_native)
    assert 'PAGE_ALIGNMENT_16K' in config
    (E/'native_16k_alignment.json').write_text(json.dumps(dict(aab=aab_native, apk=apk_native), indent=2))
    # Disassemble the actual AAB DEX; preserve only windows around active production constants.
    windows = []
    for p in sorted(extracted.glob('*.dex')):
        dump = subprocess.Popen([str(SDK/'dexdump.exe'), '-d', str(p)], stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, text=True, encoding='utf-8', errors='replace')
        previous=deque(maxlen=14);pending=[];class_name='';member_name=''
        for i, raw in enumerate(dump.stdout):
            line=raw.rstrip('\r\n')
            if 'Class descriptor' in line: class_name=line
            if re.match(r'\s+name\s+:',line): member_name=line
            for window, remaining in pending:
                window['text']+='\n'+line
            pending=[(window,remaining-1) for window,remaining in pending if remaining>1]
            if any(value in line for value in [*UNITS.values(), APP_ID]):
                window=dict(dex=p.name,dump_line=i+1,class_descriptor=class_name,member=member_name,text='\n'.join([*previous,line]))
                windows.append(window);pending.append((window,80))
            previous.append(line)
        assert dump.wait()==0
    assert all(any(value in x['text'] for x in windows) for value in [*UNITS.values(), APP_ID])
    (E/'production_dex_callsite_windows.json').write_text(json.dumps(windows, indent=2), encoding='utf-8')
    tests = []
    for directory in [R/'app/build/test-results/testReleaseUnitTest', R/'music/build/test-results/test']:
        for p in directory.glob('TEST-*.xml'):
            s = ET.parse(p).getroot()
            tests.append(dict(suite=s.get('name'), tests=int(s.get('tests')), failures=int(s.get('failures')),
                              errors=int(s.get('errors')), skipped=int(s.get('skipped'))))
    assert tests and sum(x['failures']+x['errors'] for x in tests) == 0
    lint_path = R/'app/build/reports/lint-results-release.xml'
    issues = ET.parse(lint_path).getroot().findall('issue')
    lint = {severity: sum(x.get('severity') == severity for x in issues) for severity in ['Error','Fatal','Warning','Information']}
    assert lint['Error'] == 0 and lint['Fatal'] == 0
    result = dict(artifact=file_info(AAB), optional_static_only_apk=file_info(APK), identity=identity,
                  admob_app_id=APP_ID, active_ad_units=UNITS, release_flags=expected,
                  bundletool_validation='PASS', signature=signature, bundle_crc='PASS',
                  r8=dict(mapping=file_info(mapping), configuration=file_info(configuration), resource_shrink=file_info(resource_usage), embedded_mapping_matches=True),
                  native_16k=dict(static='PASS', native_library_count=len(aab_native), bundle_page_alignment='PAGE_ALIGNMENT_16K', apk_zipalign='PASS', runtime='16KB_RUNTIME_NOT_TESTED'),
                  tests=dict(tests=sum(x['tests'] for x in tests), failures=0, errors=0, skipped=sum(x['skipped'] for x in tests), suites=tests),
                  lint=lint, runtime_ad_callsite_review='PENDING_MANUAL_DEX_REVIEW',
                  firebase=dict(status='CONFIGURED_MAIN_PACKAGE_STATIC; NO_NEW_RUNTIME_EVENTS', checks=firebase_checks),
                  physical_production_install_launch_test='NOT_PERFORMED_OWNER_PROHIBITED',
                  production_ad_requests_by_qa=0, production_ad_displays_by_qa=0, production_ad_clicks_by_qa=0,
                  source_changes=True, git='NO_GIT_REPO; NO_GIT_COMMANDS',
                  version_code_console_uniqueness='OWNER_CONSOLE_VERIFY', admob_association='OWNER_CONSOLE_VERIFY',
                  app_ads_txt='OWNER_ACTION', play_upload_authorized=False, technical_aab_valid=False,
                  owner_review='PENDING', ready_to_publish=False)
    (H/'PRODUCTION_AAB_INTEGRITY.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps({k: result[k] for k in ['artifact','identity','tests','lint','native_16k']}, indent=2))

if __name__ == '__main__':
    main()
