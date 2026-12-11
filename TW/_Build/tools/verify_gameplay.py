from inventory import B
from extend_host_roster import load_host
from crawler_parking import PARK_NAMES
host_catalog=load_host()
import xml.etree.ElementTree as E,json,pickle,collections
def tag(e):return e.tag.rsplit('}',1)[-1]
cfg=json.loads((B/'roster.json').read_text());assets={}
for inc in E.parse(B/'source/mod.xml').findall('./{*}Includes/{*}Include'):
 if inc.get('type')!='all':continue
 p=B/'source'/inc.get('source')
 if not p.name.startswith(('GameObject_','LogicCommand','UpgradeTemplate','SpecialPower','UnitAbilityButtonTemplateStore','PlayerPowerButtonTemplateStore','ObjectCreationList_')):continue
 e=E.parse(p).getroot()[0];assets[tag(e)+':'+e.get('id')]=e
host=pickle.loads((B/'reports/firestorm-source.pkl').read_bytes())
normal=json.loads((B/'reports/normal-production-source-audit.json').read_text())
normal_rows={r['source_asset']:r for r in normal['rows']}
def get(t,n):return assets.get(t+':'+n) if t+':'+n in assets else host_catalog[t+':'+n]
C24_VEHICLES={'GDISupportCrawler_StructureAircraft':['Command_ConstructGDIFalcon','Command_ConstructGDIPredator','Command_ConstructGDIHarvester','Command_ConstructGDIMCV','Command_ConstructGDIMRT'],'NODSupportCrawler_StructureAircraft':['Command_ConstructNODAttackBike','Command_ConstructNODScorpionBuggy','Command_ConstructNODRaiderTank','Command_ConstructNODHarvester','Command_ConstructNODMCV']}  # C-24 custom vehicle queue
B07_POOL={'GDIDefensiveCrawler_Deployed':C24_VEHICLES['GDISupportCrawler_StructureAircraft'],'NODDefensiveCrawler_Deployed':C24_VEHICLES['NODSupportCrawler_StructureAircraft']}  # B-07: the War Factory vehicle pool, first in the Defensive Crawler queue, in War Factory order
roles=[];defenses=[];crawlers=[]
for owner,units in cfg['roles'].items():
 if owner.endswith('SupportCrawler_StructureVehicle'):continue  # C-24: Vehicle deploy mode retired
 obj=get('GameObject','FSC_'+owner);cmdset=get('LogicCommandSet',obj.get('CommandSet'));cmds=[x.text for x in cmdset if tag(x)=='Cmd']
 host_entries=cfg.get('host_roles',{}).get(owner,[])
 expected=[r['command'] for r in host_entries]+['Command_FSC_Construct_'+n for n in units]+cfg.get('crawler_research_commands',{}).get(owner,[])+C24_VEHICLES.get(owner,[])+['FSC_Command_PackUniCrawler']
 expected=expected+[c for c in B07_POOL.get(owner,[]) if c not in expected]
 # B-12 (0.1.9): the queue order is the master order (tools/validate_queue_order.py, verify_b12_072.py); the pool-first rule of B-07 and the
 # menu order of C-24 are superseded. The composition changed as docs/BALANCE_0.1.10.md says.
 B12_REMOVED={'Command_FSC_Construct_NODEiffel','Command_FSC_Construct_GDIMammothTank_EP1','Command_FSC_Regular_GDIRhino','Command_FSC_Regular_GDIThunderhead','Command_ConstructNODMantis','Command_ConstructGDIMarv','Command_ConstructGDIMammothMK2','Command_ConstructNODRedeemer','Command_ConstructNODDarkTwilight'}
 B12_ADDED={'Command_FSC_Construct_NODMantis','Command_ConstructGDIWallHub','Command_NOD_BuildWallHub','Command_ConstructGDIAirSupport','Command_ConstructNODAirSupport'}  # + B-13: the Combat Support Airfield / Air Support Tower
 expected=[c for c in expected if c not in B12_REMOVED]+[c for c in B12_ADDED if c in cmds and c not in expected]
 assert set(cmds)==set(expected) and len(cmds)==len(expected),(owner,sorted(set(cmds)^set(expected)))
 research=set(cfg.get('crawler_research_commands',{}).get(owner,[]))
 assert len(cmds)==len(set(cmds)),owner
 queue_types={e.get('Type') for e in obj.findall('.//{*}ProductionUpdate')}
 for row in host_entries:
  cmd=get('LogicCommand',row['command']);unit=get('GameObject',row['target'])
  assert cmd.find('{*}Object').text==row['target']
  assert cmd.get('Type') in ['UNIT_BUILD','CONSTRUCTION_YARD_CONSTRUCT']
  assert unit.get('ProductionQueueType')==row['queue_type']
  assert row['queue_type'] in queue_types,(owner,row,queue_types)
  assert row['target'] not in ['FSC_'+n for n in units]
 for n in units:
  cmd=get('LogicCommand','Command_FSC_Construct_'+n);target=cmd.find('{*}Object').text;assert target=='FSC_'+n
  unit=get('GameObject',target);assert unit.get('IsForbidden')=='False'
  if target in cfg['imported_defense_requirements']:
   assert [x.text for x in unit.findall('./{*}GameDependency/{*}RequiredObject')]==[cfg['imported_defense_requirements'][target]]
   assert not unit.findall('./{*}GameDependency/{*}NeededUpgrade')
  elif target in ('FSC_GDIMammothTank_EP1','FSC_NODEiffel'):assert not unit.findall('./{*}GameDependency')  # B-12 A: power-only units, no prerequisite
  elif target in ('FSC_GDIRhino','FSC_GDIThunderhead'):assert [x.text for x in unit.findall('./{*}GameDependency/{*}RequiredObject')]==['GDIAdvancedLab']  # B-12 E
  else:assert [x.text for x in unit.findall('./{*}GameDependency/{*}NeededUpgrade')]==[cfg['uplinks'][cfg['imported_unit_uplinks'][target]]['upgrade']]
  assert unit.get('ProductionQueueType') in queue_types,(owner,n,unit.get('ProductionQueueType'),queue_types)
  if 'STRUCTURE' in unit.get('KindOf','').split():
   assert 'DefensiveCrawler' in owner;defenses.append(n)
   users=[k for k,e in assets.items() if k.startswith('LogicCommandSet:') and any(x.text=='Command_FSC_Construct_'+n for x in e)]
   assert all('DefensiveCrawler' in k or k.split(':',1)[1] in normal_rows[n]['commandsets'] for k in users),(n,users)
 roles.append({'producer':owner,'units':units})
for f in cfg['crawler_factions']:
 for kind in cfg['crawler_types']:
  n=f+kind+'Crawler';obj=get('GameObject','FSC_'+n);grants={e.get('UpgradeToGrant') for e in obj.findall('.//{*}GrantUpgradeCreate')};assert not grants&{'Upgrade_FSC_CrawlerArmed',cfg['weaponized_crawlers'][f]['roles'][kind]['upgrade']}
  power='SpecialPower_FSC_Spawn'+n;sp=get('SpecialPowerTemplate',power);assert [x.text for x in sp.findall('./{*}GameDependency/{*}RequiredObject')]==[cfg['spawn_structures'][f]];assert float(sp.get('Money'))==-float(obj.get('BuildCost'))
  assert sp.get('ReloadTime')==str(cfg['paid_crawler_reload_seconds'])+'s' and cfg['paid_crawler_reload_seconds']==240
  building=get('GameObject',cfg['spawn_structures'][f]);assert any(e.get('SpecialPowerTemplate')==power for e in building.findall('.//{*}OCLSpecialPower'))
  for provider_name in [f+'MCV',f+'ConstructionYard','FSC_PaidCrawlerProvider'+f]:assert not any(e.get('SpecialPowerTemplate')==power for e in get('GameObject',provider_name).findall('.//{*}OCLSpecialPower'))
  forms=[obj]+[e for k,e in assets.items() if k.startswith('GameObject:FSC_'+n+'_') and any(w in e.get('id') for w in ['Deployed','Structure'])]
  weapon_forms=[e.get('id') for e in forms if e.find('.//{*}WeaponSetUpdate') is not None];assert weapon_forms,n
  for e in forms:
   assert not {g.get('UpgradeToGrant') for g in e.findall('.//{*}GrantUpgradeCreate')}&{'Upgrade_FSC_CrawlerArmed',cfg['weaponized_crawlers'][f]['roles'][kind]['upgrade']}
   for w in e.findall('.//{*}WeaponSetUpdate/*/{*}Weapon'):assert 'WEAPON_UPGRADED_0' in w.get('ObjectStatus','')
  crawlers.append({'crawler':n,'spawn_structure':cfg['spawn_structures'][f],'price':int(float(obj.get('BuildCost'))),'weapon_forms':weapon_forms})
for faction in cfg['crawler_factions']:
 park=get('GameObject','FSC_'+faction+'SupportCrawler_StructureAircraft').find('.//{*}ParkingPlaceBehavior')
 assert park.get('NumRows')=='2' and park.get('NumCols')=='2' and park.get('ParkInHangars')=='True'
 public=get('GameObject','FSC_'+faction+'SupportCrawler_StructureAircraft').find('.//{*}ScriptedModelDraw').get('ExtraPublicBone','').upper().split()
 assert all(name in public for name in PARK_NAMES)
 hn='GSX_CRAWLERC_SKL' if faction=='GDI' else 'NSX_CRAWLERC_SKL'
 hierarchy=E.parse(B/'source/assets'/('W3DHierarchy_'+hn+'.xml'))
 assert all(name in [p.get('Name') for p in hierarchy.findall('.//{*}Pivot')] for name in PARK_NAMES)
# A single PLAYER marker consumes all six free options; paid OCLs cannot grant it.
marker='Upgrade_FSC_FreeCrawlerChosen'
assert get('UpgradeTemplate',marker).get('Type')=='PLAYER'
assert get('UpgradeTemplate',marker).get('Options')=='DO_NOT_TRANSFER'
token=get('GameObject','FSC_FreeCrawlerChoiceToken')
assert any(g.get('UpgradeToGrant')==marker for g in token.findall('.//{*}GrantUpgradeCreate'))
assert token.find('.//{*}DestroyObjectsUpdate') is None
# Removal must execute from an independent timed object, after the call-in returns.
timer=token.find('.//{*}OCLUpdate')
assert timer is not None and int(timer.get('MinDelay'))>0 and timer.get('Amount')=='1'
assert timer.get('OCL')=='OCL_FSC_RetireFreeChoice'
assert get('GameObject','FSC_FreeCrawlerRetireToken').find('.//{*}GrantUpgradeCreate').get('UpgradeToGrant')=='Upgrade_FSC_FreeCrawlerRetire'
assert get('UpgradeTemplate','Upgrade_FSC_FreeCrawlerRetire').get('Type')=='PLAYER'
for f in cfg['crawler_factions']:
 for kind in cfg['crawler_types']:
  n=f+kind+'Crawler';spid='SpecialPower_FSC_Free'+n;sp=get('SpecialPowerTemplate',spid)
  assert sp.get('Money')=='0'
  spellcmds=[x.text for x in get('LogicCommandSet','PlayerSpellBookCommandSet')]
  assert 'Command_FSC_Free'+n in spellcmds and 'Command_FSC_Spawn'+n in spellcmds
  # Only the choice disables a free power (B-42): the campaign AI blocker passes to the human with a handed-over AI player.
  assert [x.text for x in sp.findall('./{*}GameDependency/{*}ForbiddenUpgrade')]==[marker]
  assert not sp.findall('./{*}GameDependency/{*}RequiredObject')
  for suffix in ['MCV','ConstructionYard']:
   provider=get('GameObject',f+suffix)
   assert ('Command_FSC_Free'+n in [x.text for x in get('LogicCommandSet',provider.get('CommandSet'))]) == (suffix=='MCV')
   assert any(x.get('OCL')=='OCL_FSC_CreateFreeProvider'+f and x.get('Amount')=='1' for x in provider.findall('.//{*}OCLUpdate'))
   helper=get('GameObject','FSC_FreeCrawlerProvider'+f)
   assert any(x.get('SpecialPowerTemplate')==spid and x.get('AvailableAtStart')=='True' for x in helper.findall('.//{*}OCLSpecialPower'))
   assert helper.find('.//{*}ReplaceSelfUpgrade/{*}TriggeredBy').text=='Upgrade_FSC_FreeCrawlerRetire'
  ocl=get('ObjectCreationList','OCL_FSC_Free'+n)
  assert [x.text for x in ocl.findall('./{*}CreateObject/{*}CreateObject')]==['FSC_FreeCrawlerChoiceToken',('FSC_Delivery_' if cfg.get('delivery_proxies') else 'FSC_')+n]
  paid=get('ObjectCreationList','OCL_FSC_Spawn'+n)
  assert [x.text for x in paid.findall('./{*}CreateObject/{*}CreateObject')]==[('FSC_Delivery_' if cfg.get('delivery_proxies') else 'FSC_')+n]
  assert any(x.get('SpecialPowerTemplate')==spid for x in get('GameObject','PlayerSpellBook').findall('.//{*}PlayerPowerManager'))
ui=get('UnitAbilityButtonTemplateStore','UnitAbilityButtonTemplateStore_FS');ids=[x.get('Id') for x in ui.iter() if x.get('Id')];assert len(ids)==len(set(ids))
for x in ui.iter():
 if x.get('Id','').startswith(('FSC_','Command_FSC_')):
  state=x.find('{*}State');assert state is not None and state.get('Image') and state.get('Title'),x.get('Id')
for k,e in assets.items():
 if k.startswith('GameObject:FSC_'):
  assert not any(s in E.tostring(e,encoding='unicode') for s in ['Upgrade_CrawlerTech','SinisterLaboratory','Upgrade_GDIExperimentalTechnology','Upgrade_NODExperimentalTechnology'])
  if any(x.text=='Upgrade_FSC_Ready' for x in e.findall('.//{*}TriggeredBy')):assert any(x.get('UpgradeToGrant')=='Upgrade_FSC_Ready' for x in e.findall('.//{*}GrantUpgradeCreate')),k
 if k.startswith('LogicCommand:FSC_') and e.get('Type')=='OBJECT_UPGRADE':
  target=e.find('{*}Upgrade').text;assert get('UpgradeTemplate',target).get('Type')=='OBJECT',k
# TW 1.0.2: the Zone Defenders need what the Zone Lancers and Zone Enforcers need, the Defensive Orbital Uplink (a crawler research), not a structure
gate=lambda n:([x.text for x in get('GameObject',n).findall('./{*}GameDependency/{*}RequiredObject')],[x.text for x in get('GameObject',n).findall('./{*}GameDependency/{*}NeededUpgrade')])
ZD_GATE=gate('GDIZoneDefenderSquad');assert ZD_GATE==gate('FSC_GDIZoneLancerSquad')==gate('FSC_GDIZoneEnforcerSquad')==([],[cfg['uplinks'][cfg['imported_unit_uplinks']['FSC_GDIZoneLancerSquad']]['upgrade']]),('Zone Defender gate',ZD_GATE)
out={'zone_defender_gate_equals_lancer_and_enforcer':ZD_GATE[1],'build':json.loads((B/'reports/materialized-validation.json').read_text())['build'],'unique_buildables':len(cfg['selected_units']),'additional_unique_montauk_summons':['NODDevilsTongue','NODRaiderTank_EP1'],'crawler_count':len(crawlers),'crawlers':crawlers,'roles':roles,'host_roster':cfg.get('host_roles',{}),'unique_host_buildables':len({r['target'] for rr in cfg.get('host_roles',{}).values() for r in rr}),'imported_defenses':sorted(set(defenses)),'normal_production':normal['commandset_additions'],'imported_unit_uplinks':cfg['imported_unit_uplinks'],'imported_defense_buildings':cfg['imported_defense_requirements'],'duplicate_new_ui_ids':0,'all_new_unit_queues_match_producer_types':True,'resonance_research_gates_removed':True,'all_unit_research_commands_use_internal_object_modes':True,'scrin_free_mobile_warp_beacons':cfg.get('scrin_free_portals'),'free_choices':6,'free_choice_shared_player_marker':marker,'free_choices_available_at_start':True,'runtime_tested':False}
(B/'reports/gameplay-validation.json').write_text(json.dumps(out,indent=2));print('Gameplay source checks passed:',len(crawlers),'crawlers,',len(cfg['selected_units']),'buildables,',len(set(defenses)),'defenses')


