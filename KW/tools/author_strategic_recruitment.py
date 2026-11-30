"""Generate main-faction strategic recruitment from finalized Firestorm queues."""
from pathlib import Path
import sys,json,copy,math,xml.etree.ElementTree as E
sys.dont_write_bytecode=True;F=Path(__file__).resolve().parents[1];B=F/'_Build';N='uri:ea.com:eala:asset';E.register_namespace('',N);t=lambda x:'{'+N+'}'+x
inventory=json.loads((B/'reports/strategic-roster-inventory.json').read_text());assert not inventory['missing_sources']
root=E.Element(t('AssetDeclaration'));rows=[]
for faction,filename in [('GDI','GDI_SFBuildTemplate.xml'),('NOD','NOD_SFBuildTemplate.xml'),('Alien','Scrin_SFBuildTemplate.xml')]:
 original=E.parse(B/'stock-mode-assets/StrikeForceBuildTemplate'/filename).getroot()[0];node=copy.deepcopy(original);root.append(node)
 for e in list(node):
  if e.tag.split('}')[-1] in ['Support','Infantry','Vehicles','Aircraft']:node.remove(e)
 sections={group:E.SubElement(node,t(group)) for group in ['Support','Infantry','Vehicles','Aircraft']}
 seen=set()
 for r in [r for r in inventory['units'] if r['faction']==faction]:
  assert r['unit'] not in seen;seen.add(r['unit']);old=r['stock_strategic_entry'];cost=float(r['build_cost']);unit=next(e for e in E.parse(B/r['source']).getroot() if e.get('id')==r['unit']);kind=set(unit.get('KindOf','').split())
  category=r['category'];category='Support' if 'HARVESTER' in kind or r['unit'].endswith('MCV') else category
  # Reuse native strategic tiers and population for unchanged identities. New
  # entries use the same three-tier structure, scaled by their Firestorm cost;
  # their tactical prerequisites remain the exact Firestorm prerequisites.
  tier=int(old['Tier']) if old else 1 if cost<1800 else 2 if cost<3500 else 3
  population=int(old['PopCount']) if old else 1 if category=='Infantry' else 2 if tier==1 else 3 if tier==2 else 4
  max_type=int(unit.get('MaxSimultaneousOfType','0'));maximum=min(int(old['Maximum']) if old else 50,max_type) if max_type>0 else int(old['Maximum']) if old else 50
  # Native recruitment prices are approximately 35% of tactical construction
  # prices. Keep that strategic scaling while adopting Firestorm's prices.
  price=max(5,math.ceil(cost*.35/5)*5)
  entry=E.SubElement(sections[category],t('StrikeForceElementTemplate'),Object=r['unit'],Cost=str(price),Tier=str(tier),Maximum=str(maximum),PopCount=str(population),DisplayName=r['display_name'] or '',Description=r['description'] or '',TypeDescription=r['type_description'] or '',ButtonImage=r['icon'] or '')
  rows.append({'faction':faction,'unit':r['unit'],'category':category,'tier':tier,'population':population,'maximum':maximum,'strategic_cost':price,'tactical_cost':cost,'native_strategic_metadata_reused':old is not None,'source_production_queues':r['production_queues']})
 assert len(seen)==inventory['counts'][faction]
E.indent(root,space='  ');out=B/'source/kw-generated/StrategicRecruitment.xml';out.write_bytes(E.tostring(root,encoding='utf-8',xml_declaration=True))
report={'file':str(out.relative_to(B)),'entries':rows,'counts':inventory['counts'],'three_main_factions_only':True,'stock_strategic_cost_tiers_and_map_representations_preserved':True,'stock_strategic_population_for_existing_units_preserved':True,'new_unit_tier_policy':'Cost below 1800: tier 1; below 3500: tier 2; otherwise tier 3. Tactical requirements are unchanged.','new_unit_population_policy':'Infantry 1; other units 2/3/4 by tier. Existing stock values retained.','strategic_cost_policy':'35% of Firestorm tactical construction cost, rounded up to a multiple of 5.','tactical_prerequisites_changed':False,'compiled':False}
(B/'reports/strategic-recruitment-authoring.json').write_text(json.dumps(report,indent=2));print('Authored strategic roster',len(rows),'units in three faction templates')
