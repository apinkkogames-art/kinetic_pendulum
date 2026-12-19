"""Read-only baseline capture before implementation; never copies private device data."""
from pathlib import Path
import hashlib, json, shutil, zipfile, os
from PIL import Image, ImageOps, ImageDraw
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).parent
SKIP={'.gradle','.kotlin','.git','build','__pycache__'}
def inventory():
    result={}
    for p in ROOT.rglob('*'):
        rel=p.relative_to(ROOT)
        if p.is_file() and not SKIP.intersection(rel.parts) and 'phase_01a_r3r1' not in rel.parts:
            result[rel.as_posix()]={'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
    return result
if __name__=='__main__':
    target=OUT/'BASELINE_INVENTORY.json'
    assert not target.exists(), 'Never overwrite an existing phase baseline'
    target.write_text(json.dumps(inventory(),indent=2),encoding='utf-8')
    shutil.copyfile(Path('C:/Users/apinkkoo/Downloads/KINETIC_PENDULUM_R3R1_CODEX_FINAL.md'), OUT/'OWNER_PHASE_PROMPT.md')
    ref=ROOT/'design/reference/competitor'
    files=sorted(ref.glob('*.jpeg'))
    records=[{'index':i+1,'file':p.name,**inventory_item} for i,p in enumerate(files)
        for inventory_item in [{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}]]
    archives={p.name:zipfile.ZipFile(p).namelist() for p in ref.glob('*.zip')}
    (OUT/'COMPETITOR_INVENTORY.json').write_text(json.dumps({'images':records,'zipEntries':archives},indent=2))
    temp=Path(os.environ['TEMP'])/'kinetic-r3r1-reference';temp.mkdir(exist_ok=True)
    for page in range((len(files)+9)//10):
        sheet=Image.new('RGB',(1500,1320),'#222222');d=ImageDraw.Draw(sheet)
        for cell,p in enumerate(files[page*10:(page+1)*10]):
            x=(cell%5)*300;y=(cell//5)*660
            im=Image.open(p);im.thumbnail((290,610));sheet.paste(im,(x+(300-im.width)//2,y+32))
            d.text((x+8,y+8),f'{page*10+cell+1:02} | {p.stem.split(" at ")[-1]}',fill='white')
        sheet.save(temp/f'reference_{page+1}.jpg',quality=90)
    print(json.dumps({'baselineFiles':len(inventory()),'referenceImages':len(files),'archives':len(archives),'referenceGrids':str(temp)}))
