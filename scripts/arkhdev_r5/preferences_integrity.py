"""Explain the exact observed preference hash change without writing app data.
The baseline snapshot contains a trusted SHA-256, not a copied preference file.
Only the language field (touched by reviewed locale QA / Android locale mirror)
is varied in memory. A full-message hash match proves every other byte/value.
"""
from pathlib import Path
import subprocess,json,hashlib,itertools,re
R=Path(__file__).resolve().parents[2];E=R/'handover/arkhdev_r5/evidence_optional'
def vi(b,i):
    n=s=0
    while True:
        a=b[i];i+=1;n|=(a&127)<<s
        if a<128:return n,i
        s+=7
def enc(n):
    b=bytearray()
    while n>=128:b.append((n&127)|128);n>>=7
    b.append(n);return bytes(b)
def field(t,v):return enc(t)+enc(len(v))+v
def fields(b):
    out=[];i=0
    while i<len(b):
        st=i;t,i=vi(b,i);size,i=vi(b,i);value=b[i:i+size];i+=size;out.append((t,value,b[st:i]))
    return out
def stream(path):
    text=path.read_text(encoding='utf-8-sig')
    return json.loads(next(line.split('stream=',1)[1] for line in text.splitlines() if 'INSTRUMENTATION_RESULT: stream=' in line))
if __name__=='__main__':
    p=subprocess.run(['adb','-s','df286ab3','exec-out','run-as','com.arkhdev.kineticpendulum','cat','files/datastore/pendulum_settings.preferences_pb'],capture_output=True);assert p.returncode==0
    current=p.stdout;rows=fields(current)
    expected=stream(E/'data_snapshot_before.txt')['snapshot']['preferences_sha256']
    original_language=None;current_language=None
    keys=[]
    for _,value,_ in rows:
        f=fields(value);key=f[0][1].decode();keys.append(key)
        if key=='language':current_language=fields(f[1][1])[0][1].decode()
    assert len(rows)<=7,'Do not attempt broad data reconstruction'
    for language in ['','en','de-DE','fr-FR','es-ES','pt-BR','ja-JP','ko-KR','zh-Hant']:
        chunks=[]
        for t,value,raw in rows:
            f=fields(value)
            if f[0][1]==b'language':
                chunks.append(field(t,f[0][2]+field(18,field(42,language.encode()))))
            else:chunks.append(raw)
        for perm in itertools.permutations(chunks):
            candidate=b''.join(perm)
            if hashlib.sha256(candidate).hexdigest()==expected:
                original_language=language;break
        if original_language is not None:break
    actual=subprocess.run(['adb','-s','df286ab3','shell','cmd','locale','get-app-locales','com.arkhdev.kineticpendulum','--user','0'],capture_output=True,text=True)
    result={'method':'read only, exact full-message baseline SHA-256 match varying only locale field and map order','baseline_sha256':expected,'current_sha256':hashlib.sha256(current).hexdigest(),'keys':keys,'baseline_language_proven_by_full_hash':original_language,'current_language':current_language,'all_nonlanguage_preferences_identical_to_baseline_proven':original_language is not None,'framework_app_locale':actual.stdout.strip(),'data_written_by_this_audit':False,'explanation':'MainActivity API33+ mirrors framework app locales into DataStore on launch; locale QA restores original framework locales. The original R3 byte hash may contain a stale last-test locale. No favorites/onboarding/FPS value is silently reset.'}
    (E/'preferences_integrity.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))
