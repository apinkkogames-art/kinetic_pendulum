"""Recover only this phase's accidental helper append; exact baseline prefix required."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[3];REPORT=Path(__file__).parent;EV=REPORT/'evidence'
rel='docs/reports/phase_03a/evidence/UI_ADB_COMMANDS.log'
row=next(x for x in json.loads((REPORT/'BASELINE_INVENTORY.json').read_text())['files'] if x['path']==rel)
p=ROOT/rel;data=p.read_bytes();prefix=data[:row['bytes']];tail=data[row['bytes']:]
assert hashlib.sha256(prefix).hexdigest()==row['sha256']
assert tail and all(line.startswith(b'adb -s emulator-5554 ') for line in tail.splitlines())
(EV/'LEGACY_HELPER_APPEND_RECOVERED.log').write_bytes(tail)
p.write_bytes(prefix)
assert len(p.read_bytes())==row['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
result=dict(status='PASS_EXACT_HISTORICAL_BASELINE_RESTORED',path=rel,baselineBytes=row['bytes'],
    restoredSha256=row['sha256'],recoveredPhaseAppendBytes=len(tail),
    recoveredPhaseAppendSha256=hashlib.sha256(tail).hexdigest(),recoveredLines=len(tail.splitlines()))
(EV/'HISTORICAL_LOG_RESTORATION.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
