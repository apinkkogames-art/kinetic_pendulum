"""Validate final resources and actual evidence, not human aesthetic/listening quality."""
from pathlib import Path
import json,re,xml.etree.ElementTree as ET,hashlib,wave,array,math,struct
from PIL import Image

root=Path.cwd(); report=root/'docs/reports/phase_01a_r2'; evidence=report/'evidence'
base=ET.parse(root/'app/src/main/res/values/strings.xml').getroot()
required={n.attrib['name']:n.text or '' for n in base.findall('string') if n.get('translatable')!='false'}
catalogs=[]
for p in sorted((root/'app/src/main/res').glob('values*/strings.xml')):
    entries={n.attrib['name']:n.text or '' for n in ET.parse(p).getroot().findall('string')}
    assert required.keys()<=entries.keys(),p
    for key,english in required.items():
        assert sorted(re.findall(r'%\d+\$[ds]',english))==sorted(re.findall(r'%\d+\$[ds]',entries[key])),(p,key)
    if p.parent.name!='values': assert 'R2: UNVERIFIED_TRANSLATION' in p.read_text(encoding='utf-8')
    catalogs.append(p.parent.name)
assert len(catalogs)==8
pngs=list(evidence.glob('*.png'))
for p in pngs:
    with Image.open(p) as image: image.verify()
for p in evidence.glob('*.xml'): ET.parse(p)
matrix=[]
for width,height in [(360,1560),(393,1704)]:
    for font in (100,130):
        for scene in ['composer','sound_selector','root_selector','scale_selector']:
            p=evidence/f'matrix_{scene}_{width}_font{font}.png'
            assert Image.open(p).size==(width*2,height),p
            matrix.append(p.name)

audio=[]
for p in sorted(evidence.glob('native_*.wav')):
    j=json.loads(p.with_suffix('.json').read_text())
    assert hashlib.sha256(p.read_bytes()).hexdigest()==j['sha256'],p
    with wave.open(str(p),'rb') as w:
        assert w.getnchannels()==2 and w.getframerate()==48000 and w.getsampwidth()==2
        raw=w.readframes(w.getnframes())
    samples=array.array('h',raw);rms=math.sqrt(sum(v*v for v in samples)/len(samples));peak=max(map(abs,samples))
    assert abs(rms-j['rms'])<1e-6 and peak==j['peak']
    assert j['clippingCount']==0 and all(abs(v)<32767 for v in samples)
    assert -26<=j['rmsDbfs']<=-8 and j['peakDbfs']<-.7
    audio.append({'file':p.name,'sha256':j['sha256'],'seconds':j['seconds'],'rmsDbfs':j['rmsDbfs'],'peakDbfs':j['peakDbfs']})
assert len(audio)==4

def boxes(data):
    i=0
    while i+8<=len(data):
        size,kind=struct.unpack('>I4s',data[i:i+8]);header=8
        if size==1:
            size=struct.unpack('>Q',data[i+8:i+16])[0];header=16
        elif size==0: size=len(data)-i
        assert size>=header and i+size<=len(data)
        yield kind,data[i+header:i+size];i+=size

video=(evidence/'live_drag_393.mp4').read_bytes()
top=dict(boxes(video));assert b'ftyp' in top and b'mdat' in top and b'moov' in top
mvhd=dict(boxes(top[b'moov']))[b'mvhd'];assert mvhd[0]==0
timescale,duration=struct.unpack('>II',mvhd[12:20]);seconds=duration/timescale
assert 15<=seconds<=25 and b'avc1' in video
live=json.loads((evidence/'LIVE_DRAG_RESULTS.json').read_text())
assert all(v['swipe_process_still_running'] for v in live[:-1])
assert live[-1]['extraTrackStartsDuringDrag']==0 and live[-1]['commits']==3 and live[-1]['appliedSnapshots']>10
storage=json.loads((evidence/'STORAGE_LOCALE_RESULTS.json').read_text())
assert storage['protectedBaselineRowsIdentical'] and storage['r2UpdateRetainsIdAndCreatedAt']
assert json.loads((evidence/'BOUND_CONTROL_RESULTS.json').read_text())['balls2and12']=='PASS'
for p in [report/'01_PHASE_01A_R2_OWNER_UAT_REMEDIATION_REPORT.md',report/'02_LIVE_CONTROLS_AND_AUDIO_DESIGN.md',
          report/'03_BUILD_AND_NATIVE_SMOKE_RESULTS.md',report/'04_OWNER_EMULATOR_UAT_CHECKLIST.md',report/'05_NEXT_PHASE_GATE.md']:
    for target in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
        if not target.startswith(('http:','https:','#')): assert (p.parent/target).exists(),(p,target)
result={'status':'PASS for file/evidence integrity; OWNER_UAT_PENDING','catalogs':catalogs,
        'translatableStringKeysPerCatalog':len(required),'decodedNativePngCount':len(pngs),
        'matrixPngCount':len(matrix),'matrixDimensions':'720x1560 / 786x1704, density320, font1.0/1.3',
        'audio':audio,'nativeVideoSeconds':seconds,'nativeVideoBytes':len(video),
        'liveAppliedSnapshots':live[-1]['appliedSnapshots'],'liveCommits':3,'extraTrackStartsDuringDrag':0,
        'protectedOriginalRoomRows':storage['baselineRowCount'],'localReportLinks':'PASS'}
(report/'CONTENT_VALIDATION.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
