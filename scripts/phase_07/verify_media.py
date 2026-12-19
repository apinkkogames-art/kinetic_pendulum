"""External FFmpeg decoder validation of actual CameraX/AAC files and deterministic WAV.
Optical A/V correlation, contour placement on a real face and subjective sound remain owner gates.
"""
from pathlib import Path
import subprocess,sys,json,wave,array,hashlib,re,math
R=Path.cwd();E=R/'handover/phase_07/evidence_optional/native'
sys.path.insert(0,str(Path.home()/'AppData/Local/Temp/kinetic03c_qa_tools'))
sys.path.insert(0,str(R/'.local/phase_07_private/qa_tools'))
import imageio_ffmpeg
ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
def quantile(a,q):return sorted(a)[max(0,math.ceil(len(a)*q)-1)]
for mode in sys.argv[1:]:
 video=E/(mode+'.mp4');wav=E/(mode+'.wav');report=json.loads((E/(mode+'.json')).read_text())
 decoded=E/(mode+'_aac_decoded.wav')
 subprocess.run([ffmpeg,'-y','-v','error','-i',str(video),'-map','0:a:0','-c:a','pcm_s16le',str(decoded)],check=True)
 run=subprocess.run([ffmpeg,'-v','info','-i',str(video),'-map','0:v:0','-vf','showinfo','-an','-f','null','-'],capture_output=True,text=True,check=True)
 (E/(mode+'_external_decode.log')).write_text(run.stderr)
 pts=[float(x) for x in re.findall(r'n:\s*\d+\s+pts:\s*-?\d+\s+pts_time:([\d.]+)',run.stderr)]
 assert len(pts)>10 and all(b>a for a,b in zip(pts,pts[1:]))
 with wave.open(str(wav),'rb') as w:
  assert (w.getnchannels(),w.getframerate(),w.getsampwidth())==(2,48000,2)
  stereo=array.array('h',w.readframes(w.getnframes()));reference=stereo[::2];assert reference==stereo[1::2]
 assert hashlib.sha256(reference.tobytes()).hexdigest()==report['media']['pcmSha256']
 with wave.open(str(decoded),'rb') as w:
  assert w.getnchannels()==1 and w.getframerate()==48000 and w.getsampwidth()==2
  actual=array.array('h',w.readframes(w.getnframes()))
 assert all(x==0 for x in reference[:48000])
 assert max(map(abs,actual[:48000]))<=2
 assert max(map(abs,actual))>100
 def corr(at,lag):
  xx=yy=xy=0
  for i in range(0,4096,8):
   x=reference[at+i];y=actual[at+i+lag];xx+=x*x;yy+=y*y;xy+=x*y
  return xy/math.sqrt(xx*yy) if xx and yy else 0
 duration=len(reference)/48000;checks=[]
 for sec in [3.5,duration/2+3.5,duration-2.5]:
  at=int(sec*48000)
  # Choose a nearby window with meaningful scored signal, never correlate silence as success.
  candidates=range(max(4096,at-12000),min(len(reference)-8192,at+12000),1024)
  at=max(candidates,key=lambda start:sum(reference[start+i]**2 for i in range(0,4096,32)))
  coarse=max(range(-4096,4097,16),key=lambda lag:corr(at,lag))
  lag=max(range(coarse-16,coarse+17),key=lambda lag:corr(at,lag));value=corr(at,lag)
  checks.append({'referenceSecond':at/48000,'aacLagSamples':lag,'correlation':value});assert value>.9,checks
 gaps=[1000*(b-a) for a,b in zip(pts,pts[1:])]
 result={'status':'PASS_EXTERNAL_DECODE_AND_DETERMINISTIC_AUDIO','decoder':subprocess.check_output([ffmpeg,'-version'],text=True).splitlines()[0],
  'videoFrames':len(pts),'actualFps':(len(pts)-1)/(pts[-1]-pts[0]),'p50GapMs':quantile(gaps,.5),'p95GapMs':quantile(gaps,.95),'maxGapMs':max(gaps),
  'wavDurationSeconds':duration,'aacDurationSeconds':len(actual)/48000,'wavMonoPcmMatchesAacInputSha256':True,
  'wavFirstSecondExactDigitalSilence':True,'aacFirstSecondMaxLsb':max(map(abs,actual[:48000])),
  'correlationWindows':checks,'digitalLagRangeSamples':max(c['aacLagSamples'] for c in checks)-min(c['aacLagSamples'] for c in checks),
  'opticalSync':'UNVERIFIED_CAMERA_ORIGIN_ESTIMATE','contoursOnRealFace':'PENDING_OWNER_OPTICAL_TEST'}
 (E/(mode+'_EXTERNAL_VALIDATION.json')).write_text(json.dumps(result,indent=2))
 for label,sec in [('neutral',1),('active',3.5),('last',duration-2)]:
  subprocess.run([ffmpeg,'-y','-v','error','-ss',str(sec),'-i',str(video),'-frames:v','1',str(E/(mode+'_'+label+'.png'))],check=True)
 print(mode,json.dumps(result),flush=True)
