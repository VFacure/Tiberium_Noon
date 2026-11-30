"""Lossless campaign map inspection. Layout references: OpenSAGE Data/Map (MIT)."""
from pathlib import Path
import struct,sys,json
B=Path(__file__).resolve().parents[1];P=B.parent

from archive_utils import catalog
from refpack import prefix
class Reader:
 def __init__(self,b,pos=0):self.b=b;self.pos=pos
 def unpack(self,f):
  v=struct.unpack_from('<'+f,self.b,self.pos);self.pos+=struct.calcsize('<'+f);return v[0] if len(v)==1 else v
 def string(self,unicode=False):
  n=self.unpack('H');size=n*(2 if unicode else 1);v=self.b[self.pos:self.pos+size];self.pos+=size;return v.decode('utf-16-le' if unicode else 'cp1252')
def props(r,names):
 out={}
 for _ in range(r.unpack('H')):
  k=r.unpack('I');typ=k&255;name=names[k>>8]
  v=r.unpack('B') if typ==0 else r.unpack('i') if typ==1 else r.unpack('f') if typ==2 else r.string(typ==4)
  out[name]=(typ,v)
 return out
def unpack_map(b):
 if b[:4]==b'EAR\0':b=prefix(b[8:],int.from_bytes(b[4:8],'little'))
 assert b[:4]==b'CkMp',b[:16]
 r=Reader(b,4);n=r.unpack('I');names={}
 for _ in range(n):
  l=r.unpack('B');name=b[r.pos:r.pos+l].decode('ascii');r.pos+=l;names[r.unpack('I')]=name
 start=r.pos;chunks=[]
 while r.pos<len(b):
  p=r.pos;i,v,l=r.unpack('IHI');data=b[r.pos:r.pos+l];assert len(data)==l;chunks.append(dict(name=names[i],index=i,version=v,data=data,start=p));r.pos+=l
 assert r.pos==len(b)
 return b,names,start,chunks
def players(names,chunks):
 c=next(c for c in chunks if c['name']=='SidesList');r=Reader(c['data']);
 if c['version']>=6:r.unpack('B')
 out=[]
 for _ in range(r.unpack('I')):
  p=props(r,names);nb=r.unpack('I');out.append({k:v for k,(t,v) in p.items()})
  for _ in range(nb):
   r.string();r.string();r.pos+=17
   if c['version']>=6:r.pos+=1
   r.pos+=4;r.string();r.pos+=7
 assert r.pos==len(c['data']);return out
def archives(config):
 out=[]
 for line in config.read_text(encoding='utf-8-sig').splitlines():
  a=line.strip().split(None,1)
  if len(a)!=2:continue
  if a[0]=='add-big':out.append((config.parent/a[1]).resolve())
  elif a[0]=='add-config':out.extend(archives((config.parent/a[1]).resolve()))
 return out
def effective(game,mod):
 out={}
 for arc in mod+archives(game):
  if not arc.exists():continue
  for row in catalog(arc):
   if '/maps/' in row['name'] and row['name'].endswith(('.map','.manifest','.bin','.imp','.relo','.version')):out.setdefault(row['name'],dict(row,archive=str(arc)))
 return out
def read(row):
 with open(row['archive'],'rb') as f:f.seek(row['offset']);b=f.read(row['size'])
 if b[:2] in [b'\x10\xfb',b'\x90\xfb']:
  width=4 if b[0]&128 else 3;b=prefix(b,int.from_bytes(b[2:2+width],'big'))
 return b
from inventory import original_archive
CONFIGS={'Firestorm':Path(r'D:\SteamLibrary\steamapps\common\Command and Conquer 3 Tiberium Wars\CNC3_english_1.9.SkuDef')}  # the stock TW install
MODS={'Firestorm':[B.parent/'inputs/Firestorm_1.12.big']}


def active_stream(game,name,entries):
 from stream_io import load
 stem=name.rsplit('/',1)[0];folder=B/'campaign-evidence'/game/stem.split('/')[-1];folder.mkdir(parents=True,exist_ok=True)
 version=read(entries[stem+'/map.version']).decode('ascii').strip() if stem+'/map.version' in entries else ''
 rootname=stem+'/map'+version+'.manifest';seen=set()
 def fetch(n):
  assert n not in seen,('stream cycle',n);seen.add(n)
  local=folder/n.rsplit('/',1)[-1]
  for ext in ['manifest','bin','imp','relo']:
   path=local.with_suffix('.'+ext)
   if not path.exists():path.write_bytes(read(entries[n.rsplit('.',1)[0]+'.'+ext]))
  h,aa=load(local);effective_assets={}
  for ref in h['stream_references_raw'].split('\0'):
   if not ref.startswith('\x02'):continue
   ref=ref[1:].replace('\\','/').lower();target='data/'+ref if ref.startswith('maps/') else stem+'/'+ref
   if target in entries and target.rsplit('/',1)[-1].startswith('map'):
    _,_,base=fetch(target);effective_assets.update(base)
  effective_assets.update({a['name']:a for a in aa if a['bin']});return h,aa,effective_assets
 h,aa,effective_assets=fetch(rootname);return h,aa,effective_assets,rootname.rsplit('/',1)[-1]
