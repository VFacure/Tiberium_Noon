"""C-27: undo the red/blue swap in byte colours recovered from Firestorm's compiled TW assets.

Cause (docs/FR_ICON_COLOURS.md): the native recovery that produced `_Build/recovered-native` read SAGE byte colours
(stored B,G,R,A, the D3DCOLOR order) as R,G,B,A. Firestorm's GDI command-button tint is stored `0d be e6 ff`, which the
TW engine reads as R230 G190 B13 (gold); the recovery wrote R13 G190 B230, and the KW compiler (which stores B,G,R,A
like TW) turned that into blue. Every asymmetric byte colour in the recovered files was swapped the same way:
InGameUISettings_FS (button tints for GDI/Nod/Scrin, subtitle text), the eight MultiplayerColor entries (Red was blue),
RadiusCursorLibrary_FS and 16 FXList colours.

What this tool does (idempotent; the recovered files are never edited, they are the evidence):
  * writes R<->B corrected copies of the affected recovered files to `_Build/source/kw-converted/bytecolour/` and
    registers them in `_Build/reports/source-conversion-map.json` (compile_core.py builds Static.xml from that map, so the
    corrected copy is compiled in place of the recovered file);
  * applies the same correction to `_Build/source/kw-converted/native_InGameUISettings_FS.xml` (the earlier converted
    copy), byte-colour elements only. Float colours (AttackMoveMarkerColor, MoveMarkerColor, captions, messages,
    the power-meter colours) are left alone.
Report: `_Build/reports/byte-colour-fix-c27.json`. Proof against TW bytes: `tools/validate_byte_colours.py`.
"""
from pathlib import Path
import json,re,sys
F=Path(__file__).resolve().parents[1];B=F/'_Build';RN=B/'recovered-native';SRC=B/'source'
OUT=SRC/'kw-converted/bytecolour';STATIC=SRC/'Static.xml';IGS=SRC/'kw-converted/native_InGameUISettings_FS.xml'
# Byte-colour element names per recovered asset folder (measured against the TW binaries, see the validator).
BYTE_ELEMENTS={
 'FXList':{'Color'},
 'MultiplayerColor':{'RGBColor','RGBColorT','RGBNightColor','LivingWorldColor','LivingWorldBannerColor'},
 'RadiusCursorLibrary':{'Color'},
 'InGameUISettings':{'ImageTintColor','TextColor','PanelColor'},
}
EL=re.compile(r'<(\w+)(\s+(?:\w+="[^"]*"\s*)+)(/?>)')
def swap(text,names):
 n=0
 def one(m):
  nonlocal n
  if m.group(1) not in names:return m.group(0)
  at=m.group(2);r=re.search(r'\bR="([^"]*)"',at);b=re.search(r'\bB="([^"]*)"',at)
  if not (r and b) or not all(re.fullmatch(r'\d+',x) for x in (r.group(1),b.group(1))):return m.group(0)
  if r.group(1)==b.group(1):return m.group(0)
  at=re.sub(r'\bR="[^"]*"','R="\0B\0"',at);at=re.sub(r'\bB="[^"]*"','B="'+r.group(1)+'"',at);at=at.replace('R="\0B\0"','R="'+b.group(1)+'"')
  n+=1;return '<'+m.group(1)+at+m.group(3)
 return EL.sub(one,text),n
def affected():
 for folder,names in BYTE_ELEMENTS.items():
  if folder=='InGameUISettings':continue
  for p in sorted((RN/folder).glob('*.xml')):
   t=p.read_text(encoding='utf-8');new,n=swap(t,names)
   if n:yield p,folder,new,n
def run(write):
 cmap_path=B/'reports/source-conversion-map.json';cmap=json.loads(cmap_path.read_text());report=[]
 for p,folder,new,n in affected():
  new_rel=f'kw-converted/bytecolour/{folder}_{p.name}';key=str(p.relative_to(B))
  assert cmap.get(key) in (None,str((SRC/new_rel).relative_to(B))),(key,cmap.get(key))
  cmap[key]=str((SRC/new_rel).relative_to(B));report.append(dict(recovered=key,output='source/'+new_rel,colours_swapped=n))
  if write:OUT.mkdir(parents=True,exist_ok=True);(SRC/new_rel).write_bytes(new.encode('utf-8'))
 # The converted InGameUISettings copy: derive the correct values from the recovered file, so reruns stay correct.
 rec,_=swap((RN/'InGameUISettings/InGameUISettings_FS.xml').read_text(encoding='utf-8'),BYTE_ELEMENTS['InGameUISettings'])
 want={}
 for m in EL.finditer(rec):
  if m.group(1) in BYTE_ELEMENTS['InGameUISettings']:want.setdefault(m.group(1),[]).append(dict(re.findall(r'(\w+)="([^"]*)"',m.group(2))))
 conv=IGS.read_text(encoding='utf-8');seen={k:0 for k in want};changed=0
 def fix(m):
  nonlocal changed
  name=m.group(1)
  if name not in want:return m.group(0)
  target=want[name][seen[name]];seen[name]+=1;at=m.group(2)
  for k in ('R','G','B','A'):
   if k in target:
    new=re.sub(rf'\b{k}="[^"]*"',f'{k}="{target[k]}"',at)
    if new!=at:changed+=1
    at=new
  return '<'+name+at+m.group(3)
 conv2=EL.sub(fix,conv);assert all(seen[k]==len(v) for k,v in want.items()),(seen,want)
 report.append(dict(recovered='recovered-native/InGameUISettings/InGameUISettings_FS.xml',output=str(IGS.relative_to(B)),attributes_changed=changed,values={k:v for k,v in want.items()}))
 if write:
  cmap_path.write_text(json.dumps(cmap,indent=2));IGS.write_bytes(conv2.encode('utf-8'))
  (B/'reports/byte-colour-fix-c27.json').write_text(json.dumps(dict(cause='recovered byte colours had R and B swapped',files=report),indent=1))
 for r in report:print(r['output'],r.get('colours_swapped',r.get('attributes_changed')))
 print('files',len(report),'written' if write else 'dry run')
if __name__=='__main__':run('--write' in sys.argv)
