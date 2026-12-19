"""Snapshot the title-only baseline; never export signing credentials."""
from pathlib import Path
import hashlib, json, os
R=Path(__file__).resolve().parents[2]
H=R/'handover/title_music_r5'; E=H/'evidence_optional'
E.mkdir(parents=True,exist_ok=True)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
files={}
for current,dirs,names in os.walk(R):
    dirs[:]=[d for d in dirs if d not in {'build','.gradle','.kotlin','__pycache__','.git','handover'}]
    for name in names:
        p=Path(current)/name
        files[p.relative_to(R).as_posix()]={'bytes':p.stat().st_size,'sha256':sha(p)}
protected={}
for p in [Path('D:/flutter_project/mlb_guide/android/key.properties'),
          Path('D:/flutter_project/mlb_guide/android/app/upload-keystore.jks'),
          R/'handover/fix_appopen_r4/Kinetic_Pendulum_Melody_2.4.8_40_RELEASE.aab',
          *sorted((R/'handover/store_listing_violet_20261119/assets').rglob('*.png'))]:
    protected[str(p)]={'bytes':p.stat().st_size,'sha256':sha(p)}
out=E/'baseline.json'
assert not out.exists(),'Do not overwrite baseline'
out.write_text(json.dumps({'workspace':files,'external_read_only':protected},indent=2),encoding='utf-8')
print(json.dumps({'files':len(files),'protected':len(protected),'git':'NO_GIT_REPO'}))
