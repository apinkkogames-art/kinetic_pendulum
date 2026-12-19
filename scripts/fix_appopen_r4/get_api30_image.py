"""Download official API30 image; verify the repository checksum before extracting."""
from pathlib import Path,PurePosixPath
import hashlib,json,urllib.request,xml.etree.ElementTree as ET,zipfile
R=Path(__file__).resolve().parents[2];O=R/'handover/fix_appopen_r4/evidence_optional/sdk_cache'
O.mkdir(parents=True,exist_ok=True)
base='https://dl.google.com/android/repository/sys-img/google_apis/'
root=ET.fromstring(urllib.request.urlopen(base+'sys-img2-3.xml',timeout=60).read())
package=next(p for p in root.iter() if p.tag.split('}')[-1]=='remotePackage' and p.get('path')=='system-images;android-30;google_apis;x86_64')
archive=next(p for p in package.iter() if p.tag.split('}')[-1]=='complete')
values={p.tag.split('}')[-1]:p.text for p in archive};name=PurePosixPath(values['url'])
assert len(name.parts)==1 and '..' not in name.parts
dest=O/name.name
if not dest.exists() or dest.stat().st_size!=int(values['size']):
    print(json.dumps({'download':base+name.name,'bytes':int(values['size'])}),flush=True)
    with urllib.request.urlopen(base+name.name,timeout=120) as source,dest.open('wb') as target:
        while chunk:=source.read(1024*1024):target.write(chunk)
with dest.open('rb') as f:assert hashlib.file_digest(f,'sha1').hexdigest()==values['checksum']
out=O/'api30'
with zipfile.ZipFile(dest) as z:
    for n in z.namelist():
        p=PurePosixPath(n);assert not p.is_absolute() and '..' not in p.parts and ':' not in n
    z.extractall(out)
(O/'official_image.json').write_text(json.dumps({'package':package.get('path'),'url':base+name.name,**values,'extracted':str(out)},indent=2))
print('Official API30 image downloaded, verified and extracted.',flush=True)
