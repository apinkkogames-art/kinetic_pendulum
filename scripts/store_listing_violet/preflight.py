"""Hash source and external signing inputs without reading/exporting credentials."""
from pathlib import Path
import hashlib, json, os

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'handover/store_listing_violet_20261119/evidence_optional'
OUT.mkdir(parents=True, exist_ok=True)
def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

excluded = {'build', '.gradle', '.kotlin', '__pycache__', '.git', 'handover'}
files = {}
for current, dirs, names in os.walk(ROOT):
    dirs[:] = [d for d in dirs if d not in excluded]
    for name in names:
        p = Path(current) / name
        files[p.relative_to(ROOT).as_posix()] = {'bytes': p.stat().st_size, 'sha256': sha(p)}
old = Path('D:/flutter_project/mlb_guide')
external = {}
for relative in ['pubspec.yaml', 'android/key.properties', 'android/app/upload-keystore.jks',
                 'android/app/build.gradle.kts', 'android/app/google-services.json',
                 'build/app/outputs/bundle/release/mlbb-ver-4.5-37.aab']:
    p = old / relative
    external[str(p)] = {'bytes': p.stat().st_size, 'sha256': sha(p)}
out = OUT / 'baseline.json'
assert not out.exists(), 'Baseline already exists; do not overwrite'
out.write_text(json.dumps({'workspace': files, 'external_read_only': external}, indent=2), encoding='utf-8')
print(json.dumps({'source_files': len(files), 'external_files': len(external), 'git': 'NO_GIT_REPO'}))
