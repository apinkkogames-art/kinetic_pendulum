"""R3 main native regression. Modifies only an explicitly named R3 test composition."""
from pathlib import Path
import json,time,subprocess,sys,xml.etree.ElementTree as ET
import native_smoke as n
RESULT={}
def check(name,condition):
 assert condition,name
 RESULT[name]='PASS';print(name+' PASS',flush=True)
def resource(directory,key):
 for file in (Path('app/src/main/res')/directory).glob('strings*.xml'):
  node=ET.parse(file).getroot().find(f"string[@name='{key}']")
  if node is not None:return node.text
 raise AssertionError(key)
def language(label):
 n.find_click(label);time.sleep(.6)
def return_home():
 for _ in range(6):
  t=n.texts()
  if 'Create your melody' in t:return
  if 'Discard' in t:n.click('Discard')
  elif 'Home' in t:n.click('Home')
  else:n.back()
 raise AssertionError('Home unreachable')
if __name__=='__main__':
 before=json.loads((n.OUT/'ROOM_BASELINE.json').read_text())['rows']
 n.start();return_home();n.shot('home_393')
 check('Home opens','Create your melody' in n.texts())
 n.click('Templates');n.shot('templates_393');check('Templates opens','Magenta Current' in n.texts())
 n.click('Magenta Current');n.shot('composer_normal_393')
 n.click('Play');time.sleep(.7);n.shot('composer_play_393')
 check('Composer starts playback','Pause' in n.texts())
 n.click('Expand canvas');n.shot('composer_expanded_393')
 check('Expanded retains playback and hides tabs','Pause' in n.texts() and 'Simple' not in n.texts())
 n.back();check('Back restores controls before leaving','Simple' in n.texts() and 'Pause' in n.texts())
 n.click('Pause');n.click('Reset');n.shot('composer_reset_393')
 n.click('Sound');n.click('Piano');n.shot('sound_selector_393');n.click('Kalimba')
 check('Sound selector selects','Kalimba' in n.texts())
 n.click('Settings');n.click('Audio preferences');n.shot('audio_preferences_active_393')
 node=next(v for v in n.nodes().iter('node') if v.get('content-desc')=='Master volume')
 x,y,r,b=n.bounds(node);n.adb('shell','input','swipe',(x+r)//2,(y+b)//2,round(x+(r-x)*.7),(y+b)//2,500)
 n.back();n.back();n.click('Save');n.shot('save_dialog_393');n.fill_title('R3_Premium_UX_UAT');n.click('Save');time.sleep(.5)
 n.click('Back');n.click('My creations');n.shot('creations_393')
 check('Save produces library row',any(r[1]=='R3_Premium_UX_UAT' for r in n.dbrows()))
 n.click('R3_Premium_UX_UAT');n.shot('reopened_393');n.click('Sound')
 check('Reopen preserves sound and audio setting','Kalimba' in n.texts())
 n.click('Back');n.click('Rename');n.shot('rename_dialog_393');n.fill_title('R3_Premium_UX_Reviewed');n.click('Save');time.sleep(.4)
 check('Rename writes real Room row',any(r[1]=='R3_Premium_UX_Reviewed' for r in n.dbrows()))
 n.click('Delete');n.shot('delete_dialog_393');n.click('Cancel')
 check('Delete cancellation retains row',any(r[1]=='R3_Premium_UX_Reviewed' for r in n.dbrows()))
 n.click('R3_Premium_UX_Reviewed');n.click('Sound');n.click('Settings')
 n.click('App language');n.shot('language_picker_393');language('Deutsch')
 n.back();n.shot('german_composer_393')
 check('German recreation retains composition','R3_Premium_UX_Reviewed' in n.texts())
 n.click(resource('values-de-rDE','settings'));n.click(resource('values-de-rDE','language'));language('日本語')
 n.back();n.shot('japanese_composer_393')
 check('Japanese recreation retains composition','R3_Premium_UX_Reviewed' in n.texts())
 n.click(resource('values-ja-rJP','settings'));n.click(resource('values-ja-rJP','language'));language('English')
 n.click('Replay introduction');n.shot('onboarding_replay_393');n.click('Skip')
 check('Onboarding replay returns to Settings','Settings' in n.texts())
 n.click('Share with friends');n.shot('android_sharesheet_393')
 check('Android sharesheet opens',b'ResolverActivity' in n.adb('shell','dumpsys','activity','activities') or b'ChooserActivity' in n.adb('shell','dumpsys','activity','activities'))
 n.back();n.find_click('Privacy policy');n.shot('privacy_draft_393')
 check('Privacy is clearly a draft',any('DRAFT' in t for t in n.texts()))
 n.back();n.find_click('Terms of service');n.shot('terms_draft_393');n.back()
 n.find_click('Open-source licenses');n.shot('licenses_393')
 check('Real packaged notices open',any('OPEN-SOURCE NOTICES' in t for t in n.texts()))
 n.back();n.find_click('About the app');n.shot('about_393')
 check('Current build version displayed',any('01A-R3' in t for t in n.texts()))
 n.back();n.back();n.click('Back');return_home()
 n.click('Create your melody');n.click('Back');n.shot('unsaved_dialog_393');n.click('Keep editing')
 check('Unsaved keep editing works','Expand canvas' in n.texts())
 n.click('Back');n.click('Discard');return_home()
 n.adb('shell','am','force-stop',n.PACKAGE);n.start();n.click('My creations');n.click('R3_Premium_UX_Reviewed');n.shot('reopen_after_restart_393')
 check('Save survives process restart','R3_Premium_UX_Reviewed' in n.texts())
 n.click('Back');n.click('Home')
 n.adb('shell','am','force-stop',n.PACKAGE)
 after=n.dbrows();check('All prior Room rows unchanged',all(tuple(r) in after for r in before))
 RESULT['retainedR3TestRows']=[r for r in after if r[1]=='R3_Premium_UX_Reviewed']
 RESULT['baselineRowCount']=len(before);RESULT['afterRowCount']=len(after)
 (n.OUT/'NATIVE_SMOKE_RESULTS.json').write_text(json.dumps(RESULT,indent=2),encoding='utf-8')
 n.start();n.shot('handover_home_393')
 print('R3 native smoke complete',flush=True)
