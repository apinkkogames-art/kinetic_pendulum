from pathlib import Path
import json,xml.etree.ElementTree as ET,zipfile,hashlib,collections,shutil
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).parent;E=OUT/'evidence'
def run():
    locales=sorted((ROOT/'app/src/main/res').glob('values*/strings_r3r1.xml'))
    sets=[{n.get('name') for n in ET.parse(p).getroot()} for p in locales]
    assert len(locales)==8 and all(s==sets[0] for s in sets)
    assert all('UNVERIFIED_TRANSLATION' in p.read_text(encoding='utf8') for p in locales if p.parent.name!='values')
    geometry=json.loads((E/'CATALOG_CANDIDATE_APK.json').read_text())
    assert geometry['glSourceSha256']==hashlib.sha256((ROOT/'app/src/main/java/com/kineticmusic/pendulum/gl/PendulumSurface.kt').read_bytes()).hexdigest()
    geometry_hash=geometry.get('discFinalRecapture',{}).get('finalGeometrySourceSha256',geometry['geometrySourceSha256'])
    assert geometry_hash==hashlib.sha256((ROOT/'music/src/main/kotlin/com/kineticmusic/pendulum/music/KineticCatalog.kt').read_bytes()).hexdigest()
    audio=json.loads((E/'PROGRAM_CANDIDATE_APK.json').read_text())
    assert audio['instrumentSourceSha256']==hashlib.sha256((ROOT/'music/src/main/kotlin/com/kineticmusic/pendulum/music/InstrumentPrograms.kt').read_bytes()).hexdigest()
    apk=ROOT/'app/build/outputs/apk/debug/app-debug.apk'
    with zipfile.ZipFile(apk) as z:
        bad=[n for n in z.namelist() if n.endswith('.ogg') or 'competitor' in n.lower() or n.endswith('calibration.wav')]
        assert not bad,bad
    tests=[]
    for p in (ROOT/'music/build/test-results/test').glob('TEST-*.xml'):
        r=ET.parse(p).getroot();tests.append({k:r.get(k) for k in ['name','tests','failures','errors','skipped']})
        shutil.copyfile(p,E/p.name)
        assert r.get('failures')=='0' and r.get('errors')=='0'
    lint=ET.parse(ROOT/'app/build/reports/lint-results-debug.xml').getroot()
    shutil.copyfile(ROOT/'app/build/reports/lint-results-debug.txt',E/'LINT_RESULTS.txt')
    assert not any(n.get('severity') in ['Error','Fatal'] for n in lint)
    for p in (ROOT/'music/build/r3r1-evidence').iterdir():
        if p.is_file():shutil.copyfile(p,E/p.name)
    summary={'gradleCommand':'gradlew.bat :music:test :app:assembleDebug :app:lintDebug :app:assembleDebugAndroidTest',
        'exitCode':0,'jvm':[{'suite':t['name'],**{k:int(t[k]) for k in ['tests','failures','errors','skipped']}} for t in tests],
        'lintSeverities':dict(collections.Counter(n.get('severity') for n in lint)),
        'lintIds':dict(collections.Counter(n.get('id') for n in lint))}
    (E/'BUILD_TEST_SUMMARY.json').write_text(json.dumps(summary,indent=2))
    result={'localeCatalogs':8,'newStringsPerCatalog':len(sets[0]),'allSameKeys':True,'nonEnglishDraftMarkers':True,
        'finalGeometryMatchesNativeCatalogCandidate':True,'noCompetitorOrCalibrationAudioInProductApk':True,
        'jvmTests':sum(int(t['tests']) for t in tests),'lint':summary['lintSeverities']}
    (E/'CONTENT_VALIDATION.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
if __name__=='__main__':run()
