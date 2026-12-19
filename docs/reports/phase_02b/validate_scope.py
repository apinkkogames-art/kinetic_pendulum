from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,subprocess,zipfile
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).parent/'evidence'
baseline={r['path']:r for r in json.loads((OUT/'BASELINE_INVENTORY.json').read_text())['files']}
protected=[
'AGENTS.md','README.md','app/src/main/AndroidManifest.xml',
'app/src/main/java/com/kineticmusic/pendulum/data/Storage.kt',
'app/src/main/java/com/kineticmusic/pendulum/audio/AudioEngine.kt',
'music/src/main/kotlin/com/kineticmusic/pendulum/music/Music.kt',
'music/src/main/kotlin/com/kineticmusic/pendulum/music/KineticCatalog.kt',
'music/src/main/kotlin/com/kineticmusic/pendulum/music/InstrumentPrograms.kt',
'RUN_POCO_F5_PRO_KINETIC.ps1','build.gradle.kts','settings.gradle.kts','gradle.properties']
for name in protected:assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==baseline[name]['sha256'],name
catalogs=list((ROOT/'app/src/main/res').glob('values*/video_export_strings.xml'));assert len(catalogs)==8
keys=None
for p in catalogs:
    tree=ET.parse(p);names={n.get('name') for n in tree.getroot()};assert len(names)==18
    if keys is None:keys=names
    else:assert keys==names
    text=p.read_text(encoding='utf8');assert '??' not in text
    if p.parent.name!='values':assert 'UNVERIFIED_TRANSLATION' in text
manifest=ET.parse(ROOT/'app/src/main/AndroidManifest.xml').getroot();assert not list(manifest.iter('uses-permission'))
jvm=[ET.parse(p).getroot() for p in (ROOT/'music/build/test-results/test').glob('TEST-*.xml')]
test={k:sum(int(x.get(k,0)) for x in jvm) for k in ['tests','failures','errors','skipped']}
assert test=={'tests':24,'failures':0,'errors':0,'skipped':0}
lint=ET.parse(ROOT/'app/build/reports/lint-results-debug.xml').getroot()
errors=sum(x.get('severity') in ['Error','Fatal'] for x in lint);assert errors==0
warnings=sum(x.get('severity')=='Warning' for x in lint)
for p in (ROOT/'music/build/test-results/test').glob('TEST-*.xml'):(OUT/p.name).write_bytes(p.read_bytes())
(OUT/'lint-results-debug.xml').write_bytes((ROOT/'app/build/reports/lint-results-debug.xml').read_bytes())
remote=subprocess.check_output(['adb','-s','emulator-5554','shell','pm','path','com.kineticmusic.pendulum.debug']).decode().strip().split(':',1)[1]
remote_sha=subprocess.check_output(['adb','-s','emulator-5554','shell','sha256sum',remote]).decode().split()[0]
apk=ROOT/'handover/phase_02b/Kinetic_Music_Pendulum_02B_MP4_Export_debug.apk'
assert hashlib.sha256(apk.read_bytes()).hexdigest()==remote_sha
assert not (ROOT/'.git').exists()
result={'status':'PASS','jvm':test,'lint':{'errors':errors,'warnings':warnings},
 'eightLocaleCatalogs18KeysEach':True,'noNewPermissions':True,'protectedCriticalFiles':protected,
 'installedApkMatchesDeliveredSha256':remote_sha,'git':'NO_GIT_REPO'}
(OUT/'SCOPE_AND_BUILD_VALIDATION.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
