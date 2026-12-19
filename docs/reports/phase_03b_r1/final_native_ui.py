"""One sequential emulator owner: tests, matched screenshots, layouts, export UI."""
from pathlib import Path
import subprocess,sys,json,time
OUT=Path(__file__).parent/'evidence'
for script,args in [('run_native.py',[]),('capture_ui.py',['after']),('layout_qa.py',[]),('export_ui.py',[])]:
    with (OUT/(script.removesuffix('.py')+'_DELIVERY.log')).open('w',encoding='utf-8') as log:
        start=time.monotonic()
        r=subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).parent/script),*args],stdout=log,stderr=subprocess.STDOUT)
        print(json.dumps(dict(script=script,exitCode=r.returncode,seconds=round(time.monotonic()-start,2))),flush=True)
        if r.returncode:sys.exit(r.returncode)
