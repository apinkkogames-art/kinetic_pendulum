"""Real native frames only; shared automation helpers are read, never modified."""
from pathlib import Path
import sys,json,time
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'phase_03a'))
import native_ui as u
u.OUT=Path(__file__).parent/'evidence'
_original_fill=u.fill

def stable_fill(value):
    # Accessibility nodes can lag the dialog's visible animation on the emulator.
    end=time.monotonic()+15
    while time.monotonic()<end:
        if any(n.get('class')=='android.widget.EditText' for n in u.nodes().iter('node')):
            return _original_fill(value)
    raise AssertionError(('Editable field did not appear',u.texts()))

u.fill=stable_fill

def shot(name):
    time.sleep(.9);u.shot(name)

def expect(label,seconds=15):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        if u.find(label) is not None:return
    raise AssertionError(('Expected native state',label,u.texts()))

def capture(prefix):
    u.adb('shell','am','force-stop',u.PKG);u.launch()
    if u.find('Home') is not None:u.click('Home')
    shot(prefix+'_home')
    u.reach('Songs');shot(prefix+'_songs');u.fill('Neon');u.click('Open');shot(prefix+'_detail')
    u.reach('Use This Song');expect('Edit arrangement');shot(prefix+'_composer')
    u.click('Play');time.sleep(.7);assert u.find('Pause') is not None;shot(prefix+'_composer_playing');u.click('Pause');u.click('Reset')
    u.click('Expand canvas');time.sleep(1);shot(prefix+'_player')
    if u.find('Show controls') is not None:u.click('Show controls')
    u.click('Save');expect('Cancel');shot(prefix+'_save_dialog');u.click('Cancel')
    if prefix=='after':
        u.click('Edit arrangement');expect('MY VERSION · SCORE STUDIO');shot(prefix+'_editor')
        u.reach('Add note');shot(prefix+'_editor_added')
        u.reach('Undo');u.reach('Redo');shot(prefix+'_editor_redo');u.back()
    u.back();u.click('Discard');u.back();u.back()
    # Start a known Home state rather than assuming Back animation timing.
    u.adb('shell','am','force-stop',u.PKG);u.launch();expect('Home')
    u.reach('Settings');shot(prefix+'_settings');u.back()
    u.click('My creations');shot(prefix+'_creations');u.click('Templates');shot(prefix+'_templates')
    print(json.dumps({'capture':prefix,'status':'EXECUTED'}),flush=True)

if __name__=='__main__': capture(sys.argv[1])
