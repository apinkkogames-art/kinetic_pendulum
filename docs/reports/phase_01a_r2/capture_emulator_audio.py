"""Capture only the isolated emulator's generated output (no host/microphone capture).
Host tools: grpcio==1.85.1 grpcio-tools==1.85.1, installed under TEMP/kinetic-grpc-tools.
Uses the SDK's official emulator_controller.proto. No stubs, tokens or host deps ship in app.
Start Composer playback before running. This is validation evidence, not app WAV export.
"""
from pathlib import Path
import os,sys,time,wave,array,json,math,hashlib,argparse

def main():
    args=argparse.ArgumentParser()
    args.add_argument('--name',required=True)
    args.add_argument('--seconds',type=int,default=12)
    args=args.parse_args()
    temp=Path(os.environ['TEMP'])
    sys.path.insert(0,str(temp/'kinetic-grpc-tools'))
    import grpc,grpc_tools
    from grpc_tools import protoc
    source=Path(os.environ['ANDROID_HOME'])/'emulator/lib'
    stubs=temp/'kinetic-grpc-stubs'; stubs.mkdir(exist_ok=True)
    assert protoc.main(['protoc','-I'+str(source),'-I'+str(Path(grpc_tools.__file__).parent/'_proto'),
        '--python_out='+str(stubs),'--grpc_python_out='+str(stubs),str(source/'emulator_controller.proto')])==0
    sys.path.insert(0,str(stubs))
    import emulator_controller_pb2 as p,emulator_controller_pb2_grpc as rpc
    running=Path(os.environ['LOCALAPPDATA'])/'Temp/avd/running'
    props=None
    for ini in running.glob('pid_*.ini'):
        candidate=dict(line.split('=',1) for line in ini.read_text().splitlines() if '=' in line)
        if candidate.get('avd.name')=='Kinetic_Phase_01A_API36': props=candidate; break
    assert props,'Isolated phase AVD not running'
    channel=grpc.insecure_channel('127.0.0.1:'+props['grpc.port'])
    stub=rpc.EmulatorControllerStub(channel)
    fmt=p.AudioFormat(samplingRate=48000,channels=p.AudioFormat.Stereo,format=p.AudioFormat.AUD_FMT_S16)
    metadata=[('authorization','Bearer '+props['grpc.token'])] if props.get('grpc.token') else [] # Kept in memory, never logged.
    raw=bytearray(); count=0
    stream=stub.streamAudio(fmt,metadata=metadata,timeout=args.seconds+12)
    try:
        for packet in stream:
            raw.extend(packet.audio); count+=1
            if len(raw)>=48000*2*2*args.seconds: break
    except grpc.RpcError as e: print('gRPC status:',e.code().name)
    finally: stream.cancel(); channel.close()
    samples=array.array('h',raw)
    result={'bytes':len(raw),'packets':count,'sampleRate':48000,'channels':2,'seconds':len(raw)/192000,
        'peak':max(map(abs,samples),default=0),'rms':math.sqrt(sum(x*x for x in samples)/max(1,len(samples))),
        'source':'Isolated emulator gRPC output; no host/microphone capture; not an app export'}
    out=Path('docs/reports/phase_01a_r2/evidence')
    if samples:
        with wave.open(str(out/(args.name+'.wav')),'wb') as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes(raw)
    result['rmsDbfs']=20*math.log10(max(result['rms']/32768,1e-12))
    result['peakDbfs']=20*math.log10(max(result['peak']/32768,1e-12))
    result['clippingCount']=sum(abs(x)>=32767 for x in samples)
    result['sha256']=hashlib.sha256((out/(args.name+'.wav')).read_bytes()).hexdigest()
    (out/(args.name+'.json')).write_text(json.dumps(result,indent=2),encoding='utf8')
    print(json.dumps(result)); assert result['peak']>100 and result['rms']>1,'No audible-level signal captured'

if __name__=='__main__': main()
