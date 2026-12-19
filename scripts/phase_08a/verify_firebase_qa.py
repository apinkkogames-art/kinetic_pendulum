"""Guarded real-project QA on an explicitly selected device; refuse unrecognized installs.
Sets only the app-specific Analytics DebugView property, then restores its exact prior value.
Never uninstalls, clears app data, force-crashes or touches the existing .debug installation.
"""
import hashlib
import argparse
import json
import re
import shlex
import subprocess
from datetime import datetime, timezone, timedelta
from pathlib import Path
from collect_runtime import ADB
from summarize_evidence import ROOT, EVIDENCE

PACKAGE = 'com.kineticmusic.pendulum'
TEST_PACKAGE = PACKAGE + '.firebaseqatest'
EXPECTED_CERT = '3fccc7d6cdf548cb3338f66d8b637438da565cb9e256fd002be91e9c61af3ba7'
SERIAL = None

def shell(*args):
    return subprocess.check_output([str(ADB), '-s', SERIAL, 'shell', *args], stderr=subprocess.STDOUT).decode(errors='replace')

def package_path(package):
    probe=subprocess.run([str(ADB), '-s', SERIAL, 'shell', 'pm', 'path', package], capture_output=True, text=True)
    if probe.returncode == 1 and not probe.stdout.strip() and not probe.stderr.strip():
        return ''
    assert probe.returncode == 0, 'Package identity probe failed'
    return probe.stdout.strip()

def main():
    global SERIAL
    parser=argparse.ArgumentParser()
    parser.add_argument('--serial', required=True)
    parser.add_argument('--physical', action='store_true')
    args=parser.parse_args(); SERIAL=args.serial
    is_emulator=shell('getprop','ro.kernel.qemu').strip() == '1'
    assert is_emulator != args.physical, 'Selected device type does not match requested validation'
    model=shell('getprop','ro.product.model').strip()
    api=shell('getprop','ro.build.version.sdk').strip()
    evidence_suffix='_poco' if args.physical else ''
    apk = ROOT / 'app/build/outputs/apk/firebaseQa/app-firebaseQa.apk'
    test_apk = ROOT / 'app/build/outputs/apk/androidTest/firebaseQa/app-firebaseQa-androidTest.apk'
    assert apk.exists() and test_apk.exists()
    tools = Path(ADB).parents[1] / 'build-tools/36.0.0'
    signer = subprocess.check_output([str(tools / 'apksigner.bat'), 'verify', '--print-certs', str(apk)], text=True)
    assert EXPECTED_CERT in signer, 'Unexpected signer; no install performed'
    badging = subprocess.check_output([str(tools / 'aapt.exe'), 'dump', 'badging', str(apk)], text=True)
    assert "package: name='" + PACKAGE + "'" in badging and 'application-debuggable' in badging
    xml = subprocess.check_output([str(tools / 'aapt.exe'), 'dump', 'xmltree', str(apk), 'AndroidManifest.xml'], text=True)
    assert re.search(r'android:testOnly[^\n]*0xffffffff', xml), 'QA must be testOnly'
    marker = EVIDENCE / ('firebase_qa_install_identity_' + SERIAL + '.json')
    installed = package_path(PACKAGE)
    if installed:
        assert marker.exists(), 'Existing production package not created by this task; refusing overwrite'
        record = json.loads(marker.read_text())
        assert record['package'] == PACKAGE and record['serial'] == SERIAL
        flags = shell('dumpsys', 'package', PACKAGE)
        assert 'TEST_ONLY' in flags and 'Firebase QA' in record['label']
        # The installed APK must still carry the exact certificate we own; no assumptions.
        installed_apk = EVIDENCE / 'qa_installed_signer_check.apk'
        device_path = installed.splitlines()[0].removeprefix('package:')
        subprocess.run([str(ADB), '-s', SERIAL, 'pull', device_path, str(installed_apk)], check=True, capture_output=True)
        installed_cert = subprocess.check_output([str(tools / 'apksigner.bat'), 'verify', '--print-certs', str(installed_apk)], text=True)
        assert EXPECTED_CERT in installed_cert, 'Installed certificate mismatch'
        installed_apk.unlink()  # Only this exact task-created temporary inspection artifact.
    else:
        assert not package_path(TEST_PACKAGE), 'Unrecognized existing test package'
    for artifact in [apk, test_apk]:
        subprocess.run([str(ADB), '-s', SERIAL, 'install', '-r', '-t', str(artifact)], check=True, capture_output=True)
    marker.write_text(json.dumps({'package': PACKAGE, 'serial': SERIAL, 'label': 'Kinetic Music: Pendulum · Firebase QA',
                                 'test_only': True, 'certificate_sha256': EXPECTED_CERT,
                                 'apk_sha256': hashlib.sha256(apk.read_bytes()).hexdigest()}, indent=2), encoding='utf-8')
    prior = shell('getprop', 'debug.firebase.analytics.app').strip()
    result = {'package': PACKAGE, 'prior_production_package_present': bool(installed), 'debugview_property_restored': False,
              'started_at_jakarta': datetime.now(timezone(timedelta(hours=7))).isoformat(timespec='seconds'),
              'device_type': 'physical' if args.physical else 'emulator', 'model': model, 'api': api}
    try:
        shell('setprop', 'debug.firebase.analytics.app', PACKAGE)
        output = shell('am', 'instrument', '-w', TEST_PACKAGE + '/com.kineticmusic.pendulum.FirebaseQaVerification')
        (EVIDENCE / ('firebase_qa' + evidence_suffix + '_instrumentation.txt')).write_text(output, encoding='utf-8')
        match = re.search(r'firebase_qa_result=(.*)', output)
        assert match, 'No native QA result'
        result.update(json.loads(match.group(1)))
    finally:
        # shlex.quote handles the empty previous property as well as a package/.none. value.
        shell('setprop debug.firebase.analytics.app ' + shlex.quote(prior))
        result['debugview_property_restored'] = shell('getprop', 'debug.firebase.analytics.app').strip() == prior
        result['finished_at_jakarta'] = datetime.now(timezone(timedelta(hours=7))).isoformat(timespec='seconds')
        (EVIDENCE / ('FIREBASE_QA' + ('_POCO' if args.physical else '') + '_SUMMARY.json')).write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result, indent=2))

if __name__ == '__main__':
    main()
