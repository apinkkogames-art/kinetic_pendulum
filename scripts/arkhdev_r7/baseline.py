"""R7 read-only source fingerprint. Never reads owner application data or keys."""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / 'handover/arkhdev_r7_violet_ui/evidence_optional'

def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def inventory(root, folders):
    rows = {}
    for folder in folders:
        base = root / folder
        if not base.exists():
            continue
        files = [base] if base.is_file() else base.rglob('*')
        for path in files:
            if path.is_file() and not any(x in path.parts for x in ('build', '.gradle', '__pycache__')):
                rows[path.relative_to(root).as_posix()] = {'bytes': path.stat().st_size, 'sha256': digest(path)}
    return rows

if __name__ == '__main__':
    folders = ['app/src', 'app/schemas', 'music/src', 'design', 'docs/authority',
               'app/build.gradle.kts', 'build.gradle.kts', 'settings.gradle.kts', 'gradle.properties',
               'app/google-services.json', 'handover/arkhdev_r6_fast_ads', 'handover/arkhdev_r5',
               'handover/arkhdev_r6_closed_test']
    current = inventory(ROOT, folders)
    original = inventory(Path('D:/PROJECT/KINETIC_PENDULUM'), ['app/src', 'app/schemas', 'music/src', 'design', 'docs/authority'])
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    output = EVIDENCE / 'source_before.json'
    assert not output.exists(), 'Never overwrite initial R7 evidence'
    output.write_text(json.dumps({'current': current, 'read_only_original': original}, indent=2), encoding='utf-8')
    print(json.dumps({'current_files': len(current), 'read_only_original_files': len(original)}))
