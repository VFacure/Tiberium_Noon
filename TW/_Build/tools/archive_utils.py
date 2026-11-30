from pathlib import Path
import sys,struct,json,hashlib,shutil
B=Path(__file__).resolve().parents[1];F=B.parent

def catalog(p):
 out=[]
 with p.open('rb') as f:
  magic=f.read(4);assert magic==b'BIG4';size=struct.unpack('<I',f.read(4))[0];count,start=struct.unpack('>II',f.read(8));assert size==p.stat().st_size
  for i in range(count):
   off,n=struct.unpack('>II',f.read(8));name=bytearray()
   while (x:=f.read(1))!=b'\0':
    assert x;name.extend(x)
   out.append({'name':name.decode().replace('\\','/').lower(),'offset':off,'size':n})
 return out

def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for c in iter(lambda:f.read(4*1024*1024),b''):h.update(c)
 return h.hexdigest()

