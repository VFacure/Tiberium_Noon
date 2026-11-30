"""C-27: prove that every byte colour recovered from Firestorm compiles to the same bytes TW stores.

The recovered XML values are TW's stored bytes read in order (see fix_recovered_byte_colours.py), so for each
byte-colour element of the affected assets the compiled KW payload must contain exactly those bytes (B,G,R,A order),
and, for the three command-button tints, must NOT contain the swapped (blue) bytes that compile-ai-068 shipped.

Usage:  validate_byte_colours.py                    (the staged candidate stream, _Build/candidate/data/static_mod)
        validate_byte_colours.py <kw.big> [--tw <Firestorm_1.12.big> ...]   (a packaged BIG; optional TW cross-check)
Report: _Build/reports/byte-colours-c27.json
"""
from pathlib import Path
import json,re,sys,tempfile
sys.dont_write_bytecode=True
from manifest import read_manifest
from archive_utils import catalog
from fix_recovered_byte_colours import BYTE_ELEMENTS,EL,RN,B
def expected():
 out={}
 for folder,names in BYTE_ELEMENTS.items():
  for p in sorted((RN/folder).glob('*.xml')):
   t=p.read_text(encoding='utf-8');ident=re.search(r'<(\w+)\s+[^>]*?id="([^"]+)"',t,re.S);name=ident.group(1)+':'+ident.group(2)
   for m in EL.finditer(t):
    if m.group(1) not in names:continue
    at=dict(re.findall(r'(\w+)="([^"]*)"',m.group(2)))
    if not all(re.fullmatch(r'\d+',at.get(k,'x')) for k in 'RGB'):continue
    r,g,b=(int(at[k]) for k in 'RGB')
    if r==b:continue                              # symmetric: the swap cannot change it
    out.setdefault(name,[]).append(dict(element=m.group(1),stored=bytes([r,g,b]).hex(),swapped=bytes([b,g,r]).hex(),file=f'{folder}/{p.name}'))
 return out
def payloads_from_stream(manifest,binary,want):
 h,aa=read_manifest(manifest);raw=Path(binary).read_bytes();return {a['name']:raw[a['binary_offset']:a['binary_offset']+a['binary_bytes']] for a in aa if a['name'] in want and a['binary_bytes']}
def payloads_from_big(big,want):
 cat={e['name']:e for e in catalog(Path(big))};res={}
 with open(big,'rb') as f:
  for n,e in cat.items():
   if not n.endswith('.manifest') or n[:-9]+'.bin' not in cat:continue
   f.seek(e['offset']);tmp=Path(tempfile.gettempdir())/'fr_c27_check.manifest';tmp.write_bytes(f.read(e['size']))
   try:h,aa=read_manifest(tmp)
   except Exception:continue
   for a in aa:
    if a['name'] in want and a['binary_bytes']:
     f.seek(cat[n[:-9]+'.bin']['offset']+a['binary_offset']);res[a['name']]=f.read(a['binary_bytes'])
 return res
def main():
 exp=expected();want=set(exp);args=[a for a in sys.argv[1:]]
 tw=[];
 while '--tw' in args:i=args.index('--tw');tw.append(args[i+1]);del args[i:i+2]
 if args:kw=payloads_from_big(args[0],want);target=args[0]
 else:
  d=B/'candidate/data';kw=payloads_from_stream(d/'static_mod.manifest',d/'static_mod.bin',want);target=str(d/'static_mod')
 twp={}
 for t in tw:twp.update(payloads_from_big(t,want))
 checks=[];fails=[]
 for name,cols in sorted(exp.items()):
  pay=kw.get(name)
  if pay is None:fails.append(f'{name}: not in the KW stream');continue
  for c in cols:
   ok=bytes.fromhex(c['stored']) in pay;row=dict(asset=name,**c,kw_has_tw_bytes=ok)
   if name.startswith('InGameUISettings:') and c['element']=='ImageTintColor':
    row['kw_free_of_swapped_bytes']=bytes.fromhex(c['swapped']) not in pay;ok=ok and row['kw_free_of_swapped_bytes']
   if twp:row['tw_has_same_bytes']=bytes.fromhex(c['stored']) in twp.get(name,b'');ok=ok and row['tw_has_same_bytes']
   checks.append(row)
   if not ok:fails.append(f"{name} {c['element']} {c['stored']}")
 rep=dict(target=target,tw=tw,assets=len(exp),colours=len(checks),passed=len(checks)-len([f for f in fails if 'not in' not in f]),failures=fails,checks=checks)
 (B/'reports/byte-colours-c27.json').write_text(json.dumps(rep,indent=1))
 print(f"byte colours: {len(checks)} checked in {len(exp)} assets, {len(fails)} failures");[print('  FAIL',f) for f in fails]
 sys.exit(1 if fails else 0)
if __name__=='__main__':main()
