"""Verify the precise serialized null-reference repair, not just XML syntax."""
from pathlib import Path
import json,struct,sys,xml.etree.ElementTree as E,copy
from stream_io import load_selected
F=Path(__file__).resolve().parents[1];B=F/'_Build'
build=sys.argv[1];plan=json.loads((F/'reports/empty-levelup-ocl-fix.json').read_text())
def sem(e):return (e.tag,tuple(sorted(e.attrib.items())),(e.text or '').strip(),tuple(sem(c) for c in e))
names=set()
for path in plan['changed_existing_files']:
 p=Path(path);r=E.parse(p).getroot();original=B/'inputs/tw-golden'/p.name.removeprefix('nullocl_')
 before=E.parse(original).getroot();expected=copy.deepcopy(before)
 for e in expected:
  if e.get('LevelUpOCL')=='':del e.attrib['LevelUpOCL']
 assert sem(r)==sem(expected),('Unintended source change',p)
 names.update(e.tag.split('}')[-1]+':'+e.get('id') for e in r if e.get('id'))
def assets(label):
 _,aa=load_selected(B/label/'Static_mod.manifest',lambda a:a['name'] in names)
 return {a['name']:a for a in aa if a['bin']}
old=assets('compile-ai-025-core');new=assets(build);assert set(old)==set(new)==names
def offsets(blob):
 assert len(blob)%4==0 and blob[-4:]==b'\xff'*4
 return list(struct.unpack('<'+'I'*(len(blob)//4-1),blob[:-4]))
def table(values):return struct.pack('<'+'I'*(len(values)+1),*values,0xffffffff)
for name,a in old.items():
 z=new[name];raw=bytearray(a['bin']);at=struct.unpack_from('<I',raw,24)[0]
 assert at and raw[at:at+4]==bytes(4),(name,'not an empty serialized OCL reference')
 assert struct.unpack_from('<I',z['bin'],24)[0]==0,(name,'OCL pointer is not null')
 relo=offsets(a['relo']);imp=offsets(a['imp']);assert 24 in relo and at not in imp
 struct.pack_into('<I',raw,24,0)
 for loc in relo:
  if loc==24:continue
  value=struct.unpack_from('<I',raw,loc)[0]
  assert not at<=value<at+4,(name,'Another relocation targets removed block')
  if value>=at+4:struct.pack_into('<I',raw,loc,value-4)
 del raw[at:at+4]
 shift=lambda x:x-4 if x>=at+4 else x
 assert bytes(raw)==z['bin'],(name,'Unexpected BIN difference')
 assert table([shift(x) for x in relo if x!=24])==z['relo'],(name,'Unexpected relocation difference')
 assert table([shift(x) for x in imp])==z['imp'],(name,'Unexpected import difference')
 assert a['references']==z['references'] and a['type_hash']==z['type_hash'],name
report={'passed':True,'build':build,'templates_verified':len(names),'precise_change':'Remove one allocated four-byte empty OCL reference; null its root pointer; adjust offsets only','source_values_otherwise_identical':True,'strong_references_identical':True,'live_verified':False}
(F/'reports/empty-levelup-ocl-binary-validation.json').write_text(json.dumps(report,indent=2))
print('Exact null OCL transformation verified:',len(names),'experience templates')
