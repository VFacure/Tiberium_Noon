"""Version-specific addon packaging helpers; never write the base BIG."""
from pathlib import Path
import struct,hashlib,json
from inventory import catalog,sha
B=Path(__file__).resolve().parents[1];F=B.parent
def big(root,dest):
 files=sorted(p for p in Path(root).rglob('*') if p.is_file());names=[p.relative_to(root).as_posix() for p in files]
 start=16+sum(9+len(n.encode('ascii')) for n in names);size=start+sum(p.stat().st_size for p in files);assert size<2**32
 with Path(dest).open('wb') as out:
  out.write(b'BIG4'+struct.pack('<I',size)+struct.pack('>II',len(files),start));offset=start
  for n,p in zip(names,files):out.write(struct.pack('>II',offset,p.stat().st_size)+n.replace('/','\\').encode('ascii')+b'\0');offset+=p.stat().st_size
  for p in files:
   with p.open('rb') as src:
    for block in iter(lambda:src.read(4*1024*1024),b''):out.write(block)
 assert len(catalog(dest))==len(files)
 return {'archive':str(dest),'bytes':size,'entries':len(files),'sha256':sha(dest)}
