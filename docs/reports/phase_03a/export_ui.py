"""Real Song WAV/MP4 export UI, open and share chooser. Never sends media to a person."""
from native_ui import *
import hashlib,wave
ROOT=OUT.parents[3];DELIVERY=ROOT/'handover/phase_03a/evidence';DELIVERY.mkdir(parents=True,exist_ok=True)
def wait(text,seconds=180):
    until=time.monotonic()+seconds
    while time.monotonic()<until:
        if find(text) is not None:return
        time.sleep(.3)
    raise AssertionError((text,texts()))
def collect(kind,prefix):
    raw=adb('shell','content','query','--uri','content://media/external_primary/'+kind+'/media','--projection','_id:_display_name:relative_path:is_pending').decode()
    rows=[]
    for line in raw.splitlines():
        if prefix not in line:continue
        values=dict(re.findall(r'(\w+)=([^,]+)',line))
        assert values['is_pending'].strip()=='0'
        target=DELIVERY/values['_display_name'].strip()
        adb('pull','/sdcard/'+values['relative_path'].strip()+values['_display_name'].strip(),str(target))
        rows.append({'file':str(target.relative_to(ROOT)),'bytes':target.stat().st_size,'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'uri':'content://media/external_primary/'+kind+'/media/'+values['_id'].strip()})
    assert rows
    return rows[-1]
def main():
    result={};open_songs();fill('Neon');click('Open');reach('Use This Song')
    click('Export');fill('03A_UI_Neon_WAV');click('30 s');reach('Export WAV');wait('WAV SAVED');shot('ui_song_wav_success')
    wav=collect('audio','03A_UI_Neon_WAV')
    expected=json.loads((OUT/'neon_nocturne_VALIDATION.json').read_text())['wav']['sha256']
    assert wav['sha256']==expected
    with wave.open(str(ROOT/wav['file'])) as w:assert w.getnframes()==1440000
    reach('Play / Open');time.sleep(1);shot('ui_song_wav_external_player');back();wait('WAV SAVED')
    reach('Share');time.sleep(.6);shot('ui_song_wav_share_chooser');back();click('Done')
    click('Export');click('Video (MP4)');fill('03A_UI_Neon_MP4');click('15 s');reach('Export MP4');wait('MP4 SAVED');shot('ui_song_mp4_success')
    mp4=collect('video','03A_UI_Neon_MP4')
    reach('Play / Open');time.sleep(1);shot('ui_song_mp4_external_player');back();wait('MP4 SAVED')
    reach('Share');time.sleep(.6);shot('ui_song_mp4_share_chooser');back();click('Done')
    result.update(wav=wav,mp4=mp4,wavExactNativePcmSha=True,externalOpenBoth=True,shareChooserBoth=True,status='PASS_EXECUTED_UI_ASSERTIONS')
    (OUT/'UI_EXPORT_RESULTS.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
if __name__=='__main__':main()
