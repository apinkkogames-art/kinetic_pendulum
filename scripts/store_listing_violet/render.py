"""Original HTML/CSS marketing layouts. Actual UI remains an embedded capture.
Generated camera subjects and feature art are copied unmodified from imagegen.
"""
from pathlib import Path
import html,json,subprocess,shutil,sys,re
from PIL import Image,ImageCms

R=Path(__file__).resolve().parents[2]
S=R/'store_listing_violet_20261119';H=R/'handover/store_listing_violet_20261119'
E=H/'evidence_optional';A=H/'assets';L=S/'source_layouts'
for p in [A,A/'screenshots',L]:p.mkdir(parents=True,exist_ok=True)
CHROME=Path('C:/Program Files/Google/Chrome/Application/chrome.exe')
ICC=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
SPECS=[
 dict(slug='make_motion_musical',headline=['Make motion','musical.'],category='MUSIC IN MOTION',support='Create a melody. Watch it come alive.',capture='composer'),
 dict(slug='explore_motion_styles',headline=['See every','rhythm.'],category='19 ORIGINAL MOTION PATTERNS',support='Pendulums, spirals, orbits. Find your flow.',capture='motion_styles'),
 dict(slug='find_your_sound',headline=['Find your','sound.'],category='20 MODELED INSTRUMENTS',support='From delicate keys to resonant strings.',capture='instruments'),
 dict(slug='layer_your_melody',headline=['Give melodies','more depth.'],category='THREE MUSICAL LAYERS',support='Melody, Harmony & Atmosphere.',capture='layer_mixer',size=91),
 dict(slug='play_with_hand_gestures',headline=['Your hands.','Your music.'],category='HAND MUSIC',support='Explore camera-based gesture control.',capture='hand_fullscreen',camera='hand'),
 dict(slug='play_through_expression',headline=['Play through','expression.'],category='FACE MUSIC',support='Turn facial movements into musical ideas.',capture='face_fullscreen',camera='face',size=96),
 dict(slug='export_audio_and_video',headline=['Create it.','Share it.'],category='WAV AUDIO & MP4 VIDEO',support='Take your sound and motion further.',capture='export'),
 dict(slug='save_every_spark',headline=['Keep every','spark.'],category='YOUR PERSONAL COLLECTION',support='Save. Reopen. Create again.',capture='saved_creations'),
]
CSS='''
*{box-sizing:border-box}html,body{margin:0;padding:0;background:#000;color:#fcfaff;font-family:"Segoe UI",sans-serif}
.artboard{position:relative;width:1080px;height:1920px;overflow:hidden;background:radial-gradient(ellipse at 4% 63%,#6035bf29,transparent 49%),radial-gradient(ellipse at 100% 82%,#19f1ff0a,transparent 42%),#000}
.brand{position:absolute;left:76px;top:59px;display:flex;align-items:center;gap:16px;z-index:5}
.brand img{width:56px;height:56px}.brand-name{font-size:24px;font-weight:650;letter-spacing:-.4px}.brand-sub{margin-top:3px;font-size:19px;letter-spacing:1.6px;color:#c5b5e3}
.pill{position:absolute;top:160px;left:80px;font-size:19px;letter-spacing:2.7px;font-weight:650;color:#19f1ff;display:flex;align-items:center;gap:14px}
.pill:before{content:"";display:block;width:26px;height:3px;background:#8854ff;border-radius:2px}
h1{position:absolute;left:75px;top:208px;margin:0;font-size:104px;line-height:1.04;letter-spacing:-4.8px;font-weight:720;z-index:5}
h1 span{display:block}h1 .accent{color:#b779ff;background:linear-gradient(90deg,#b779ff 0%,#a18bff 50%,#52ecff 100%);background-clip:text;-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.support{position:absolute;left:80px;top:449px;font-size:27px;color:#c4b8d8;letter-spacing:-.2px;z-index:5}
.orbits{position:absolute;inset:0;width:1080px;height:1920px;pointer-events:none}
.phone{position:absolute;left:200px;top:524px;width:680px;height:1329.18px;padding:17px;border-radius:65px;background:linear-gradient(135deg,#c2b6e0 0%,#6f5e8d 1.1%,#1d1927 3%,#0b0b10 34%,#504667 62%,#16141b 84%,#9b8db4 99%);box-shadow:0 28px 90px #000,0 0 0 1px #a7a0b644,0 0 80px #8854ff16;z-index:4}
.phone:before{position:absolute;content:"";inset:7px;border:1px solid #b2a5d32e;border-radius:58px;pointer-events:none;z-index:6}
.phone:after{position:absolute;content:"";width:5px;height:94px;right:-5px;top:250px;background:linear-gradient(#82729d,#342c43);border-radius:0 4px 4px 0}
.screen{position:relative;width:646px;height:1295.18px;overflow:hidden;border-radius:47px;background:#000}
.screen>.ui{display:block;position:absolute;left:0;top:-65.66px;width:646px;height:auto;max-width:none}
.earpiece{position:absolute;z-index:8;left:calc(50% - 34px);top:6px;width:68px;height:3px;background:#14101c;border-radius:5px}
.camera-composite{display:block;width:646px;height:1295.18px}
.foot{position:absolute;left:80px;right:80px;bottom:26px;display:flex;align-items:center;justify-content:space-between;font-size:17px;color:#9d91b0;letter-spacing:.3px}
.foot .label{border-left:20px solid #8854ff;padding-left:12px;line-height:3px}.foot .wordmark{color:#a7c8d4;letter-spacing:2px;font-size:15px}
.side{position:absolute;left:108px;top:650px;width:1px;height:970px;background:linear-gradient(transparent,#8854ff55,#19f1ff33,transparent)}
'''
def orbits():
    return '''<svg class="orbits" viewBox="0 0 1080 1920" fill="none"><g stroke-width="1"><path d="M-150 1470Q450 620 1300 1080" stroke="#8854ff" opacity=".26"/><path d="M-180 1507Q480 625 1320 1138" stroke="#b779ff" opacity=".12"/><path d="M-200 1555Q500 640 1300 1205" stroke="#19f1ff" opacity=".13"/><ellipse cx="615" cy="1330" rx="690" ry="500" transform="rotate(-27 615 1330)" stroke="#8854ff" opacity=".13"/></g></svg>'''
def brand():
    return f'<div class="brand"><img src="{(A/"app_icon_512.png").as_uri()}"><div><div class="brand-name">Kinetic:</div><div class="brand-sub">Pendulum Melody</div></div></div>'
def tracking(kind):
    data=json.loads((S/'source_art/landmarks_detected.json').read_text())
    points=data[kind]
    with Image.open(S/'source_art'/f'{kind}_studio_violet.png') as im:w,h=im.size
    relative='hand/HandCameraOverlay.kt' if kind=='hand' else 'face/FaceCameraOverlay.kt'
    source=(R/'app/src/main/java/com/kineticmusic/pendulum'/relative).read_text(encoding='utf-8')
    token='private val CHAINS=' if kind=='hand' else 'private val CONTOURS='
    chains=[[int(v) for v in item.split(',')] for item in re.findall(r'intArrayOf\(([0-9,]+)\)',source.split(token)[1])]
    assert len(chains)==6
    color='#19F1FF' if kind=='hand' else '#B779FF'
    stroke=w*(.004 if kind=='hand' else .0025)
    lines=''.join('<polyline points="'+' '.join(f'{points[i][0]*w:.3f},{points[i][1]*h:.3f}' for i in chain)+'"/>' for chain in chains)
    nodes=''.join(f'<circle cx="{p[0]*w:.3f}" cy="{p[1]*h:.3f}" r="{stroke*1.25:.3f}"/>' for p in points) if kind=='hand' else ''
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><g fill="none" stroke="{color}" stroke-width="{stroke:.3f}" stroke-linecap="round" stroke-linejoin="round">{lines}</g><g fill="#FFFFFF">{nodes}</g></svg>'
    path=S/'source_art'/f'{kind}_tracking.svg';path.write_text(svg,encoding='utf-8')
    return path.as_uri()
def camera(kind,capture):
    art=(S/'source_art'/f'{kind}_studio_violet.png').as_uri();raw=(E/(capture+'.png')).as_uri()
    guides=tracking(kind)
    # Preserve native controls. Camera feed was hidden before capture; never store owner's photo.
    # HUD is provided by the true captured app wherever present, not retyped.
    rects=[(36,2000,510,110),(36,2125,510,120),(36,2264,510,110),(36,2408,510,110)] if kind=='face' else [(36,2250,492,110),(36,2408,492,110)]
    mask=''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="29"/>' for x,y,w,h in rects)
    return f'''<svg class="camera-composite" viewBox="0 124 1220 2446" xmlns="http://www.w3.org/2000/svg"><defs><clipPath id="hud">{mask}</clipPath></defs><rect x="0" y="124" width="1220" height="2446" fill="#000"/><image x="0" y="124" width="1220" height="2446" href="{art}" preserveAspectRatio="xMidYMid meet"/><image x="0" y="124" width="1220" height="2446" href="{guides}" preserveAspectRatio="xMidYMid meet"/><image x="0" y="0" width="1220" height="2712" href="{raw}" clip-path="url(#hud)"/></svg>'''
def phone(spec):
    content=camera(spec['camera'],spec['capture']) if spec.get('camera') else f'<img class="ui" src="{(E/(spec["capture"]+".png")).as_uri()}">'
    return f'<div class="phone"><div class="earpiece"></div><div class="screen">{content}</div></div>'
def page(spec):
    title=''.join(f'<span class="{"accent" if i else ""}">{html.escape(line)}</span>' for i,line in enumerate(spec['headline']))
    note='Illustrative camera & tracking · Actual app controls' if spec.get('camera') else 'Motion. Sound. Possibility.'
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><title>{spec['slug']}</title><style>{CSS}</style><main class="artboard">{orbits()}{brand()}<div class="pill">{html.escape(spec['category'])}</div><h1 style="font-size:{spec.get('size',104)}px">{title}</h1><div class="support">{html.escape(spec['support'])}</div><div class="side"></div>{phone(spec)}<div class="foot"><span class="label">{note}</span><span class="wordmark">CREATE YOUR OWN</span></div></main></html>'''
def banner():
    bg=(S/'source_art/feature_background_violet.png').as_uri()
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><style>*{{box-sizing:border-box}}html,body{{margin:0;width:1024px;height:500px;overflow:hidden;background:#000;color:#fcfaff;font-family:"Segoe UI",sans-serif}}.art{{position:relative;width:1024px;height:500px;background:#000 url('{bg}') center/cover no-repeat}}.title{{position:absolute;left:64px;top:113px;font-size:52px;line-height:1.05;letter-spacing:-2px;font-weight:700}}.title span{{display:block}}.title .sub{{font-size:43px;color:#b779ff;letter-spacing:-1.5px;margin-top:9px}}.tag{{position:absolute;left:66px;top:275px;font-size:22px;color:#c5bdd3;line-height:1.4}}.line{{position:absolute;left:66px;top:345px;width:76px;height:3px;border-radius:3px;background:linear-gradient(90deg,#8854ff,#19f1ff)}}</style><main class="art"><div class="title"><span>Kinetic:</span><span class="sub">Pendulum Melody</span></div><div class="tag">Where motion becomes music.</div><div class="line"></div></main></html>'''
def render(source,dest,width,height):
    profile=E/'chrome_listing_profile'
    cmd=[str(CHROME),'--headless=new','--no-first-run','--no-default-browser-check','--hide-scrollbars',
         '--disable-extensions','--disable-background-networking','--allow-file-access-from-files','--force-device-scale-factor=1',
         '--user-data-dir='+str(profile),'--window-size='+str(width)+','+str(height),'--screenshot='+str(dest),
         '--timeout=15000','--virtual-time-budget=1500',source.as_uri()]
    p=subprocess.run(cmd,capture_output=True,timeout=50)
    assert p.returncode==0 and dest.exists(),p.stderr[-1200:]
    with Image.open(dest) as im:
        assert im.size==(width,height),im.size
        # Export screenshot to Play's opaque 24-bit sRGB PNG, no artwork repaint.
        im.convert('RGB').save(dest,optimize=True,icc_profile=ICC)
    print(dest.name,flush=True)
def main():
    with Image.open(R/'app/src/main/res/drawable-nodpi/brand_mark.png') as icon:
        # Format export only: preserve every RGB pixel; opaque alpha makes a 32-bit Play PNG.
        icon.convert('RGBA').save(A/'app_icon_512.png',optimize=True,icc_profile=ICC)
    selected=sys.argv[1:] or [s['slug'] for s in SPECS]+['feature_graphic']
    for spec in SPECS:
        f=L/(spec['slug']+'.html');f.write_text(page(spec),encoding='utf-8')
        if spec['slug'] in selected:render(f,A/'screenshots'/(spec['slug']+'.png'),1080,1920)
    f=L/'feature_graphic.html';f.write_text(banner(),encoding='utf-8')
    if 'feature_graphic' in selected:render(f,A/'feature_graphic_1024x500.png',1024,500)
    (S/'CAPTURE_MAPPING.json').write_text(json.dumps({'specs':SPECS,'viewport':[0,124,1220,2570],
        'numbering':'No slide counters or 01/08–08/08','camera':'Synthetic subjects with real native controls; preview suppressed for privacy'},indent=2),encoding='utf-8')
if __name__=='__main__':main()
