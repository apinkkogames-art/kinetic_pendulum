"""Native 360/393dp and 1.0/1.3 font checks; run with Warm Glass Composer open."""
import sys,time,json
import native_smoke as n

width=int(sys.argv[1]); height=round(width*852/393)
results=[]
for scale in (1.0,1.3):
    n.adb('shell','wm','size',f'{width*2}x{height*2}')
    n.adb('shell','settings','put','system','font_scale',scale)
    time.sleep(.8)
    tag=f'{width}_font{int(scale*100)}'
    n.click('Simple');n.click('Simple') # Collapse/reopen resets panel scroll, preserving the draft.
    n.shot('matrix_composer_'+tag)
    n.click('Sound');n.click('Warm Glass');n.shot('matrix_sound_selector_'+tag);n.back()
    n.click('Simple')
    n.adb('shell','input','swipe',round(width*1.5),round(height*1.85),round(width*1.5),round(height*1.48),400)
    n.click('Root key');n.shot('matrix_root_selector_'+tag);n.back()
    n.click('Scale');n.shot('matrix_scale_selector_'+tag);n.back()
    results.append({'widthDp':width,'fontScale':scale,'result':'CAPTURED; owner visual review pending'})
(n.OUT/f'LAYOUT_{width}_RESULTS.json').write_text(json.dumps(results,indent=2))
print(json.dumps(results),flush=True)
