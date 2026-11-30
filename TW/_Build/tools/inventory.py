"""Inventory actual fork inputs and recovered source; never modify input archives."""
from pathlib import Path
import sys, json, struct, hashlib, shutil, pickle, xml.etree.ElementTree as E
B=Path(__file__).resolve().parents[1]; F=B.parent
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools'))
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'_shared'))
from asset_paths import RESONANCE_UNPACK as R  # the shared asset library (TIBERIUM_NOON_ASSETS)
sys.path.insert(0,str(R/'tools'))
from manifest import read_manifest

def original_archive(name):
 """Resolve immutable inputs independently from the consolidated distribution."""
 locations=B/'reports/consolidation-inputs.json'
 p=Path(json.loads(locations.read_text())[name]) if locations.exists() else F/name
 assert p.is_file(),p
 return p
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for d in iter(lambda:f.read(4*1024*1024),b''):h.update(d)
 return h.hexdigest()
def catalog(p):
 with p.open('rb') as f:
  magic=f.read(4); assert magic==b'BIG4',magic
  length=struct.unpack('<I',f.read(4))[0];count,start=struct.unpack('>II',f.read(8));assert length==p.stat().st_size
  out=[]
  for _ in range(count):
   offset,size=struct.unpack('>II',f.read(8));name=bytearray()
   while (c:=f.read(1))!=b'\0':
    assert c;name.extend(c)
   n=name.decode('ascii').replace('\\','/');assert '..' not in n.split('/') and ':' not in n and not n.startswith('/')
   assert offset>=start and offset+size<=length
   out.append(dict(name=n,offset=offset,size=size))
  return out
