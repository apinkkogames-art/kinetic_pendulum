"""Inspect actual packaged ELF headers and uncompressed APK library offsets."""
from pathlib import Path
import struct,zipfile,json,argparse
r=Path(__file__).resolve().parents[2]
parser=argparse.ArgumentParser();parser.add_argument('--signed',action='store_true');args=parser.parse_args()
apk=r/('handover/phase_08c/Kinetic_Music_Pendulum_08C_UPLOAD_SIGNED_NOT_UPLOAD_DEMO.apk' if args.signed else 'handover/phase_08c/Kinetic_Music_Pendulum_08C_NOT_UPLOAD_DEMO_QA_DEBUG_CERT.apk')
rows=[]
with zipfile.ZipFile(apk) as z, apk.open('rb') as raw:
 for info in z.infolist():
  if not info.filename.endswith('.so'):continue
  b=z.read(info);assert b[:4]==b'\x7fELF'
  endian='<' if b[5]==1 else '>'
  is64=b[4]==2
  phoff=struct.unpack_from(endian+('Q' if is64 else 'I'),b,32 if is64 else 28)[0]
  size,count=struct.unpack_from(endian+'HH',b,54 if is64 else 42)
  headers=[]
  for i in range(count):
   h=struct.unpack_from(endian+('IIQQQQQQ' if is64 else 'IIIIIIII'),b,phoff+i*size)
   if is64:t,flags,off,va,pa,fs,ms,align=h
   else:t,off,va,pa,fs,ms,flags,align=h
   headers.append(dict(type=t,flags=flags,offset=off,vaddr=va,filesz=fs,memsz=ms,align=align))
  loads=[h for h in headers if h['type']==1]
  relros=[h for h in headers if h['type']==0x6474e552]
  relro_ok=all((h['vaddr']+h['memsz'])%16384==0 or any(
   load['vaddr']<=h['vaddr']<load['vaddr']+load['memsz'] and
   load['vaddr']+load['memsz']<=h['vaddr']+h['memsz'] for load in loads) for h in relros)
  raw.seek(info.header_offset+26);names,extras=struct.unpack('<HH',raw.read(4))
  offset=info.header_offset+30+names+extras
  rows.append({'path':info.filename,'load_alignments':[h['align'] for h in loads],
   'load_alignment_16k':all(h['align']>=16384 and (h['vaddr']-h['offset'])%16384==0 for h in loads),
   'relro_16k':relro_ok,'compressed':info.compress_type!=0,'apk_offset':offset,
   'zip_alignment_16k':info.compress_type!=0 or offset%16384==0,'headers':headers})
out=r/('handover/phase_08c/evidence_optional/upload_native_alignment.json' if args.signed else 'handover/phase_08c/evidence_optional/native_alignment.json')
out.write_text(json.dumps(rows,indent=2))
print('Libraries',len(rows),'LOAD failures',[x['path'] for x in rows if not x['load_alignment_16k']],
 'RELRO failures',[x['path'] for x in rows if not x['relro_16k']],
 'ZIP failures',[x['path'] for x in rows if not x['zip_alignment_16k']])
