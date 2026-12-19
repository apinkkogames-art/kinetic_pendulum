from native_qa import *
from capture_audio import capture

def visual_choice(label,value):
    # Check row directly: selected tab is not tapped again (that would collapse controls).
    if find('Animation') is None:click('Visual')
    find_click(label);find_click(value,contains=True)
def instrument(value):
    click('Sound');find_click('Instrument');find_click(value);click('Done')
def save_as(title,copy=False):
    click('Save');fill_title(title)
    if copy:find_click('Save as new')
    click('Save');time.sleep(.7)
def get_qa(title):
    matching=[r for r in rows() if r[1]==title];assert len(matching)==1
    return matching[0]
def row_value(row):return json.loads(row[-1])
def slider(label,fraction):
    matches=[n for n in nodes().iter('node') if n.get('class')=='android.widget.SeekBar' and any(c.get('content-desc')==label for c in n.iter('node'))]
    assert matches,label
    x,y,r,b=bounds(matches[0]);padding=(b-y)*.25
    start=x+padding;end=r-padding
    adb('shell','input','swipe',int((start+end)/2),(y+b)//2,int(start+(end-start)*fraction),(y+b)//2,500)
    time.sleep(.4)
def run(resume=False):
    result={};assert b'POCO_F5_PRO' in adb('emu','avd','name')
    if not resume:
        click('Home');click('Create your melody');click('Play')
        visual_choice('Animation','Heart');visual_choice('Color Palette','Rainbow Spectrum')
        instrument('Flute');assert find('Pause') is not None
        save_as('R3R1_QA_Heart');first=get_qa('R3R1_QA_Heart');a=row_value(first)
        assert (a['pattern'],a['palette'],a['timbre'])==('heart','rainbow_spectrum','FLUTE')
        shot('save_heart_rainbow_flute');result['newSaveAllFields']=True
        visual_choice('Animation','Lissajous Loom');visual_choice('Color Palette','Gold Pulse');instrument('Guitar')
        save_as('R3R1_QA_Copy',True);second=get_qa('R3R1_QA_Copy');b=row_value(second)
        assert first==get_qa('R3R1_QA_Heart') and first[0]!=second[0]
        assert (b['pattern'],b['palette'],b['timbre'])==('lissajous_loom','gold_pulse','GUITAR')
        result['saveAsNewPreservesOriginal']=True
        visual_choice('Animation','Helix Bloom');save_as('R3R1_QA_Copy')
        updated=get_qa('R3R1_QA_Copy');assert updated[0]==second[0] and updated[3]==second[3]
        assert row_value(updated)['pattern']=='helix_bloom';result['updatePreservesIdentityCreatedAt']=True
        click('Expand canvas');shot('expanded_saved_copy');click('Show controls')
        click('Pause');back();click('My creations');find_click('R3R1_QA_Heart');click('Visual')
        assert find('Heart') is not None and find('Rainbow Spectrum') is not None
        shot('reopened_heart_rainbow');result['reopenVisuals']=True
        click('Sound');assert find('Flute') is not None;result['reopenInstrument']=True
    else:
        # Earlier run reached the slider lookup only after these real assertions passed.
        # Revalidate saved states; preserve both QA records instead of creating duplicates.
        first=get_qa('R3R1_QA_Heart');second=get_qa('R3R1_QA_Copy')
        assert first[0]!=second[0]
        assert (row_value(first)['pattern'],row_value(first)['palette'],row_value(first)['timbre'])==('heart','rainbow_spectrum','FLUTE')
        assert row_value(second)['pattern']=='helix_bloom'
        assert find('Flute') is not None
        result.update({k:True for k in ['newSaveAllFields','saveAsNewPreservesOriginal','updatePreservesIdentityCreatedAt','reopenVisuals','reopenInstrument']})
        result['resumeNote']='Earlier save/copy/update/reopen assertions passed before slider harness lookup failed; corrected descendant semantics and continued without duplicate QA records.'
    # Move master to zero using the actual native slider, then capture output silence.
    slider('Master volume',0)
    if find('Pause') is None:click('Play')
    time.sleep(2)
    zero=capture('native_master_zero_retry',3)
    if zero['peakDbfs']>=-90:
        time.sleep(2);zero=capture('native_master_zero_settled_retry',3)
    assert zero['peakDbfs']<-90
    result['masterZeroActualOutputSilent']=True
    slider('Master volume',.5);shot('master_50')
    half=capture('native_master_50',3);assert half['rmsDbfs']>-75;result['master50Output']=half
    slider('Master volume',1);shot('master_100')
    full=capture('native_master_100',3);assert full['rmsDbfs']>-75;result['master100Output']=full
    click('Simple')
    slider('Balls',0);slider('BPM',0);slider('Tempo delta (1/X)',0)
    shot('native_low_bpm_2_balls');result['nativeLowControls']=texts()
    slider('Balls',1);slider('BPM',1);slider('Tempo delta (1/X)',1)
    shot('native_high_bpm_12_balls');result['nativeHighControls']=texts()
    # Backgrounding must pause, then restore dirty state without auto-resume.
    adb('shell','input','keyevent',3);time.sleep(.5)
    adb('shell','am','start','-W','-n',PACKAGE+'/com.kineticmusic.pendulum.MainActivity');time.sleep(.4)
    assert find('Pause') is None;shot('background_returns_paused');result['backgroundPause']=True
    # Representative native layout matrix, preserve physical/default configuration later.
    for density,width in [(480,360),(440,393)]:
        adb('shell','wm','density',density)
        for font in [1.0,1.3]:
            adb('shell','settings','put','system','font_scale',font);time.sleep(.7)
            if find('Animation') is None:click('Visual')
            shot(f'layout_{width}_font_{str(font).replace(".","_")}')
            find_click('Animation');shot(f'animation_chooser_{width}_font_{str(font).replace(".","_")}');back()
    result['layoutCasesCaptured']=4
    adb('shell','settings','put','system','font_scale',1.0);adb('shell','wm','density',440)
    back()
    if find('Discard changes') is not None:click('Discard changes')
    elif find('Discard') is not None:click('Discard')
    click('Home');click('Settings');shot('settings_preserved');back()
    click('Templates');click('Relax');shot('template_relax_filter')
    assert find('Glass Garden') is not None and find('Magenta Current') is None
    result['categoryFilterNative']=True
    # Read-only open of an actual baseline owner row; never save or rename it.
    originals=json.loads((OUT/'BASELINE_ROW_DIGESTS.json').read_text())
    owner=next(r for r in rows() if any(hashlib.sha256(r[0].encode()).hexdigest()==d['idSha256'] for d in originals))
    click('My creations');find_click(owner[1]);click('Visual')
    if 'pattern' not in row_value(owner):assert find('Pendulum') is not None
    if 'palette' not in row_value(owner):assert find('Hyper Magenta Drive') is not None
    shot('legacy_owner_reopened');back();assert owner in rows()
    result['actualLegacyOwnerRowReopenedWithoutMutation']=True
    result['preservation']=preserved()
    (OUT/'NATIVE_STORAGE_LAYOUT_RESULTS.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
if __name__=='__main__':
    import sys
    run('--resume' in sys.argv)
