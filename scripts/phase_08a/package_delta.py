"""Reproducible lean changed/new-only 08A delivery with independent ZIP verification."""
import csv
import hashlib
import io
import json
import shutil
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[2]
HANDOVER = ROOT / 'handover/phase_08a'
REPORTS = ROOT / 'docs/reports/phase_08a'
EVIDENCE = HANDOVER / 'evidence_optional'
MANIFEST = 'docs/reports/phase_08a/DELTA_MANIFEST.csv'

def sha(path):
    value = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024*1024), b''):
            value.update(block)
    return value.hexdigest()

def describe(path):
    return {'path': str(path.resolve()), 'bytes': path.stat().st_size, 'sha256': sha(path)}

def main():
    captured=json.loads((EVIDENCE / 'baseline_files.json').read_text(encoding='utf-8-sig'))
    # Windows PowerShell can wrap a deserialized array as {value,Count} when
    # appending the later .gitignore baseline; original per-file hashes are intact.
    def flatten(values):
        for row in values:
            if 'path' in row:
                yield row
            else:
                assert isinstance(row.get('value'),list) and row.get('Count')==len(row['value'])
                yield from flatten(row['value'])
    initial=list(flatten(captured))
    assert len(initial)==len({r['path'] for r in initial}), 'Duplicate baseline paths'
    baseline = {r['path']: r for r in initial}
    rows = []
    protected_changes = []
    unchanged = 0
    for name, old in baseline.items():
        path = ROOT / name
        if not path.is_file():
            raise RuntimeError(f'Unapproved deletion: {name}')
        if sha(path) == old['sha256']:
            unchanged += 1
            continue
        if name.startswith(('music/', 'app/schemas/', 'docs/authority/', 'design/authority/')) or name in ('AGENTS.md', 'README.md', 'settings.gradle.kts', 'music/build.gradle.kts'):
            raise RuntimeError(f'Protected baseline changed: {name}')
        protected_changes.append(name)
        rows.append(dict(path=name, classification='MODIFY', bytes=path.stat().st_size, sha256=sha(path), baseline_sha256=old['sha256']))
    candidates = list((ROOT / 'app/src').rglob('*'))
    candidates += list(REPORTS.glob('*.md'))
    candidates += list((ROOT / 'scripts/phase_08a').glob('*.py'))
    for path in candidates:
        if not path.is_file():
            continue
        name = path.relative_to(ROOT).as_posix()
        if name in baseline or name == MANIFEST:
            continue
        if path.suffix in ('.pyc', '.apk', '.aab') or path.name == 'google-services.json':
            continue
        rows.append(dict(path=name, classification='ADD', bytes=path.stat().st_size, sha256=sha(path), baseline_sha256=''))
    rows.sort(key=lambda r: r['path'])
    names = [r['path'] for r in rows]
    assert len(names) == len(set(n.casefold() for n in names))
    for name in names:
        assert not PurePosixPath(name).is_absolute() and '..' not in PurePosixPath(name).parts
        assert not any(part in name for part in ['evidence_optional/', '/build/', '/.gradle/', 'google-services.json'])
        assert not name.lower().endswith(('.apk', '.aab', '.wav', '.mp4', '.tflite', '.so', '.jks', '.keystore'))
    text = io.StringIO(newline='')
    writer = csv.DictWriter(text, fieldnames=['path', 'classification', 'bytes', 'sha256', 'baseline_sha256'])
    writer.writeheader(); writer.writerows(rows)
    (ROOT / MANIFEST).write_text(text.getvalue(), encoding='utf-8', newline='')
    apk = HANDOVER / 'Kinetic_Music_Pendulum_08A_Privacy_Firebase_debug.apk'
    shutil.copyfile(ROOT / 'app/build/outputs/apk/debug/app-debug.apk', apk)
    qa_apk = HANDOVER / 'Kinetic_Music_Pendulum_08A_Firebase_QA_production_package.apk'
    shutil.copyfile(ROOT / 'app/build/outputs/apk/firebaseQa/app-firebaseQa.apk', qa_apk)
    archive = HANDOVER / 'PHASE_08A_GMA_UMP_FIREBASE_FOUNDATION_LEAN_DELTA.zip'
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name in sorted(names + [MANIFEST]):
            z.write(ROOT / name, name)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None, 'CRC failure'
        members = z.namelist()
        assert len(members) == len(set(n.casefold() for n in members)), 'Duplicate/casefold collision'
        assert set(members) == set(names + [MANIFEST]), 'Manifest membership mismatch'
        for row in rows:
            content = z.read(row['path'])
            assert len(content) == row['bytes'] and hashlib.sha256(content).hexdigest() == row['sha256']
    evidence_rows = []
    for path in sorted(EVIDENCE.rglob('*')):
        if path.is_file() and path.name != 'EVIDENCE_INDEX.csv':
            evidence_rows.append({'path': path.relative_to(HANDOVER).as_posix(), 'bytes': path.stat().st_size, 'sha256': sha(path)})
    with (EVIDENCE / 'EVIDENCE_INDEX.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=['path', 'bytes', 'sha256']); writer.writeheader(); writer.writerows(evidence_rows)
    result = {
        'phase': '08A', 'status': 'PARTIAL', 'owner_uat': 'PENDING',
        'apk': describe(apk), 'firebase_qa_apk': describe(qa_apk), 'delta': describe(archive), 'manifest': describe(ROOT / MANIFEST),
        'counts': dict(Counter(row['classification'] for row in rows), DELETE=0),
        'integrity': {'crc': 'PASS', 'duplicates_casefold': 'PASS', 'path_traversal': 'PASS',
                      'manifest_membership': 'PASS', 'per_payload_sha256': 'PASS',
                      'manifest_self_hash': 'Stored here; manifest is the single metadata member outside its payload rows'},
        'baseline': {'files_checked': len(baseline), 'unchanged': unchanged, 'authorized_modified': protected_changes,
                     'missing': 0, 'protected_music_schemas_authority': 'UNCHANGED'},
        'firebase_configuration_packaged': False, 'debug_apk_inside_delta': False,
        'firebase_configuration': 'REAL owner app/google-services.json; verified production package only; excluded from ZIP',
        'firebase_qa_identity': 'com.kineticmusic.pendulum; testOnly; existing debug signer; not a production release artifact',
        'analytics_backend': 'PASS_OWNER_OBSERVED_DEBUGVIEW_ON_PHYSICAL_POCO',
        'crashlytics_performance_backend': 'NOT_VERIFIED',
        'evidence_index': describe(EVIDENCE / 'EVIDENCE_INDEX.csv'),
        'git': 'NO_GIT_REPO; one failed read-only status preflight probe disclosed; no mutation operations',
    }
    (HANDOVER / 'DELIVERY_INTEGRITY.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result, indent=2))

if __name__ == '__main__':
    main()
