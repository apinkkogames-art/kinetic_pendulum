from pathlib import Path
from PIL import Image,ImageChops,ImageDraw
import json
root=Path(__file__).resolve().parents[1];rows=[]
for p in sorted((root/'assets/screenshots').glob('*.png')):
    original=Image.open(root/'sources/input'/p.name).convert('RGB');current=Image.open(p).convert('RGB')
    mask=Image.new('L',current.size);ImageDraw.Draw(mask).rounded_rectangle((204,492,875,1818),radius=54,fill=255)
    differences=ImageChops.difference(original,current).split()
    assert all(ImageChops.multiply(c,mask).getbbox() is None for c in differences),p.name
    rows.append({'file':p.name,'R_changed_pixels':0,'G_changed_pixels':0,'B_changed_pixels':0,'protected_phone_pixels':sum(mask.histogram()[1:])})
p=root/'assets/feature_graphic_1024x500.png'
original=Image.open(root/'sources/input'/p.name).convert('RGB');current=Image.open(p).convert('RGB')
mask=Image.new('L',current.size);d=ImageDraw.Draw(mask);d.rounded_rectangle((601,105,754,407),radius=20,fill=255);d.rounded_rectangle((748,52,932,418),radius=20,fill=255)
assert all(ImageChops.multiply(c,mask).getbbox() is None for c in ImageChops.difference(original,current).split())
rows.append({'file':p.name,'R_changed_pixels':0,'G_changed_pixels':0,'B_changed_pixels':0})
out={'status':'PASS','method':'exact independent R/G/B channel comparison within preserved phone regions; no luma approximation','results':rows}
(root/'evidence_optional/exact_rgb_preservation.json').write_text(json.dumps(out,indent=2))
print('PASS: all 8 listing phone regions and both banner phones retain exact RGB pixels. No rerender performed.')
