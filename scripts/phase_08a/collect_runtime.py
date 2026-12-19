"""Read-only emulator evidence plus app-process cold launches. No system/data resets."""
import hashlib
import json
import os
import subprocess
from pathlib import Path
from summarize_evidence import EVIDENCE, instrument

ADB = Path(os.environ['ANDROID_HOME']) / 'platform-tools/adb.exe'
SERIAL = 'emulator-5554'
PACKAGE = 'com.kineticmusic.pendulum.debug'

def adb(*args):
    return subprocess.check_output([str(ADB), '-s', SERIAL, *args], stderr=subprocess.STDOUT)

def main():
    assert adb('shell', 'getprop', 'ro.kernel.qemu').strip() == b'1'
    text = ''
    for _ in range(3):
        adb('shell', 'am', 'force-stop', PACKAGE)
        text += adb('shell', 'am', 'start', '-W', '-n', PACKAGE + '/com.kineticmusic.pendulum.MainActivity').decode()
    (EVIDENCE / 'after_startup.txt').write_text(text, encoding='utf-8')
    (EVIDENCE / 'after_memory.txt').write_bytes(adb('shell', 'dumpsys', 'meminfo', PACKAGE))
    (EVIDENCE / 'privacy_local_logcat.txt').write_bytes(adb('logcat', '-d', '-s', 'Privacy08A:D', 'AndroidRuntime:E'))
    for width in [360, 393]:
        for scale in ['1.0', '1.3']:
            name = f'privacy_{width}_{scale}.png'
            (EVIDENCE / name).write_bytes(adb('exec-out', 'run-as', PACKAGE, 'cat', 'cache/' + name))
    base = instrument('baseline_inventory_full.txt')['inventory']['opaque_file_digests']
    last = instrument('privacy_instrumentation_2.txt')['inventory_after']['opaque_file_digests']
    before = {r['identity']: r['sha256'] for r in base}
    after = {r['identity']: r['sha256'] for r in last}
    changed = {k for k, v in before.items() if after.get(k) != v}
    paths = adb('shell', 'run-as', PACKAGE, 'find', 'files', 'shared_prefs', '-type', 'f').decode().splitlines()
    classifications = []
    for path in paths:
        if hashlib.sha256(path.encode()).hexdigest() in changed:
            classification = 'AndroidX ProfileInstaller install marker (not owner content)' if path == 'files/profileInstalled' else ('UMP default SharedPreferences (IAB/consent storage)' if path == f'shared_prefs/{PACKAGE}_preferences.xml' else 'other app-owned private file')
            classifications.append(classification)
    (EVIDENCE / 'changed_private_file_classification.json').write_text(json.dumps(classifications, indent=2), encoding='utf-8')
    print({'changed_private_file_classifications': classifications, 'screenshots_collected': 4})

if __name__ == '__main__':
    main()
