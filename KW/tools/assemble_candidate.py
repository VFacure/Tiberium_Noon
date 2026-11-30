"""Audit and merge true KW payloads; never ship compile-only placeholder metadata."""
from pathlib import Path
import sys,json,struct,collections,copy,xml.etree.ElementTree as E
sys.dont_write_bytecode=True;F=Path(__file__).resolve().parents[1];B=F/'_Build'
from manifest import read_manifest
from stream_io import load,write,key
build=sys.argv[1] if len(sys.argv)>1 else 'compile-full-004'
assert json.loads((B/build/'exit-code.json').read_text())['exit_code']==0
ch,compiled=load(B/build/'Static_mod.manifest');ph,portable=load(B/'portable-media/portable.manifest')
if (B/'stock-portable/stock.manifest').exists():
 _,extra=load(B/'stock-portable/stock.manifest');portable+=extra
local={key(a):a for a in portable if a['bin']};local.update({key(a):a for a in compiled if a['bin']})
accepted=[]
if (B/'accepted-portable/accepted.manifest').exists():
 _,accepted=load(B/'accepted-portable/accepted.manifest')
 assert all(a['name'].startswith('W3DHierarchy:FSC_') and a['type_hash']==local[key(a)]['type_hash'] and not a['references'] for a in accepted)
 local.update({key(a):a for a in accepted})
mode_build=None;mode_assets=[]
if '--modes' in sys.argv:
 mode_build=sys.argv[sys.argv.index('--modes')+1];assert json.loads((B/mode_build/'exit-code.json').read_text())['exit_code']==0
 _,mode_rows=load(B/mode_build/'ModeDefinitions_mod.manifest');mode_assets=[a for a in mode_rows if a['bin']]
 expected=set()
 for file in json.loads((B/mode_build/'exit-code.json').read_text())['files']:
  expected.update(e.tag.split('}')[-1]+':'+e.get('id') for e in E.parse(B/'source'/file).getroot() if e.get('id'))
 assert {a['name'] for a in mode_assets}==expected,('Mode payloads differ from authored inputs',expected-{a['name'] for a in mode_assets},{a['name'] for a in mode_assets}-expected)
 local.update({key(a):a for a in mode_assets})
stock={};scratch={'max_binary':0,'max_relo':0,'max_imp':0}
for p in sorted((B/'reference/KW').glob('*.manifest')):
 if not any(s in p.name.lower() for s in ['__data_static_common','__data_static_l_common','__data_global_common','__data_global_english']):continue
 sh,sa=read_manifest(p)
 for field in scratch:scratch[field]=max(scratch[field],sh[field])
 for a in sa:
  k=key(a)
  if a['binary_bytes'] or k not in stock:stock[k]=a
missing=[];invalid=[];edges=0
for k,a in local.items():
 for t,i in a['references']:
  ref=f'{t:08x}:{i:08x}';edges+=1
  if ref not in local and ref not in stock:missing.append({'asset':a['name'],'reference':ref})
 for field in ['imp','relo']:
  data=a[field]
  if not data:continue
  if len(data)%4 or struct.unpack_from('<I',data,len(data)-4)[0]!=0xffffffff:invalid.append({'asset':a['name'],'field':field,'error':'invalid offset-table sentinel'});continue
  for at in struct.unpack('<'+'I'*(len(data)//4-1),data[:-4]):
   if at+4>len(a['bin']):invalid.append({'asset':a['name'],'field':field,'offset':at,'error':'offset outside binary'});continue
   value=struct.unpack_from('<I',a['bin'],at)[0]
   if field=='imp' and value>=len(a['references']):invalid.append({'asset':a['name'],'field':field,'offset':at,'value':value,'error':'reference index outside array'})
   if field=='relo' and value>len(a['bin']):invalid.append({'asset':a['name'],'field':field,'offset':at,'value':value,'error':'relocation target outside binary'})
states={};ordered=[];cycles=[];stack=[]
def visit(k):
 if states.get(k)==2:return
 if states.get(k)==1:
  cycles.append([local[x]['name'] for x in stack[stack.index(k):]]+[local[k]['name']]);return
 states[k]=1;stack.append(k);a=local[k]
 for t,i in a['references']:
  ref=f'{t:08x}:{i:08x}'
  if ref in local:visit(ref)
 stack.pop();states[k]=2;ordered.append(a)
for k in local:visit(k)
names={key(a):a['name'] for a in compiled+portable+mode_assets}
for r in missing:r['reference_name']=names.get(r['reference'],'unresolved type/instance ID')
report={'build':build,'compiled_payload_assets':sum(bool(a['bin']) for a in compiled),'portable_payload_assets':len(portable),'total_payload_assets':len(local),'strong_references':edges,'missing_strong_references':missing,'invalid_pointers':invalid,'cycles':cycles,'runtime_stock_asset_keys':len(stock),'stock_loader_scratch_requirements':scratch,'compile_catalogue_is_not_runtime':True,'ready_for_packaging':False}
report['mode_build']=mode_build;report['mode_asset_overrides']=[a['name'] for a in mode_assets]
report['accepted_hierarchies_preserved']=len(accepted)
(B/'reports/runtime-assembly-audit.json').write_text(json.dumps(report,indent=2))
print('Local payloads',len(local),'edges',edges,'missing',len(missing),'invalid',len(invalid),'cycles',len(cycles),flush=True)
print(json.dumps(missing[:25],indent=2));print(json.dumps(invalid[:6],indent=2))
if '--write' in sys.argv:
 assert not missing and not invalid and not cycles,'Runtime closure validation failed'
 # A runtime patch must inherit actual stock payloads, not merely know their
 # IDs. Otherwise a container can resolve a stock mesh to null despite passing
 # the identity audit. Follow the proven KW/Resonance stock patch chain.
 _,base_rows=read_manifest(B/'inputs/kw-runtime/1.2/patch2/data/static_common_2.manifest')
 aliases=[dict(a,bin=b'',imp=b'',relo=b'') for a in base_rows if key(a) not in local]
 runtime={key(a):a for a in aliases+ordered};runtime_order=[];runtime_states={};runtime_stack=[];runtime_cycles=[]
 def runtime_visit(k):
  if runtime_states.get(k)==2:return
  if runtime_states.get(k)==1:
   runtime_cycles.append([runtime[x]['name'] for x in runtime_stack[runtime_stack.index(k):]]+[runtime[k]['name']]);return
  runtime_states[k]=1;runtime_stack.append(k)
  for t,i in runtime[k]['references']:
   r=f'{t:08x}:{i:08x}'
   if r in runtime:runtime_visit(r)
  runtime_stack.pop();runtime_states[k]=2;runtime_order.append(runtime[k])
 for k in runtime:runtime_visit(k)
 report['runtime_alias_dependency_cycles']=runtime_cycles
 assert not runtime_cycles,('Inherited runtime dependency cycle',runtime_cycles[:3])
 target=B/'candidate/data/static_mod.manifest';refs=b'\x02static_common_2.manifest\0\x01global.manifest\0\x01static.manifest\0'
 write(target,runtime_order,streamrefs=refs,types_hash=313780067,inherited_header=scratch)
 report['stock_inherited_aliases']=len(aliases);report['runtime_manifest_assets']=len(aliases)+len(ordered);report['explicit_stock_patch_stream']='static_common_2.manifest'
 report['assembled_stream']=str(target.relative_to(B));report['ready_for_packaging']=False
 (B/'reports/runtime-assembly-audit.json').write_text(json.dumps(report,indent=2));print('Assembled candidate stream; media, UI, source parity and game modes still require validation')
