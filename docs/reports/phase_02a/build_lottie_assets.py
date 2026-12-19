"""Author actual self-contained Lottie compositions from original generated WebP art.
No generated frames/timers are used as export progress. Image and vector layers only.
"""
from pathlib import Path
import base64,json,math,hashlib

ROOT=Path(__file__).resolve().parents[3]
def static(value):return {'a':0,'k':value}
def animated(points):
    result=[]
    for i,(frame,value) in enumerate(points):
        entry={'t':frame,'s':value if isinstance(value,list) else [value]}
        if i+1<len(points):
            next_value=points[i+1][1];entry.update({'e':next_value if isinstance(next_value,list) else [next_value],
                'o':{'x':[.33],'y':[0]},'i':{'x':[.67],'y':[1]}})
        result.append(entry)
    return {'a':1,'k':result}
def transform(position=[256,256,0],rotation=0,scale=[100,100,100],opacity=100):
    return {'p':position if isinstance(position,dict) else static(position),'a':static([256,256,0]),
            's':scale if isinstance(scale,dict) else static(scale),'r':rotation if isinstance(rotation,dict) else static(rotation),
            'o':opacity if isinstance(opacity,dict) else static(opacity)}
def orbit_layer(index,color,rotation,offset):
    # A small bounded path shimmer complements the hero without screen-wide particles.
    path=[]
    for i in range(65):
        t=i*2*math.pi/64
        path.append([256+218*math.cos(t),275+74*math.sin(t)])
    shape={'ty':'sh','ks':static({'v':path,'i':[[0,0]]*len(path),'o':[[0,0]]*len(path),'c':True})}
    return {'ddd':0,'ind':index,'ty':4,'nm':'Original kinetic light trace','sr':1,
        'ks':transform(rotation=rotation,opacity=42),'ip':0,'op':120,'st':0,'bm':0,
        'shapes':[shape,{'ty':'st','c':static(color),'o':static(100),'w':static(1.4),'lc':2,'lj':2},
            {'ty':'tm','s':static(0),'e':static(20),'o':animated([(0,offset),(120,offset+360)]),'m':1}]}
def make(name):
    success=name=='success';end=72 if success else 120
    image=(ROOT/f'app/src/main/res/drawable-nodpi/export_{name}_art.webp').read_bytes()
    if success:
        ks=transform(position=animated([(0,[256,278,0]),(24,[256,252,0]),(42,[256,256,0]),(72,[256,256,0])]),
            scale=animated([(0,[82,82,100]),(24,[102,102,100]),(42,[100,100,100]),(72,[100,100,100])]),
            opacity=animated([(0,0),(12,100),(72,100)]))
    else:
        ks=transform(position=animated([(0,[256,260,0]),(60,[256,250,0]),(120,[256,260,0])]),
            rotation=animated([(0,-2),(60,2),(120,-2)]),
            scale=animated([(0,[96,96,100]),(60,[100,100,100]),(120,[96,96,100])]))
    layers=[{'ddd':0,'ind':1,'ty':2,'nm':'Original imagegen '+name+' sculpture','refId':'hero',
        'sr':1,'ks':ks,'ao':0,'ip':0,'op':end,'st':0,'bm':0}]
    if not success:
        layers += [orbit_layer(2,[.098,.945,1,1],-8,0),orbit_layer(3,[1,.169,.71,1],12,180)]
    doc={'v':'5.12.2','fr':30,'ip':0,'op':end,'w':512,'h':512,'nm':'Kinetic Music: Pendulum — '+name,
         'ddd':0,'assets':[{'id':'hero','w':512,'h':512,'u':'','p':'data:image/webp;base64,'+base64.b64encode(image).decode(),'e':1}],
         'layers':layers,'markers':[]}
    raw=json.dumps(doc,separators=(',',':'),ensure_ascii=True).encode()
    source=ROOT/f'design/motion/phase_02a/export_{name}_premium.json';source.parent.mkdir(parents=True,exist_ok=True)
    dest=ROOT/f'app/src/main/res/raw/export_{name}_premium.json';dest.parent.mkdir(parents=True,exist_ok=True)
    source.write_bytes(raw);dest.write_bytes(raw)
    return {'name':name,'frames':end,'fps':30,'seconds':end/30,'layers':len(layers),'bytes':len(raw),
            'sha256':hashlib.sha256(raw).hexdigest(),'imageAssetEmbedded':True,'networkResources':False,
            'runtime':dest.relative_to(ROOT).as_posix(),'editableSource':source.relative_to(ROOT).as_posix()}
if __name__=='__main__':
    result=[make(name) for name in ['loading','success']]
    (Path(__file__).parent/'LOTTIE_ASSET_REGISTER.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print(json.dumps(result))
