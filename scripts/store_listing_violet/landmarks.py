"""Run the app's bundled landmark models on generated subjects, not camera input."""
from pathlib import Path
import subprocess,json
R=Path(__file__).resolve().parents[2];S=R/'store_listing_violet_20261119/source_art'
E=R/'handover/store_listing_violet_20261119/evidence_optional';ADB=['adb','-s','df286ab3'];PKG='com.akrh.mlb_guide.consentqa'
def run(name,args):
    p=subprocess.run(ADB+args,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=150)
    (E/(name+'.txt')).write_text(p.stdout+p.stderr,encoding='utf-8')
    assert p.returncode==0,(name,p.stdout+p.stderr)
    return p.stdout+p.stderr
def main():
    run('install_landmark_runner',['install','-r','-t',str(R/'app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk')])
    created=[]
    try:
        for kind in ['hand','face']:
            temp=f'/data/local/tmp/kinetic_store_violet_20261119_{kind}.png'
            run('push_'+kind,['push',str(S/f'{kind}_studio_violet.png'),temp]);created.append(temp)
            run('stage_'+kind,['shell','run-as',PKG,'cp',temp,f'cache/listing_violet_{kind}.png'])
        body=run('landmark_inference',['shell','am','instrument','-w','-r','-e','mode','landmarks',PKG+'.test/com.kineticmusic.pendulum.ListingVioletCapture'])
        data=subprocess.check_output(ADB+['exec-out','run-as',PKG,'cat','cache/listing_violet_landmarks.json'])
        result=json.loads(data);assert result['status']=='PASS',result
        assert len(result['hand'])==21 and len(result['face'])>=468
        (S/'landmarks_detected.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        print(json.dumps({'status':result['status'],'hand_points':len(result['hand']),'face_points':len(result['face'])}))
    finally:
        for temp in created:run('cleanup_'+Path(temp).stem,['shell','rm',temp])
        for kind in ['hand','face']:run('cleanup_qa_'+kind,['shell','run-as',PKG,'rm','-f',f'cache/listing_violet_{kind}.png'])
if __name__=='__main__':main()
