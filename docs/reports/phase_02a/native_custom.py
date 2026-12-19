"""One explicitly named new QA creation; never modifies any baseline Room row."""
from native_exports import *

def slider(label,fraction):
    matches=[n for n in nodes().iter('node') if n.get('class')=='android.widget.SeekBar' and any(c.get('content-desc')==label for c in n.iter('node'))]
    assert matches, label
    x,y,r,b=bounds(matches[0]);padding=(b-y)*.25
    a=x+padding;z=r-padding
    adb('shell','input','swipe',int((a+z)/2),(y+b)//2,int(a+(z-a)*fraction),(y+b)//2,500);time.sleep(.3)
def run():
    launch()
    if find('Export Audio') is not None:back()
    if find('Composer') is not None:
        back()
        if find('Discard') is not None:click('Discard')
    if find('Home') is not None:click('Home')
    click('Create your melody')
    slider('BPM',(107-30)/150);slider('Balls',.3);slider('Tempo delta (1/X)',.2)
    find_click('Scale');find_click('Natural minor')
    click('Sound');find_click('Instrument');find_click('Koto');click('Done');slider('Master volume',.37)
    click('Visual');find_click('Animation');find_click('Helix Bloom',contains=True)
    find_click('Color Palette');find_click('Laser Cyan',contains=True)
    shot('native_custom_unsaved')
    # Exporting this draft does not write Room. Save afterward is an explicit QA step.
    before=digests(rows());draft=export_current('custom_unsaved',15);click('Done');assert before==digests(rows())
    click('Save');fill('02A_QA_CUSTOM');click('Save')
    deadline=time.monotonic()+15
    while time.monotonic()<deadline:
        matching=[r for r in rows() if r[1]=='02A_QA_CUSTOM']
        if len(matching)==1:break
        time.sleep(.2)
    assert len(matching)==1;original=matching[0];c=json.loads(original[-1])
    assert c['pattern']=='helix_bloom' and c['timbre']=='KOTO' and c['scale']=='NATURAL_MINOR'
    assert c['masterVolume'] in range(34,41) and c['bpm'] not in (84,64)
    saved=export_current('custom_saved',15);click('Done')
    assert original==next(r for r in rows() if r[1]=='02A_QA_CUSTOM')
    assert draft['sha256']==saved['sha256'],'Save must not alter audio'
    shot('native_custom_saved_after_export')
    # Reopen the same named QA row and verify selectors, playback and expanded player.
    back();click('My creations');find_click('02A_QA_CUSTOM');click('Visual')
    assert find('Helix Bloom') is not None and find('Laser Cyan') is not None
    click('Expand canvas');shot('native_expanded_regression');click('Show controls')
    click('Play');time.sleep(.5);shot('native_custom_playback');click('Pause')
    result={'draft':draft,'saved':saved,'composition':c,'unsavedExportNoRoomWrite':True,
        'savedExportPreservesRowIdentityAndPayload':True,'draftAndSavedPcmIdentical':True,
        'reopenVisualSelectors':True,'expandedPlayerAndPlayback':True,'preservation':preserved()}
    (OUT/'NATIVE_CUSTOM_RESULTS.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
if __name__=='__main__':run()
