"""Focused smoke of final APK + 360/393dp font matrix; never clears app data."""
from pathlib import Path
import json,time,subprocess,sys
import native_smoke as n
def go_home():
 for _ in range(7):
  t=n.texts()
  if 'Create your melody' in t:return
  if 'Discard' in t:n.click('Discard')
  elif 'Home' in t:n.click('Home')
  else:n.back()
 raise AssertionError('Home unreachable')
if __name__=='__main__':
 results=[]
 n.start();go_home()
 # New APK changes only explicit white dialog title and the complete attribution text.
 n.click('Create your melody');n.click('Save');n.shot('save_dialog_393');n.click('Cancel')
 n.click('Back');n.shot('unsaved_dialog_393');n.click('Discard')
 n.click('My creations');n.click('Rename');n.shot('rename_dialog_393');n.click('Cancel')
 n.click('Delete');n.shot('delete_dialog_393');n.click('Cancel');n.click('Home')
 n.click('Settings');n.find_click('Open-source licenses');n.shot('licenses_393');n.back();n.back()
 n.click('Create your melody');n.click('Save');n.fill_title('R3_Delete_Smoke');n.click('Save');n.click('Back');n.click('My creations')
 assert any(r[1]=='R3_Delete_Smoke' for r in n.dbrows())
 n.click('Delete');n.shot('delete_dialog_393');n.click('Delete');time.sleep(.4)
 assert not any(r[1]=='R3_Delete_Smoke' for r in n.dbrows())
 print('Confirmed delete of disposable R3 test row PASS',flush=True);n.click('Home')
 for width,height,font in [(360,1560,1.0),(360,1560,1.3),(393,1704,1.3)]:
  n.adb('shell','wm','size',f'{width*2}x{height}');n.adb('shell','settings','put','system','font_scale',str(font));time.sleep(.4)
  tag=f'{width}_font{round(font*100)}'
  n.shot('matrix_home_'+tag);assert 'Create your melody' in n.texts()
  n.click('Settings');n.shot('matrix_settings_'+tag);n.click('App language');n.shot('matrix_language_'+tag);n.back();n.back()
  n.click('Create your melody');n.shot('matrix_composer_'+tag);n.click('Expand canvas');n.shot('matrix_expanded_'+tag)
  assert 'Show controls' in n.texts() and 'Play' in n.texts()
  n.back();n.click('Save');n.shot('matrix_dialog_'+tag);n.click('Cancel');n.click('Back');n.click('Discard')
  results.append(dict(widthDp=width,heightPx=height,fontScale=font,result='PASS for navigation and captures; owner visual UAT pending'))
  print('Layout '+tag+' PASS',flush=True)
 n.adb('shell','wm','size','786x1704');n.adb('shell','settings','put','system','font_scale','1.0');time.sleep(.3)
 n.click('Create your melody');n.click('Play');n.click('Expand canvas')
 subprocess.run([sys.executable,'docs/reports/phase_01a_r3/capture_emulator_audio.py','--name','expanded_native_audio','--seconds','6'],check=True)
 n.shot('composer_expanded_393');n.click('Show controls');n.shot('composer_final_normal_play_393')
 n.click('Pause');n.adb('shell','input','keyevent',3);n.start()
 assert 'Resume' in n.texts(),'background must pause'
 n.click('Back');n.click('Discard');go_home();n.shot('handover_home_393')
 baseline=json.loads((n.OUT/'ROOM_BASELINE.json').read_text())['rows']
 n.adb('shell','am','force-stop',n.PACKAGE);rows=n.dbrows()
 assert all(tuple(r) in rows for r in baseline),'Protected baseline row changed'
 r3=next(r for r in rows if r[1]=='R3_Premium_UX_Reviewed');c=json.loads(r3[5])
 assert c['timbre']=='KALIMBA' and 65<=c['masterVolume']<=75,c
 result=dict(matrix=results,protectedPriorRowsIdentical=True,retainedR3Composition=c,
    finalApkTitleFixRecaptured=True,finalLicenseScreenOpened=True,expandedAudioCaptured=True,
    backgroundPaused=True,confirmedDeleteOfDisposableTestRow=True,ownerUat='PENDING',finalDisplay='393dp, font 1.0, English, Home, paused')
 (n.OUT/'FINAL_SMOKE_RESULTS.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
 n.start()
 pid=n.adb('shell','pidof',n.PACKAGE).decode().strip()
 (n.OUT/'FINAL_APP_LOGCAT.txt').write_bytes(n.adb('logcat','-d','--pid='+pid,'-s','PendulumAudio:I','AndroidRuntime:E'))
 print('Final installed APK smoke PASS',flush=True)
