"""Small, checked SAGE v5 stream writer for materializing owned overlays."""
from manifest import read_manifest
from pathlib import Path
import struct,zlib
def key(a):return a['type_id']+':'+a['instance_id']
def load_selected(path,predicate):
 """Read requested payloads without loading unrelated media into memory."""
 path=Path(path);h,assets=read_manifest(path)
 assets=[a for a in assets if predicate(a)]
 for ext,field in [('bin','binary'),('imp','imp'),('relo','relo')]:
  with path.with_suffix('.'+ext).open('rb') as f:
   for a in assets:
    f.seek(a[field+'_offset']);a[ext]=f.read(a[field+'_bytes'])
    assert len(a[ext])==a[field+'_bytes']
 return h,assets

def load(path):
 h,assets=read_manifest(path);blobs={e:Path(path).with_suffix('.'+e).read_bytes() for e in ['bin','imp','relo']}
 for a in assets:
  for ext,field in [('bin','binary'),('imp','imp'),('relo','relo')]:
   start=a[field+'_offset'];size=a[field+'_bytes'];a[ext]=blobs[ext][start:start+size];assert len(a[ext])==size
 return h,assets
def write(path,assets,streamrefs=b'\x01global.manifest\0\x01static.manifest\0',types_hash=3944339829, inherited_header=None):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 assert len({key(a) for a in assets})==len(assets),'Duplicate asset IDs'
 names=bytearray();sources=bytearray();refs=bytearray();entries=bytearray()
 checksum=zlib.crc32('\n'.join(a['name'] for a in assets).encode())
 total=0;maxbin=maxrelo=maximp=0
 for a in assets:
  no=len(names);so=len(sources);ro=len(refs)
  names.extend(a['name'].encode()+b'\0');sources.extend(a.get('source','').encode()+b'\0')
  for ref in a['references']:refs.extend(struct.pack('<II',*ref))
  bs,rs,im=len(a.get('bin',b'')),len(a.get('relo',b'')),len(a.get('imp',b''))
  entries.extend(struct.pack('<11I',*[int(a[f],16) for f in ['type_id','instance_id','type_hash','instance_hash']],ro,len(a['references']),no,so,bs,rs,im))
  total+=bs;maxbin=max(maxbin,bs);maxrelo=max(maxrelo,rs);maximp=max(maximp,im)
 # Patch streams inherit assets whose loader scratch requirements exceed local payloads.
 if inherited_header:
  maxbin=max(maxbin,inherited_header['max_binary']);maxrelo=max(maxrelo,inherited_header['max_relo']);maximp=max(maximp,inherited_header['max_imp'])
 header=struct.pack('<BBH11I',0,1,5,checksum,types_hash,len(assets),total,maxbin,maxrelo,maximp,len(refs),len(streamrefs),len(names),len(sources))
 path.write_bytes(header+entries+refs+streamrefs+names+sources)
 for ext in ['bin','imp','relo']:
  with path.with_suffix('.'+ext).open('wb') as f:
   f.write(struct.pack('<I',checksum))
   for a in assets:f.write(a.get(ext,b''))
 h,_=read_manifest(path)
 for ext,field in [('bin','bin'),('imp','imp'),('relo','relo')]:assert path.with_suffix('.'+ext).stat().st_size==h['expected_'+field+'_bytes']
