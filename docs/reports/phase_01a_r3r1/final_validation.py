from pathlib import Path
import json,hashlib,subprocess
from diagnostics import SERIAL,PACKAGE
OUT=Path(__file__).parent;E=OUT/'evidence';ROOT=OUT.resolve().parents[2]
def load(name):return json.loads((E/name).read_text())
def run():
    catalog=load('NATIVE_CATALOG_RESULTS.json');programs=load('NATIVE_PROGRAM_RESULTS.json');library=load('NATIVE_LIBRARY_FRAMES.json')
    assert len(catalog)==19 and len(programs)==20 and len(library)==19
    storage=load('NATIVE_STORAGE_LAYOUT_RESULTS.json')
    for key in ['newSaveAllFields','saveAsNewPreservesOriginal','updatePreservesIdentityCreatedAt','reopenVisuals','reopenInstrument',
        'masterZeroActualOutputSilent','backgroundPause','categoryFilterNative','actualLegacyOwnerRowReopenedWithoutMutation']:
        assert storage[key] is True,key
    assert storage['layoutCasesCaptured']==4 and storage['preservation']['allOriginalRowsByteIdentical']
    assert load('FIXED_VOLUME_AB.json')['sameMediaVolume']
    assert abs(load('CALIBRATION_RESULT.json')['endpointAttenuationDb'])<.1
    assert 'PASS:' in (E/'ANDROID_INSTRUMENTATION_RESULT.txt').read_text()
    assert len(load('NATIVE_MOTION_PIXEL_COMPARISON.json'))==19
    assert all(p['actualOutput']['clippingCount']==0 for p in programs)
    candidate=load('PROGRAM_CANDIDATE_APK.json')
    assert candidate['instrumentSourceSha256']==hashlib.sha256((ROOT/'music/src/main/kotlin/com/kineticmusic/pendulum/music/InstrumentPrograms.kt').read_bytes()).hexdigest()
    path=subprocess.check_output(['adb','-s',SERIAL,'shell','pm','path',PACKAGE]).decode().strip().split(':',1)[1]
    installed=subprocess.check_output(['adb','-s',SERIAL,'shell','sha256sum',path]).decode().split()[0]
    assert installed==hashlib.sha256((ROOT/'app/build/outputs/apk/debug/app-debug.apk').read_bytes()).hexdigest()
    result={'phase':'01A-R3R1','nativePatterns':19,'nativeSelectedPrograms':20,'nativeLibraryCards':19,
        'motionFramesCompared':19,'motionClips':len(list(E.glob('motion_*.mp4'))),
        'storageAssertions':'PASS','oldOwnerRowsUnchanged':True,'actualAndroidInstrumentation':'PASS',
        'fixedVolumeAB':'PASS','calibration':'PASS','installedApkEqualsFinalBuild':True,
        'installedApkSha256':installed,'jvm':load('BUILD_TEST_SUMMARY.json')['jvm'],
        'ownerUat':'PENDING','perProgramOwnerListening':'PENDING','phaseStatus':'PARTIAL'}
    (E/'FINAL_VALIDATION.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
if __name__=='__main__':run()
