"""Structural preservation and evidence audit; never manufactures native PASS."""
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET,re,shutil,csv

ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).parent/'evidence'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run():
    baseline=json.loads((OUT.parent/'BASELINE_INVENTORY.json').read_text())
    protected=[
      'AGENTS.md','README.md','RUN_POCO_F5_PRO_KINETIC.ps1','settings.gradle.kts','build.gradle.kts',
      'music/src/main/kotlin/com/kineticmusic/pendulum/music/Music.kt',
      'music/src/main/kotlin/com/kineticmusic/pendulum/music/InstrumentPrograms.kt',
      'music/src/main/kotlin/com/kineticmusic/pendulum/music/KineticCatalog.kt',
      'app/src/main/java/com/kineticmusic/pendulum/audio/AudioEngine.kt',
      'app/src/main/java/com/kineticmusic/pendulum/data/Storage.kt',
      'app/src/main/java/com/kineticmusic/pendulum/gl/PendulumSurface.kt',
      'app/src/main/AndroidManifest.xml',
    ]
    result={'protectedCore':{name:sha(ROOT/name)==baseline[name]['sha256'] for name in protected}}
    assert all(result['protectedCore'].values())
    for prefix in ['docs/authority/','docs/reference/','design/','docs/reports/phase_01','handover/phase_01']:
        selected=[k for k in baseline if k.startswith(prefix)]
        assert all(sha(ROOT/k)==baseline[k]['sha256'] for k in selected)
    result['historicalAuthoritiesReferencesDesignAndDeliveriesUnchanged']=True
    catalogs={}
    for p in (ROOT/'app/src/main/res').glob('values*/strings_export.xml'):
        raw=p.read_text(encoding='utf8');items={n.attrib['name']:''.join(n.itertext()) for n in ET.fromstring(raw)}
        assert len(items)==42 and all(items.values())
        if p.parent.name!='values':assert 'UNVERIFIED_TRANSLATION' in raw
        catalogs[p.parent.name]=items
    base=catalogs['values'];assert len(catalogs)==8
    for locale,items in catalogs.items():
        assert set(items)==set(base)
        for k,v in items.items():assert re.findall(r'%\d+\$[dsf]',v)==re.findall(r'%\d+\$[dsf]',base[k]),(locale,k)
    result['locales']={'catalogs':len(catalogs),'keysEach':len(base),'placeholdersMatch':True,'humanReview':'PENDING / UNVERIFIED_TRANSLATION'}
    suites=[]
    for p in (ROOT/'music/build/test-results/test').glob('TEST-*.xml'):
        node=ET.parse(p).getroot();suites.append({k:node.attrib[k] for k in ['name','tests','failures','errors','skipped','time']})
        shutil.copyfile(p,OUT/p.name)
    assert sum(int(s['tests']) for s in suites)==20 and all(int(s['failures'])+int(s['errors'])+int(s['skipped'])==0 for s in suites)
    result['jvm']={'suites':suites,'total':20,'failures':0,'errors':0,'skipped':0}
    lint=ET.parse(ROOT/'app/build/reports/lint-results-debug.xml').getroot()
    counts={level:sum(n.get('severity')==level for n in lint.findall('issue')) for level in ['Error','Fatal','Warning','Information']}
    assert counts['Error']==counts['Fatal']==0
    result['lint']=counts
    for suffix in ['xml','txt','html']:
        p=ROOT/f'app/build/reports/lint-results-debug.{suffix}'
        if p.exists():shutil.copyfile(p,OUT/('lint-results-debug.'+suffix))
    shutil.copyfile(ROOT/'music/build/02a-evidence/programs.csv',OUT/'JVM_20_PROGRAMS.csv')
    parity_file=ROOT/'music/build/02a-evidence/native_parity.csv'
    native_file=OUT/'NATIVE_EXPORTS.json'
    if parity_file.exists() and native_file.exists():
        host=list(csv.DictReader(parity_file.open()))
        native=json.loads(native_file.read_text())
        comparison=[{'template':h['template'],'hostSha256':h['sha256'],'nativeSha256':n['sha256'],
                     'identical':h['sha256']==n['sha256']} for h,n in zip(host,native)]
        assert len(comparison)==2 and all(x['identical'] for x in comparison)
        (OUT/'JVM_ANDROID_EXACT_PARITY.json').write_text(json.dumps(comparison,indent=2))
        result['hostAndNativePcmByteIdentical']=True
    final=ROOT/'app/build/outputs/apk/debug/app-debug.apk'
    result['apk']={'bytes':final.stat().st_size,'sha256':sha(final)}
    result['git']='NO_GIT_REPO';result['ownerUat']='PENDING'
    (OUT/'STRUCTURAL_VALIDATION.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print(json.dumps(result,indent=2))
if __name__=='__main__':run()
