"""Validate real R3 resources/evidence; does not approve human visual/listening quality."""
from pathlib import Path
import json,re,hashlib,xml.etree.ElementTree as ET,wave,array,math
from PIL import Image
report=Path('docs/reports/phase_01a_r3');e=report/'evidence';res=Path('app/src/main/res')
catalogs=list(res.glob('values*/strings_r3.xml'));assert len(catalogs)==8
base={n.get('name'):n.text for n in ET.parse(res/'values/strings_r3.xml').getroot().findall('string')}
assert len(base)==30
for p in catalogs:
 entries={n.get('name'):n.text for n in ET.parse(p).getroot().findall('string')}
 assert entries.keys()==base.keys(),p
 for key,text in base.items():assert sorted(re.findall(r'%\d+\$[ds]',text))==sorted(re.findall(r'%\d+\$[ds]',entries[key])),(p,key)
assets=json.loads((report/'ASSET_REGISTER.json').read_text())
for a in assets:
 p=Path(a['path']);data=p.read_bytes();im=Image.open(p)
 assert im.format=='WEBP' and im.size==(a['width'],a['height'])
 assert len(data)==a['bytes'] and hashlib.sha256(data).hexdigest()==a['sha256']
runtime=sum(a['bytes'] for a in assets if 'drawable-nodpi' in a['path']);assert runtime==43258
licenses=json.loads((report/'RUNTIME_LICENSE_INVENTORY.json').read_text());assert len(licenses)==101 and all(r['declaredLicenses'] for r in licenses)
for p in e.glob('*.png'):
 with Image.open(p) as im:im.verify()
for p in e.glob('*.xml'):ET.parse(p)
for width,height,font in [(360,1560,100),(360,1560,130),(393,1704,130)]:
 for scene in ['home','settings','language','composer','expanded','dialog']:
  p=e/f'matrix_{scene}_{width}_font{font}.png';assert Image.open(p).size==(width*2,height),p
required=['home_393','templates_393','creations_393','settings_top_393','composer_normal_393','composer_expanded_393','save_dialog_393']
assert all((e/(n+'.png')).exists() for n in required)
native=json.loads((e/'NATIVE_SMOKE_RESULTS.json').read_text());assert sum(v=='PASS' for v in native.values())==20
final=json.loads((e/'FINAL_SMOKE_RESULTS.json').read_text());assert final['protectedPriorRowsIdentical'] and final['confirmedDeleteOfDisposableTestRow'] and final['backgroundPaused']
a=json.loads((e/'expanded_native_audio.json').read_text());p=e/'expanded_native_audio.wav'
assert hashlib.sha256(p.read_bytes()).hexdigest()==a['sha256']
with wave.open(str(p),'rb') as w:
 assert w.getnchannels()==2 and w.getframerate()==48000 and w.getsampwidth()==2
 samples=array.array('h',w.readframes(w.getnframes()))
rms=math.sqrt(sum(v*v for v in samples)/len(samples));peak=max(map(abs,samples))
assert abs(rms-a['rms'])<1e-6 and peak==a['peak'] and a['clippingCount']==0 and a['seconds']>=6
tests=[ET.parse(p).getroot() for p in e.glob('TEST*.xml')]
assert sum(int(t.get('tests')) for t in tests)==7 and all(t.get('failures')=='0' and t.get('errors')=='0' and t.get('skipped')=='0' for t in tests)
assert '0 errors, 24 warnings' in (e/'LINT_RESULTS.txt').read_text(encoding='utf-8')
result=dict(status='PASS for content/resources/evidence consistency; owner UAT pending',newStrings=30,catalogs=8,runtimeWebpBytes=runtime,
 runtimeArtifactLicenseRecords=101,mainNativePasses=20,layoutMatrixCaptures=18,jvmTestsExecuted=7,requiredEvidence=required,
 actualAudioSeconds=a['seconds'],actualAudioRmsDbfs=a['rmsDbfs'],actualAudioPeakDbfs=a['peakDbfs'],audioClippingSamples=0)
(report/'CONTENT_VALIDATION.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result,indent=2))
