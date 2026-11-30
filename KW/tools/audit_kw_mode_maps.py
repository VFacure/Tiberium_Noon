"""Inspect stock tactical start positions and script locks without editing maps.

Layout references: OpenSAGE Data/Map/MapObject.cs and HeightMapData.cs (MIT).
https://github.com/OpenSAGE/OpenSAGE/tree/master/src/OpenSage.Game/Data/Map
"""
from pathlib import Path
import sys,json,re,collections,xml.etree.ElementTree as E
sys.dont_write_bytecode=True;F=Path(__file__).resolve().parents[1];B=F/'_Build'
from campaign_maps import read,unpack_map,Reader,props
from campaign_script_reader import walk,actions
inventory=json.loads((B/'reports/kw-mode-inventory.json').read_text());missions={}
for p in (B/'stock-mode-assets/MissionTemplate').glob('*.xml'):
 n=E.parse(p).getroot()[0]
 if n.get('MapName'):missions[n.get('MapName').replace('\\','/').lower()]=n.get('id')
rows=[];errors=[]
for m in inventory['maps']:
 name=m['path'];mode='campaign' if name in missions and '/cm_' in name else 'tutorial' if '/map_sp_tutorial_' in name else 'strategic' if '/metagameworld' in name else 'battle'
 m['mode']=mode;m['mission']=missions.get(name)
 try:
  raw,names,start,chunks=unpack_map(read(m['source']));by={c['name']:c for c in chunks}
  h=by['HeightMapData'];r=Reader(h['data']);w,height,border,n=r.unpack('4I');borders=[r.unpack('4I' if h['version']>=6 else '2I') for _ in range(n)];area=r.unpack('I');assert area==w*height
  assert len(h['data'])-r.pos==area*(2 if h['version']>=5 else 1)
  bounds=[0.,0.,float((w-1)*10),float((height-1)*10)];starts=[];objects=0
  if 'ObjectsList' in by:
   r=Reader(by['ObjectsList']['data'])
   while r.pos<len(r.b):
    at=r.pos;idx,version,length=r.unpack('IHI');end=r.pos+length;x,y,z,angle,road=r.unpack('ffffI');kind=r.string();ps=props(r,names);assert r.pos==end
    objects+=1
    label=ps.get('waypointName',(None,''))[1]
    if kind.lower().rsplit('/',1)[-1]=='waypoint' and re.search(r'(player.*start|start.*player)',str(label),re.I):
     starts.append({'name':label,'position':[x,y,z],'within_terrain_rectangle':bounds[0]<=x<=bounds[2] and bounds[1]<=y<=bounds[3],'minimum_terrain_edge_distance':min(x-bounds[0],y-bounds[1],bounds[2]-x,bounds[3]-y),'object_offset':at})
  locks=[];action_count=0
  if mode in ['campaign','tutorial'] and 'PlayerScriptsList' in by:
   parsed=walk(by['PlayerScriptsList']['data'],names)
   for a in actions(parsed):
    action_count+=1
    if a['action'] in ['PLAYER_SPECIAL_POWER_AVAILABILITY','ALLOW_DISALLOW_ONE_BUILDING','ALLOW_DISALLOW_ALL_BUILDINGS','PLAYER_SET_BUILDABILITY']:
     locks.append({k:a[k] for k in ['action','args','enabled','owner','path']})
  rows.append({'map':name,'mode':mode,'mission':m.get('mission'),'terrain_grid':[w,height],'border_width':border,'native_boundaries':borders,'terrain_world_rectangle':bounds,'player_start_waypoints':starts,'object_count':objects,'campaign_restriction_actions':locks,'parsed_script_actions':action_count})
  print(mode,name.split('/')[-1],'starts',len(starts),'locks',len(locks),flush=True)
 except Exception as ex:errors.append({'map':name,'error':repr(ex)})
counts=dict(collections.Counter(m['mode'] for m in inventory['maps']));inventory['classification_counts']=counts;inventory['campaign_maps']=counts.get('campaign',0);inventory['battle_maps']=counts.get('battle',0)
inventory['classification_note']='Use the native MissionTemplate map paths and separate tutorial/strategic maps. isScenarioMultiplayer alone does not identify tactical battle maps.'
(B/'reports/kw-mode-inventory.json').write_text(json.dumps(inventory,indent=2))
outside=[{'map':r['map'],**s} for r in rows if r['mode']=='battle' for s in r['player_start_waypoints'] if not s['within_terrain_rectangle']]
report={'maps':rows,'errors':errors,'classification_counts':counts,'battle_starts_outside_terrain':outside,'original_maps_modified':False,'runtime_formation_spawns_tested':False,'note':'This checks native starting waypoints, not dynamically generated army formations. Provider placement and live Global Conquest behavior still need validation.'}
report['battle_maps_without_standard_player_starts']=[r['map'] for r in rows if r['mode']=='battle' and not r['player_start_waypoints']]
(B/'reports/kw-mode-map-audit.json').write_text(json.dumps(report,indent=2));print('Mode counts',counts,'errors',len(errors),'battle starts outside terrain',len(outside))
