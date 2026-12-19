"""POCO output-only gRPC PCM capture. No microphone/host capture or credential logging."""
from pathlib import Path
import os,sys,wave,array,json,math,hashlib,argparse
def capture(name,seconds=8):
    temp=Path(os.environ['TEMP']);sys.path.insert(0,str(temp/'kinetic-grpc-tools'))
    import grpc,grpc_tools
    from grpc_tools import protoc
    source=Path(os.environ['ANDROID_HOME'])/'emulator/lib';stubs=temp/'kinetic-grpc-stubs';stubs.mkdir(exist_ok=True)
    assert protoc.main(['protoc','-I'+str(source),'-I'+str(Path(grpc_tools.__file__).parent/'_proto'),
        '--python_out='+str(stubs),'--grpc_python_out='+str(stubs),str(source/'emulator_controller.proto')])==0
    sys.path.insert(0,str(stubs));import emulator_controller_pb2 as p,emulator_controller_pb2_grpc as rpc
    props=None
    for ini in (Path(os.environ['LOCALAPPDATA'])/'Temp/avd/running').glob('pid_*.ini'):
        candidate=dict(l.split('=',1) for l in ini.read_text().splitlines() if '=' in l)
        if candidate.get('avd.name','').replace(' ','_')=='POCO_F5_PRO': props=candidate;break
    assert props,'POCO not running'
    channel=grpc.insecure_channel('127.0.0.1:'+props['grpc.port'])
    stub=rpc.EmulatorControllerStub(channel)
    fmt=p.AudioFormat(samplingRate=48000,channels=p.AudioFormat.Stereo,format=p.AudioFormat.AUD_FMT_S16)
    metadata=[('authorization','Bearer '+props['grpc.token'])] if props.get('grpc.token') else []
    raw=bytearray();stream=stub.streamAudio(fmt,metadata=metadata,timeout=seconds+15)
    try:
        for packet in stream:
            raw.extend(packet.audio)
            if len(raw)>=192000*seconds: break
    finally: stream.cancel();channel.close()
    samples=array.array('h',raw);peak=max(map(abs,samples),default=0);rms=math.sqrt(sum(x*x for x in samples)/max(1,len(samples)))
    out=Path(__file__).parent/'evidence';out.mkdir(exist_ok=True)
    with wave.open(str(out/(name+'.wav')),'wb') as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(48000);w.writeframes(raw)
    result={'avd':'POCO_F5_PRO','seconds':len(raw)/192000,'sampleRate':48000,'channels':2,
        'peakDbfs':20*math.log10(max(peak/32768,1e-12)),'rmsDbfs':20*math.log10(max(rms/32768,1e-12)),
        'clippingCount':sum(abs(x)>=32767 for x in samples),'sha256':hashlib.sha256((out/(name+'.wav')).read_bytes()).hexdigest(),
        'source':'Actual POCO emulator output, not physical endpoint listening or app media export'}
    (out/(name+'.json')).write_text(json.dumps(result,indent=2));return result
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--name',required=True);ap.add_argument('--seconds',type=int,default=8);args=ap.parse_args()
    print(json.dumps(capture(args.name,args.seconds)))
