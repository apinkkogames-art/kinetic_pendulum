"""Verified physical device install/test loop. No uninstall, data clear, OS setting changes.
Run with --install once after build; then pass native runner modes in sequence.
"""
from pathlib import Path
import subprocess,json,sys,time,threading,hashlib
R=Path.cwd();E=R/'handover/phase_07/evidence_optional/native';E.mkdir(parents=True,exist_ok=True)
SERIAL='df286ab3'; PKG='com.kineticmusic.pendulum.debug'
def adb(*a,timeout=300): return subprocess.check_output(['adb','-s',SERIAL,*a],stderr=subprocess.STDOUT,timeout=timeout)
assert adb('shell','getprop','ro.product.model').decode().strip()=='24069PC21G'
assert adb('shell','getprop','ro.build.version.sdk').decode().strip()=='36'
args=sys.argv[1:]
owner_seconds=180
for arg in args[:]:
 if arg.startswith('--owner-seconds='):owner_seconds=int(arg.split('=',1)[1]);args.remove(arg)
if '--install' in args:
 args.remove('--install')
 for path in ['app/build/outputs/apk/debug/app-debug.apk','app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk']:
  log=adb('install','-r',str(R/path));assert b'Success' in log,log
 (E/'install.txt').write_text('Verified df286ab3 / 24069PC21G API 36, adb install -r app and test APK: Success\n')
for mode in args:
 (E/'CURRENT_MODE.txt').write_text(mode)
 if mode=='owner': adb('shell','run-as',PKG,'rm','-f','files/07_qa/owner_ready.json')
 try:
  (E/(mode+'_thermal_before.txt')).write_bytes(adb('shell','dumpsys','thermalservice'))
  if mode=='owner' and owner_seconds<180:
   def finish_short_owner():
    deadline=time.monotonic()+60
    while time.monotonic()<deadline:
     try:
      if b'"ready":true' in adb('exec-out','run-as',PKG,'cat','files/07_qa/owner_ready.json',timeout=10):break
     except subprocess.CalledProcessError:pass
     time.sleep(.5)
    time.sleep(owner_seconds)
    adb('shell','run-as',PKG,'touch','files/07_qa/owner_stop')
   threading.Thread(target=finish_short_owner,daemon=True).start()
  output=adb('shell','am','instrument','-w','-e','mode',mode,PKG+'.test/com.kineticmusic.pendulum.FaceMusicVerification',timeout=600)
  (E/(mode+'_instrumentation.txt')).write_bytes(output)
  result=adb('exec-out','run-as',PKG,'cat','files/07_qa/'+mode+'.json')
  report=json.loads(result)
  report['hostBuildApkSha256']=hashlib.sha256((R/'app/build/outputs/apk/debug/app-debug.apk').read_bytes()).hexdigest()
  (E/(mode+'.json')).write_text(json.dumps(report,indent=2),encoding='utf-8')
  (E/(mode+'_meminfo.txt')).write_bytes(adb('shell','dumpsys','meminfo',PKG))
  (E/(mode+'_thermal_after.txt')).write_bytes(adb('shell','dumpsys','thermalservice'))
  if mode.startswith('pipeline'):
   for ext in ['mp4','wav']:
    try: (E/(mode+'.'+ext)).write_bytes(adb('exec-out','run-as',PKG,'cat','files/07_qa/'+mode+'.'+ext))
    except subprocess.CalledProcessError: pass
  if mode=='ui':
   for w in [360,393]:
    for f in ['1.0','1.3']:
     for prefix in ['ui','guide']:
      name=f'{prefix}_{w}_{f}.png'
      try: (E/name).write_bytes(adb('exec-out','run-as',PKG,'cat','files/07_qa/'+name))
      except subprocess.CalledProcessError: pass
  print(mode,report['status'],flush=True)
  if report['status']=='FAIL': print(report.get('error',''),flush=True);sys.exit(1)
 except Exception as error:
  (E/(mode+'_host_error.txt')).write_text(str(error));raise
(E/'COMPLETE.txt').write_text('Finished modes: '+', '.join(args))
