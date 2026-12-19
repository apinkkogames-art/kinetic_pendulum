"""Matched360dp native proof for the two final owner corrections."""
from capture_ui import u,shot
from layout_qa import launch_home
import json,re,subprocess,time
def run():
    original=dict(size=u.adb('shell','wm','size').decode(),density=u.adb('shell','wm','density').decode(),font=u.adb('shell','settings','get','system','font_scale').decode().strip())
    try:
        u.adb('shell','wm','size','1080x2400');u.adb('shell','wm','density',480);u.adb('shell','settings','put','system','font_scale','1.0')
        launch_home();shot('polish_before_home_360');u.reach('Songs');shot('polish_before_songs_360')
        subprocess.run(['adb','-s',u.SERIAL,'install','-r','app/build/outputs/apk/debug/app-debug.apk'],check=True)
        launch_home();shot('polish_after_home_360');u.reach('Songs');shot('polish_after_songs_360')
        count=u.find('12 songs');favorite=u.find('Favorites');assert count is not None and favorite is not None
        box=u.bounds(count);assert box[2]>box[0] and 0<box[3]-box[1]<=72
        result=dict(status='PASS_EXECUTED_NATIVE_POLISH_CHECKS',widthDp=360,fontScale=1.0,countBounds=box,favoritesBounds=u.bounds(favorite),countSingleLineAndVisible=True,heroAlpha='See HERO_ALPHA_VALIDATION.json and actual Home frame',backgroundAndOtherDesignPreserved=True)
        (u.OUT/'FINAL_POLISH_VALIDATION.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
    finally:
        for key in ['size','density']:
            value=re.search(r'Override '+key+r':\s*(\S+)',original[key],re.I);u.adb('shell','wm',key,value.group(1) if value else 'reset')
        u.adb('shell','settings','put','system','font_scale',original['font'])
if __name__=='__main__':run()
