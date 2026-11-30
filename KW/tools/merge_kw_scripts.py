"""Keep KW-specific callbacks and add the finalized Firestorm Lua/event behavior."""
from pathlib import Path
import sys,re,json,copy,xml.etree.ElementTree as E
sys.dont_write_bytecode=True;F=Path(__file__).resolve().parents[1];B=F/'_Build';sys.path.insert(0,str(B/'tools/python_deps'))
from luaparser import ast
kw=B/'inputs/kw-sidecars/data/scripts';fs=B/'source/data/scripts'
def decode(p):
 raw=p.read_bytes()
 try:return raw.decode('utf-8-sig')
 except UnicodeDecodeError:return raw.decode('cp1252')
kws=decode(kw/'scripts.lua');fss=decode(fs/'scripts.lua');pattern=r'(?m)^function\s+([A-Za-z_][A-Za-z0-9_]*)\s*\('
kfn=set(re.findall(pattern,kws));ffn=set(re.findall(pattern,fss));overlap=kfn&ffn;aliases={name:'FR_KW_Original_'+name for name in sorted(overlap)}
lua='-- Native KW callbacks.\n'+kws+'\n-- Preserve KW-specific event bindings before tactical overrides.\n'+'\n'.join(alias+' = '+name for name,alias in aliases.items())+'\n\n-- Finalized Firestorm tactical callbacks.\n'+fss+'\n'
ast.parse(kws);ast.parse(fss);ast.parse(lua)
kr=E.parse(kw/'scriptevents.xml').getroot();fr=E.parse(fs/'scriptevents.xml').getroot();N=kr.tag.split('}')[0][1:];E.register_namespace('',N)
native_list_names={e.get('Name') for e in kr if e.tag.endswith('EventList')}
native_external_parents={(e.get('Name'),e.get('Inherit')) for e in kr if e.tag.endswith('EventList') and e.get('Inherit') and e.get('Inherit') not in native_list_names}
def tag(n):return n.tag.split('}')[-1]
events=next(e for e in kr if tag(e)=='Events');fevents=next(e for e in fr if tag(e)=='Events');emap={e.get('Name'):e for e in events}
for e in fevents:
 old=emap.get(e.get('Name'))
 if old is not None:events.remove(old)
 clone=copy.deepcopy(e);events.append(clone);emap[e.get('Name')]=clone
lists={e.get('Name'):e for e in kr if tag(e)=='EventList'};rewired=[];incoming_bindings=set();overrides=[]
for incoming in [e for e in fr if tag(e)=='EventList']:
 name=incoming.get('Name');existing=lists.get(name)
 if existing is None:
  existing=E.Element(incoming.tag,dict(incoming.attrib));kr.append(existing);lists[name]=existing
 else:existing.attrib.update(incoming.attrib)
 for h in incoming:
  same=[e for e in existing if e.get('EventName')==h.get('EventName')]
  for old in same:existing.remove(old)
  existing.append(copy.deepcopy(h));incoming_bindings.add((name,h.get('EventName')))
  if same:overrides.append({'event_list':name,'event':h.get('EventName'),'firestorm_function':h.get('ScriptFunctionName')})
for name,eventlist in lists.items():
 for handler in eventlist:
  fn=handler.get('ScriptFunctionName')
  if (name,handler.get('EventName')) not in incoming_bindings and fn in aliases:
   handler.set('ScriptFunctionName',aliases[fn]);rewired.append({'event_list':name,'event':handler.get('EventName'),'native_function':fn,'preserved_function':aliases[fn]})
known=kfn|ffn|set(aliases.values());native_external={h.get('ScriptFunctionName') for e in E.parse(kw/'scriptevents.xml').getroot() if tag(e)=='EventList' for h in e}-kfn
missing=[{'event_list':name,'function':h.get('ScriptFunctionName')} for name,e in lists.items() for h in e if h.get('ScriptFunctionName') not in known|native_external]
assert not missing,missing
assert len({e.get('Name') for e in events})==len(events),'Duplicate event definitions'
assert len({e.get('Name') for e in kr if tag(e)=='EventList'})==len(lists)
for name,e in lists.items():
 if e.get('Inherit'):assert e.get('Inherit') in lists or (name,e.get('Inherit')) in native_external_parents,(name,'new missing inherited event list',e.get('Inherit'))
out=B/'candidate/data/scripts';out.mkdir(parents=True,exist_ok=True);(out/'scripts.lua').write_bytes(lua.encode('utf-8'));E.indent(kr,space='  ')
# The game's lightweight XML reader is stricter than ElementTree. Retain the
# native double-quoted declaration, rather than Python's single-quoted form.
(out/'scriptevents.xml').write_bytes(b'<?xml version="1.0"?>\r\n'+E.tostring(kr,encoding='utf-8',xml_declaration=False))
report={'native_functions':len(kfn),'firestorm_functions':len(ffn),'firestorm_function_overrides':sorted(overlap),'kw_only_bindings_preserved_via_aliases':rewired,'tactical_event_overrides':overrides,'event_lists':len(lists),'events':len(events),'undefined_added_functions':missing,'native_external_functions':sorted(native_external),'preexisting_native_external_event_parents':sorted(native_external_parents),'lua_syntax_checked':'luaparser 4.2.0; native, Firestorm and merged files parsed','scripts_executed_in_game':False}
(B/'reports/kw-script-merge-validation.json').write_text(json.dumps(report,indent=2));print('Merged KW/Firestorm scripts:',len(kfn),'native functions,',len(ffn),'Firestorm functions,',len(lists),'event lists;',len(rewired),'KW-only bindings preserved')
