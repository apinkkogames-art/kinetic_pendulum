"""Render existing HTML layouts with only the title node changed; check pixels."""
from pathlib import Path
import hashlib, html, json, subprocess, zipfile
from PIL import Image, ImageChops, ImageCms
R=Path(__file__).resolve().parents[2]
H=R/'handover/title_music_r5'; A=H/'assets'; E=H/'evidence_optional'
S=R/'store_title_music_r5/source_layouts'
L=R/'store_listing_violet_20261119/source_layouts'
OLD=R/'handover/store_listing_violet_20261119/assets'
CHROME=Path('C:/Program Files/Google/Chrome/Application/chrome.exe')
ICC=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    for d in [A/'screenshots',S,E]:d.mkdir(parents=True,exist_ok=True)
    specs=json.loads((R/'store_listing_violet_20261119/CAPTURE_MAPPING.json').read_text())['specs']
    items=[('feature_graphic','feature_graphic_1024x500.png',1024,500,(60,168,500,235))]
    items += [(x['slug'],'screenshots/'+x['slug']+'.png',1080,1920,(145,85,440,120)) for x in specs]
    rows=[]
    for slug,target,w,h,allowed in items:
        original=(L/(slug+'.html')).read_text(encoding='utf-8')
        assert original.count('Pendulum Melody')==1
        updated=original.replace('Pendulum Melody','Pendulum Music')
        assert updated.replace('Pendulum Music','Pendulum Melody')==original
        source=S/(slug+'.html');source.write_text(updated,encoding='utf-8')
        dest=A/target
        cmd=[str(CHROME),'--headless=new','--no-first-run','--no-default-browser-check','--hide-scrollbars',
             '--disable-extensions','--disable-background-networking','--allow-file-access-from-files','--force-device-scale-factor=1',
             '--user-data-dir='+str(E/'chrome_listing_profile'),'--window-size='+str(w)+','+str(h),'--screenshot='+str(dest),
             '--timeout=15000','--virtual-time-budget=1500',source.as_uri()]
        run=subprocess.run(cmd,capture_output=True,timeout=60)
        assert run.returncode==0 and dest.exists(),run.stderr[-1000:]
        with Image.open(dest) as im:
            assert im.size==(w,h)
            im.convert('RGB').save(dest,optimize=True,icc_profile=ICC)
        with Image.open(OLD/target) as before,Image.open(dest) as after:
            box=ImageChops.difference(before.convert('RGB'),after.convert('RGB')).getbbox()
            assert box is not None
            assert box[0]>=allowed[0] and box[1]>=allowed[1] and box[2]<=allowed[2] and box[3]<=allowed[3],(slug,box,allowed)
        rows.append(dict(path=target,width=w,height=h,bytes=dest.stat().st_size,sha256=sha(dest),
                         changed_pixel_bbox=box,only_title_region_changed=True,
                         original_png_sha256=sha(OLD/target),html_title_only_change=True))
        print(slug,box,flush=True)
    assert len(list(A.rglob('*.png')))==9
    (H/'LISTING_VALIDATION.json').write_text(json.dumps(dict(status='PASS_TITLE_ONLY_PIXELS',assets=rows,
        count=9,icon_unchanged_not_reexported=True,subjects_and_tracking_unchanged=True),indent=2),encoding='utf-8')
    archive=H/'Kinetic_Pendulum_Music_STORE_9_PNG.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for row in rows:z.write(A/row['path'],row['path'])
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and len(z.namelist())==9
        for row in rows:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
    cards=''.join('<article><a href="assets/'+r['path']+'"><img src="assets/'+r['path']+'"></a><p>'+html.escape(r['path'])+'</p></article>' for r in rows)
    (H/'REVIEW.html').write_text('<!doctype html><meta charset="utf-8"><title>Kinetic: Pendulum Music</title><style>body{background:#000;color:#fcfaff;font:16px Segoe UI;margin:28px}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:20px}img{width:100%;height:auto}article{background:#100b19;padding:12px;border-radius:16px}p{color:#b779ff}</style><h1>Kinetic: Pendulum Music</h1><p>Title-only update: 1 banner and 8 listing screenshots.</p><main>'+cards+'</main>',encoding='utf-8')
    print(json.dumps({'zip':str(archive),'bytes':archive.stat().st_size,'sha256':sha(archive)}))
if __name__=='__main__':main()
