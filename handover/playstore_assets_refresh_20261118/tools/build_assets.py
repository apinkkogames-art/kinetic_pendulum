"""Native HTML/SVG listing refresh. Phone pixels are preserved from owner PNGs.
No app build/device test/generative repaint is involved. Original inputs stay read-only.
"""
from pathlib import Path
import subprocess, shutil, hashlib, json, csv, zipfile, html, re
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageCms

ROOT=Path(__file__).resolve().parents[1]
INPUT=Path(r'D:\KINEKTIC MUSIC PENDULUM\store_listing')
ICON=Path(r'D:\PROJECT\KINETIC_PENDULUM_ARKHDEV_NEW_APP\handover\arkhdev_r5\icon\Kinetic_ARKHDEV_PLAY_ICON_512.png')
CHROME=Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')
ASSETS=ROOT/'assets';LAY=ROOT/'source_layouts';SRC=ROOT/'sources/input';EV=ROOT/'evidence_optional'
for p in [ASSETS/'screenshots',LAY,SRC,EV]:p.mkdir(parents=True,exist_ok=True)
ICC=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
SPECS=[
 ('01_make_motion_musical','MAKE MOTION','MUSICAL','THE CREATIVE EXPERIENCE','A little motion. A melody of your own.',90),
 ('02_explore_motion_styles','EXPLORE 19','MOTION STYLES','VISUAL RHYTHM','Find a new way to see your sound.',86),
 ('03_shape_your_own_sound','SHAPE YOUR','OWN SOUND','20 MODELED INSTRUMENTS','From delicate keys to resonant strings.',91),
 ('04_mix_three_musical_layers','MIX THREE','MUSICAL LAYERS','MORE DEPTH. MORE POSSIBILITY.','Melody. Harmony. Atmosphere.',84),
 ('05_play_with_hand_gestures','PLAY WITH','HAND GESTURES','HAND MUSIC · FULLSCREEN','Change your gesture. Change the chord.',86),
 ('06_turn_expressions_into_music','TURN EXPRESSIONS','INTO MUSIC','FACE MUSIC · FULLSCREEN','Smile to play. Explore with expression.',76),
 ('07_record_export_your_creations','RECORD & EXPORT','YOUR CREATIONS','TAKE YOUR MUSIC FURTHER','Export audio as WAV. Motion as MP4.',78),
 ('08_save_replay_create_again','SAVE. REPLAY.','CREATE AGAIN.','YOUR PERSONAL COLLECTION','Keep your ideas. Make them your own.',88),
]
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
inputs={}
for slug,*_ in SPECS:
    p=INPUT/'assets/screenshots'/f'{slug}.png';assert Image.open(p).size==(1080,1920)
    inputs[str(p)]=sha(p);shutil.copy2(p,SRC/p.name)
banner_input=INPUT/'assets/feature_graphic_1024x500.png';inputs[str(banner_input)]=sha(banner_input)
shutil.copy2(banner_input,SRC/banner_input.name)
shutil.copy2(ICON,ASSETS/'app_icon_512.png')

CSS='''
*{box-sizing:border-box}html,body{margin:0;padding:0;width:1080px;height:1920px;overflow:hidden;background:#000;color:#fff;font-family:"Segoe UI",sans-serif}
.artboard{position:relative;width:1080px;height:1920px;overflow:hidden;background:radial-gradient(ellipse at -15% 64%,#ff24bd18 0,transparent 56%),radial-gradient(ellipse at 112% 68%,#28d9ff16 0,transparent 50%),#000}
.arcs,.phone-preserved{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
.arcs{z-index:0}.phone-preserved{z-index:2;filter:drop-shadow(0px 22px 28px #000b)}
.brand{position:absolute;left:56px;top:42px;display:flex;align-items:center;gap:18px;z-index:3}
.brand img{width:82px;height:82px}.brand-name{font-size:24px;font-weight:700;letter-spacing:2.2px;line-height:1.1}
.brand-sub{margin-top:10px;font-size:13px;letter-spacing:6px;color:#bcaecb}
.index{position:absolute;right:64px;top:53px;display:flex;align-items:center;gap:10px;font-size:36px;font-weight:300;color:#f5f1ff;z-index:3}
.index small{font-size:16px;letter-spacing:2px;color:#9a8da9}.index:before{content:"";height:30px;width:2px;background:linear-gradient(#ff24bd,#8854ff,#28d9ff);margin-right:12px}
.category{position:absolute;left:64px;top:166px;font-size:18px;letter-spacing:2.7px;font-weight:600;color:#a8eafa;z-index:3;display:flex;align-items:center;gap:13px}
.category:before{content:"";width:34px;height:3px;background:linear-gradient(90deg,#ff24bd,#8854ff,#28d9ff)}
h1{position:absolute;left:60px;top:213px;margin:0;font-weight:750;line-height:1.015;letter-spacing:-3.6px;z-index:3}
h1 .accent{background:linear-gradient(104deg,#ff51cc 2%,#e779ff 62%,#70eaff 100%);background-clip:text;-webkit-background-clip:text;color:transparent}
.support{position:absolute;left:64px;top:419px;color:#beb4cc;font-size:25px;line-height:1.35;z-index:3;letter-spacing:.05px}
.footer-line{position:absolute;left:64px;right:64px;top:1854px;height:1px;background:linear-gradient(90deg,#ff24bd99,#8854ff38 48%,#28d9ff99);z-index:3}
.footer{position:absolute;left:64px;right:64px;top:1874px;display:flex;align-items:center;justify-content:space-between;color:#a89ab8;font-size:17px;letter-spacing:.7px;z-index:3}
.footer .right{font-size:13px;letter-spacing:2.2px;color:#a5dce7}
'''

def brand():
    return '<div class="brand"><img src="../assets/app_icon_512.png" alt="Kinetic Music: Pendulum"><div><div class="brand-name">KINETIC MUSIC</div><div class="brand-sub">PENDULUM</div></div></div>'
def arcs(banner=False):
    if banner:
        paths='''<path d="M 584 459 C 520 316 588 91 780 26" stroke="url(#plasma)" stroke-width="2" opacity=".7"/><path d="M 633 499 C 1003 551 1080 273 975 113" stroke="#28d9ff" stroke-width="2" opacity=".65"/><path d="M 558 499 C 453 282 572 40 803 -6" stroke="url(#plasma)" opacity=".22"/>'''
        view='0 0 1024 500'
    else:
        paths='''<path d="M 851 412 C 572 224 167 416 49 846 C -77 1307 132 1702 431 1912" stroke="url(#plasma)" stroke-width="3" opacity=".55"/><path d="M 1014 640 C 1207 1114 1083 1682 761 1927" stroke="#28d9ff" stroke-width="3" opacity=".48"/><path d="M 805 380 C 523 204 119 422 7 841 C -117 1288 68 1739 391 1938" stroke="url(#plasma)" stroke-width="1" opacity=".22"/><path d="M 1050 617 C 1240 1093 1123 1704 803 1948" stroke="#28d9ff" opacity=".18"/>'''
        view='0 0 1080 1920'
    return f'''<svg class="arcs" viewBox="{view}" fill="none" xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="plasma" x1="500" y1="300" x2="65" y2="1740" gradientUnits="userSpaceOnUse"><stop stop-color="#ff24bd"/><stop offset=".54" stop-color="#a343fa"/><stop offset="1" stop-color="#8854ff"/></linearGradient></defs>{paths}</svg>'''

def phone_image(filename,banner=False):
    if banner:
        view='0 0 1024 500';width=1024;height=500
        # Both original phone bodies, in their original stack and positions.
        clip='<rect x="595" y="99" width="165" height="314.7327868852459" rx="24"/><rect x="742" y="46" width="197" height="378.8901639344262" rx="24"/>'
    else:
        view='0 0 1080 1920';width=1080;height=1920
        clip='<rect x="198" y="486" width="684" height="1339.2065573770492" rx="59"/><rect x="881" y="741" width="6" height="105" rx="2"/>'
    return f'''<svg class="phone-preserved" viewBox="{view}" xmlns="http://www.w3.org/2000/svg"><defs><clipPath id="original-phones">{clip}</clipPath></defs><image href="../sources/input/{filename}" x="0" y="0" width="{width}" height="{height}" clip-path="url(#original-phones)"/></svg>'''

def document(body,css,title):return '<!doctype html><html lang="en"><meta charset="utf-8"><title>'+html.escape(title)+'</title><style>'+CSS+css+'</style><main class="artboard">'+body+'</main></html>'
for index,(slug,line1,line2,category,support,size) in enumerate(SPECS,1):
    footer='Illustrative camera · Actual app UI' if index in [5,6] else 'Motion. Sound. Possibility.'
    body=arcs()+phone_image(slug+'.png')+brand()+f'<div class="index">{index:02}<small>/ 08</small></div>'
    body+=f'<div class="category">{html.escape(category)}</div><h1 style="font-size:{size}px">{html.escape(line1)}<br><span class="accent">{html.escape(line2)}</span></h1><div class="support">{html.escape(support)}</div>'
    body+='<div class="footer-line"></div><div class="footer"><span>'+footer+'</span><span class="right">CREATE YOUR OWN</span></div>'
    (LAY/(slug+'.html')).write_text(document(body,'',slug),encoding='utf-8')

banner_css='''html,body,.artboard{width:1024px;height:500px}.artboard{background:radial-gradient(ellipse at 90% 82%,#28d9ff17,transparent 60%),radial-gradient(ellipse at 56% 54%,#ff24bd1c,transparent 62%),#000}.brand{left:40px;top:34px;gap:12px}.brand img{width:72px;height:72px}.brand-name{font-size:20px;letter-spacing:1.7px}.brand-sub{font-size:11px;letter-spacing:4.7px;margin-top:8px}h1{left:48px;top:167px;font-size:56px;line-height:1.12;letter-spacing:-2px;font-weight:700}.banner-note{position:absolute;left:52px;top:355px;font-size:14px;letter-spacing:2px;color:#acdce9}.banner-rule{position:absolute;left:52px;top:330px;width:140px;height:2px;background:linear-gradient(90deg,#ff24bd,#8854ff,#28d9ff)}'''
body=arcs(True)+phone_image(banner_input.name,True)+brand()+'<h1>Where motion<br><span class="accent">becomes music.</span></h1><div class="banner-rule"></div><div class="banner-note">COMPOSE · PLAY · EXPORT</div>'
(LAY/'feature_graphic.html').write_text(document(body,banner_css,'Kinetic Music: Pendulum — feature graphic'),encoding='utf-8')

commands=[]
def render(name,width,height,dest):
    raw=EV/(name+'_render.png')
    cmd=[str(CHROME),'--headless=new','--no-first-run','--no-default-browser-check','--disable-extensions','--hide-scrollbars','--allow-file-access-from-files','--force-device-scale-factor=1',f'--window-size={width},{height}','--user-data-dir='+str(EV/'chrome_profile'),'--screenshot='+str(raw),(LAY/(name+'.html')).as_uri()]
    p=subprocess.run(cmd,capture_output=True,text=True,timeout=60);commands.append({'command':cmd,'exit_code':p.returncode})
    assert p.returncode==0 and raw.is_file(),p.stderr[-500:]
    image=Image.open(raw).convert('RGB');assert image.size==(width,height),image.size
    image.save(dest,icc_profile=ICC)
    print('Rendered',dest.name,flush=True)
for slug,*_ in SPECS:render(slug,1080,1920,ASSETS/'screenshots'/f'{slug}.png')
render('feature_graphic',1024,500,ASSETS/'feature_graphic_1024x500.png')
(EV/'render_commands.json').write_text(json.dumps(commands,indent=2),encoding='utf-8')

checks=[]
for slug,*_ in SPECS:
    old=Image.open(SRC/(slug+'.png')).convert('RGB');new=Image.open(ASSETS/'screenshots'/f'{slug}.png').convert('RGB')
    mask=Image.new('L',old.size);d=ImageDraw.Draw(mask)
    d.rounded_rectangle((204,492,875,1818),radius=54,fill=255)
    channels=ImageChops.difference(old,new).split()
    delta=ImageChops.lighter(ImageChops.lighter(channels[0],channels[1]),channels[2])
    assert ImageChops.multiply(delta,mask).getbbox() is None,slug+' phone pixels changed'
    checks.append({'file':slug+'.png','size':[1080,1920],'protected_phone_pixels_identical':True,'protected_pixel_count':sum(mask.histogram()[1:])})
old=Image.open(SRC/banner_input.name).convert('RGB');new=Image.open(ASSETS/banner_input.name).convert('RGB')
mask=Image.new('L',old.size);d=ImageDraw.Draw(mask);d.rounded_rectangle((601,105,754,407),radius=20,fill=255);d.rounded_rectangle((748,52,932,418),radius=20,fill=255)
channels=ImageChops.difference(old,new).split()
delta=ImageChops.lighter(ImageChops.lighter(channels[0],channels[1]),channels[2])
assert ImageChops.multiply(delta,mask).getbbox() is None,'Banner phone pixels changed'
checks.append({'file':banner_input.name,'size':[1024,500],'protected_phone_pixels_identical':True})
assert sha(ASSETS/'app_icon_512.png')==sha(ICON)
assert all(sha(Path(path))==value for path,value in inputs.items()),'Original listing input changed'

# Compact review sheet; the production assets retain the exact original sizes.
sheet=Image.new('RGB',(1200,1310),'#101014')
font=ImageFont.truetype(r'C:\Windows\Fonts\segoeui.ttf',18)
draw=ImageDraw.Draw(sheet);draw.text((20,12),'KINETIC MUSIC: PENDULUM  /  NEON ARC REFRESH',fill='white',font=font)
for i,(slug,*_) in enumerate(SPECS):
    image=Image.open(ASSETS/'screenshots'/f'{slug}.png').resize((270,480),Image.Resampling.LANCZOS)
    x=20+(i%4)*300;y=50+(i//4)*510;sheet.paste(image,(x,y));draw.text((x,y+484),f'{i+1:02} / 08',fill='#a7dce8',font=font)
sheet.paste(Image.open(ASSETS/'feature_graphic_1024x500.png').resize((410,200),Image.Resampling.LANCZOS),(320,1090))
sheet.paste(Image.open(ASSETS/'app_icon_512.png').convert('RGB').resize((180,180),Image.Resampling.LANCZOS),(80,1100))
sheet.save(ROOT/'PREVIEW_CONTACT_SHEET.jpg',quality=93)
validation={'status':'PASS','owner_visual_review':'PENDING','strategy':'native HTML/SVG redesign; original phone composites clipped without scaling or repainting','new_icon_source':str(ICON),'icon_byte_identical_to_R5':True,'phone_checks':checks,'original_input_sha256_unchanged':inputs,'camera_watermarks_inside_phone':'Preserved exactly as requested, including logos already baked into screenshot pixels. Only exterior branding is refreshed.','app_code_build_release_or_device_tests_performed':False,'google_play_upload_performed':False}
(ROOT/'VALIDATION.json').write_text(json.dumps(validation,indent=2),encoding='utf-8')
(ROOT/'README_ID.md').write_text('''# Aset Play Store terbaru — Kinetic Music: Pendulum

18 November 2026. Desain luar diperbarui mengikuti ikon R5: hitam, neon magenta, violet dan cyan. Mockup HP, posisi/ukuran HP, screenshot aplikasi, model Hand/Face dan watermark yang sudah menyatu di dalam HP dipertahankan. Ini bukan capture aplikasi baru.

Isi assets: app_icon_512.png (512×512, ikon R5 opaque sRGB), feature_graphic_1024x500.png (1024×500), dan screenshots/01–08 (1080×1920). Nama file mempertahankan urutan listing lama. Semua hasil PNG warna sRGB; banner/listing opaque RGB. Tidak ada perubahan APK/AAB, source aplikasi, data perangkat atau upload Play.

VALIDATION.json membuktikan area HP sama secara piksel, ukuran tetap, ikon identik dengan R5 dan input asli tidak berubah. MANIFEST.csv memuat ukuran dan SHA-256 aset. PREVIEW_CONTACT_SHEET.jpg untuk tinjauan saja, bukan untuk diunggah sebagai screenshot listing.

Layout editable dan input referensi dipertahankan secara lokal di source_layouts/ dan sources/input/; tidak dimasukkan ke ZIP aset agar paket unggah ringkas. tools/build_assets.py mereproduksi hasil dengan Chrome/Pillow. Tidak menggunakan template Adobe atau generative repaint pada screenshot.

OWNER VISUAL REVIEW PENDING. Tidak ada upload otomatis ke Google Play.
''',encoding='utf-8')
rows=[]
for p in sorted(ASSETS.rglob('*.png')):
    image=Image.open(p);rows.append({'path':p.relative_to(ROOT).as_posix(),'width':image.width,'height':image.height,'bytes':p.stat().st_size,'sha256':sha(p)})
with (ROOT/'MANIFEST.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['path','width','height','bytes','sha256']);w.writeheader();w.writerows(rows)
zip_path=ROOT.parent/'Kinetic_Music_Pendulum_PlayStore_Assets_Neon_Arc_20261118.zip'
payload=[ROOT/row['path'] for row in rows]+[ROOT/'MANIFEST.csv',ROOT/'README_ID.md',ROOT/'VALIDATION.json']
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for p in payload:z.write(p,p.relative_to(ROOT).as_posix())
with zipfile.ZipFile(zip_path) as z:
    assert z.testzip() is None
    names=z.namelist();assert len(names)==len(set(names))
    assert all('..' not in Path(n).parts and ':' not in n and not n.startswith(('/','\\')) for n in names)
    for row in rows:assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
integrity={'zip':str(zip_path),'bytes':zip_path.stat().st_size,'sha256':sha(zip_path),'assets':len(rows),'zip_crc':'PASS','duplicate_and_path_check':'PASS','asset_hashes':'PASS','phone_pixel_preservation':'PASS','owner_review':'PENDING'}
(ROOT/'DELIVERY_INTEGRITY.json').write_text(json.dumps(integrity,indent=2),encoding='utf-8')
print(json.dumps(integrity,indent=2),flush=True)
