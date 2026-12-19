from native_qa import *
def run():
    click('Home');click('Templates');find_click('Silver Dial');click('Visual')
    assert find('Disc') is not None
    shot('config_06');click('Play');time.sleep(.8);shot('mode_06')
    click('Expand canvas');record('motion_06',3);click('Show controls')
    back();click('Discard')
    data=json.loads((OUT/'NATIVE_CATALOG_RESULTS.json').read_text());data[5]['motion']='motion_06.mp4'
    data[5]['recaptureNote']='Final APK: uniform phase spacing, distinct initial markers at 2/8/12 balls.'
    (OUT/'NATIVE_CATALOG_RESULTS.json').write_text(json.dumps(data,indent=2))
    metadata=json.loads((OUT/'CATALOG_CANDIDATE_APK.json').read_text())
    code=Path('music/src/main/kotlin/com/kineticmusic/pendulum/music/KineticCatalog.kt').read_bytes()
    old=b'            AnimationPattern.DISC -> { val r=.76; x=r*cos(t+a); y=r*sin(t+a) }'
    new=b'            AnimationPattern.DISC -> {\n                val r=.76; val q=t+2*PI*i/count\n                x=r*cos(q); y=r*sin(q)\n            }'
    assert new in code and hashlib.sha256(code.replace(new,old)).hexdigest()==metadata['geometrySourceSha256']
    metadata['discFinalRecapture']={'apkSha256':hashlib.sha256(Path('app/build/outputs/apk/debug/app-debug.apk').read_bytes()).hexdigest(),
        'finalGeometrySourceSha256':hashlib.sha256(code).hexdigest(),'allOtherGeometrySourceIdentical':True,
        'frame':'mode_06.png','motion':'motion_06.mp4'}
    metadata['note']='Catalog initially captured on candidate. Only Disc changed (uniform unique initial phases) and was recaptured on final APK. Reverse-patch SHA verifies every other geometry byte unchanged. GL source unchanged.'
    (OUT/'CATALOG_CANDIDATE_APK.json').write_text(json.dumps(metadata,indent=2));print(json.dumps(metadata),flush=True)
if __name__=='__main__':run()
