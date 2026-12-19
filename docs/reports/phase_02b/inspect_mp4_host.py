"""Independent ISO-BMFF table check using only Python stdlib, no Android or FFmpeg."""
from pathlib import Path
import struct,json,hashlib
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).parent/'evidence'
def u32(b,i):return struct.unpack_from('>I',b,i)[0]
def boxes(b,start=0,end=None):
    end=len(b) if end is None else end;pos=start
    while pos<end:
        size=u32(b,pos);kind=b[pos+4:pos+8].decode('ascii');header=8
        if size==1:size=struct.unpack_from('>Q',b,pos+8)[0];header=16
        elif size==0:size=end-pos
        assert size>=header and pos+size<=end
        yield kind,pos+header,pos+size
        pos+=size
    assert pos==end
def children(b,box):return list(boxes(b,box[1],box[2]))
def child(b,box,kind):return next(x for x in children(b,box) if x[0]==kind)
def inspect(path):
    b=path.read_bytes();top=list(boxes(b));assert any(x[0]=='mdat' for x in top)
    movie=next(x for x in top if x[0]=='moov');tracks=[]
    for track in [x for x in children(b,movie) if x[0]=='trak']:
        mdia=child(b,track,'mdia');mdhd=child(b,mdia,'mdhd');p=mdhd[1]
        if b[p]==0:scale=u32(b,p+12);duration=u32(b,p+16)
        else:scale=u32(b,p+20);duration=struct.unpack_from('>Q',b,p+24)[0]
        handler=child(b,mdia,'hdlr');kind=b[handler[1]+8:handler[1]+12].decode()
        stbl=child(b,child(b,mdia,'minf'),'stbl')
        stsd=child(b,stbl,'stsd');codec=b[stsd[1]+12:stsd[1]+16].decode()
        stsz=child(b,stbl,'stsz');count=u32(b,stsz[1]+8)
        stts=child(b,stbl,'stts');entries=u32(b,stts[1]+4);ticks=0;samples=0;max_error=0.0
        for i in range(entries):
            n,delta=struct.unpack_from('>II',b,stts[1]+8+i*8)
            if kind=='vide':
                for j in range(n):max_error=max(max_error,abs((ticks+j*delta)*1e6/scale-(samples+j)*1e6/30))
            samples+=n;ticks+=n*delta
        assert samples==count
        record={'handler':kind,'codec':codec,'sampleCount':count,'timescale':scale,'durationTicks':duration,
                'durationUs':duration*1e6/scale,'sttsTicks':ticks}
        if kind=='vide':
            tkhd=child(b,track,'tkhd');width=u32(b,tkhd[2]-8)/65536;height=u32(b,tkhd[2]-4)/65536
            assert codec=='avc1' and (width,height)==(720,1280)
            record.update(width=width,height=height,averageFps=count*scale/ticks,maxCadenceErrorUs=max_error)
            assert abs(record['averageFps']-30)<.001 and max_error<2
        else:assert kind=='soun' and codec=='mp4a'
        tracks.append(record)
    assert len(tracks)==2
    return {'path':path.relative_to(ROOT).as_posix(),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'tracks':tracks}
paths=[OUT/'development_3s.mp4']+sorted((ROOT/'handover/phase_02b/evidence').glob('*.mp4'))
results=[inspect(p) for p in paths]
(OUT/'HOST_ISO_BMFF_VALIDATION.json').write_text(json.dumps({'method':'Independent Python ISO-BMFF stsd/tkhd/mdhd/stsz/stts parser','status':'PASS','files':results},indent=2))
print('ISO-BMFF verified:',len(results),'files')
