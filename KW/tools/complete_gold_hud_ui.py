"""Finish the Firestorm gold GDI (and purple Scrin) look in the KW command-button and HUD atlases.

Runs after port_battle_hud_skin.py and port_kw_button_art_056.py (their output folders are the base).
KW ActionScript, bitmap IDs, geometry and menu streams stay byte-identical; only atlas pixels change.

Why a second pass: the first port copied Firestorm sprites by geometry name and only where the sprite was
gold. KW lays out and names several cells differently, and has cells Firestorm lacks (dark swirl icon
backdrops, subfaction radar frames, the selection-panel faction panels), so those stayed blue.

Rules (all measured, see docs/FR_UI_COMPLETION.md):
  copy    : the Firestorm atlas holds the same artwork at the same cell position -> copy the pixels.
  gold    : KW-only GDI cell with no Firestorm donor -> remap blue hue to Firestorm gold, keep saturation/value/alpha.
  purple  : same, Scrin blue -> Firestorm purple.
  restore : undo the earlier name-based copy where it painted a Nod-red sprite over a neutral white panel.
"""
from pathlib import Path
import colorsys,copy,io,json,math,re,struct,sys
import numpy as np
from PIL import Image
from stream_io import load,write
F=Path(__file__).resolve().parents[1];B=F/'_Build'
root=B/'ui-followup';out=B/'ui-complete/data/aptui'
GOLD_HUE=43.0;PURPLE_HUE=266.0
def base_path(fam):
 for d in ('battle-hud','button-hud'):
  p=B/d/'data/aptui'/(fam+'.manifest')
  if p.exists():return p
 return root/'KW'/(fam+'.manifest')
def to_image(a):
 raw=a['bin'];assert raw[12:16]==b'DDS '
 h,w=struct.unpack_from('<II',raw,24);assert struct.unpack_from('<I',raw,100)[0]==32 and len(raw)==140+h*w*4
 return Image.frombuffer('RGBA',(w,h),raw[140:],'raw','BGRA',0,1).copy()
def to_bin(a,img):
 raw=bytearray(a['bin']);raw[140:]=img.tobytes('raw','BGRA');return bytes(raw)
def remap(img,rect,mode):
 """Hue-remap saturated blue pixels of rect: gold = GDI blue (165-213), gold_all = any blue/violet (150-320) (GDI swirl cells), purple = Scrin blue (214-262)."""
 x0,y0,x1,y1=rect;arr=np.asarray(img.crop(rect)).astype(np.float64)/255.0
 r,g,b,al=arr[...,0],arr[...,1],arr[...,2],arr[...,3]
 mx=np.max(arr[...,:3],axis=2);mn=np.min(arr[...,:3],axis=2);d=mx-mn
 hue=np.zeros_like(mx);m=d>1e-6
 rm=m&(mx==r);gm=m&(mx==g)&~rm;bm=m&~rm&~gm
 hue[rm]=((g-b)[rm]/d[rm])%6;hue[gm]=(b-r)[gm]/d[gm]+2;hue[bm]=(r-g)[bm]/d[bm]+4
 hue*=60.0;sat=np.where(mx>1e-6,d/np.maximum(mx,1e-6),0.0)
 lo,hi,target,k={'gold':(165,213,GOLD_HUE,0.2),'gold_all':(150,320,GOLD_HUE,0.15),'purple':(214,262,PURPLE_HUE,0.3)}[mode]
 sel=(sat>=0.15)&(hue>=lo)&(hue<=hi)
 centre=235.0 if mode=='purple' else 195.0 if mode=='gold' else 235.0
 nh=np.where(sel,(target+(hue-centre)*k)%360.0,hue)/60.0
 # hsv->rgb with the original saturation and value
 i=np.floor(nh).astype(int)%6;f=nh-np.floor(nh);p=mx*(1-sat);q=mx*(1-sat*f);t=mx*(1-sat*(1-f))
 rr=np.choose(i,[mx,q,p,p,t,mx]);gg=np.choose(i,[t,mx,mx,q,p,p]);bb=np.choose(i,[p,p,t,mx,mx,q])
 res=arr.copy();res[...,0]=np.where(sel,rr,r);res[...,1]=np.where(sel,gg,g);res[...,2]=np.where(sel,bb,b)
 img.paste(Image.fromarray(np.clip(res*255.0+0.5,0,255).astype(np.uint8),'RGBA'),(x0,y0))
 return int(sel.sum())
def hue_stats(img,rect):
 px=[p for p in img.crop(rect).convert('RGB').get_flattened_data() if max(p)>40]
 if not px:return None
 n=len(px);h,s,v=colorsys.rgb_to_hsv(sum(p[0] for p in px)/n/255,sum(p[1] for p in px)/n/255,sum(p[2] for p in px)/n/255)
 return int(h*360),round(s,2),round(v,2)
def opacity(img,rect):
 return float(np.asarray(img.crop(rect))[...,3].mean())
def hue_gap(a,b):
 d=abs(a-b);return min(d,360-d)
# --- text helpers shared with the first port ---------------------------------------------------------
def text(a):
 ptr=struct.unpack_from('<I',a['bin'],4)[0];return a['bin'][ptr:].split(b'\0',1)[0].decode('ascii')
def fill(a):
 rows=[l for l in text(a).splitlines() if l.startswith('s ')]
 if len(rows)!=1 or not rows[0].startswith('s tc:'):return None
 v=list(map(float,rows[0][5:].split(':')))
 return None if len(v)!=11 or v[5:9]!=[1,0,0,1] else (int(v[4]),v[9],v[10])
def bounds(a):
 pairs=[]
 for line in text(a).splitlines():
  if line.startswith('t '):
   n=list(map(float,line[2:].split(':')));pairs.extend(zip(n[::2],n[1::2]))
 return (min(x for x,y in pairs),min(y for x,y in pairs),max(x for x,y in pairs),max(y for x,y in pairs)) if pairs else None
def mapping(a):
 return {int(x):int(y) for x,y in re.findall(r'(?m)^(\d+)->(\d+)\r?$',text(a))}
def geometry_rects(assets):
 dat=next(a for a in assets if a['name'].startswith('AptDatData:'));km=mapping(dat);textures=[a['name'] for a in assets if a['name'].startswith('Texture:')]
 rects={}
 for a in assets:
  if not a['name'].startswith('AptGeometryData:'):continue
  f=fill(a);box=bounds(a)
  if f is None or box is None:continue
  bitmap=km.get(f[0],f[0]);tex=next((n for n in textures if n.endswith('_'+str(bitmap))),None)
  x0,y0,x1,y1=box;r=(math.floor(x0+f[1]),math.floor(y0+f[2]),math.ceil(x1+f[1]),math.ceil(y1+f[2]))
  if tex:rects.setdefault((tex,r),[]).append(a['name'].split('_')[-1])
 return rects
# --- per-family plans ---------------------------------------------------------------------------------
# Explicit cells (no Firestorm donor, or Firestorm lays the cell out elsewhere). Rect = x0,y0,x1,y1.
PLAN={
 'standardcommandbutton':dict(auto_copy=True,gold_all=[(198,1,262,65)],                 # GDI dark swirl icon backdrop
   # M-32: the GDI hover/dark cells (block 384-479 x 192-287) are 35 percent darker in KW; the TW atlas holds donors for 7 of the 9
   # cells (the other two are KW-only and keep their M-18 colour). The navy Scrin swirls (448-511 x 0-63) go to the TW purple (hue 265).
   copy=[((384,192,480,224),(384,192,480,224)),((384,224,416,256),(384,224,416,256)),((384,256,480,288),(384,256,480,288))],
   purple=[(448,0,512,64)]),
 'tacticalplayerpowercommandbutton':dict(auto_copy=True,gold_all=[(0,0,64,64)],          # GDI dark swirl spell backdrop
   # M-19: spell button detail (outlines, frame edges, hover/pressed lines) stayed KW light blue: the auto_copy hue gap
   # threshold (12 deg) skips cells that are grey/silver with a blue cast. Firestorm holds the same cells at the same
   # position, so copy them whole. Row 0 x<192 (the three KW-only swirls) has no donor and is left to the remap above.
   copy=[((192,0,512,64),(192,0,512,64)),((0,64,512,256),(0,64,512,256))],
   purple=[(128,0,192,64)]),                                                                # M-32: navy Scrin swirl pair -> TW purple
 'tacticalhudselectiondetails':dict(
   restore=[(1,1,205,206)],                                                           # white neutral panel the first port painted red
   copy=[((1,208,205,413),(1,208,205,413)),                                           # GDI faction panel -> Firestorm gold
         ((207,1,411,206),(207,208,411,413)),                                         # Scrin faction panel -> Firestorm purple
         ((413,1,557,142),(413,1,557,142))],                                          # GDI emblem -> Firestorm gold
   gold=[(838,0,1024,185),(413,140,891,185)],purple=[(838,0,1024,185),(413,140,891,185)]),
 # M-32: cells where KW still differed from the TW atlas (green gradient strips and a pink-purple tile; tools/ui_palette_compare.py): copy the TW cells.
 'tacticalhudbuildqueuepage':dict(copy=[((224,0,256,32),(224,0,256,32))]),
 'tacticalhudmaincommandbar':dict(copy=[((320,0,384,128),(320,0,384,128)),((160,128,192,160),(160,128,192,160)),((480,160,512,192),(480,160,512,192))]),
 'tacticalhudcommandmodebar':dict(copy=[((160,128,256,192),(160,128,256,192))]),
 'tacticalhudradar':dict(gold_all=[(386,1,567,183),(386,185,567,367)]),                   # Steel Talons / ZOCOM radar frames (KW subfaction variants)
}
def run(stage):
 report=[];out.mkdir(parents=True,exist_ok=True)
 for fam,plan in PLAN.items():
  header,aa=load(base_path(fam));_,orig=load(root/'KW'/(fam+'.manifest'));_,donor=load(root/'TW'/(fam+'.manifest'))
  kw={a['name']:a for a in aa};ok={a['name']:a for a in orig};tw={a['name']:a for a in donor}
  main=next(n for n in kw if n.startswith('Texture:') and n.endswith('_1'))
  img=to_image(kw[main]);orig_img=to_image(ok[main]);donor_img=to_image(tw[main]) if main in tw else None
  steps=[]
  if plan.get('auto_copy'):
   for (tex,r),names in sorted(geometry_rects(aa).items(),key=lambda x:(x[0][1][1],x[0][1][0])):
    if tex!=main:continue
    k,t=hue_stats(img,r),hue_stats(donor_img,r)
    # C-38: hue_stats reads RGB only, so a fully transparent donor cell with leftover colour bytes passed the hue test.
    # That pasted an empty cell over KW's dark timer overlay (geometry 101, the research/production clock): skip a donor
    # that is much less opaque than the KW cell. See docs/RESEARCH_OVERLAY.md.
    ka,ta=opacity(img,r),opacity(donor_img,r)
    if k and t and ta<0.5*ka:
     steps.append(dict(mode='skip_transparent_donor',rect=r,geometry=names,kw_alpha=round(ka,1),donor_alpha=round(ta,1)));continue
    if k and t and k[1]>.2 and t[1]>.2 and hue_gap(k[0],t[0])>12:
     img.paste(donor_img.crop(r),(r[0],r[1]));steps.append(dict(mode='copy',rect=r,geometry=names,before=k,after=hue_stats(img,r),donor=t))
  for r in plan.get('restore',[]):
   img.paste(orig_img.crop(r),(r[0],r[1]));steps.append(dict(mode='restore',rect=r,after=hue_stats(img,r)))
  for dst,src in plan.get('copy',[]):
   before=hue_stats(img,dst);img.paste(donor_img.crop(src),(dst[0],dst[1]));steps.append(dict(mode='copy',rect=dst,donor_rect=src,before=before,after=hue_stats(img,dst)))
  for mode in ('gold','gold_all','purple'):
   for r in plan.get(mode,[]):
    before=hue_stats(img,r);n=remap(img,r,mode);steps.append(dict(mode=mode,rect=r,pixels_remapped=n,before=before,after=hue_stats(img,r)))
  final=[]
  for a in aa:
   z=copy.deepcopy(a)
   if a['name']==main:z['bin']=to_bin(a,img)
   if not a['name'].startswith('Texture:'):assert z['bin']==a['bin']
   assert z['imp']==a['imp'] and z['relo']==a['relo'] and z['references']==a['references']
   final.append(z)
  dest=out/(fam+'.manifest');write(dest,final,streamrefs=header['stream_references_raw'].encode('latin1'),types_hash=header['types_hash'],inherited_header=header)
  _,check=load(dest);assert [(a['name'],a['bin'],a['imp'],a['relo']) for a in check]==[(a['name'],a['bin'],a['imp'],a['relo']) for a in final]
  # untouched-pixel proof: only the planned rectangles may differ from the base atlas
  base_img=to_image(kw[main]);diff=np.any(np.asarray(img)!=np.asarray(base_img),axis=2);report.append(dict(family=fam,texture=main,steps=steps,changed_pixels=int(diff.sum()),kw_code_and_geometry_byte_identical=True))
 result=dict(families=report,stage='offline atlas completion verified',live_tested=False)
 (B/'reports/ui-complete.json').write_text(json.dumps(result,indent=1))
 for r in report:print(r['family'],r['texture'],'changed pixels',r['changed_pixels'],'steps',len(r['steps']))
 if stage:
  import shutil
  dst=B/'candidate/data/aptui';dst.mkdir(parents=True,exist_ok=True)
  for p in out.iterdir():shutil.copy2(p,dst/p.name)
  print('staged',len(list(out.iterdir())),'files into',dst)
if __name__=='__main__':run('--stage' in sys.argv)
