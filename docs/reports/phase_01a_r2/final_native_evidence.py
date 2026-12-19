"""Final installed APK: capture actual native output, live gestures and four programs.
Starts on English Home, 786x1704 px, density 320, font scale 1.0. No volume/data changes.
"""
import sys,subprocess,time,json
import native_smoke as n

def capture(name,seconds):
    subprocess.run([sys.executable,'docs/reports/phase_01a_r2/capture_emulator_audio.py',
                    '--name',name,'--seconds',str(seconds)],check=True)
    assert not any('interruptions' in t.lower() or 'could not start' in t.lower() for t in n.texts())

n.click('Create your melody');n.click('Play')
capture('native_default_PIANO_84_A_MINOR_PENTATONIC_8',12)
n.shot('stable_composer_play_393')
subprocess.run([sys.executable,'docs/reports/phase_01a_r2/live_drag_smoke.py'],check=True)
for i in range(8): n.adb('shell','input','swipe',120 if i%2==0 else 650,1410,650 if i%2==0 else 120,1410,180)
n.shot('rapid_drag_play_393')
assert not any('interruptions' in t.lower() for t in n.texts())
n.click('Pause');n.adb('shell','input','swipe',650,1266,200,1266,1200)
n.shot('paused_live_balls_393');n.shot('pause_a_393');time.sleep(.4);n.shot('pause_b_393')
n.click('Resume');n.shot('resume_393');n.adb('shell','input','keyevent',3);time.sleep(.4)
n.adb('shell','am','start','-W','-n',n.PACKAGE+'/com.kineticmusic.pendulum.MainActivity')
assert 'Resume' in n.texts();n.shot('background_paused_393')
n.click('Back');n.click('Discard');n.click('Templates');n.click('Glass Garden');n.click('Play')
capture('native_MUSIC_BOX_64_C_MAJOR_6',12);n.shot('template_music_box_play_393')
n.click('Back');n.click('Discard');n.adb('shell','input','swipe',550,1480,550,600,500)
n.click('Violet Cascade');n.click('Play')
capture('native_KALIMBA_112_D_NATURAL_MINOR_10',8);n.shot('template_kalimba_play_393')
n.click('Back');n.click('Discard');n.adb('shell','input','swipe',550,1480,550,700,500)
n.click('Cyan Constellation');n.click('Play')
capture('native_WARM_GLASS_96_G_MINOR_PENTATONIC_12',8);n.shot('template_warm_glass_play_393');n.click('Pause')
pid=n.adb('shell','pidof',n.PACKAGE).decode().strip()
(n.OUT/'FINAL_APP_LOGCAT.txt').write_bytes(n.adb('logcat','-d','--pid='+pid,'-s','PendulumAudio:I','PendulumLive:D','AndroidRuntime:E'))
(n.OUT/'FINAL_NATIVE_RESULTS.json').write_text(json.dumps({'result':'PASS for automated smoke; owner UAT PENDING',
    'checks':['four actual emulator PCM captures','three slow held drags','eight rapid BPM drags',
              'paused Balls drag','pause/resume','background pauses','three alternate templates'],
    'appPid':pid,'finalTexts':n.texts()},indent=2),encoding='utf-8')
print('FINAL_NATIVE_EVIDENCE_COMPLETE',flush=True)
