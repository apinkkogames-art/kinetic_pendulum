"""Original, deterministic editable atmosphere geometry. No third-party asset input."""
from pathlib import Path
import json, re, base64
from PIL import Image

ROOT=Path(__file__).resolve().parents[3]
REPORT=ROOT/'docs/reports/phase_00b_02r1'
SOURCE=ROOT/'design/source/backgrounds/phase_00b_02r1'
EXPORT=ROOT/'design/export/webp/backgrounds/phase_00b_02r1'
PREVIEW=ROOT/'design/export/previews/phase_00b_02r1'
for p in [SOURCE,EXPORT,PREVIEW]: p.mkdir(parents=True,exist_ok=True)

NAMES=['home_background_atmosphere','onboarding_hear_motion_background','onboarding_shape_sound_background','onboarding_share_creation_background']

def master(name,index):
    # A field of shaped light, never an opaque full-page surface. Every contour is editable.
    variants=[
        # Home: asymmetrical right-side crest, folded magenta current below the hero.
        ('M 145 945 C 250 650 1000 1140 1315 530 C 1190 1050 550 1040 145 945 Z',
         'M 620 400 C 1140 180 1420 545 1190 805 C 1325 470 1050 335 620 400 Z',
         'M 160 946 C 460 776 1050 1120 1300 590',
         'M 670 400 C 1050 270 1330 475 1234 697',
         [(790,805,600,350,'magenta'),(1065,550,325,350,'cyan'),(400,925,320,230,'violet')]),
        # Hear: one fluid wave sweeping from lower left to upper right.
        ('M 100 1120 C 390 1410 1160 900 1300 400 C 1270 1040 450 1450 100 1120 Z',
         'M 150 660 C 430 240 1090 280 1250 620 C 1000 390 490 400 150 660 Z',
         'M 105 1121 C 400 1370 1140 925 1285 480',
         'M 175 638 C 480 350 1000 300 1230 590',
         [(470,1000,490,420,'magenta'),(1100,650,290,430,'cyan'),(690,530,510,300,'violet')]),
        # Shape: opposing sculpted folds, a more angular compression/expansion story.
        ('M 115 1040 C 415 450 765 1350 1305 675 C 900 1440 470 650 115 1040 Z',
         'M 140 660 C 480 100 1000 400 1290 910 C 930 520 550 320 140 660 Z',
         'M 123 1038 C 475 580 800 1290 1280 740',
         'M 175 620 C 500 280 970 435 1250 865',
         [(400,870,380,480,'magenta'),(1110,910,300,350,'cyan'),(760,480,430,310,'violet')]),
        # Share: ascending folded light, leaving the portrait frame unobstructed.
        ('M 150 1170 C 650 1390 1270 990 1225 410 C 1380 1010 690 1490 150 1170 Z',
         'M 130 810 C 90 320 700 170 1075 465 C 620 260 245 490 130 810 Z',
         'M 175 1185 C 680 1370 1240 950 1233 475',
         'M 139 745 C 245 345 740 290 1030 440',
         [(850,1060,460,400,'magenta'),(1130,580,245,350,'cyan'),(360,580,340,390,'violet')])
    ]
    ribbon,foil,edge,rim,fields=variants[index]
    defs='''<defs>
      <linearGradient id="plasma" x1="100" y1="1050" x2="1280" y2="550" gradientUnits="userSpaceOnUse"><stop stop-color="#8854FF" stop-opacity="0"/><stop offset=".22" stop-color="#8854FF" stop-opacity=".65"/><stop offset=".48" stop-color="#FF2BB5" stop-opacity=".9"/><stop offset=".75" stop-color="#FF2BB5" stop-opacity=".5"/><stop offset="1" stop-color="#19F1FF" stop-opacity="0"/></linearGradient>
      <linearGradient id="cool" x1="230" y1="420" x2="1260" y2="820" gradientUnits="userSpaceOnUse"><stop stop-color="#8854FF" stop-opacity="0"/><stop offset=".35" stop-color="#8854FF" stop-opacity=".55"/><stop offset=".7" stop-color="#19F1FF" stop-opacity=".65"/><stop offset="1" stop-color="#19F1FF" stop-opacity="0"/></linearGradient>
      <linearGradient id="hot-edge" x1="120" y1="1000" x2="1300" y2="650" gradientUnits="userSpaceOnUse"><stop stop-color="#8854FF" stop-opacity="0"/><stop offset=".3" stop-color="#FF2BB5"/><stop offset=".5" stop-color="#FFACDF"/><stop offset=".7" stop-color="#FF2BB5"/><stop offset="1" stop-color="#19F1FF" stop-opacity="0"/></linearGradient>
      <filter id="wide" x="-35%" y="-80%" width="170%" height="260%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="28"/></filter>
      <filter id="bloom" x="-30%" y="-60%" width="160%" height="220%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="10"/></filter>
      <linearGradient id="fade-y" x2="0" y2="1"><stop stop-color="white" stop-opacity="0"/><stop offset=".12" stop-color="white"/><stop offset=".78" stop-color="white"/><stop offset=".94" stop-color="white" stop-opacity="0"/></linearGradient>
      <linearGradient id="fade-x"><stop stop-color="white" stop-opacity="0"/><stop offset=".06" stop-color="white"/><stop offset=".94" stop-color="white"/><stop offset="1" stop-color="white" stop-opacity="0"/></linearGradient>
      <mask id="safe-y"><rect width="1440" height="1800" fill="url(#fade-y)"/></mask>
      <mask id="safe-x"><rect width="1440" height="1800" fill="url(#fade-x)"/></mask>
    '''
    for color,value in [('magenta','#FF2BB5'),('cyan','#19F1FF'),('violet','#8854FF')]:
        defs+=f'<radialGradient id="field-{color}"><stop stop-color="{value}" stop-opacity=".36"/><stop offset=".35" stop-color="{value}" stop-opacity=".18"/><stop offset=".72" stop-color="{value}" stop-opacity=".045"/><stop offset="1" stop-color="{value}" stop-opacity="0"/></radialGradient>'
    defs+='</defs>'
    field=''.join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#field-{c})"/>' for x,y,rx,ry,c in fields)
    body=f'''<g id="edge-fade" mask="url(#safe-x)"><g mask="url(#safe-y)">
      <g id="localized-depth-fields">{field}</g>
      <g id="plasma-broad-light" filter="url(#wide)" opacity=".8"><path d="{ribbon}" fill="url(#plasma)"/><path d="{foil}" fill="url(#cool)"/></g>
      <g id="sculpted-light-ribbons"><path d="{ribbon}" fill="url(#plasma)" opacity=".68"/><path d="{foil}" fill="url(#cool)" opacity=".52"/></g>
      <g id="trajectory-halo" filter="url(#bloom)" fill="none" stroke-linecap="round"><path d="{edge}" stroke="url(#hot-edge)" stroke-width="14"/><path d="{rim}" stroke="url(#cool)" stroke-width="12"/></g>
      <g id="precise-trajectory-cores" fill="none" stroke-linecap="round"><path d="{edge}" stroke="url(#hot-edge)" stroke-width="2.5"/><path d="{rim}" stroke="url(#cool)" stroke-width="2"/></g>
    </g></g>'''
    # Asset-local names avoid identifier collisions if multiple masters are inspected inline.
    text=f'<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="1800" viewBox="0 0 1440 1800" fill="none"><title>{name.replace("_"," ")}</title><desc>Original geometric plasma atmosphere, Phase 00B-02R1. Transparent. No UI text. Named editable depth, ribbon, halo and core groups. Owner review pending.</desc>{defs}{body}</svg>\n'
    text=re.sub(r'id="([^"]+)"',lambda m:f'id="{name}-{m[1]}"',text)
    text=re.sub(r'url\(#([^\)]+)\)',lambda m:f'url(#{name}-{m[1]})',text)
    return text

def sources():
    items=[]
    for i,name in enumerate(NAMES):
        p=SOURCE/(name+'_master.svg');p.write_text(master(name,i),encoding='utf-8')
        items.append({'name':name,'source':p.relative_to(ROOT).as_posix(),'width':1440,'height':1800,'export':(EXPORT/(name+'_full.webp')).relative_to(ROOT).as_posix()})
    (REPORT/'SOURCE_MAP.json').write_text(json.dumps(items,indent=2),encoding='utf-8')

def exports():
    for name in NAMES:
        im=Image.open(PREVIEW/(name+'_master_render.png')).convert('RGBA')
        for w in ([1440,720,512] if name==NAMES[0] else [1440,720]):
            out=im if w==1440 else im.resize((w,round(w*1800/1440)),Image.Resampling.LANCZOS)
            out.save(EXPORT/(name+('_full' if w==1440 else '_'+str(w))+'.webp'),lossless=True,method=6,exact=True)

def review():
    # Reuse the documented prior preview layout, not prior output media as new artwork.
    script=(ROOT/'docs/reports/phase_00b_02/build_preview.py').read_text(encoding='utf-8')
    script=script.replace("'design/export/webp/backgrounds/home_plasma_atmosphere_720.webp'", "'design/export/webp/backgrounds/phase_00b_02r1/home_background_atmosphere_720.webp'")
    script=script.replace("'design/export/webp/backgrounds/onboarding_plasma_atmosphere_720.webp'", "'design/export/webp/backgrounds/phase_00b_02r1/onboarding_hear_motion_background_720.webp'")
    script=script.replace(" 'onAtmos':", " 'hearAtmos':")
    script=script.replace(" 'hear':'", " 'shapeAtmos':'design/export/webp/backgrounds/phase_00b_02r1/onboarding_shape_sound_background_720.webp',\n 'shareAtmos':'design/export/webp/backgrounds/phase_00b_02r1/onboarding_share_creation_background_720.webp',\n 'hear':'")
    script=script.replace('${A.onAtmos}',"${A[kind+'Atmos']}")
    script=script.replace('design/export/previews/home_{w}_font_{s}.png','design/export/previews/phase_00b_02/home_{w}_font_{s}.png')
    script=script.replace('PHASE_00B_02_PREMIUM_PLASMA_REVIEW.html','PHASE_00B_02R1_PREMIUM_BACKGROUND_REVIEW.html')
    script=script.replace('00B-01','00B-02').replace('00B-02 visual review','00B-02R1 visual review').replace('PHASE 00B-02 /','PHASE 00B-02R1 /')
    script=script.replace('Premium Plasma','Revised Premium Atmosphere').replace('two atmosphere overlays','four scene-specific atmosphere overlays')
    script=script.replace("[['homeAtmos','Home atmosphere · alpha'],['onAtmos','Onboarding atmosphere · alpha'],['hero','Create CTA artwork'],['creations','My creations card'],['hear','Hear motion · non-destructive proposal'],['shape','Shape sound'],['share','Share creation']]", "[['homeAtmos','Home / sculpted current'],['hearAtmos','Hear motion / flowing wave'],['shapeAtmos','Shape sound / opposing folds'],['shareAtmos','Share creation / ascending light']]")
    # Keep foreground, controls and text geometry unchanged to isolate the background revision.
    script=script.replace('</style>', '.asset-grid{grid-template-columns:repeat(4,minmax(0,1fr))}.asset-panel img{height:260px}.contact-scenes{display:flex;gap:18px}.mini{width:260px;height:610px;overflow:hidden}.mini .phone,.mini>img{transform:scale(.66);transform-origin:top left}.mini>p{height:34px;color:#ADABD1;font-size:12px}.contact .sheet{max-width:none;padding:30px}.contact .asset-panel img{height:210px}</style>')
    start=script.index("if(view==='contact')")
    end=script.index("\nelse if(view==='compare')",start)
    replacement="""if(view==='contact'){document.body.className='contact';document.body.innerHTML=`<main class="sheet"><p class="kicker">PHASE 00B-02R1 / OWNER REVIEW PENDING</p><h1>Light with intention.</h1><p class="sub">Home before / revised Home / three revised onboarding scenes. Static browser composition; no native Android rendering.</p><div class="contact-scenes"><div class="mini"><p>HOME BEFORE / actual 00B-02</p><img width="393" height="852" src="${BEFORE['393_100']}" alt="Prior Home capture"></div>${['home','hear','shape','share'].map(k=>`<div class="mini"><p>${k.toUpperCase()} / REVISED</p>${phone(k,393,1,true)}</div>`).join('')}</div>${assetSheet()}<p class="note">Four separate editable SVG masters and transparent lossless WebPs. Exact black shell. No competitor media. UI text is separate.<br>360 / 393 dp and 1.0 / 1.3 text-scale evidence is available in the offline review. Owner acceptance pending.</p></main>`}"""
    script=script[:start]+replacement+script[end:]
    script=script.replace('7 new editable masters','4 new editable atmosphere masters')
    ns={'__file__':str(REPORT/'build_review.py')}
    exec(compile(script,str(REPORT/'build_review.py'),'exec'),ns)

if __name__=='__main__':
    import sys
    {'sources':sources,'exports':exports,'review':review}[sys.argv[1]]()
