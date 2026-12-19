"""Verify original app text/control/signature pixels survive the camera illustration."""
from render_listing import camera_svg,render,E
from PIL import Image,ImageChops
import json

cases={
 'hand':('05f_hand_fullscreen_actual.png',[(70,190,1130,330),(75,2270,490,2340),(75,2428,490,2490),(765,2380,1150,2445)]),
 'face':('06c_face_fullscreen_actual.png',[(70,215,1130,390),(75,2020,510,2080),(75,2150,510,2220),(75,2280,510,2350),(75,2420,510,2490),(765,2380,1150,2445)])}
results=[]
for kind,(name,regions) in cases.items():
    page=E/(kind+'_ui_preservation_proof.html')
    page.write_text('<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#000;overflow:hidden}svg{display:block}</style>'+camera_svg(kind,1220),encoding='utf-8')
    proof=E/(kind+'_ui_preservation_proof.png');render(page,proof,1220,2446)
    # ADB PNGs carry a wide-gamut ICC profile. Compare both through the same browser
    # color-management path rather than treating device RGB bytes as sRGB values.
    reference_page=E/(kind+'_ui_color_managed_reference.html')
    reference_page.write_text('<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#000;overflow:hidden}svg{display:block}</style>'+
        f'<svg width="1220" height="2446" viewBox="0 124 1220 2446" xmlns="http://www.w3.org/2000/svg"><image href="{(E/name).as_uri()}" width="1220" height="2712"/></svg>',encoding='utf-8')
    reference=E/(kind+'_ui_color_managed_reference.png');render(reference_page,reference,1220,2446)
    with Image.open(reference) as raw,Image.open(proof) as full:
        raw=raw.convert('RGB');full=full.convert('RGB')
        for box in regions:
            target=(box[0],box[1]-124,box[2],box[3]-124)
            assert ImageChops.difference(raw.crop(target),full.crop(target)).getbbox() is None,(kind,box)
    results.append(dict(feature=kind,regions_compared=len(regions),result='EXACT MATCH TO COLOR-MANAGED ORIGINAL UI',
        covers='HUD text, fullscreen controls, recording controls, Kinetic Music signature'))
(E/'fullscreen_ui_preservation.json').write_text(json.dumps(dict(result='PASS',cases=results,
    illustrated_area='Camera subject/backdrop and tracking visualization only; not a live optical performance capture'),indent=2))
print('PASS: 10 native UI regions exactly match the color-managed original before uniform mockup scaling.')
