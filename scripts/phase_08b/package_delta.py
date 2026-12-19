"""Package only this phase's source/report delta; no config, APK, cache or raw QA.

Run with py scripts/phase_08b/package_delta.py after the final validated build.
The original pre-edit baseline is deliberately external in evidence_optional.
"""
from pathlib import Path, PurePosixPath
from collections import Counter
import csv
import hashlib
import json
import re
import zipfile
import zlib
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'handover/phase_08b'
EVIDENCE = OUT / 'evidence_optional'
REPORTS = ROOT / 'docs/reports/phase_08b'
MANIFEST = REPORTS / 'DELTA_MANIFEST.csv'
ZIP = OUT / 'PHASE_08B_GMA_NEXT_GEN_CONSENT_AWARE_LEAN_DELTA.zip'
APK = OUT / 'Kinetic_Music_Pendulum_08B_Firebase_QA_testOnly.apk'

def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

def metadata(path):
    return {'path': path.relative_to(ROOT).as_posix(), 'bytes': path.stat().st_size, 'sha256': sha(path)}

baseline = {row['path']: row for row in json.loads((EVIDENCE / 'baseline.json').read_text(encoding='utf-8-sig'))}
missing = [p for p in baseline if not (ROOT / p).is_file()]
assert not missing, f'Unexpected source deletion: {missing}'

def protected(path):
    return (path == 'AGENTS.md' or path.startswith(('docs/authority/', 'design/authority/', 'music/src/'))
            or path.startswith('app/src/main/assets/') and path != 'app/src/main/assets/information/privacy_status.txt'
            or path.startswith('app/src/main/res/') and not path.endswith('/strings_privacy.xml')
            or path.startswith(('app/src/main/java/com/kineticmusic/pendulum/gl/', 'app/src/main/java/com/kineticmusic/pendulum/data/'))
            or path.endswith(('/AudioEngine.kt', '/NativeMp4Renderer.kt', '/HandCameraSession.kt', '/FaceCameraSession.kt')))

protection = [p for p in baseline if protected(p)]
assert all(sha(ROOT / p) == baseline[p]['sha256'] for p in protection), 'Protected baseline source/asset changed'

scoped = [ROOT / 'app/build.gradle.kts']
scoped += [p for p in (ROOT / 'app/src').rglob('*') if p.is_file()]
scoped += sorted(REPORTS.glob('*.md'))
scoped += sorted((ROOT / 'scripts/phase_08b').glob('*.py'))
rows = []
for file in sorted(set(scoped)):
    path = file.relative_to(ROOT).as_posix()
    digest = sha(file)
    if path in baseline and digest == baseline[path]['sha256']:
        continue
    assert file.suffix.lower() not in ('.apk', '.aab', '.zip', '.jks', '.keystore', '.png', '.mp4', '.wav', '.jar', '.aar')
    assert 'google-services.json' not in path and 'local.properties' not in path
    rows.append({'path': path, 'action': 'MODIFY' if path in baseline else 'ADD',
                 'sha256': digest, 'bytes': file.stat().st_size,
                 'reason': 'PHASE 08B consent-aware test ads, scoped integration, validation or handover'})
with MANIFEST.open('w', encoding='utf-8', newline='') as stream:
    writer = csv.DictWriter(stream, fieldnames=['path', 'action', 'sha256', 'bytes', 'reason'])
    writer.writeheader(); writer.writerows(rows)

with zipfile.ZipFile(ZIP, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
    for row in rows:
        archive.write(ROOT / row['path'], row['path'])
    archive.write(MANIFEST, MANIFEST.relative_to(ROOT).as_posix())

members = []
with zipfile.ZipFile(ZIP) as archive:
    names = archive.namelist()
    assert len(names) == len(set(x.casefold() for x in names)), 'Duplicate ZIP path'
    assert set(names) == {r['path'] for r in rows} | {MANIFEST.relative_to(ROOT).as_posix()}
    assert archive.testzip() is None, 'ZIP CRC failure'
    expected = {r['path']: r for r in rows}
    for info in archive.infolist():
        path = PurePosixPath(info.filename)
        assert not path.is_absolute() and '..' not in path.parts and ':' not in info.filename and '\\' not in info.filename
        data = archive.read(info)
        digest = hashlib.sha256(data).hexdigest()
        if info.filename in expected:
            assert digest == expected[info.filename]['sha256'] and len(data) == expected[info.filename]['bytes']
        else:
            assert digest == sha(MANIFEST)
        members.append({'path': info.filename, 'bytes': len(data), 'sha256': digest, 'crc32': f'{info.CRC:08x}'})

test_roots = [ET.parse(p).getroot() for folder in ('app/build/test-results/testFirebaseQaUnitTest', 'music/build/test-results/test')
              for p in (ROOT / folder).glob('TEST-*.xml')]
test_ids = [(suite.get('name'), case.get('name')) for suite in test_roots for case in suite.findall('testcase')]
assert len(test_ids) == len(set(test_ids)), 'Duplicate test identity in final count'
tests = {'tests': len(test_ids), 'failures': sum(int(s.get('failures', 0)) for s in test_roots),
         'errors': sum(int(s.get('errors', 0)) for s in test_roots), 'suites': len(test_roots)}
lint = Counter(issue.get('severity') for issue in ET.parse(ROOT / 'app/build/reports/lint-results-firebaseQa.xml').getroot())
assert tests['tests'] == 191 and tests['failures'] == 0 and tests['errors'] == 0 and lint.get('Error', 0) == 0
(EVIDENCE / 'FINAL_JVM_LINT_SUMMARY.json').write_text(json.dumps({'jvm': tests, 'lint': dict(lint)}, indent=2), encoding='utf-8')

build_config = (ROOT / 'app/build/generated/source/buildConfig/firebaseQa/com/kineticmusic/pendulum/BuildConfig.java').read_text()
app_id = re.search(r'ADMOB_APP_ID = "([^"]+)"', build_config).group(1)
manifest_xml = (EVIDENCE / 'FINAL_APK_MANIFEST.txt').read_text(encoding='utf-16')
badging = (EVIDENCE / 'FINAL_APK_BADGING.txt').read_text(encoding='utf-16')
signer = (EVIDENCE / 'FINAL_APK_SIGNER.txt').read_text(encoding='utf-16')
certificate = '3fccc7d6cdf548cb3338f66d8b637438da565cb9e256fd002be91e9c61af3ba7'
assert app_id in manifest_xml and 'com.google.android.gms.ads.APPLICATION_ID' in manifest_xml
assert "package: name='com.kineticmusic.pendulum'" in badging
assert re.search(r'testOnly[^\n]*=true', manifest_xml) and re.search(r'debuggable[^\n]*=true', manifest_xml)
assert certificate in signer and 'FIREBASE_CONFIGURED = true' in build_config
assert 'ADS_AUDIENCE = "GENERAL"' in build_config and 'UMP_DEBUG_GEOGRAPHY = "NONE"' in build_config
assert 'MobileAdsInitProvider' not in manifest_xml
assert sha(APK) == sha(ROOT / 'app/build/outputs/apk/firebaseQa/app-firebaseQa.apk')

index = EVIDENCE / 'EVIDENCE_INDEX.csv'
with index.open('w', encoding='utf-8', newline='') as stream:
    writer = csv.DictWriter(stream, fieldnames=['path', 'bytes', 'sha256']); writer.writeheader()
    for file in sorted(EVIDENCE.rglob('*')):
        if file.is_file() and file != index:
            writer.writerow(metadata(file))

counts = dict(Counter(row['action'] for row in rows)); counts['DELETE'] = 0
including_manifest = counts.copy(); including_manifest['ADD'] = including_manifest.get('ADD', 0) + 1
integrity = {
    'phase': '08B', 'status': 'PARTIAL', 'owner_uat': 'PENDING', 'git': 'NO_GIT_REPO; no mutations',
    'apk': metadata(APK), 'zip': metadata(ZIP), 'zip_crc32': f'{zlib.crc32(ZIP.read_bytes()):08x}',
    'manifest': metadata(MANIFEST), 'payload_counts': counts, 'counts_including_manifest': including_manifest,
    'zip_checks': {'crc': 'PASS', 'duplicate_casefold_paths': 'PASS', 'path_traversal': 'PASS',
                   'manifest_membership': 'PASS', 'all_file_sha256_bytes': 'PASS'},
    'manifest_self_hash': 'Recorded here externally; CSV lists payloads and ZIP adds CSV exactly once',
    'baseline_protection': {'files_checked': len(protection), 'all_unchanged': True, 'missing_baseline_files': []},
    'final_jvm': tests, 'lint': dict(lint),
    'apk_identity': {'application_id': 'com.kineticmusic.pendulum', 'debuggable': True, 'test_only': True,
                     'certificate_sha256': certificate, 'owner_admob_id_manifest_buildconfig_match': True,
                     'firebase_configured': True, 'audience': 'GENERAL', 'age_restricted_treatment': 'UNSPECIFIED',
                     'forced_ump_geography': 'NONE', 'production_ad_units': False, 'production_packaging_blocked': True},
    'physical': {'serial': 'df286ab3', 'model': '24069PC21G', 'api': 36,
                 'main_package_initially_absent': True, 'main_apk_installed': False,
                 'initial_and_one_retry': 'INSTALL_FAILED_USER_RESTRICTED',
                 'runtime_ump_and_creatives': 'BLOCKED', 'data_clear_uninstall': 'NOT_PERFORMED',
                 'historical_private_data_hashes': 'NOT_VERIFIABLE_PACKAGES_ABSENT'},
    'console': {'european_us_published': 'OWNER_VERIFIED', 'general_audience': 'OWNER_CONFIRMED',
                'programmatic_limited_ads': 'OWNER_DECISION_ON; ACCOUNT_SETTING_UNVERIFIED', 'serving_mode': 'NOT_VERIFIED'},
    'evidence_index': metadata(index), 'members': members,
}
(OUT / 'DELIVERY_INTEGRITY.json').write_text(json.dumps(integrity, indent=2), encoding='utf-8')
print(json.dumps({key: integrity[key] for key in ('apk', 'zip', 'counts_including_manifest', 'baseline_protection', 'zip_checks')}, indent=2))
