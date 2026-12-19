"""Reuse the prior independent ISO-BMFF parser without executing its old report-writing entrypoint."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).parent/'evidence'
source=(ROOT/'docs/reports/phase_02b/inspect_mp4_host.py').read_text(encoding='utf-8')
definitions=source.split("paths=[OUT/",1)[0]
assert 'results=[inspect' not in definitions
scope={'__file__':__file__}
exec(compile(definitions,'existing_readonly_iso_bmff_parser','exec'),scope)
results=[scope['inspect'](p) for p in sorted((ROOT/'handover/phase_03a/evidence').glob('*.mp4'))]
assert len(results)>=3
for row in results:
    video=next(t for t in row['tracks'] if t['handler']=='vide')
    assert video['sampleCount']==450 and abs(video['durationUs']-15000000)<2
(OUT/'HOST_ISO_BMFF_VALIDATION.json').write_text(json.dumps({'method':'Independent ISO-BMFF track/sample/codec/cadence parser, stdlib only','status':'PASS','files':results},indent=2))
print('Verified',len(results),'actual MP4 files independently.')
