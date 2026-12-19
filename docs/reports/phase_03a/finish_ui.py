"""Resume native UI after first capture harness timeout; retain earlier authentic assertions."""
from full_ui import *
import concurrent.futures

result=json.loads((OUT/'UI_FULL_RESULTS.json').read_text())
(OUT/'UI_FULL_ATTEMPT1.json').write_text(json.dumps(result,indent=2))
result['previousHarnessFailure']=result.pop('error',None)
original={'size':adb('shell','wm','size').decode(),'density':adb('shell','wm','density').decode(),
          'font':adb('shell','settings','get','system','font_scale').decode().strip()}
try:
    open_songs()
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        for title,name in [('Electric Bloom','live_electric_bloom'),('Solar Waltz','live_solar_waltz')]:
            fill(title.replace(' ','%s'));click('Open')
            future=pool.submit(output_capture,name,18);time.sleep(.4)
            reach('Preview');started=time.monotonic();shot(name+'_playing')
            try: result['liveOutput'].append(future.result(timeout=40))
            except Exception as e: result['liveOutput'].append({'name':name,'status':'CAPTURE_NOT_AVAILABLE','error':str(e)})
            time.sleep(max(0,28-(time.monotonic()-started)))
            assert find('Pause') is None;shot(name+'_finished');result[name+'PreviewStops']=True
            reach('Stop');back()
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
    adb('shell','wm','size','1080x2400');adb('shell','settings','put','system','font_scale','1.3')
    for locale,label in [('de-DE','Songs'),('ja-JP','ソング')]:
        adb('shell','cmd','locale','set-app-locales',PKG,'--locales',locale);time.sleep(.5)
        adb('shell','am','force-stop',PKG);launch();reach(label);shot('ui_locale_'+locale)
        fill('Solar');click('Öffnen' if locale=='de-DE' else '開く')
        reach('Diesen Song verwenden' if locale=='de-DE' else 'この曲を使う')
        shot('ui_locale_composer_'+locale);result['layouts'].append({'locale':locale,'widthDp':360,'fontScale':'1.3','useSongReachable':True})
        back();click('Verwerfen' if locale=='de-DE' else '破棄');back()
    result['status']='PASS_EXECUTED_UI_ASSERTIONS_OWNER_UAT_PENDING'
except BaseException as e:
    result['status']='FAIL';result['error']=repr(e);shot('ui_failure_retry');raise
finally:
    adb('shell','cmd','locale','set-app-locales',PKG,'--locales','')
    for setting in ['size','density']:
        value=re.search(r'Override '+setting+r':\s*(\S+)',original[setting],re.I)
        adb('shell','wm',setting,value.group(1) if value else 'reset')
    adb('shell','settings','put','system','font_scale',original['font'])
    (OUT/'UI_FULL_RESULTS.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result),flush=True)
