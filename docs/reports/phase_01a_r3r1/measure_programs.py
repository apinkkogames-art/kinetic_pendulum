"""Offline model signal comparison; numbers do not establish perceived musical quality."""
from pathlib import Path
import wave,array,math,json,cmath,csv
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).parent/'evidence'
def fft(x):
    n=len(x)
    if n==1:return x
    a=fft(x[::2]);b=fft(x[1::2]);v=[cmath.exp(-2j*math.pi*k/n)*b[k] for k in range(n//2)]
    return [a[k]+v[k] for k in range(n//2)]+[a[k]-v[k] for k in range(n//2)]
def main():
    files=sorted((ROOT/'music/build/r3r1-evidence').glob('model_*.wav'));signals={};result=[]
    for f in files:
        with wave.open(str(f)) as w:
            rate=w.getframerate();a=array.array('h',w.readframes(w.getnframes()))
        signal=[v/32768 for v in a];signals[f.stem]=signal
        powers=[0.0]*1025
        for start in [rate//2,rate,rate*2,rate*3,rate*4]:
            spectrum=fft([signal[start+i]*(.5-.5*math.cos(2*math.pi*i/2047)) for i in range(2048)])
            for k in range(1025):powers[k]+=abs(spectrum[k])**2
        total=sum(powers);centroid=sum(k*rate/2048*powers[k] for k in range(len(powers)))/total
        bands=[sum(powers[k] for k in range(len(powers)) if lo<=k*rate/2048<hi)/total for lo,hi in [(0,250),(250,1000),(1000,4000),(4000,8001)]]
        result.append({'program':f.stem.removeprefix('model_'),'spectralCentroidHz':centroid,
            'bandEnergyFractions':bands,'source':'six-second original JVM model, 16kHz QA only','subjectiveQuality':'OWNER_PENDING'})
    pairs=[]
    for i,(name,a) in enumerate(signals.items()):
        for other,b in list(signals.items())[:i]:
            corr=sum(x*y for x,y in zip(a,b))/math.sqrt(sum(x*x for x in a)*sum(x*x for x in b))
            pairs.append({'a':name,'b':other,'normalizedWaveformCorrelation':corr})
    result.sort(key=lambda r:r['program']);pairs.sort(key=lambda r:r['normalizedWaveformCorrelation'],reverse=True)
    (OUT/'MODEL_SPECTRAL_COMPARISON.json').write_text(json.dumps({'programs':result,'mostSimilarPairs':pairs[:10],
        'limitation':'Signal fingerprints and spectra cannot certify 20 perceptually distinct or acoustically authentic instruments.'},indent=2))
    print(json.dumps({'programs':len(result),'highestWaveformCorrelation':pairs[0]}))
if __name__=='__main__':main()
