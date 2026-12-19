"""Read-only hashes of the existing owner .debug sandbox; never copy database/media.
Stores opaque path identities and hashes only, not private filenames, titles or rows.
"""
import argparse
import hashlib
import json
import subprocess
from collect_runtime import ADB
from summarize_evidence import EVIDENCE

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--serial',required=True); parser.add_argument('--label',choices=['before','after'],required=True)
    args=parser.parse_args(); package='com.kineticmusic.pendulum.debug'
    def shell(*command):
        return subprocess.check_output([str(ADB),'-s',args.serial,'shell',*command],stderr=subprocess.STDOUT).decode(errors='replace')
    assert shell('getprop','ro.kernel.qemu').strip() != '1', 'Physical device required'
    # Code-owned app directories only. SHA-256 reads on device; no contents leave sandbox.
    command='find files databases shared_prefs -type f -exec sha256sum {} \\;'
    output=shell('run-as',package,'sh','-c',"'"+command+"'")
    files=[]
    for line in output.splitlines():
        if len(line)>66 and all(ch in '0123456789abcdef' for ch in line[:64]):
            digest=line[:64]; path=line[66:]
            files.append({'identity':hashlib.sha256(path.encode()).hexdigest(),'sha256':digest})
    assert files, 'No protected files hashed'
    result={'package':package,'files':files,'count':len(files)}
    if args.label=='after':
        before=json.loads((EVIDENCE/'physical_owner_data_before.json').read_text())
        initial={r['identity']:r['sha256'] for r in before['files']}; final={r['identity']:r['sha256'] for r in files}
        result['comparison']={'before':len(initial),'after':len(final),
                              'unchanged':sum(final.get(k)==v for k,v in initial.items()),
                              'missing':sum(k not in final for k in initial),
                              'changed':sum(k in final and final[k]!=v for k,v in initial.items())}
    (EVIDENCE/('physical_owner_data_'+args.label+'.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
    print({'protected_physical_files':len(files),**result.get('comparison',{})})

if __name__=='__main__': main()
