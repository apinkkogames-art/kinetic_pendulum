"""12 Songs, real preview output, favorites/restart, layout/language and exported player checks."""
from native_ui import *
import importlib.util,concurrent.futures,os

def favorite(id_text): click(id_text)
def output_capture(name,seconds):
    spec=importlib.util.spec_from_file_location('phase03a_output_capture',OUT.parent.parent/'phase_01a_r3r1/capture_audio.py')
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    m.__file__=str(OUT.parent/'capture_audio_runtime.py')
    return m.capture(name,seconds)
def main():
    result={'discoverable':[],'categories':{},'layouts':[],'liveOutput':[]}
    original={'size':adb('shell','wm','size').decode(),'density':adb('shell','wm','density').decode(),
              'font':adb('shell','settings','get','system','font_scale').decode().strip(),
              'locale':adb('shell','cmd','locale','get-app-locales',PKG).decode()}
    (OUT/'UI_ORIGINAL_DEVICE.json').write_text(json.dumps(original,indent=2))
    try:
        open_songs()
        assert find('12 songs') is not None
        shot('ui_twelve_songs')
        for title in ['Neon Nocturne','Glass Horizon','Electric Bloom','Moonlit Clock','Solar Waltz','Rain Ribbon','Violet Drift','Golden Tide','Orbit Runner','Midnight Arcade','Lumen Garden','Paper Comet']:
            fill(title.replace(' ','%s'));assert find(title) is not None
            result['discoverable'].append(title)
        fill('')
        for category in ['Ambient','Relax','Groove','Classic']:
            # There can also be a card label; the first matching node is the filter.
            click(category);assert find('3 songs') is not None;result['categories'][category]=3
        click('All');fill('  nEoN  '.replace(' ','%s'));assert find('Neon Nocturne') is not None
        shot('ui_case_trim_search');fill('')
        click('Favorites')
        assert find('Your favorite songs will appear here.') is not None;shot('ui_empty_favorites')
        click('Favorites');click('Favorite Neon Nocturne')
        open_songs();assert find('Unfavorite Neon Nocturne') is not None
        click('Favorites');assert find('1 song') is not None;shot('ui_favorite_after_restart')
        click('Unfavorite Neon Nocturne');assert find('Your favorite songs will appear here.') is not None
        click('Favorites');result['favoriteRestartAndRemove']=True
        # Stream the emulator OUTPUT, never a microphone or synthetic screenshot/audio.
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            for title,name in [('Electric Bloom','live_electric_bloom'),('Solar Waltz','live_solar_waltz')]:
                fill(title.replace(' ','%s'));click('Open')
                future=pool.submit(output_capture,name,18);time.sleep(.4)
                reach('Preview');started=time.monotonic();shot(name+'_playing')
                result['liveOutput'].append(future.result(timeout=50))
                time.sleep(max(0,28-(time.monotonic()-started)))
                # Preview should stop itself after one score (both are under26s).
                assert find('Pause') is None;shot(name+'_finished');result[name+'PreviewStops']=True
                reach('Stop');back()
        # Navigation and background return require an explicit Play, never auto resume.
        fill('Neon');click('Open');reach('Preview');time.sleep(.5);back()
        assert find('Pause') is None;result['previewStopsOnNavigation']=True
        fill('Neon');click('Open');reach('Preview');time.sleep(.5)
        adb('shell','input','keyevent',3);time.sleep(1);launch();assert find('Pause') is None
        result['previewPausesInBackground']=True;reach('Stop');back()
        for width,size in [(360,'1080x2400'),(393,'1179x2556')]:
            adb('shell','wm','size',size);adb('shell','wm','density',480)
            for font in ['1.0','1.3']:
                adb('shell','settings','put','system','font_scale',font);time.sleep(.5)
                open_songs();shot(f'ui_library_{width}_font{font.replace(".","")}')
                fill('Solar');click('Open');reach('Use This Song')
                assert find('Composer') is not None;shot(f'ui_composer_{width}_font{font.replace(".","")}')
                back();click('Discard');back()
                result['layouts'].append({'widthDp':width,'fontScale':font,'useSongReachable':True})
        # System per-app locale changes; originals are restored below.
        adb('shell','wm','size','1080x2400');adb('shell','settings','put','system','font_scale','1.3')
        for locale,label,title in [('de-DE','Songs','Solar Waltz'),('ja-JP','ソング','Solar Waltz')]:
            adb('shell','cmd','locale','set-app-locales',PKG,'--locales',locale);time.sleep(.5)
            adb('shell','am','force-stop',PKG);launch();reach(label)
            shot('ui_locale_'+locale)
            fill('Solar');click('Öffnen' if locale=='de-DE' else '開く')
            reach('Diesen Song verwenden' if locale=='de-DE' else 'この曲を使う')
            shot('ui_locale_composer_'+locale);result['layouts'].append({'locale':locale,'widthDp':360,'fontScale':'1.3','useSongReachable':True})
            back();click('Verwerfen' if locale=='de-DE' else '破棄');back()
        result['status']='PASS_EXECUTED_UI_ASSERTIONS_OWNER_UAT_PENDING'
    except BaseException as e:
        result['status']='FAIL';result['error']=repr(e);shot('ui_failure');raise
    finally:
        adb('shell','cmd','locale','set-app-locales',PKG,'--locales','')
        for setting,key in [('size','size'),('density','density')]:
            value=re.search(r'Override '+setting+r':\s*(\S+)',original[key],re.I)
            adb('shell','wm',setting,value.group(1) if value else 'reset')
        adb('shell','settings','put','system','font_scale',original['font'])
        (OUT/'UI_FULL_RESULTS.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        print(json.dumps(result),flush=True)
if __name__=='__main__':main()
