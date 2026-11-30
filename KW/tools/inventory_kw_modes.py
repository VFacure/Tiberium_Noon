"""Inventory effective KW campaign maps and Global Conquest setup assets."""
from pathlib import Path
import sys,json,collections
sys.dont_write_bytecode=True
F=Path(__file__).resolve().parents[1];B=F/'_Build'
from campaign_maps import effective,archives,read,unpack_map,players,props,Reader
from archive_utils import catalog
from manifest import read_manifest
G=Path(r"D:\SteamLibrary\steamapps\common\Command and Conquer 3 - Kane's Wrath")
cfg=G/'CNC3EP1_english_1.2.SkuDef';chain=archives(cfg);entries=effective(cfg,[])
maps=[];errors=[]
for name,row in entries.items():
 if not name.endswith('.map'):continue
 try:
  raw,names,start,chunks=unpack_map(read(row));pl=players(names,chunks)
  world=props(Reader(next(c for c in chunks if c['name']=='WorldInfo')['data']),names)
  multi=bool(world.get('isScenarioMultiplayer',(0,False))[1])
  maps.append({'path':name,'source':row,'multiplayer':multi,'players':pl,'world_info':world,'chunks':[{'name':c['name'],'version':c['version'],'bytes':len(c['data'])} for c in chunks],'bytes':len(raw)})
 except Exception as ex:errors.append({'path':name,'error':repr(ex)})
 print('Inspected',len(maps),'KW maps',name,flush=True)
meta=[]
for arc in chain:
 for row in catalog(arc):
  if any(s in row['name'] for s in ['metagame','playertemplate','scripts.lua','scriptevents','skirmishscripts']):meta.append(dict(row,archive=str(arc)))
assets=[]
for p in (B/'inputs/kw-runtime').rglob('*.manifest'):
 for a in read_manifest(p)[1]:
  if any(x in a['name'].split(':')[0].lower() for x in ['metagame','strikeforce','strategic','campaign','player','army']):
   assets.append({'manifest':str(p.relative_to(B)),'asset':a['name'],'binary_bytes':a['binary_bytes'],'references':[list(x) for x in a['references']]})
report={'configuration':str(cfg),'archive_precedence':[str(x) for x in chain],'maps':maps,'errors':errors,'mode_resources':meta,'mode_assets':assets,'campaign_maps':sum(not r['multiplayer'] for r in maps),'battle_maps':sum(r['multiplayer'] for r in maps)}
(B/'reports/kw-mode-inventory.json').write_text(json.dumps(report,indent=2));print('Campaign',report['campaign_maps'],'battle maps',report['battle_maps'],'errors',len(errors),'mode assets',len(assets))
