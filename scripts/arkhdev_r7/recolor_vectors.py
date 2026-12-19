"""Only authored UI vector colors. Never touches rasters, scene presets or keyframes."""
from pathlib import Path
import json

R = Path(__file__).resolve().parents[2]

def normalized(value):
    if isinstance(value, dict):
        return {k: ('UI_COLOR' if k == 'c' and value.get('ty') in ('st', 'fl') else normalized(v)) for k,v in value.items()}
    if isinstance(value, list): return [normalized(v) for v in value]
    return value

for path in (R/'app/src/main/res/raw').glob('export_*_premium.json'):
    before = json.loads(path.read_text(encoding='utf-8'))
    after = json.loads(json.dumps(before))
    count = 0
    def visit(value):
        global count
        if isinstance(value, dict):
            if value.get('ty') in ('st','fl') and isinstance(value.get('c'),dict) and value['c'].get('a') == 0:
                old = value['c']['k']
                # Only the two known decorative trace colors, not arbitrary JSON numbers.
                if old in ([.098,.945,1,1], [1,.169,.71,1]):
                    rgb = (183,121,255) if old[0] < .5 else (136,84,255)
                    value['c']['k'] = [x/255 for x in rgb] + [old[3]]
                    count += 1
            for v in value.values(): visit(v)
        elif isinstance(value,list):
            for v in value: visit(v)
    visit(after)
    assert normalized(before) == normalized(after), 'Animation structure changed'
    if count:
        path.write_text(json.dumps(after,separators=(',',':'))+'\n',encoding='utf-8')
    print(path.name, 'decorative strokes changed',count, 'animation structure unchanged')

for path in (R/'app/src/main/res/drawable').glob('face_guide_*.xml'):
    before = path.read_text(encoding='utf-8')
    after = before.replace('android:strokeColor="#19F1FF"','android:strokeColor="#B779FF"')
    if before != after:
        path.write_text(after,encoding='utf-8')
        print(path.name, 'instruction accent only')
