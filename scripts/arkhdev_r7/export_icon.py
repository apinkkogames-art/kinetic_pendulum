"""Deterministic export of the EDITED EXISTING SVG. No generative raster edit.
Requires Pillow and installed Chrome. SVG is the editable production master.
"""
from pathlib import Path
import subprocess, json, shutil, hashlib, math
from PIL import Image, ImageDraw, ImageFont, ImageCms
R=Path(__file__).resolve().parents[2]
E=R/'handover/arkhdev_r7_violet_ui/evidence_optional'; O=R/'handover/arkhdev_r7_violet_ui/icon'
O.mkdir(parents=True,exist_ok=True)
SVG=R/'design/source/brand/kinetic_music_mark.svg'
CHROME=Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')
icc=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
before=Image.open(R/'app/src/main/res/drawable-nodpi/brand_mark.png').convert('RGB')
if (E/'icon_before.png').exists():before=Image.open(E/'icon_before.png').convert('RGB')
else:before.save(E/'icon_before.png')
svg=SVG.read_text(encoding='utf-8').replace('<rect id="black-underlay" width="512" height="512" fill="#000000"/>','')
html=E/'render_icon.html'
html.write_text('<!doctype html><style>html,body{margin:0;padding:0;background:transparent}svg{display:block}</style>'+svg,encoding='utf-8')
raw=E/'icon_foreground_render.png'
cmd=[str(CHROME),'--headless=new','--no-first-run','--no-default-browser-check','--disable-extensions','--hide-scrollbars','--force-device-scale-factor=2','--window-size=512,640','--default-background-color=00000000','--user-data-dir='+str(E/'chrome_icon_profile'),'--screenshot='+str(raw),html.as_uri()]
p=subprocess.run(cmd,capture_output=True,text=True,timeout=90)
(E/'icon_render_command.json').write_text(json.dumps({'command':cmd,'exit_code':p.returncode},indent=2))
assert p.returncode==0 and raw.is_file()
fg=Image.open(raw).convert('RGBA').crop((0,0,1024,1024)).resize((512,512),Image.Resampling.LANCZOS)
assert fg.getpixel((0,0))[3]==0, 'Foreground must be genuinely transparent'
fg.save(R/'app/src/main/res/drawable-nodpi/brand_mark_foreground.png',icc_profile=icc)
black=Image.new('RGBA',(512,512),'#000000');black.alpha_composite(fg)
play=black.convert('RGB')
assert play.getpixel((0,0))==(0,0,0)
for target in [O/'Kinetic_ARKHDEV_PLAY_ICON_512.png',R/'app/src/main/res/drawable-nodpi/brand_mark.png',R/'design/export/previews/kinetic_music_mark_512.png']:
    play.save(target,icc_profile=icc)
shutil.copy2(SVG,O/'kinetic_music_mark_master.svg')
# Foreground on a 108dp layer, logo centered. Main orbit is inside radius33dp;
# transparent overscan carries only the subtle halo. No opaque foreground tile.
adaptive=Image.new('RGBA',(432,432),(0,0,0,0))
logo=fg.resize((328,328),Image.Resampling.LANCZOS)
adaptive.alpha_composite(logo,(52,52))
(R/'app/src/main/res/drawable-nodpi').mkdir(exist_ok=True)
adaptive.save(R/'app/src/main/res/drawable-nodpi/ic_launcher_foreground.png',icc_profile=icc)
for density,size in [('mdpi',48),('hdpi',72),('xhdpi',96),('xxhdpi',144),('xxxhdpi',192)]:
    folder=R/f'app/src/main/res/mipmap-{density}';folder.mkdir(exist_ok=True)
    thumb=play.resize((size,size),Image.Resampling.LANCZOS)
    # Legacy-only fallbacks have actual rounded/circular silhouettes. API29+
    # uses the adaptive resource; Play listing alone retains opaque black corners.
    for name,rounding in [('ic_launcher',.23),('ic_launcher_round',.5)]:
        scale=4;mask=Image.new('L',(size*scale,size*scale),0);md=ImageDraw.Draw(mask)
        md.rounded_rectangle((scale,scale,size*scale-scale-1,size*scale-scale-1),radius=int(size*scale*rounding),fill=255)
        shaped=thumb.convert('RGBA');shaped.putalpha(mask.resize((size,size),Image.Resampling.LANCZOS))
        shaped.save(folder/(name+'.png'),icc_profile=icc)
for size in [24,48,72,192,512]:
    play.resize((size,size),Image.Resampling.LANCZOS).save(O/f'icon_{size}.png',icc_profile=icc)
    if size in [24,48]:play.resize((size,size),Image.Resampling.LANCZOS).save(R/f'design/export/previews/kinetic_music_mark_{size}.png',icc_profile=icc)
font=ImageFont.truetype(r'C:\Windows\Fonts\segoeui.ttf',22)
preview=Image.new('RGB',(1024,552),'#000000');preview.paste(before,(0,40));preview.paste(play,(512,40))
d=ImageDraw.Draw(preview);d.text((20,8),'BEFORE - R5/R6',font=font,fill='white');d.text((532,8),'AFTER - R7',font=font,fill='white')
preview.save(O/'ICON_BEFORE_AFTER.png',icc_profile=icc)
sheet=Image.new('RGB',(1080,640),'#111111');d=ImageDraw.Draw(sheet)
x=20
for size in [48,72,192,512]:
    sheet.paste(play.resize((size,size),Image.Resampling.LANCZOS),(x,50));d.text((x,15),f'{size}px',font=font,fill='white');x+=size+40
sheet.save(O/'ICON_SIZE_REVIEW.png')
mask_sheet=Image.new('RGB',(768,300),'#151515');d=ImageDraw.Draw(mask_sheet)
base=Image.new('RGBA',(432,432),'black');base.alpha_composite(adaptive)
for i,shape in enumerate(['Circle','Squircle','Rounded square']):
    mask=Image.new('L',(432,432),0);md=ImageDraw.Draw(mask)
    if i==0:md.ellipse((72,72,360,360),fill=255)
    else:md.rounded_rectangle((72,72,360,360),radius=110 if i==1 else 58,fill=255)
    tile=Image.new('RGBA',(432,432),'#151515');tile.paste(base,(0,0),mask)
    tile=tile.crop((66,66,366,366)).resize((240,240),Image.Resampling.LANCZOS)
    mask_sheet.paste(tile.convert('RGB'),(i*256+8,45));d.text((i*256+8,10),shape,font=font,fill='white')
mask_sheet.save(O/'ADAPTIVE_MASK_REVIEW.png')
# Quantify visible core inside guaranteed central 66dp circle; low alpha glow can
# extend outside that circle. Use alpha-weighted brightness so blur is not core.
core=[]
for y in range(432):
    for x in range(432):
        r,g,b,a=adaptive.getpixel((x,y))
        if max(r,g,b)*a/255>=100:core.append(math.hypot(x-216,y-216)/4)
result={'master':str(SVG),'strategy':'edit existing SVG; Chrome rasterization + Pillow size/color exports','generative_tool_used':False,'play_size':play.size,'play_mode':play.mode,'play_opaque':True,'play_srgb':True,'adaptive_grid_dp':108,'adaptive_core_max_radius_dp':max(core),'guaranteed_safe_radius_dp':33,'safe_core':max(core)<=33,'monochrome_preexisting':True,'monochrome_added':(R/'app/src/main/res/mipmap-anydpi-v33/ic_launcher.xml').is_file()}
(E/'icon_validation.json').write_text(json.dumps(result,indent=2))
assert result['safe_core'],result
print(json.dumps(result,indent=2))
