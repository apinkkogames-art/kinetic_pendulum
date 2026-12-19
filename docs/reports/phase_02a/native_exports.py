"""Real Composer UI exports. QA audio derives only from bundled original templates."""
from native_qa import *
from analyze_wav import analyze

def media_rows():
    raw=adb('shell','content','query','--uri','content://media/external_primary/audio/media','--projection',
        '_id:_display_name:relative_path:is_pending:_size:mime_type').decode()
    parsed=[]
    for line in raw.splitlines():
        if not line.startswith('Row:'):continue
        fields=dict(re.findall(r'(?:^Row: \d+ |, )([\w]+)=(.*?)(?=, \w+=|$)',line))
        parsed.append(fields)
    return parsed
def capture_result(found,label,seconds=30):
    filename=found['_display_name'];file=OUT/('EVIDENCE_UI_'+label+f'_{seconds}s.wav')
    file.write_bytes(adb('exec-out','cat','/sdcard/'+found['relative_path']+filename))
    info=analyze(file);assert info['durationSeconds']==seconds
    info.update({'mediaStore':found,'uri':'content://media/external_primary/audio/media/'+found['_id'],
        'source':'Actual native Composer Export WAV UI; first-party template/test creation','uiResultVerified':True})
    return info
def export_current(label,seconds=30):
    before={r['_id'] for r in media_rows()}
    click('Export');shot(label+'_setup')
    if seconds!=30:click(str(seconds)+' s')
    click('Export WAV')
    # Accessibility idle can wait until fast-changing progress ends; capture the
    # actual framebuffer immediately instead of mislabeling a later success frame.
    (OUT/(label+'_render_frame.png')).write_bytes(adb('exec-out','screencap','-p'))
    deadline=time.monotonic()+300
    found=None
    while time.monotonic()<deadline:
        new=[r for r in media_rows() if r['_id'] not in before and r['is_pending']=='0']
        if new:found=new[-1];break
        time.sleep(2)
    assert found is not None,('Export timeout',texts())
    shot(label+'_success');assert find('Your music is ready.') is not None
    return capture_result(found,label,seconds)
def run():
    assert b'POCO_F5_PRO' in adb('emu','avd','name')
    launch()
    if find('Home') is not None:click('Home')
    click('Templates');find_click('Magenta Current');click('Play');shot('composer_playing_before_export')
    results=[export_current('magenta_final')]
    click('Done');shot('composer_paused_after_export')
    assert (find('Resume') is not None or find('Play') is not None) and find('Pause') is None
    results[0]['transparentPausePolicy']=True
    click('Resume' if find('Resume') is not None else 'Play');shot('composer_manual_resume');assert find('Pause') is not None;click('Pause');back()
    if find('Discard') is not None:click('Discard')
    click('Templates');find_click('Glass Garden')
    results.append(export_current('glass_final'))
    click('Share');shot('native_share_chooser');results[1]['shareChooser']=texts();back()
    assert find('Your music is ready.') is not None
    click('Play / Open');time.sleep(1);shot('native_external_glass');results[1]['externalPlayer']=texts()
    (OUT/'EXTERNAL_PLAYER_DUMP.txt').write_bytes(adb('shell','dumpsys','media_session'))
    back();assert find('Your music is ready.') is not None
    click('Done');shot('composer_after_glass_export');back()
    if find('Discard') is not None:click('Discard')
    (OUT/'NATIVE_EXPORTS.json').write_text(json.dumps(results,indent=2),encoding='utf8')
    print(json.dumps({'exports':results,'preservation':preserved()}),flush=True)
if __name__=='__main__':run()
