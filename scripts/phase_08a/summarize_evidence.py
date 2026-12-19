"""Local-only 08A evidence summary. Emits no owner rows, filenames or identifiers."""
import json
import re
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / 'handover/phase_08a/evidence_optional'

def read(path):
    raw = Path(path).read_bytes()
    return raw.decode('utf-16' if raw.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig', errors='replace')

def instrument(name, key='privacy_result'):
    return json.loads(re.search(re.escape(key) + r'=(.*)', read(EVIDENCE / name)).group(1))

def main():
    base = instrument('baseline_inventory_full.txt')['inventory']
    candidates = sorted(EVIDENCE.glob('privacy_instrumentation_*.txt'))
    runs = [instrument(p.name) for p in candidates]
    passed = [r for r in runs if r.get('result') == 'PASS']
    last = passed[-1]
    after = last['inventory_after']
    before_files = {f['identity']: f['sha256'] for f in base['opaque_file_digests']}
    after_files = {f['identity']: f['sha256'] for f in after['opaque_file_digests']}
    data = {
        'creations_before': base['creation_count'], 'creations_after': after['creation_count'],
        'creation_rows_digest_unchanged': base['creation_rows_sha256'] == after['creation_rows_sha256'],
        'baseline_private_files': len(before_files),
        'baseline_private_files_unchanged': sum(after_files.get(k) == v for k, v in before_files.items()),
        'baseline_private_files_missing': sum(k not in after_files for k in before_files),
        'baseline_private_files_changed': sum(k in after_files and after_files[k] != v for k, v in before_files.items()),
    }
    tests = {}
    for module, folder in [('music', 'music/build/test-results/test'), ('app', 'app/build/test-results/testDebugUnitTest')]:
        totals = dict(tests=0, failures=0, errors=0, skipped=0)
        for path in (ROOT / folder).glob('TEST-*.xml'):
            suite = ET.parse(path).getroot()
            for key in totals:
                totals[key] += int(suite.get(key, '0'))
        tests[module] = totals
    summary = {'data_protection': data, 'jvm': tests,
               'native_privacy': {k: v for k, v in last.items() if not k.startswith('inventory')},
               'earlier_privacy_runs_failed': sum(r.get('result') != 'PASS' for r in runs)}
    for prefix in ['baseline', 'after']:
        path = EVIDENCE / f'{prefix}_startup.txt'
        if path.exists():
            values = [int(x) for x in re.findall(r'TotalTime:\s*(\d+)', read(path))]
            summary[f'{prefix}_startup_ms'] = {'samples': values, 'median': sorted(values)[len(values)//2]} if values else {}
    output = EVIDENCE / 'SUMMARY.json'
    output.write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print(json.dumps(summary, indent=2))

if __name__ == '__main__':
    main()
