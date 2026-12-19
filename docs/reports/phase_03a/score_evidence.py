"""Independent standard-library WAV/score diagnostics. No synthetic native evidence."""
from pathlib import Path
import array,csv,hashlib,json,math,wave,shutil,itertools,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).parent/'evidence'
catalog=[];pcm={}
for row in csv.DictReader((ROOT/'music/build/song-evidence/score_catalog.tsv').open(),delimiter='\t'):
    f=row.pop('score').split('|')
    notes=[dict(zip(['tick','length','midi','velocity','layer'],map(int,n.split(',')))) for n in f[8].split(';')]
    sections=[{'name':s[0],'startTick':int(s[1]),'endTick':int(s[2])} for s in (v.split(',') for v in f[7].split(';'))]
    row.update(notes=notes,sections=sections)
    for key in ['bpm','meter','root','totalTicks','frames']:row[key]=int(row[key])
    for key in ['peak','rms']:row[key]=float(row[key])
    path=ROOT/'music/build/song-evidence'/(row['id']+'_complete.wav')
    with wave.open(str(path)) as w:
        assert (w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getnframes())==(2,2,48000,row['frames'])
        raw=w.readframes(w.getnframes());samples=array.array('h',raw)
    assert samples[-1]==samples[-2]==0
    assert all(samples[i]==samples[i+1] for i in range(0,len(samples),2))
    row['wavSha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    row['durationSeconds']=row['frames']/48000
    row['clippedSamples']=sum(abs(x)>=32767 for x in samples)
    row['sectionDiagnostics']=[]
    for sec in sections:
        a=round(sec['startTick']*60*48000/(row['bpm']*480));b=round(sec['endTick']*60*48000/(row['bpm']*480))
        ns=[n for n in notes if sec['startTick']<=n['tick']<sec['endTick'] and n['midi']>=0]
        values=samples[a*2:b*2:2]
        row['sectionDiagnostics'].append({'name':sec['name'],'firstFrame':a,'endFrame':b,'pitchedEvents':len(ns),
            'midiRange':[min(n['midi'] for n in ns),max(n['midi'] for n in ns)],
            'rms':math.sqrt(sum(x*x for x in values)/len(values))/32768})
    pitched=[n for n in notes if n['midi']>=0]
    row['maxFourSecondVoices']=max(sum(0<=(n['tick']-m['tick'])*60/(row['bpm']*480)<4 for m in pitched) for n in pitched)
    assert row['maxFourSecondVoices']<48
    lead=[n for n in notes if n['layer']==0 and n['midi']>=0];base=lead[0]['midi']
    contour=[(n['tick'],n['midi']-base) for n in lead]
    row['melodyTimingFingerprint']=hashlib.sha256(json.dumps(contour,separators=(',',':')).encode()).hexdigest()
    pcm[row['id']]=samples[::2]
    catalog.append(row)
assert len(catalog)==12 and len({r['fingerprint'] for r in catalog})==12
assert len({r['melodyTimingFingerprint'] for r in catalog})==12
comparisons=[]
for a,b in itertools.combinations(catalog,2):
    x=pcm[a['id']][::96];y=pcm[b['id']][::96];n=min(len(x),len(y))
    xy=sum(x[i]*y[i] for i in range(n));xx=sum(v*v for v in x[:n]);yy=sum(v*v for v in y[:n])
    comparisons.append({'a':a['id'],'b':b['id'],'normalizedPcmCorrelationAtSameTime':xy/math.sqrt(xx*yy)})
result={'scores':catalog,'pairwisePcmComparisons':comparisons,'originalProvenance':'First-party explicitly authored Kotlin score phrases; no imported music/audio/model/competitor material.',
        'listeningApproval':'OWNER_PENDING; waveform/fingerprint diagnostics cannot approve musical quality.'}
(OUT/'SCORE_CATALOG_AND_AUDIO_QA.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
shutil.copyfile(ROOT/'music/build/song-evidence/score_catalog.tsv',OUT/'score_catalog.tsv')
for id in ['neon_nocturne','electric_bloom','solar_waltz','violet_drift']:
    # Bounded original full-arrangement audio stays alongside handover, outside the changed-source ZIP.
    dst=ROOT/'handover/phase_03a/evidence';dst.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(ROOT/'music/build/song-evidence'/(id+'_complete.wav'),dst/(id+'_complete_jvm.wav'))
tests=[]
for p in (ROOT/'music/build/test-results/test').glob('TEST-*.xml'):
    e=ET.parse(p).getroot();tests.append({k:e.get(k) for k in ['name','tests','failures','errors','skipped']})
    shutil.copyfile(p,OUT/p.name)
lint=ET.parse(ROOT/'app/build/reports/lint-results-debug.xml').getroot()
prior=ET.parse(ROOT/'docs/reports/phase_02b/evidence/lint-results-debug.xml').getroot()
def issues(tree):
    return {(e.get('id'),e.get('message'),e.find('location').get('file').replace('\\','/').split('/KINETIC_PENDULUM/')[-1]) for e in tree.findall('issue')}
lint_delta=[{'id':i[0],'message':i[1],'path':i[2]} for i in sorted(issues(lint)-issues(prior))]
summary={'tests':tests,'totalTests':sum(int(t['tests']) for t in tests),'lintErrors':sum(i.get('severity')=='Error' for i in lint.findall('issue')),
         'lintWarnings':sum(i.get('severity')=='Warning' for i in lint.findall('issue')),'lintDelta':lint_delta,
         'songCount':len(catalog),'uniqueTimingContours':len({r['melodyTimingFingerprint'] for r in catalog}),
         'maxVoices':max(r['maxFourSecondVoices'] for r in catalog),'maxAbsPcmPairCorrelation':max(abs(r['normalizedPcmCorrelationAtSameTime']) for r in comparisons)}
shutil.copyfile(ROOT/'app/build/reports/lint-results-debug.txt',OUT/'lint-results-debug.txt')
(OUT/'MACHINE_VALIDATION.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2))
