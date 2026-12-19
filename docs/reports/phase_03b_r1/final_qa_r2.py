"""Single sequential emulator owner for the owner-directed warm UI revision."""
from pathlib import Path
import subprocess,sys,time,json
OUT=Path(__file__).parent/'evidence'
for name,args in [('run_native',[]),('capture_ui',['after']),('layout_qa',[]),('export_ui',[]),('talkback_qa',[])]:
    with (OUT/(name+'_WARM_R2.log')).open('w',encoding='utf-8') as log:
        start=time.monotonic()
        r=subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).parent/(name+'.py')),*args],stdout=log,stderr=subprocess.STDOUT)
        print(json.dumps(dict(script=name,exitCode=r.returncode,seconds=round(time.monotonic()-start,2))),flush=True)
        if r.returncode:sys.exit(r.returncode)
