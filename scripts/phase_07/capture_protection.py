"""Capture only the app-owned Hand recording manifest, without printing private media."""
from pathlib import Path
import subprocess,json,hashlib
P=Path('.local/phase_07_private')
raw=subprocess.check_output(['adb','-s','df286ab3','shell','content','query','--uri','content://media/external/video/media','--projection','_id:relative_path:_display_name:duration'])
selected='\n'.join(line.split(' ',2)[2] for line in raw.decode().splitlines() if 'relative_path=Movies/Kinetic Music/Hand Music/,' in line)
assert selected, 'Expected pre-existing app-owned Hand videos'
(P/'hand_media_before.txt').write_text(selected,encoding='utf-8')
data=json.loads((P/'data_before.json').read_text());data['handMediaManifestSha256']=hashlib.sha256(selected.encode()).hexdigest();data['handRecordingCount']=len(selected.splitlines())
data['initialMediaQueryCorrection']='Initial projection used display_name instead of _display_name; corrected before first Phase 07 install.'
(P/'data_before.json').write_text(json.dumps(data,indent=2))
print('Pre-install protected Hand recording rows:',data['handRecordingCount'])
