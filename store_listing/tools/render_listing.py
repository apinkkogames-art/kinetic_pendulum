"""Code-native marketing layouts embedding unmodified ADB PNGs as image elements.

No application UI is regenerated. Only OS bars are excluded by the viewport.
Requires Python/Pillow and the installed Chrome browser. No app build is performed.
"""
from pathlib import Path
import subprocess, os, json, html, sys
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'store_listing'
E=ROOT/'handover/store_listing/evidence_optional'
LAY=OUT/'source_layouts';LAY.mkdir(exist_ok=True)
CHROME=Path('C:/Program Files/Google/Chrome/Application/chrome.exe')
SPECS=[
 dict(slug='01_make_motion_musical',headline='MAKE MOTION\nMUSICAL',size=94,category='THE CREATIVE EXPERIENCE',support='A little motion. A melody of your own.',capture='01b_composer_magenta_drift.png'),
 dict(slug='02_explore_motion_styles',headline='EXPLORE 19\nMOTION STYLES',size=88,category='VISUAL RHYTHM',support='Find a new way to see your sound.',capture='02_animation_catalog.png'),
 dict(slug='03_shape_your_own_sound',headline='SHAPE YOUR\nOWN SOUND',size=96,category='20 MODELED INSTRUMENTS',support='From delicate keys to resonant strings.',capture='03_instrument_catalog.png'),
 dict(slug='04_mix_three_musical_layers',headline='MIX THREE\nMUSICAL LAYERS',size=86,category='MORE DEPTH. MORE POSSIBILITY.',support='Melody. Harmony. Atmosphere.',capture='04_mixer_melody_harmony.png'),
 dict(slug='05_play_with_hand_gestures',headline='PLAY WITH\nHAND GESTURES',size=88,category='HAND MUSIC · FULLSCREEN',support='Change your gesture. Change the chord.',capture='05f_hand_fullscreen_actual.png',camera_art='hand'),
 dict(slug='06_turn_expressions_into_music',headline='TURN EXPRESSIONS\nINTO MUSIC',size=78,category='FACE MUSIC · FULLSCREEN',support='Smile to play. Explore with expression.',capture='06c_face_fullscreen_actual.png',camera_art='face'),
 dict(slug='07_record_export_your_creations',headline='RECORD & EXPORT\nYOUR CREATIONS',size=80,category='TAKE YOUR MUSIC FURTHER',support='Export audio as WAV. Motion as MP4.',capture='07b_mp4_export.png'),
 dict(slug='08_save_replay_create_again',headline='SAVE. REPLAY.\nCREATE AGAIN.',size=90,category='YOUR PERSONAL COLLECTION',support='Keep your ideas. Make them your own.',capture='08_my_creations_samples.png'),
]

CSS='''
*{box-sizing:border-box}html,body{margin:0;padding:0;width:1080px;height:1920px;overflow:hidden;background:#000;color:#fff;font-family:"Segoe UI",sans-serif}
.artboard{position:relative;width:1080px;height:1920px;overflow:hidden;background:radial-gradient(ellipse at 0% 66%,#380c3155 0,transparent 49%),radial-gradient(ellipse at 100% 58%,#28164d88 0,transparent 49%),#000}
.orbits{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
.brand{position:absolute;left:78px;top:62px;display:flex;gap:17px;align-items:center}
.brand img{width:52px;height:52px;border-radius:12px}.brand-name{font-size:22px;font-weight:650;letter-spacing:2.4px}.brand-sub{font-size:13px;letter-spacing:5.1px;color:#c2b2d0;margin-top:3px}
.number{position:absolute;right:80px;top:75px;font-size:20px;letter-spacing:4px;color:#a28fae}
.category{position:absolute;left:80px;top:158px;display:flex;align-items:center;gap:14px;font-size:20px;font-weight:600;letter-spacing:3px;color:#19f1ff}
.category:before{content:"";display:block;width:28px;height:2px;background:#19f1ff}
h1{position:absolute;left:76px;top:213px;margin:0;font-size:92px;line-height:1.025;font-weight:700;letter-spacing:-4px;white-space:pre-line}
h1 span{color:#fff}h1 span:last-child{color:#ff77d3}
.support{position:absolute;left:80px;top:421px;font-size:26px;letter-spacing:.1px;color:#c4b8d0}
.phone{position:absolute;padding:16px;border-radius:59px;background:linear-gradient(132deg,#9c8b9d 0,#302a35 7%,#111116 27%,#625466 51%,#1d1a25 67%,#85758d 100%);box-shadow:0 35px 65px #000b,0 0 0 2px #2a2531,0 0 90px #ff2bb514;z-index:3}
.phone:before{content:"";position:absolute;inset:4px;border:1px solid #cbb8d94d;border-radius:55px;pointer-events:none}
.phone:after{content:"";position:absolute;right:-5px;top:255px;height:105px;width:5px;background:linear-gradient(#88798c,#2e2832);border-radius:0 3px 3px 0}
.screen{position:relative;overflow:hidden;background:#000;border-radius:43px}.screen img{display:block;position:absolute;max-width:none;left:0}
.earpiece{position:absolute;top:5px;width:70px;height:3px;background:#17141b;border-radius:4px;left:calc(50% - 35px);z-index:4}
.footer{position:absolute;left:80px;right:80px;bottom:47px;display:flex;align-items:center;justify-content:space-between;font-size:19px;color:#a796b3;letter-spacing:1.1px}
.footer:before{content:"";height:2px;width:30px;background:#ff2bb5;margin-right:14px}.footer .right{margin-left:auto;font-size:17px;letter-spacing:2.3px}
.model{position:absolute;object-fit:contain;z-index:2}.model.hand{left:-16px;top:710px;width:475px;height:auto}.model.face{left:-125px;top:834px;width:660px;height:auto}
.model-note{position:absolute;left:70px;top:1555px;z-index:2;font-size:28px;line-height:1.55;letter-spacing:1px;font-weight:600;color:#ddd0e8}
.model-note em{font-style:normal;color:#19f1ff}.side-rule{position:absolute;left:90px;top:660px;width:1px;height:925px;background:linear-gradient(transparent,#ff2bb555,transparent)}
'''

def orbit(w=1080,h=1920):
    return f'''<svg class="orbits" viewBox="0 0 {w} {h}" fill="none" xmlns="http://www.w3.org/2000/svg"><g opacity=".24" stroke-width="1"><ellipse cx="570" cy="1260" rx="710" ry="500" transform="rotate(-24 570 1260)" stroke="#8854ff"/><ellipse cx="570" cy="1260" rx="770" ry="545" transform="rotate(-24 570 1260)" stroke="#ff2bb5"/><ellipse cx="570" cy="1260" rx="825" ry="580" transform="rotate(-24 570 1260)" stroke="#19f1ff" opacity=".38"/></g></svg>'''

def camera_svg(kind,width):
    raw=(E/('05f_hand_fullscreen_actual.png' if kind=='hand' else '06c_face_fullscreen_actual.png')).as_uri()
    art=(OUT/'source_art'/('hand_fullscreen_clean_camera.png' if kind=='hand' else 'face_fullscreen_camera_illustration.png')).as_uri()
    if kind=='hand':
        rects=[(36,175,1148,168),(36,2253,492,107),(36,2408,492,108),(738,2365,438,100)]
    else:
        rects=[(36,199,1148,207),(36,2000,510,108),(36,2126,510,119),(36,2264,510,108),(36,2408,510,108),(738,2365,438,100)]
    masks=''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="28"/>' for x,y,w,h in rects)
    guides=''
    if kind=='hand':
        # Same 21-joint indexing, six chains, colors and radius rules as HandCameraOverlay.
        # These landmarks are illustrative anatomical placements on the synthetic photo.
        pts=[(382,1190),(521,1090),(605,967),(678,881),(747,797),
             (512,785),(559,642),(596,530),(624,437),
             (416,758),(431,598),(438,486),(444,366),
             (326,804),(297,641),(276,531),(264,423),
             (237,853),(191,727),(158,641),(127,552)]
        chains=[[0,1,2,3,4],[0,5,6,7,8],[5,9,10,11,12],[9,13,14,15,16],[13,17,18,19,20],[17,0]]
        lines=''.join('<polyline points="'+' '.join(f'{pts[i][0]},{pts[i][1]}' for i in chain)+'"/>' for chain in chains)
        nodes=''.join(f'<circle cx="{x}" cy="{y}" r="4.2"/>' for x,y in pts)
        guides=f'<svg x="0" y="0" width="1220" height="2712" viewBox="0 0 841 1870" preserveAspectRatio="none"><g fill="none" stroke="#ff2bb5" stroke-width="3.36" stroke-linecap="round" stroke-linejoin="round">{lines}</g><g fill="#fff">{nodes}</g></svg>'
    return f'''<svg class="camera-composite" width="{width}" height="{2446*width/1220}" viewBox="0 124 1220 2446" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"><defs><clipPath id="actual-ui-{kind}">{masks}</clipPath></defs><image x="0" y="0" width="1220" height="2712" href="{art}" preserveAspectRatio="none"/>{guides}<image x="0" y="0" width="1220" height="2712" href="{raw}" clip-path="url(#actual-ui-{kind})"/></svg>'''

def phone(capture,x,y,width,feature=False,camera_art=None):
    # Keep the complete app content [0,124,1220,2570]. Do not crop application UI.
    scale=width/1220
    height=2446*scale
    pad=8 if feature else 16
    raw=(E/capture).as_uri()
    screen=camera_svg(camera_art,width) if camera_art else f'<img alt="Actual app UI, captured on POCO F6" src="{raw}" style="width:{width}px;height:{2712*scale}px;top:{-124*scale}px">'
    return f'''<div class="phone" style="left:{x}px;top:{y}px;padding:{pad}px;width:{width+2*pad}px;height:{height+2*pad}px;{('border-radius:24px' if feature else '')}"><div class="earpiece"></div><div class="screen" style="width:{width}px;height:{height}px;{('border-radius:16px' if feature else '')}">{screen}</div></div>'''

def make_page(spec,index):
    brand=(OUT/'assets/app_icon_512.png').as_uri()
    title=''.join('<span>'+html.escape(s)+'</span><br>' for s in spec['headline'].split('\n')).removesuffix('<br>')
    model=''
    if spec.get('camera_art'):
        device=phone(spec['capture'],198,486,652,camera_art=spec['camera_art'])
        footer='Illustrative camera · Actual app UI'
    else:
        device=phone(spec['capture'],198,486,652)
        footer='Motion. Sound. Possibility.'
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><title>{html.escape(spec['slug'])}</title><style>{CSS}</style><main class="artboard">{orbit()}<div class="brand"><img src="{brand}"><div><div class="brand-name">KINETIC MUSIC</div><div class="brand-sub">PENDULUM</div></div></div><div class="number">{index:02d} / 08</div><div class="category">{html.escape(spec['category'])}</div><h1 style="font-size:{spec['size']}px">{title}</h1><div class="support">{html.escape(spec['support'])}</div><div class="side-rule"></div>{model}{device}<div class="footer"><span>{footer}</span><span class="right">CREATE YOUR OWN</span></div></main></html>'''

def feature():
    css=CSS+'''html,body,.artboard{width:1024px;height:500px}.artboard{background:radial-gradient(ellipse at 79% 75%,#511442aa,transparent 66%),#000}.phone:after{display:none}.brand{left:65px;top:55px;gap:14px}.brand img{width:45px;height:45px}.brand-name{font-size:18px;letter-spacing:2px}.brand-sub{font-size:11px;letter-spacing:4px}h1{left:61px;top:171px;font-size:55px;line-height:1.12;letter-spacing:-2.2px;font-weight:650}h1 span:last-child{color:#ff77d3}'''
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><title>Feature graphic</title><style>{css}</style><main class="artboard">{orbit(1024,500)}<div class="brand"><img src="{(OUT/'assets/app_icon_512.png').as_uri()}"><div><div class="brand-name">KINETIC MUSIC</div><div class="brand-sub">PENDULUM</div></div></div><h1><span>Where motion</span><br><span>becomes music.</span></h1>{phone('02_animation_catalog.png',595,99,149,True)}{phone('01b_composer_magenta_drift.png',742,46,181,True)}</main></html>'''

def render(page,dest,w,h):
    profile=E/'browser_render_profile';profile.mkdir(exist_ok=True)
    args=[str(CHROME),'--headless=new','--disable-gpu','--hide-scrollbars','--no-first-run','--no-default-browser-check',
        '--disable-background-networking','--disable-extensions','--force-device-scale-factor=1',
        '--allow-file-access-from-files','--user-data-dir='+str(profile),'--window-size='+str(w)+','+str(h),
        '--screenshot='+str(dest),'--timeout=15000','--virtual-time-budget=1800',page.as_uri()]
    startup=subprocess.STARTUPINFO();startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    p=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,startupinfo=startup,timeout=40)
    if not dest.exists(): raise RuntimeError(p.stderr.decode(errors='replace')[-1500:])
    with Image.open(dest) as im:
        assert im.size==(w,h),im.size
        im.convert('RGB').save(dest,optimize=True)
    print(dest.name,flush=True)

def main():
    source=ROOT/'app/src/main/res/drawable-nodpi/brand_mark.png'
    with Image.open(source) as im:
        assert im.size==(512,512)
        im.convert('RGBA').save(OUT/'assets/app_icon_512.png',optimize=True)
    (OUT/'CAPTURE_MAPPING.json').write_text(json.dumps(dict(
        app_viewport_raw_pixels=[0,124,1220,2570],capture_method='ADB exec-out screencap -p',
        ui_policy='Six unmodified UI views. Hand/Face use real fullscreen HUD, controls and signature as protected image elements over owner-requested synthetic camera illustrations; tracking is illustrative. Uniform final scaling. No invented app components.',
        screenshots=SPECS,feature_graphic_captures=['01b_composer_magenta_drift.png','02_animation_catalog.png']),indent=2))
    selected=sys.argv[1:] or [s['slug'] for s in SPECS]+['feature_graphic']
    for index,spec in enumerate(SPECS,1):
        page=LAY/(spec['slug']+'.html');page.write_text(make_page(spec,index),encoding='utf-8')
        if spec['slug'] in selected: render(page,OUT/'assets/screenshots'/(spec['slug']+'.png'),1080,1920)
    page=LAY/'feature_graphic.html';page.write_text(feature(),encoding='utf-8')
    if 'feature_graphic' in selected: render(page,OUT/'assets/feature_graphic_1024x500.png',1024,500)

if __name__=='__main__': main()
