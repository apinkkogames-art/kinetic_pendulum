"""Read-only A/B using preserved first-party R3 APK, then restoring final R3R1 in place.
No app-data clearing, deletion, owner record edit or system-volume modification.
"""
from native_qa import *
from capture_audio import capture
def media():
    raw=adb('shell','dumpsys','audio').decode(errors='replace')
    block=raw.split('- STREAM_MUSIC:',1)[1].split('- STREAM_',1)[0]
    return int(re.search(r'streamVolume:(\d+)',block).group(1))
def default_play(name):
    adb('shell','am','start','-W','-n',PACKAGE+'/com.kineticmusic.pendulum.MainActivity');time.sleep(.5)
    if find('Home') is not None:click('Home')
    click('Create your melody');click('Play');time.sleep(.3)
    v=media();result=capture(name,8);assert v==media(),'Endpoint volume changed: invalid fixed-volume A/B'
    return {'mediaVolume':v,'maxMediaVolume':15,'capture':result}
def run():
    report={}
    old='handover/phase_01a_r3/Kinetic_Music_Pendulum_01A_R3_debug.apk'
    final='app/build/outputs/apk/debug/app-debug.apk'
    try:
        adb('install','-r',old);report['R3']=default_play('AB_R3_fixed_volume')
    finally:
        adb('install','-r',final)
    report['R3R1']=default_play('AB_R3R1_fixed_volume')
    report['sameMediaVolume']=report['R3']['mediaVolume']==report['R3R1']['mediaVolume']
    report['interpretation']='Original default configuration in both builds. Phase excerpts differ; RMS is a coarse level comparison, not a phase-aligned acoustic/music-quality judgment.'
    report['ownerRecords']=preserved()
    (OUT/'FIXED_VOLUME_AB.json').write_text(json.dumps(report,indent=2));assert report['sameMediaVolume'];print(json.dumps(report),flush=True)
    click('Pause');back()
    if find('Discard') is not None:click('Discard')
if __name__=='__main__':run()
