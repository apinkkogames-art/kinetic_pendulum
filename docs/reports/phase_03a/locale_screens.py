"""Capture settled Songs UI in representative draft locales; restore exact display settings."""
from native_ui import *
original={'size':adb('shell','wm','size').decode(),'density':adb('shell','wm','density').decode(),
          'font':adb('shell','settings','get','system','font_scale').decode().strip()}
results=[]
try:
    adb('shell','wm','size','1080x2400');adb('shell','wm','density','480');adb('shell','settings','put','system','font_scale','1.3')
    for locale,label,search,open_label,use in [('de-DE','Songs','Songs suchen','Öffnen','Diesen Song verwenden'),('ja-JP','ソング','曲を検索','開く','この曲を使う')]:
        adb('shell','cmd','locale','set-app-locales',PKG,'--locales',locale)
        adb('shell','am','force-stop',PKG);launch();reach(label)
        assert find(search) is not None
        shot('ui_settled_library_'+locale)
        fill('Solar');click(open_label);reach(use)
        shot('ui_settled_composer_'+locale)
        results.append({'locale':locale,'widthDp':360,'fontScale':'1.3','libraryAndUseReachable':True})
finally:
    adb('shell','cmd','locale','set-app-locales',PKG,'--locales','')
    for setting in ['size','density']:
        value=re.search(r'Override '+setting+r':\s*(\S+)',original[setting],re.I)
        adb('shell','wm',setting,value.group(1) if value else 'reset')
    adb('shell','settings','put','system','font_scale',original['font'])
    (OUT/'UI_SETTLED_LOCALE_RESULTS.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
print(json.dumps(results),flush=True)
