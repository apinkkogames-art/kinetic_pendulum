"""Independent standard-library RIFF decoder and PCM measurements, bounded reads."""
from pathlib import Path
import wave, hashlib, array, math, struct, json

def analyze(path):
    path=Path(path); digest=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(65536),b''):digest.update(b)
    with path.open('rb') as f:header=f.read(44)
    _,riff,_,_,fmt,tag,channels,rate,byte_rate,align,bits,_,data=struct.unpack('<4sI4s4sIHHIIHH4sI',header)
    assert header[:4]==b'RIFF' and header[8:16]==b'WAVEfmt ' and header[36:40]==b'data'
    assert (fmt,tag,channels,rate,byte_rate,align,bits)==(16,1,2,48000,192000,4,16)
    assert riff==path.stat().st_size-8 and data==path.stat().st_size-44
    peak=0;squares=0;count=0;clips=0;dual=True;last=None;segments={}
    with wave.open(str(path),'rb') as w:
        frames=w.getnframes();assert frames*4==data
        while True:
            raw=w.readframes(8192)
            if not raw:break
            samples=array.array('h',raw);dual=dual and samples[::2]==samples[1::2]
            peak=max(peak,max(map(abs,samples)));squares+=sum(s*s for s in samples);count+=len(samples)
            clips+=sum(s in (-32768,32767) for s in samples);last=samples[-2:]
        for label,at in [('start',0),('middle',frames//2),('end',max(0,frames-48000))]:
            w.setpos(at);s=array.array('h',w.readframes(48000));segments[label]={'frame':at,'rms':math.sqrt(sum(x*x for x in s)/len(s))/32768}
    assert dual and clips==0 and list(last)==[0,0]
    return {'file':path.name,'bytes':path.stat().st_size,'sha256':digest.hexdigest(),'durationSeconds':frames/rate,
        'frames':frames,'sampleRate':rate,'channels':channels,'encoding':'PCM16_LE format tag 1','byteRate':byte_rate,
        'blockAlign':align,'peak':peak/32768,'rms':math.sqrt(squares/count)/32768,'fullScaleSamples':clips,
        'dualMonoIdentical':dual,'lastFrame':[int(x) for x in last],'decodeSegments':segments,'decoder':'Python wave + struct + array'}
if __name__=='__main__':
    import sys
    report=[analyze(p) for p in sys.argv[1:]];print(json.dumps(report,indent=2))
