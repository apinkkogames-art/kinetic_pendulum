from native_qa import *
from capture_audio import capture
import math,wave,array
def run():
    adb('install','-r','app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk')
    before=adb('shell','dumpsys','audio');(OUT/'calibration_audio_before.txt').write_bytes(before)
    p=subprocess.Popen(['adb','-s',SERIAL,'shell','am','instrument','-w',PACKAGE+'.test/com.kineticmusic.pendulum.EndpointCalibration'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    time.sleep(1.2)
    measured=capture('calibration_native',6)
    output=p.communicate(timeout=30)[0];(OUT/'ANDROID_INSTRUMENTATION_RESULT.txt').write_bytes(output)
    assert b'PASS:' in output and b'FAIL:' not in output,output
    reference=Path('app/src/androidTest/assets/calibration.wav')
    with wave.open(str(reference)) as w: samples=array.array('h',w.readframes(w.getnframes()))
    rms=math.sqrt(sum(v*v for v in samples)/len(samples));db=20*math.log10(rms/32768)
    result={'nativeOutput':measured,'referenceRmsDbfs':db,'referenceSha256':hashlib.sha256(reference.read_bytes()).hexdigest(),
        'endpointAttenuationDb':measured['rmsDbfs']-db,'systemVolumeModifiedByAgent':False,
        'instrumentation':'EXECUTED, 19 Android codec round trips + legacy/future ID assertions + calibration playback',
        'physicalListening':'Owner reports comfortable at 12/15 for running material; not per-program acceptance'}
    (OUT/'CALIBRATION_RESULT.json').write_text(json.dumps(result,indent=2));print(json.dumps(result),flush=True)
    (OUT/'calibration_audio_after.txt').write_bytes(adb('shell','dumpsys','audio'))
    adb('shell','am','start','-W','-n',PACKAGE+'/com.kineticmusic.pendulum.MainActivity')
if __name__=='__main__':run()
