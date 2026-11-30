"""Repack Firestorm battle artwork into KW's native texture-atlas layout.

The KW ActionScript, bitmap IDs, geometry, controls and all menu streams stay
byte-identical. Only matching triangle/affine-fill regions transfer between
uncompressed BGRA DDS atlases. This is asset layout conversion, not a new HUD.
"""
from pathlib import Path
import json,math,re,struct,hashlib,copy,sys,io
from PIL import Image
from stream_io import load,write
F=Path(__file__).resolve().parents[1];B=F/'_Build'
root=B/'ui-followup';out=B/'button-hud/data/aptui';out.mkdir(parents=True,exist_ok=True)
def text(a):
 ptr=struct.unpack_from('<I',a['bin'],4)[0]
 return a['bin'][ptr:].split(b'\0',1)[0].decode('ascii')
def tex(a):
 raw=a['bin'];assert raw[12:16]==b'DDS '
 height,width=struct.unpack_from('<II',raw,24);bits=struct.unpack_from('<I',raw,100)[0]
 assert bits==32 and len(raw)==140+height*width*4,(a['name'],bits,len(raw),height,width)
 return width,height
def mapping(a):
 s=text(a);return {int(x):int(y) for x,y in re.findall(r'(?m)^(\d+)->(\d+)\r?$',s)}
def shape(a):return [l for l in text(a).splitlines() if not l.startswith('s ')]
def fill(a):
 rows=[l for l in text(a).splitlines() if l.startswith('s ')]
 if len(rows)!=1 or not rows[0].startswith('s tc:'):return None
 values=list(map(float,rows[0][5:].split(':')))
 if len(values)!=11 or values[5:9]!=[1,0,0,1]:return None
 # rgba, bitmap ID, affine a,b,c,d, translation x,y
 return int(values[4]),values[9],values[10]
def bounds(a):
 pairs=[]
 for line in text(a).splitlines():
  if not line.startswith('t '):continue
  nums=list(map(float,line[2:].split(':')));assert len(nums)==6
  pairs.extend(zip(nums[::2],nums[1::2]))
 if not pairs:return None
 return min(x for x,y in pairs),min(y for x,y in pairs),max(x for x,y in pairs),max(y for x,y in pairs)
report=[]
for target in [root/'KW'/n for n in ('standardcommandbutton.manifest','tacticalplayerpowercommandbutton.manifest')]:
 donor=root/'TW'/target.name
 if not donor.exists():continue
 header,aa=load(target);_,bb=load(donor);kw={a['name']:a for a in aa};tw={a['name']:a for a in bb}
 dat=next((a for a in aa if a['name'].startswith('AptDatData:')),None);dd=next((a for a in bb if a['name'].startswith('AptDatData:')),None)
 if dat is None or dd is None:continue
 km,tm=mapping(dat),mapping(dd);textures={};copies=[];skipped=[]
 for name,a in kw.items():
  if not name.startswith('AptGeometryData:') or name not in tw:continue
  d=tw[name]
  if shape(a)!=shape(d):skipped.append((name,'different shape'));continue
  af,df=fill(a),fill(d);box=bounds(a)
  if af is None or df is None or box is None:continue
  ki,ti=km.get(af[0],af[0]),tm.get(df[0],df[0])
  kt=next((n for n in kw if n.startswith('Texture:') and n.endswith('_'+str(ki))),None)
  dt=next((n for n in tw if n.startswith('Texture:') and n.endswith('_'+str(ti))),None)
  if kt is None or dt is None:skipped.append((name,'unresolved bitmap'));continue
  ka,da=kw[kt],tw[dt]
  try:width,height=tex(ka);dw,dh=tex(da)
  except AssertionError:skipped.append((name,'unsupported texture format'));continue
  x0,y0,x1,y1=box
  krect=(math.floor(x0+af[1]),math.floor(y0+af[2]),math.ceil(x1+af[1]),math.ceil(y1+af[2]))
  drect=(math.floor(x0+df[1]),math.floor(y0+df[2]),math.ceil(x1+df[1]),math.ceil(y1+df[2]))
  kx,ky,kendx,kendy=krect;dx,dy,dendx,dendy=drect;w,h=kendx-kx,kendy-ky
  if (w,h)!=(dendx-dx,dendy-dy) or min(kx,ky,dx,dy)<0 or kendx>width or kendy>height or dendx>dw or dendy>dh:skipped.append((name,'rectangle outside atlas'));continue
  # Only transfer Firestorm gold sprites. Other factions and KW-specific
  # states retain the original KW atlas, even when shape IDs coincide.
  im=Image.open(io.BytesIO(da['bin'][12:])).convert('RGB').crop(drect)
  visible=[(r,g,b) for r,g,b in im.get_flattened_data() if max(r,g,b)>40]
  gold=sum(1 for r,g,b in visible if r>g*1.05 and g>b*1.12 and r>70)
  if not visible or gold<15 or gold/len(visible)<0.60:continue
  dest=textures.setdefault(kt,bytearray(ka['bin']))
  for y in range(h):
   start=140+((ky+y)*width+kx)*4;source=140+((dy+y)*dw+dx)*4
   dest[start:start+w*4]=da['bin'][source:source+w*4]
  copies.append(dict(geometry=name,texture=kt,source_texture=dt,destination_rect=krect,source_rect=drect))
 changed=[];final=[]
 for a in aa:
  z=copy.deepcopy(a)
  if a['name'] in textures:z['bin']=bytes(textures[a['name']])
  if z['bin']!=a['bin']:changed.append(a['name'])
  if not a['name'].startswith('Texture:'):assert z['bin']==a['bin']
  assert z['imp']==a['imp'] and z['relo']==a['relo'] and z['references']==a['references']
  final.append(z)
 if changed:
  dest=out/target.name;write(dest,final,streamrefs=header['stream_references_raw'].encode('latin1'),types_hash=header['types_hash'],inherited_header=header)
  _,check=load(dest);assert [(a['name'],a['bin'],a['imp'],a['relo']) for a in check]==[(a['name'],a['bin'],a['imp'],a['relo']) for a in final]
 report.append(dict(family=target.stem,changed_textures=changed,region_copies=copies,skipped=skipped,kw_code_and_geometry_byte_identical=True))
assert sum(len(r['changed_textures']) for r in report)>=1
result=dict(families=report,changed_texture_count=sum(len(r['changed_textures']) for r in report),battle_only=True,main_menu_preserved=True,kw_actionscript_and_geometry_preserved=True,stage='offline atlas remap verified',live_tested=False)
(B/'reports/button-hud-skin-port.json').write_text(json.dumps(result,indent=2))
print('Battle HUD:',result['changed_texture_count'],'textures;',sum(len(r['region_copies']) for r in report),'matching shape regions; KW code/geometry preserved')
if '--stage' in sys.argv:
 import shutil
 stage=B/'candidate/data/aptui';stage.mkdir(parents=True,exist_ok=True)
 for p in out.iterdir():shutil.copy2(p,stage/p.name)
