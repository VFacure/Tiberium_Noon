"""Reused lossless raw-map and GameMap provider insertion from finalized TW tooling.
Private KW adaptation: coordinates are explicit; no original tools are changed.
"""
from campaign_maps import *
import copy,zlib

def append_provider(asset,provider,player,team,unique,position=(0.,0.,0.)):
 a=copy.deepcopy(asset);b=bytearray(a['bin']);count,old=struct.unpack_from('<II',b,20);size=56
 assert old+count*size<=len(b)
 imports=list(struct.unpack('<'+'I'*(len(a['imp'])//4),a['imp']));relos=list(struct.unpack('<'+'I'*(len(a['relo'])//4),a['relo']));assert imports.pop()==0xffffffff and relos.pop()==0xffffffff
 while len(b)%4:b.append(0)
 new=len(b);b.extend(b[old:old+count*size]);p=len(b);b.extend(bytes(size))
 for offsets in [imports,relos]:offsets.extend(new+(o-old) for o in list(offsets) if old<=o<old+count*size)
 struct.pack_into('<II',b,20,count+1,new)
 if 24 not in relos:relos.append(24)
 ref=(int(provider['type_id'],16),int(provider['instance_id'],16));idx=len(a['references']);a['references'].append(ref)
 struct.pack_into('<IIIffff',b,p,int(provider['instance_id'],16),idx,0,*position,0.);imports.append(p+4)
 for off,s in [(28,team),(36,player),(48,'')]:
  while len(b)%4:b.append(0)
  ptr=len(b);data=s.encode('ascii');b.extend(data+b'\0');struct.pack_into('<II',b,p+off,len(data),ptr);relos.append(p+off+4)
 struct.pack_into('<f',b,p+44,100.)
 while len(b)%4:b.append(0)
 # Everything in the original blob except the Unit list header remains byte-identical.
 assert b[:20]==asset['bin'][:20] and b[28:len(asset['bin'])]==asset['bin'][28:]
 assert b[new:new+count*size]==asset['bin'][old:old+count*size]
 for offsets in [imports,relos]:assert all(o+4<=len(b) for o in offsets)
 a['bin']=bytes(b);a['imp']=struct.pack('<'+'I'*(len(imports)+1),*sorted(set(imports)),0xffffffff);a['relo']=struct.pack('<'+'I'*(len(relos)+1),*sorted(set(relos)),0xffffffff);a['instance_hash']=f'{zlib.crc32(b):08x}'
 return a

def raw_helper(b,names,start,chunks,provider,player,team,unique,position=(0.,0.,0.)):
 index={v:k for k,v in names.items()}
 def string(s):v=s.encode('ascii');return struct.pack('<H',len(v))+v
 properties={'teamOwner':(3,team),'objectName':(3,unique),'uniqueID':(3,unique),'objectPowered':(0,1),'objectSleeping':(0,0),'objectTargetable':(0,0),'objectInitialHealth':(1,100),'objectEnabled':(0,1),'objectIndestructible':(0,1),'objectSelectable':(0,0),'objectRecruitableAI':(0,0)}
 # Use the native map's ownership key, rather than assuming it from XML labels.
 objchunk=next(c for c in chunks if c['name']=='ObjectsList');r=Reader(objchunk['data']);owners=set()
 while r.pos<len(r.b):
  i,v,length=r.unpack('IHI');end=r.pos+length;r.pos+=20;r.string();ps=props(r,names);owners.update(k for k in ps if k=='originalOwner');assert r.pos==end
 assert len(owners)==1,owners;properties[next(iter(owners))]=properties.pop('teamOwner')
 # Add missing property names without renumbering existing entries.
 for name in properties:
  if name not in index:index[name]=max(names)+1;names[index[name]]=name
 header=b'CkMp'+struct.pack('<I',len(names))+b''.join(bytes([len(s)])+s.encode('ascii')+struct.pack('<I',i) for i,s in names.items())
 pd=struct.pack('<H',len(properties))
 for name,(typ,val) in properties.items():pd+=struct.pack('<I',(index[name]<<8)|typ)+(string(val) if typ==3 else struct.pack('<i',val) if typ==1 else bytes([val]))
 data=struct.pack('<ffffI',*position,0,0)+string(provider['name'].split(':',1)[1])+pd
 helper=struct.pack('<IHI',index['Object'],3,len(data))+data
 out=bytearray(header);changed=[]
 for c in chunks:
  data=c['data']
  if c['name']=='ObjectsList':data+=helper;changed.append(c['name'])
  if c['name']=='AssetList':
   num=struct.unpack_from('<I',data)[0];data=struct.pack('<I',num+1)+data[4:]+struct.pack('<II',int(provider['type_id'],16),int(provider['instance_id'],16));changed.append(c['name'])
  out+=struct.pack('<IHI',c['index'],c['version'],len(data))+data
 checked=unpack_map(bytes(out));assert players(checked[1],checked[3])==players(names,chunks)
 for c,z in zip(chunks,checked[3]):
  if c['name'] not in changed:assert c['data']==z['data'],c['name']
 return bytes(out)

