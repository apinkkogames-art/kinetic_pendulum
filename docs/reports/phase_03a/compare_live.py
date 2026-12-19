"""Normalized actual emulator OUTPUT versus the authored score PCM, allowing output latency."""
from pathlib import Path
import array,json,math,wave
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).parent/'evidence'
def mono(path):
    with wave.open(str(path)) as w:
        assert w.getframerate()==48000 and w.getsampwidth()==2 and w.getnchannels()==2
        return array.array('h',w.readframes(w.getnframes()))[::2]
results=[]
for song in ['electric_bloom','solar_waltz']:
    reference=mono(ROOT/'music/build/song-evidence'/(song+'_complete.wav'))
    actual=mono(OUT/('live_'+song+'.wav'));points=[]
    for second in [3,9,15]:
        start=second*48000;size=2048
        x=reference[start:start+size:4];xx=sum(v*v for v in x)
        def correlate(lag):
            y=actual[start+lag:start+lag+size:4]
            if len(y)!=len(x):return -2.0
            yy=sum(v*v for v in y)
            return sum(a*b for a,b in zip(x,y))/math.sqrt(xx*yy) if xx*yy else 0.0
        lag=max(range(-12000,12001,8),key=correlate)
        lag=max(range(lag-8,lag+9),key=correlate)
        points.append({'referenceSeconds':second,'bestLagFrames':lag,'correlation':correlate(lag)})
    results.append({'songId':song,'points':points,'note':'Actual output includes unchanged low system media volume. Normalization removes gain, not note/timing content.'})
(OUT/'LIVE_OUTPUT_PCM_COMPARISON.json').write_text(json.dumps(results,indent=2))
print(json.dumps(results,indent=2))
