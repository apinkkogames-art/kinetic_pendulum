"""Read runtime artifact notices and official Maven metadata, using cached POMs first."""
from pathlib import Path
import tempfile,json,zipfile,xml.etree.ElementTree as ET,hashlib,urllib.request,concurrent.futures
items=json.loads((Path(tempfile.gettempdir())/'kinetic_r3_runtime_inventory.json').read_text())
cache=Path.home()/'.gradle/caches/modules-2/files-2.1'
records=[];texts={}
ns={'m':'http://maven.apache.org/POM/4.0.0'}
def metadata(item):
 folder=cache/item['group']/item['name']/item['version']
 poms=list(folder.glob('*/*.pom'))
 if poms: return poms[0].read_bytes(),None
 if item['group']=='KineticMusicPendulum': return None,None
 host='https://dl.google.com/dl/android/maven2/' if item['group'].startswith('androidx.') else 'https://repo.maven.apache.org/maven2/'
 url=host+item['group'].replace('.','/')+'/'+item['name']+'/'+item['version']+'/'+item['name']+'-'+item['version']+'.pom'
 return urllib.request.urlopen(url,timeout=30).read(),url
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
 metadata_results=list(pool.map(metadata,items))
for item,(pomdata,sourceurl) in zip(items,metadata_results):
 folder=cache/item['group']/item['name']/item['version']
 poms=list(folder.glob('*/*.pom'))
 licenses=[]
 if pomdata:
  xml=ET.fromstring(pomdata)
  for node in xml.findall('.//m:licenses/m:license',ns):
   licenses.append({k:node.findtext('m:'+k,default='',namespaces=ns) for k in ['name','url']})
  for node in xml.findall('.//licenses/license'):
   licenses.append({k:node.findtext(k,default='') for k in ['name','url']})
 record={k:item[k] for k in ['group','name','version','fileName']};record['declaredLicenses']=licenses
 if sourceurl: record['officialMetadataSource']=sourceurl;record['metadataSha256']=hashlib.sha256(pomdata).hexdigest()
 if not licenses and pomdata:
  parent=xml.find('m:parent',ns)
  if parent is not None:
   group=parent.findtext('m:groupId',namespaces=ns);name=parent.findtext('m:artifactId',namespaces=ns);version=parent.findtext('m:version',namespaces=ns)
   parenturl='https://repo.maven.apache.org/maven2/'+group.replace('.','/')+'/'+name+'/'+version+'/'+name+'-'+version+'.pom'
   parentdata=urllib.request.urlopen(parenturl,timeout=30).read();parentxml=ET.fromstring(parentdata)
   for node in parentxml.findall('.//m:licenses/m:license',ns):
    licenses.append({k:node.findtext('m:'+k,default='',namespaces=ns) for k in ['name','url']})
   record['parentMetadataSource']=parenturl;record['parentMetadataSha256']=hashlib.sha256(parentdata).hexdigest()
 record['embeddedNoticeFiles']=[]
 with zipfile.ZipFile(item['file']) as z:
  for name in z.namelist():
   if name.upper().startswith('META-INF/') and any(t in name.upper() for t in ['LICENSE','NOTICE','COPYING']) and not name.endswith('/'):
    try: body=z.read(name).decode('utf-8')
    except UnicodeDecodeError: continue
    record['embeddedNoticeFiles'].append(name)
    if not record['declaredLicenses'] and 'Apache License' in body and 'Version 2.0' in body:
     record['declaredLicenses']=[dict(name='Apache License, Version 2.0 (embedded artifact text)',url='https://www.apache.org/licenses/LICENSE-2.0')]
    digest=hashlib.sha256(body.encode()).hexdigest()
    if digest not in texts: texts[digest]={'text':body,'sources':[]}
    texts[digest]['sources'].append(item['group']+':'+item['name']+':'+item['version']+' / '+name)
 if item['group']=='KineticMusicPendulum':
  record['declaredLicenses']=[dict(name='Original first-party project module; not a third-party dependency',url='')]
 records.append(record)
header='OPEN-SOURCE NOTICES — KINETIC MUSIC: PENDULUM / 01A-R3\n\n'
header+='Runtime component inventory derived from the resolved debugRuntimeClasspath, official Maven POM metadata and embedded artifact notices. No competitor code, sound samples, models or artwork are included. KSP and Gradle are build tools, not app runtime components. System fonts are supplied by Android.\n\n'
header+='This alpha inventory is not a release compliance certification. Notices bundled in runtime artifacts are reproduced below. Components without embedded notices retain the license declared in their official artifact metadata. Final release attribution audit remains pending.\n\n'
for r in records:
 header+=f"{r['group']}:{r['name']}:{r['version']}\n"
 for license in r['declaredLicenses']: header+=f"  {license['name']} — {license['url']}\n"
 if not r['declaredLicenses']: header+='  No direct POM license entry; upstream/inherited metadata review pending.\n'
header+='\nBUNDLED LICENSE AND NOTICE TEXTS\n'
for value in texts.values():
 header+='\n'+'='*48+'\n'+'\n'.join(value['sources'])+'\n\n'+value['text']+'\n'
Path('app/src/main/assets/information/open_source_notices.txt').write_text(header,encoding='utf-8')
Path('docs/reports/phase_01a_r3/RUNTIME_LICENSE_INVENTORY.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
print('Runtime artifacts:',len(records),'unique embedded notice texts:',len(texts),'missing direct POM licenses:',sum(not r['declaredLicenses'] for r in records))
