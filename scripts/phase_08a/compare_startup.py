"""Same-AVD, sequential delivered-07 vs 08A cold-launch samples; no data clearing.
Run after Gradle has finished. The final installed app is always the 08A candidate.
"""
import hashlib
import json
import re
import subprocess
from collect_runtime import adb, ADB, SERIAL, PACKAGE
from summarize_evidence import ROOT, EVIDENCE

def main():
    assert adb('shell', 'getprop', 'ro.kernel.qemu').strip() == b'1'
    baseline = ROOT / 'handover/phase_07/Kinetic_Music_Pendulum_07_Face_Expression_DJ_debug.apk'
    candidate = ROOT / 'app/build/outputs/apk/debug/app-debug.apk'
    results = {}
    try:
        for label, apk in [('baseline07', baseline), ('candidate08a', candidate)]:
            subprocess.run([str(ADB), '-s', SERIAL, 'install', '-r', str(apk)], check=True, capture_output=True)
            starts = ''
            for _ in range(3):
                adb('shell', 'am', 'force-stop', PACKAGE)
                starts += adb('shell', 'am', 'start', '-W', '-n', PACKAGE + '/com.kineticmusic.pendulum.MainActivity').decode()
            (EVIDENCE / f'{label}_startup.txt').write_text(starts, encoding='utf-8')
            (EVIDENCE / f'{label}_memory.txt').write_bytes(adb('shell', 'dumpsys', 'meminfo', PACKAGE))
            (EVIDENCE / f'{label}_gfxinfo.txt').write_bytes(adb('shell', 'dumpsys', 'gfxinfo', PACKAGE))
            times = [int(x) for x in re.findall(r'TotalTime:\s*(\d+)', starts)]
            results[label] = {'apk_bytes': apk.stat().st_size, 'apk_sha256': hashlib.sha256(apk.read_bytes()).hexdigest(),
                              'cold_start_ms': times, 'median_ms': sorted(times)[len(times)//2]}
    finally:
        # Preserve data and leave the final candidate installed even if sampling fails.
        subprocess.run([str(ADB), '-s', SERIAL, 'install', '-r', str(candidate)], check=True, capture_output=True)
    (EVIDENCE / 'STARTUP_COMPARISON.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
    print(json.dumps(results, indent=2))

if __name__ == '__main__':
    main()
