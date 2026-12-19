"""Original editable SVG production and static review UI; no Android implementation."""
from pathlib import Path
import re, json, csv, hashlib
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
REPORT = ROOT / 'docs/reports/phase_00b_02'
PREVIEW = ROOT / 'design/export/previews/phase_00b_02'
WEBP = ROOT / 'design/export/webp'
M, C, V, G, W = '#FF2BB5', '#19F1FF', '#8854FF', '#FFCF58', '#FCFAFF'

def write(p, text):
    p = ROOT / p; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text.rstrip()+'\n', encoding='utf-8')

def svg(name, w, h, body, extra=''):
    # Every identifier is asset-prefixed, including reusable light definitions.
    p = name.replace('_','-')
    defs = f'''<defs>
 <linearGradient id="{p}-spectrum" x1="180" y1="600" x2="880" y2="300" gradientUnits="userSpaceOnUse"><stop stop-color="{V}" stop-opacity=".05"/><stop offset=".32" stop-color="{M}"/><stop offset=".7" stop-color="{M}"/><stop offset="1" stop-color="{C}" stop-opacity=".2"/></linearGradient>
 <linearGradient id="{p}-arm" x1="400" y1="180" x2="680" y2="720" gradientUnits="userSpaceOnUse"><stop stop-color="{C}" stop-opacity=".4"/><stop offset=".5" stop-color="{V}"/><stop offset="1" stop-color="{M}"/></linearGradient>
 <radialGradient id="{p}-pearl" cx=".31" cy=".23" r=".78"><stop stop-color="{W}"/><stop offset=".14" stop-color="{M}"/><stop offset=".7" stop-color="{V}"/><stop offset="1" stop-color="{M}" stop-opacity=".45"/></radialGradient>
 <radialGradient id="{p}-mist"><stop stop-color="{M}" stop-opacity=".2"/><stop offset=".45" stop-color="{V}" stop-opacity=".07"/><stop offset="1" stop-color="{V}" stop-opacity="0"/></radialGradient>
 <radialGradient id="{p}-cyan-mist"><stop stop-color="{C}" stop-opacity=".12"/><stop offset="1" stop-color="{C}" stop-opacity="0"/></radialGradient>
 <filter id="{p}-light" x="-120%" y="-120%" width="340%" height="340%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="22" result="bloom"/><feComponentTransfer in="bloom" result="low"><feFuncA type="linear" slope=".3"/></feComponentTransfer><feGaussianBlur in="SourceGraphic" stdDeviation="5" result="halo"/><feMerge><feMergeNode in="low"/><feMergeNode in="halo"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
 {extra}</defs>'''
    body=body.replace('@spectrum', f'url(#{p}-spectrum)').replace('@arm',f'url(#{p}-arm)').replace('@pearl',f'url(#{p}-pearl)').replace('@mist',f'url(#{p}-mist)').replace('@cyanmist',f'url(#{p}-cyan-mist)').replace('@light',f'url(#{p}-light)')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">
 <title>Kinetic Music: Pendulum — {name.replace('_',' ')}</title><desc>Original editable geometric light study, phase 00B-02. Transparent background; separate localized UI text. Owner visual acceptance pending.</desc>
 {defs}
 {body}
</svg>'''

SPECS=[
 ('backgrounds/home_plasma_atmosphere',1080,1400),
 ('backgrounds/onboarding_plasma_atmosphere',1080,1600),
 ('home/home_create_hero',1024,640),
 ('home/home_creations',1024,640),
 ('onboarding/onboard_shape_sound',1080,1270),
 ('onboarding/onboard_share_creation',1080,1270),
 ('onboarding/onboard_hear_motion_cinematic_proposal',1080,1270),
]

def sources():
    for item,w,h in SPECS[:2]:
        # Compact central arcs; transparent outer border and lower copy-safe zone.
        offset = 135 if 'onboarding' in item else 0
        body=f'''<g id="{Path(item).name}-localized-refraction" transform="translate(0 {offset})">
 <ellipse cx="430" cy="560" rx="380" ry="285" fill="@mist"/>
 <ellipse cx="760" cy="445" rx="235" ry="240" fill="@cyanmist"/>
 <g stroke="{V}" stroke-width="1.2" opacity=".18"><path d="M 105 710 C 79 358 675 144 937 389"/><path d="M 166 782 C 437 899 943 633 946 438"/></g>
 <g filter="@light" stroke-linecap="round">
 <path d="M 117 674 C 65 474 404 258 676 310 C 809 333 892 382 918 442" stroke="@spectrum" stroke-width="3.5" opacity=".6"/>
 <path d="M 176 740 C 351 889 795 707 917 482" stroke="@spectrum" stroke-width="5" opacity=".5"/>
 <path d="M 741 335 Q 882 363 914 441" stroke="{C}" stroke-width="2" opacity=".45"/>
 <path d="M 152 661 Q 185 725 265 738" stroke="{M}" stroke-width="2" opacity=".65"/>
 <path d="M 202 329 L 329 282" stroke="{M}" stroke-width="1.5" opacity=".32"/>
 <path d="M 790 753 L 882 710" stroke="{C}" stroke-width="1.4" opacity=".32"/>
 </g><g fill="{M}" opacity=".65"><circle cx="211" cy="420" r="2"/><circle cx="340" cy="749" r="2.5"/></g><circle cx="864" cy="486" r="2" fill="{C}" opacity=".5"/>
 </g>'''
        write('design/source/'+item+'.svg',svg(Path(item).name,w,h,body))
    body=f'''<g id="hero-spatial-depth"><ellipse cx="512" cy="350" rx="324" ry="195" fill="@mist"/><ellipse cx="719" cy="289" rx="170" ry="180" fill="@cyanmist"/>
 <ellipse cx="515" cy="347" rx="285" ry="131" transform="rotate(-17 515 347)" stroke="{V}" stroke-width="1.4" opacity=".35"/>
 <path d="M 276 435 Q 494 579 775 337" stroke="{V}" opacity=".3"/>
 </g><g id="hero-pendulum-melody" filter="@light" stroke-linecap="round">
 <path d="M 281 378 C 283 479 562 527 746 371" stroke="@spectrum" stroke-width="5"/>
 <path d="M 466 133 L 337 374 M 466 133 L 425 440 M 466 133 L 532 459 M 466 133 L 653 420 M 466 133 L 746 330" stroke="@arm" stroke-width="2.2"/>
 <path d="M 266 289 C 357 182 677 169 775 290" stroke="@spectrum" stroke-width="2.5"/>
 <circle cx="466" cy="133" r="6" fill="{W}"/>
 <circle cx="337" cy="374" r="10" fill="{V}"/><circle cx="425" cy="440" r="17" fill="{M}"/><circle cx="532" cy="459" r="22" fill="{M}"/><circle cx="653" cy="420" r="35" fill="@pearl"/><circle cx="746" cy="330" r="14" fill="{C}"/>
 <circle cx="643" cy="409" r="5" fill="{W}"/>
 </g><g id="hero-sound-notation" stroke="{C}" stroke-width="2" opacity=".42" stroke-linecap="round"><path d="M 401 548 V 558 M 427 537 V 569 M 453 527 V 579 M 479 540 V 566 M 505 548 V 558 M 531 539 V 567 M 557 530 V 576 M 583 541 V 565 M 609 548 V 558"/></g>'''
    write('design/source/home/home_create_hero.svg',svg('home_create_hero',1024,640,body))
    body=f'''<g id="creations-archive-depth"><ellipse cx="527" cy="334" rx="269" ry="223" fill="@mist"/>
 <path d="M 336 207 L 638 160 Q 653 158 656 175 L 700 444 Q 702 461 687 464 L 385 510 Q 368 512 365 496 L 321 228 Q 318 211 336 207 Z" stroke="{V}" stroke-width="2" opacity=".4"/>
 <path d="M 389 186 L 692 217 Q 707 218 705 236 L 678 502 Q 676 520 660 518 L 357 488" stroke="{C}" stroke-width="1.5" opacity=".27"/>
 </g><g id="creations-kept-melody" stroke-linecap="round" filter="@light">
 <path d="M 344 244 Q 344 230 361 230 H 661 Q 679 230 679 247 V 478 Q 679 496 661 496 H 361 Q 344 496 344 478 Z" stroke="@spectrum" stroke-width="3"/>
 <path d="M 499 270 L 571 390" stroke="@arm" stroke-width="3"/><circle cx="499" cy="270" r="4" fill="{W}"/>
 <path d="M 406 373 Q 467 450 591 375" stroke="@spectrum" stroke-width="4"/>
 <circle cx="571" cy="390" r="23" fill="@pearl"/><circle cx="406" cy="373" r="8" fill="{C}"/>
 <path d="M 405 455 H 421 M 434 448 V 462 M 449 438 V 472 M 464 445 V 465 M 479 451 V 459 H 604" stroke="{M}" stroke-width="2.5"/>
 </g><g id="creations-bookmark" stroke="{C}" stroke-width="2"><path d="M 606 230 V 292 L 624 280 L 642 292 V 230"/></g>'''
    write('design/source/home/home_creations.svg',svg('home_creations',1024,640,body))
    body=f'''<g id="shape-depth"><ellipse cx="540" cy="555" rx="343" ry="315" fill="@mist"/>
 <ellipse cx="540" cy="579" rx="283" ry="161" transform="rotate(-25 540 579)" stroke="{V}" stroke-width="1.5" opacity=".3"/>
 </g><g id="shape-trajectory" filter="@light" stroke-linecap="round">
 <path d="M 281 629 C 240 315 610 284 747 435 C 859 558 660 767 459 701 C 252 634 433 407 583 459 C 720 507 611 662 515 612" stroke="@spectrum" stroke-width="6"/>
 <path d="M 491 267 L 685 623" stroke="@arm" stroke-width="5"/><circle cx="491" cy="267" r="8" fill="{W}"/><circle cx="685" cy="623" r="38" fill="@pearl"/>
 <path d="M 322 841 H 747" stroke="{V}" stroke-width="2" opacity=".5"/>
 <path d="M 360 816 V 867 M 447 801 V 881 M 534 827 V 855 M 621 808 V 875 M 708 819 V 862" stroke="{C}" stroke-width="4" opacity=".65"/>
 <circle cx="447" cy="841" r="13" fill="{M}"/><circle cx="621" cy="834" r="10" fill="{C}"/>
 </g>'''
    write('design/source/onboarding/onboard_shape_sound.svg',svg('onboard_shape_sound',1080,1270,body))
    body=f'''<g id="share-depth"><ellipse cx="534" cy="567" rx="335" ry="316" fill="@mist"/>
 <ellipse cx="540" cy="835" rx="234" ry="34" stroke="{V}" stroke-width="1.5" opacity=".3"/>
 </g><g id="share-composition-frame" stroke-linecap="round" filter="@light">
 <path d="M 352 295 Q 352 279 369 279 H 658 Q 677 279 677 298 V 725 Q 677 744 658 744 H 371 Q 352 744 352 724 Z" stroke="@spectrum" stroke-width="3"/>
 <path d="M 492 360 L 586 548" stroke="@arm" stroke-width="4"/>
 <path d="M 404 534 Q 493 649 606 535" stroke="@spectrum" stroke-width="5"/>
 <circle cx="492" cy="360" r="7" fill="{W}"/><circle cx="586" cy="548" r="31" fill="@pearl"/><circle cx="404" cy="534" r="10" fill="{C}"/>
 <path d="M 406 669 H 426 M 442 655 V 683 M 463 644 V 694 M 484 657 V 681 M 506 662 V 676 H 624" stroke="{M}" stroke-width="3"/>
 </g><g id="share-outward-intent" stroke-linecap="round" stroke-linejoin="round" filter="@light">
 <path d="M 621 482 C 750 468 789 376 793 293 M 746 329 L 793 283 L 827 336" stroke="{C}" stroke-width="4"/>
 <circle cx="782" cy="407" r="4" fill="{C}"/><circle cx="707" cy="786" r="5" fill="{G}"/>
 </g>'''
    write('design/source/onboarding/onboard_share_creation.svg',svg('onboard_share_creation',1080,1270,body))
    # Non-destructive proposal: all original hear-motion paths retained; remove opaque underlay,
    # namespace every original ID, add matching localized refraction only.
    original=(ROOT/'design/source/onboarding/onboard_hear_motion.svg').read_text(encoding='utf-8')
    original=re.sub(r'  <rect id="black-underlay"[^>]+/>\n','',original)
    original=re.sub(r'id="([^"]+)"',lambda m:'id="hear-cinematic-'+m[1]+'"',original)
    original=re.sub(r'url\(#([^)]+)\)',lambda m:'url(#hear-cinematic-'+m[1]+')',original)
    original=original.replace('editorial sample','cinematic proposal — OWNER_REVIEW')
    original=original.replace('  </defs>',f'    <radialGradient id="hear-cinematic-local-depth"><stop stop-color="{V}" stop-opacity=".12"/><stop offset="1" stop-color="{V}" stop-opacity="0"/></radialGradient>\n  </defs>')
    original=original.replace('  <g id="hear-cinematic-swing-construction"', '  <ellipse cx="540" cy="610" rx="340" ry="300" fill="url(#hear-cinematic-local-depth)"/>\n  <g id="hear-cinematic-swing-construction"')
    write('design/source/onboarding/onboard_hear_motion_cinematic_proposal.svg',original)
    write('design/inventory/PHASE_00B_02_SOURCE_MAP.json',json.dumps([{'source':'design/source/'+p+'.svg','width':w,'height':h,'transparent':True,'export':'design/export/webp/'+p+'.webp'} for p,w,h in SPECS],indent=2))

def exports():
    rows=[]
    for item,w,h in SPECS:
        source='design/source/'+item+'.svg'
        png=PREVIEW/(Path(item).name+'_render.png')
        image=Image.open(png).convert('RGBA')
        assert image.size==(w,h)
        for width in ([w,720] if w>1024 else [w,512]):
            suffix='' if width==w else '_'+str(width)
            out=WEBP/(item+suffix+'.webp');out.parent.mkdir(parents=True,exist_ok=True)
            export=image if width==w else image.resize((width,round(h*width/w)),Image.Resampling.LANCZOS)
            export.save(out,'WEBP',lossless=True,method=6,exact=True)
            decoded=Image.open(out).convert('RGBA');assert decoded.tobytes()==export.tobytes()
            rows.append({'path':out.relative_to(ROOT).as_posix(),'source':source,'width':decoded.width,'height':decoded.height,'bytes':out.stat().st_size,'alpha_min':decoded.getchannel('A').getextrema()[0],'alpha_max':decoded.getchannel('A').getextrema()[1],'decoded_rgba_bytes':decoded.width*decoded.height*4,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'derivation':'Edge SVG RGBA PNG -> Pillow lossless WebP method=6 exact=True; Lanczos for variants','rights':'OWNER_PROJECT_ORIGINAL; OWNER_REVIEW'})
    # Small old onboarding derivative for a consistent deployment option, unchanged source.
    old=Image.open(ROOT/'design/export/webp/onboard_hear_motion.webp').convert('RGBA').resize((720,847),Image.Resampling.LANCZOS)
    out=WEBP/'onboarding/onboard_hear_motion_720.webp';out.parent.mkdir(parents=True,exist_ok=True);old.save(out,'WEBP',lossless=True,method=6)
    rows.append({'path':out.relative_to(ROOT).as_posix(),'source':'design/source/onboarding/onboard_hear_motion.svg','width':720,'height':847,'bytes':out.stat().st_size,'alpha_min':255,'alpha_max':255,'decoded_rgba_bytes':720*847*4,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'derivation':'Unchanged 00B-01 WebP -> Lanczos -> lossless WebP','rights':'OWNER_PROJECT_ORIGINAL; OWNER_REVIEW'})
    with (REPORT/'ASSET_EXPORT_REGISTER.csv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print(json.dumps({'webp_count':len(rows),'total_bytes':sum(x['bytes'] for x in rows)}))

if __name__=='__main__':
    import sys
    {'sources':sources,'exports':exports}[sys.argv[1]]()
