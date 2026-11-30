"""Derive the strategic roster from actual finalized Firestorm production queues."""
from pathlib import Path
import sys,json,xml.etree.ElementTree as E,collections
sys.dont_write_bytecode=True;F=Path(__file__).resolve().parents[1];B=F/'_Build';ix=json.loads((B/'inputs/tw-golden-index.json').read_text());sets=json.loads((B/'inputs/tw-commandsets.json').read_text());cache={}
def asset(k):
 if k not in ix:
  candidate=B/'recovered-native'/(k.replace(':','/')+'.xml')
  if candidate.exists():ix[k]={'file':str(candidate.relative_to(B))}
  else:return None
 if k not in cache:cache[k]=next(e for e in E.parse(B/ix[k]['file']).getroot() if e.get('id')==k.split(':',1)[1] and e.tag.split('}')[-1]==k.split(':',1)[0])
 return cache[k]
queues={'GDI':['GDIBarracksCommandSet','GDIWarFactoryCommandSet','GDIAirTowerCommandSet','GDIDropshipBayCommandSet'],'NOD':['NODHandOfNODCommandSet','NODWarmechFacilityCommandSet','NODDropZoneCommandSet','NODDropshipBayCommandSet'],'Alien':['AlienPortalCommandSet','AlienGatewayCommandSet','AlienWarpBeaconCommandSet','AlienWarpChasmCommandSet','AlienDropshipBayCommandSet']}
rows=[];missing=[]
for faction,qs in queues.items():
 known={}
 for q in qs:
  assert q in sets,q
  for cid in sets[q]:
   cmd=asset('LogicCommand:'+cid)
   if cmd is None:continue # stock commands that are not production remain stock
   if cmd.get('Type')!='UNIT_BUILD':continue
   node=cmd.find('{*}Object');assert node is not None and node.text,cid
   ident=node.text.strip()
   if ident in known:known[ident]['production_queues'].append(q);continue
   unit=asset('GameObject:'+ident)
   if unit is None:missing.append({'faction':faction,'unit':ident,'queue':q});continue
   kind=set(unit.get('KindOf','').split());category='Infantry' if 'INFANTRY' in kind else 'Aircraft' if 'AIRCRAFT' in kind else 'Vehicles'
   deps=unit.find('{*}GameDependency');display=unit.find('{*}DisplayName')
   r={'faction':faction,'unit':ident,'category':category,'production_queues':[q],'build_cost':unit.get('BuildCost'),'build_limit':unit.get('BuildLimit'),'display_name':display.text if display is not None else None,'description':unit.get('Description'),'type_description':unit.get('TypeDescription'),'icon':unit.get('ButtonImage'),'prerequisites':E.tostring(deps,encoding='unicode') if deps is not None else None,'source':ix['GameObject:'+ident]['file']}
   known[ident]=r;rows.append(r)
 stockfile=B/'stock-mode-assets/StrikeForceBuildTemplate'/('Scrin_SFBuildTemplate.xml' if faction=='Alien' else faction+'_SFBuildTemplate.xml')
 stock={c.get('Object'):{'category':group.tag.split('}')[-1],**c.attrib} for a in E.parse(stockfile).getroot() for group in a for c in group if c.get('Object')}
 for r in known.values():
  r['stock_strategic_entry']=stock.get(r['unit']);r['needs_new_strategic_entry']=r['unit'] not in stock
  if r['unit'] in stock:r['category']=stock[r['unit']]['category']
 removed=[k for k in stock if k not in known]
 print(faction,'Firestorm recruitment units',len(known),'stock entries requiring replacement/removal',removed,flush=True)
report={'source':'Finalized TW revision 6 normal faction production queues, including faction Dropship Bays','units':rows,'missing_sources':missing,'counts':dict(collections.Counter(r['faction'] for r in rows)),'new_entries':sum(r['needs_new_strategic_entry'] for r in rows),'applied':False,'pending':'Generate KW strategic templates, assign tiers/population using stock rules and Firestorm dependencies, preserve campaign-only object aliases.'}
(B/'reports/strategic-roster-inventory.json').write_text(json.dumps(report,indent=2));print('New strategic entries needed',report['new_entries'],'missing unit source',len(missing))
