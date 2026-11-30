"""Author shared, faction-correct crawler AI additions; runtime verification is separate.

The generator adds native AI-only power controllers. Humans retain the original
commands and costs. Random choice uses synchronized simulation RNG, never a
client/UI RNG. Campaign blockers are player upgrades granted by owned map helpers.
"""
from pathlib import Path
import xml.etree.ElementTree as E,json,copy,sys
F=Path(__file__).resolve().parents[1];P=F.parent;N='uri:ea.com:eala:asset';E.register_namespace('',N)
t=lambda n:'{'+N+'}'+n

def child(p,n,**a):return E.SubElement(p,t(n),a)
def save(p,r):
 E.indent(r,space='  ');p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b'<?xml version="1.0"?>\r\n'+E.tostring(r,encoding='utf-8'))
def author(root,kw):
 native_dispatch='--native-upgrade-dispatch' in sys.argv
 host_powers='--host-ai-powers' in sys.argv
 force_ai_unpack='--ai-start-unpack' in sys.argv
 paid_research='--native-paid-research' in sys.argv
 factory_variants='--ai-factory-variants' in sys.argv
 research_defined=set()
 source=root/('_Build/source' if kw else '_AddonBuild/source');assets=source/'assets';out=E.Element(t('AssetDeclaration'));changed=[]
 backup=root/('_Build/ai-baseline' if kw else '_AddonBuild/ai-baseline');backup.mkdir(exist_ok=True)
 previous=root/('reports/crawler-ai-authoring.json' if kw else '_AddonBuild/reports/crawler-ai-authoring.json')
 if previous.exists():
  for name in json.loads(previous.read_text())['changed_existing_files']:
   q=Path(name);original=backup/q.name
   if original.exists():q.write_bytes(original.read_bytes())
 conversion={k.replace('\\','/'):v for k,v in json.loads((root/'_Build/reports/source-conversion-map.json').read_text()).items()} if kw else {}
 def editable(p):
  if kw:
   rel=p.relative_to(root/'_Build').as_posix();p=root/'_Build'/conversion.get(rel,rel)
  b=backup/p.name
  if not b.exists():b.write_bytes(p.read_bytes())
  return p,E.fromstring(p.read_bytes() if str(p) in changed else b.read_bytes())
 for name,typ in [('Upgrade_FR_CampaignAIBlocked','PLAYER'),('Upgrade_FR_AIControllerCreated','PLAYER')]+[('Upgrade_FR_AIChoice'+c,'OBJECT') for c in ['Offensive','Defensive','Support']]:
  u=child(out,'UpgradeTemplate',id=name,Type='PLAYER' if host_powers and 'AIChoice' in name else typ,BuildCost='0',BuildTime='0s')
  if name=='Upgrade_FR_CampaignAIBlocked':u.set('Options','DO_NOT_TRANSFER')  # C-109: the block stays with the AI player
 if force_ai_unpack:child(out,'UpgradeTemplate',id='Upgrade_FR_AIStartingUnpack',Type='OBJECT',BuildCost='0',BuildTime='0s')
 blocker=child(out,'GameObject',id='FR_CampaignAIBlocker',Side='Neutral',EditorSorting='SYSTEM',KindOf='IMMOBILE UNATTACKABLE NO_COLLIDE NOT_AUTOACQUIRABLE IGNORE_FOR_VICTORY',CommandPoints='0')
 behaviors=child(blocker,'Behaviors');child(behaviors,'GrantUpgradeCreate',id='ModuleTag_FR_BlockCampaignAI',UpgradeToGrant='Upgrade_FR_CampaignAIBlocked')
 body=child(blocker,'Body');child(body,'HighlanderBody',id='ModuleTag_Body',MaxHealth='1')
 ai=child(blocker,'AI');child(ai,'AIUpdate',id='ModuleTag_AI',AutoAcquireEnemiesWhenIdle='NO')
 # Native BUILD_CONYARD is an idle-capable self-target AI adapter. BASIC_SELF_BUFF
 # requires combat/health conditions and is unsuitable for starting choices.
 # Controllers are anchored to the first real owned unit, never the spellbook
 # origin. A player marker prevents duplicates across later units/MCVs.
 controllers={}
 for faction in ['GDI','NOD','Alien']:
  obj=child(out,'GameObject',id='FR_AIController'+faction,Side=faction,EditorSorting='SYSTEM',KindOf='IMMOBILE UNATTACKABLE NO_COLLIDE NOT_AUTOACQUIRABLE IGNORE_FOR_VICTORY IGNORED_IN_FINDPOSITIONAROUND',CommandPoints='0',ForceLuaRegistration='True',CommandSet='FR_AIControllerCommands'+faction)
  bs=child(obj,'Behaviors');child(bs,'GrantUpgradeCreate',id='ModuleTag_Marker',UpgradeToGrant='Upgrade_FR_AIControllerCreated')
  if '--diagnostic-unrestricted-seed' in sys.argv:
   child(bs,'OCLUpdate',id='ModuleTag_DiagnosticMoney',OCL='OCL_FSC_EmergencyRequisitions'+faction,MinDelay='1',MaxDelay='1',Amount='1')
  child(child(obj,'Body'),'HighlanderBody',id='ModuleTag_Body',MaxHealth='1')
  child(child(obj,'AI'),'AIUpdate',id='ModuleTag_AI',AutoAcquireEnemiesWhenIdle='NO',AILuaEventsList='FR_RandomCrawlerChoice')
  child(obj,'VisionInfo',VisionRange='0',ShroudClearingRange='0')
  if '--ocl-controller-seed' in sys.argv:
   oc=child(out,'ObjectCreationList',id='OCL_FR_InitController'+faction)
   nugget=child(oc,'CreateObject',Count='1',Disposition='ON_GROUND_ALIGNED',Options='IGNORE_COMMANDPOINT_LIMIT')
   for choice in (['FR_AIController'+faction+role for role in ['Offensive','Defensive','Support']] if faction!='Alien' else ['FR_AIControllerAlien']):child(nugget,'CreateObject').text=choice
   child(nugget,'ForbiddenUpgrade').text='Upgrade_FR_AIControllerCreated'
   child(nugget,'Offset',x='200',y='0',z='0')
  cs=child(out,'LogicCommandSet',id='FR_AIControllerCommands'+faction);controllers[faction]=(bs,cs)
  if faction!='Alien':
   for role in ['Offensive','Defensive','Support']:
    original='SpecialPower_FSC_Free'+faction+role+'Crawler';hidden='SpecialPower_FR_AI'+faction+role+'Crawler';cmd='Command_FR_AI'+faction+role+'Crawler';ocl='OCL_FR_AI'+faction+role+'Crawler'
    child(bs,'OCLSpecialPower',id='ModuleTag_AI'+role,SpecialPowerTemplate=hidden,OCL=ocl,CreateLocation='USE_OWNER_OBJECT',AvailableAtStart='True' if '--ocl-controller-seed' in sys.argv else 'False')
    child(bs,'AISpecialPowerUpdate',id='ModuleTag_AIUse'+role,CommandButtonName=cmd,SpecialPowerAIType='SPECIAL_POWER_BUILD_CONYARD',UpdateTime='3s',RandomizeTargetLocation='False')
    child(cs,'Cmd').text=cmd
    sp=child(out,'SpecialPowerTemplate',id=hidden,TargetType='NONE',ReloadTime='1s' if '--ocl-controller-seed' in sys.argv else '15s',Money='0');dep=child(sp,'GameDependency')
    if '--ocl-controller-seed' not in sys.argv or host_powers:child(dep,'NeededUpgrade').text='Upgrade_FR_AIChoice'+role
    for u in ['Upgrade_FR_CampaignAIBlocked','Upgrade_FSC_FreeCrawlerChosen']:child(dep,'ForbiddenUpgrade').text=u
    lc=child(out,'LogicCommand',id=cmd,Type='SPECIAL_POWER');child(lc,'SpecialPower').text=hidden
    original_ocl=E.parse(assets/('ObjectCreationList_OCL_FSC_Free'+faction+role+'Crawler.xml')).getroot()[0]
    oc=copy.deepcopy(original_ocl);oc.set('id',ocl)
    # AI retains the same free choice and factory object, but starts deployed.
    # Native BUILD_CONYARD dispatch is designed for the primary MCV, not a
    # second mobile factory after a construction yard already exists.
    for nugget in oc.findall(t('CreateObject')):
     node=nugget.find(t('CreateObject'))
     if node is not None and node.text.startswith('FSC_Delivery_'):
      node.text='FSC_'+faction+role+'Crawler'+('_StructureAircraft' if role=='Support' else '_Deployed')
      nugget.set('Disposition','ON_GROUND_ALIGNED' if native_dispatch or host_powers else 'SPAWN_AROUND')
      nugget.set('DispositionIntensity','0' if native_dispatch or host_powers else '240')
      nugget.set('Options','IGNORE_COMMANDPOINT_LIMIT CLEAR_REMOVEABLES')
     offset=nugget.find(t('Offset'))
     if offset is not None:nugget.remove(offset)
     if host_powers and node is not None and node.text.startswith('FSC_'+faction):child(nugget,'Offset',x='200',y='0',z='0')
    out.append(oc)
    if native_dispatch:
     hook=child(bs,'ObjectCreationUpgrade',id='ModuleTag_AINative'+role,UpgradeObject=ocl)
     child(hook,'TriggeredBy').text='Upgrade_FR_AIChoice'+role
     for u in ['Upgrade_FR_CampaignAIBlocked','Upgrade_FSC_FreeCrawlerChosen']:child(hook,'ConflictsWith').text=u
    # C-109: the human free power is not touched; only a pick (Upgrade_FSC_FreeCrawlerChosen) disables it.
  # Supply uses the existing one-use cash implementation, including its spent gate.
  powers=[('StartingFunds','SpecialPower_FSC_EmergencyRequisitions'+faction,'OCL_FSC_EmergencyRequisitions'+faction)]
  if faction=='Alien':powers.append(('FreeAlienMobilePortals','SpecialPower_FSC_FreeAlienMobilePortals','OCL_FSC_FreeAlienMobilePortals'))
  for suffix,original,ocl in powers:
   spid='SpecialPower_FR_AI'+suffix+(faction if suffix=='StartingFunds' else '');cmd='Command_FR_AI'+suffix+(faction if suffix=='StartingFunds' else '')
   child(bs,'OCLSpecialPower',id='ModuleTag_AI'+suffix,SpecialPowerTemplate=spid,OCL=ocl,CreateLocation='USE_OWNER_OBJECT',AvailableAtStart='True')
   child(bs,'AISpecialPowerUpdate',id='ModuleTag_AIUse'+suffix,CommandButtonName=cmd,SpecialPowerAIType='SPECIAL_POWER_BUILD_CONYARD',UpdateTime='3s',RandomizeTargetLocation='False');child(cs,'Cmd').text=cmd
   sp=copy.deepcopy(E.parse(assets/('SpecialPowerTemplate_'+original+'.xml')).getroot()[0]);sp.set('id',spid);sp.set('TargetType','NONE');sp.attrib.pop('Flags',None)
   d=sp.find(t('GameDependency'))
   if d is None:d=child(sp,'GameDependency')
   child(d,'ForbiddenUpgrade').text='Upgrade_FR_CampaignAIBlocked';out.append(sp)
   lc=child(out,'LogicCommand',id=cmd,Type='SPECIAL_POWER');child(lc,'SpecialPower').text=spid
   if suffix=='FreeAlienMobilePortals':
    sp.set('ReloadTime','15s')
    next(m for m in bs if m.get('id')=='ModuleTag_AI'+suffix).set('AvailableAtStart','False')
   if native_dispatch:
    hook=child(bs,'ObjectCreationUpgrade',id='ModuleTag_AINative'+suffix,UpgradeObject=ocl)
    child(hook,'TriggeredBy').text='Upgrade_AnyFaction'
    child(hook,'ConflictsWith').text='Upgrade_FR_CampaignAIBlocked'
 # Real combat/production objects seed the controller at a valid tactical location.
 # The conflict marker makes this one helper per player, including no-MCV GC armies.
 entry=source/('Static.xml' if kw else 'mod.xml')
 actual_inputs={(source/e.get('source')).resolve() for e in E.parse(entry).getroot().findall('./{*}Includes/{*}Include') if e.get('type')=='all'}
 for p in sorted(assets.glob('GameObject_*.xml')):
  q=Path(p)
  if kw:
   rel=q.relative_to(root/'_Build').as_posix();q=root/'_Build'/conversion.get(rel,rel)
  if q.resolve() not in actual_inputs:continue
  obj=E.parse(q).getroot()[0];faction={'GDI':'GDI','NOD':'NOD','ALIEN':'Alien'}.get(obj.get('Side','').upper());kinds=obj.get('KindOf','').split()
  if faction not in controllers or not any(k in kinds for k in ['MCV','CONSTRUCTION_YARD','INFANTRY','VEHICLE','AIRCRAFT']):continue
  if 'SELECTABLE' not in kinds or 'PROJECTILE' in kinds or 'IGNORE_FOR_VICTORY' in kinds:continue
  # Limit seeding to normal buildable units and base MCVs, rather than projectiles,
  # passengers, cinematic models, corpses or scripted weapon payloads.
  if float(obj.get('BuildCost','0'))<=0 and 'MCV' not in kinds and 'CONSTRUCTION_YARD' not in kinds:continue
  q,r=editable(p);bs=r[0].find(t('Behaviors'))
  if bs is None:bs=child(r[0],'Behaviors')
  if force_ai_unpack and r[0].get('id') in ['GDIMCV','NODMCV','AlienMCV']:
   spid='SpecialPower_FR_AIStartingUnpack'+faction;cmd='Command_FR_AIStartingUnpack'+faction
   power=child(out,'SpecialPowerTemplate',id=spid,TargetType='NONE',ReloadTime='1s',Money='0')
   child(child(power,'GameDependency'),'ForbiddenUpgrade').text='Upgrade_FR_CampaignAIBlocked'
   child(child(out,'LogicCommand',id=cmd,Type='SPECIAL_POWER'),'SpecialPower').text=spid
   child(bs,'SpecialPower',id='ModuleTag_FR_AIStartPower',SpecialPowerTemplate=spid,UpdateModuleStartsAttack='True',AvailableAtStart='True')
   update=copy.deepcopy(next(m for m in bs if m.tag==t('GiveOrRestoreUpgradeSpecialPower') and m.get('UpgradeToGive')=='Upgrade_UnPack'))
   update.set('id','ModuleTag_FR_AIStartGrant');update.set('SpecialPowerTemplate',spid);update.set('UpgradeToGive','Upgrade_FR_AIStartingUnpack');bs.append(update)
   replacement=copy.deepcopy(next(m for m in bs if m.tag==t('ReplaceSelfUpgrade') and any(x.text=='Upgrade_UnPack' for x in m.findall(t('TriggeredBy')))))
   replacement.set('id','ModuleTag_FR_AIStartReplace');replacement.set('CheckBuildAssistant','False')
   for x in replacement.findall(t('TriggeredBy')):x.text='Upgrade_FR_AIStartingUnpack'
   bs.append(replacement)
   child(bs,'AISpecialPowerUpdate',id='ModuleTag_FR_AIStartDispatch',CommandButtonName=cmd,SpecialPowerAIType='SPECIAL_POWER_BUILD_CONYARD',SpellMakesAStructure='AlienDronePlatform' if faction=='Alien' else faction+'ConstructionYard',UpdateTime='1s',RandomizeTargetLocation='False')
  if not native_dispatch and '--ocl-controller-seed' not in sys.argv and r[0].get('id') in ['GDIMCV','NODMCV','AlienMCV']:
   # Keep human MCV flags and its original NONE-target unpack command intact.
   # AI receives a location-targeted upgrade ability: move into range first,
   # then grant the same normal unpack upgrade and use normal placement checks.
   spid='SpecialPower_FR_AIUnpackMCV'+faction;cmd='Command_FR_AIUnpackMCV'+faction
   child(out,'SpecialPowerTemplate',id=spid,TargetType='LOCATION',ReloadTime='1s',MaxCastRange='1000000',Money='0')
   lc=child(out,'LogicCommand',id=cmd,Type='SPECIAL_POWER');child(lc,'SpecialPower').text=spid
   child(bs,'SpecialPower',id='ModuleTag_FR_AIMCVDeployPower',SpecialPowerTemplate=spid,UpdateModuleStartsAttack='True',AvailableAtStart='True')
   original_update=next(m for m in bs if m.tag==t('GiveOrRestoreUpgradeSpecialPower') and m.get('UpgradeToGive')=='Upgrade_UnPack')
   update=copy.deepcopy(original_update);update.set('id','ModuleTag_FR_AIMCVDeployUpdate');update.set('SpecialPowerTemplate',spid);update.set('StartAbilityRange','1');update.set('AbilityAbortRange','1000000');update.set('FaceTarget','False');bs.append(update)
   for m in list(bs):
    if m.tag==t('AISpecialPowerUpdate') and 'UnPack' in m.get('CommandButtonName',''):bs.remove(m)
   yard='AlienDronePlatform' if faction=='Alien' else faction+'ConstructionYard'
   child(bs,'AISpecialPowerUpdate',id='ModuleTag_FR_AIMCVDeployDispatch',CommandButtonName=cmd,SpecialPowerAIType='SPECIAL_POWER_BUILD_CONYARD',SpellMakesAStructure=yard,SpecialPowerRadius='200',UpdateTime='1s',RandomizeTargetLocation='True')
  if '--ocl-controller-seed' in sys.argv:
   child(bs,'OCLUpdate',id='ModuleTag_FR_AIControllerSeed',OCL='OCL_FR_InitController'+faction,MinDelay='1',MaxDelay='1',Amount='1')
  else:
   hook=child(bs,'ObjectCreationUpgrade',id='ModuleTag_FR_AIControllerSeed',ThingToSpawn='FR_AIController'+faction,Permanent='True')
   for upgrade in (['Upgrade_'+difficulty+'AI'+mode for difficulty in ['Easy','Medium','Hard'] for mode in ['MultiPlayer','SinglePlayer']] if native_dispatch and '--diagnostic-unrestricted-seed' not in sys.argv else ['Upgrade_AnyFaction']):child(hook,'TriggeredBy').text=upgrade
   child(hook,'ConflictsWith').text='Upgrade_FR_AIControllerCreated'
   if native_dispatch:
    child(hook,'ConflictsWith').text='Upgrade_FR_CampaignAIBlocked'
    child(hook,'Offset',x='200',y='0',z='0')
  if host_powers:
   for module in controllers[faction][0]:
    if module.tag not in [t('OCLSpecialPower'),t('AISpecialPowerUpdate')]:continue
    copy_module=copy.deepcopy(module);copy_module.set('id','ModuleTag_FR_AIHost_'+module.get('id'))
    bs.append(copy_module)
  save(q,r);changed.append(str(q))
 if '--ocl-controller-seed' in sys.argv:
  for faction in ['GDI','NOD']:
   original=next(x for x in out if x.get('id')=='FR_AIController'+faction)
   for role in ['Offensive','Defensive','Support']:
    clone=copy.deepcopy(original);clone.set('id','FR_AIController'+faction+role);clone.set('CommandSet','FR_AIControllerCommands'+faction+role)
    clone.find(t('AI'))[0].attrib.pop('AILuaEventsList',None)
    behaviors=clone.find(t('Behaviors'))
    if host_powers:child(behaviors,'GrantUpgradeCreate',id='ModuleTag_GrantRole',UpgradeToGrant='Upgrade_FR_AIChoice'+role)
    for m in list(behaviors):
     ident=m.get('id','')
     if any(other in ident for other in ['Offensive','Defensive','Support'] if other!=role):behaviors.remove(m)
    out.append(clone)
    cs=child(out,'LogicCommandSet',id='FR_AIControllerCommands'+faction+role)
    child(cs,'Cmd').text='Command_FR_AI'+faction+role+'Crawler';child(cs,'Cmd').text='Command_FR_AIStartingFunds'+faction
 # A crawler remains deployed for production; it does not auto-pack to chase enemies.
 for faction in ['GDI','NOD']:
  for role in ['Offensive','Defensive','Support']:
   for suffix in (['','_StructureAircraft','_StructureVehicle'] if role=='Support' else ['','_Deployed']):
    deployed=bool(suffix)
    p,r=editable(assets/('GameObject_'+faction+role+'Crawler'+suffix+'.xml'));bs=r[0].find(t('Behaviors'))
    for m in list(bs):
     if m.tag==t('AISpecialPowerUpdate') and 'Pack' in m.get('CommandButtonName',''):
      if deployed or (role=='Support' and m.get('CommandButtonName','').endswith('_Vehicle')):bs.remove(m)
      else:m.set('SpecialPowerAIType','SPECIAL_POWER_BUILD_CONYARD');m.set('UpdateTime','3s')
    if deployed and paid_research:
     category={'Offensive':'Vehicle','Defensive':'Infantry','Support':'Aircraft'}[role]
     uplink='Upgrade_FSC_'+faction+('OrbitalCommandUplink_' if faction=='GDI' else 'SubterraneanOperationsUplink_')+category
     for stage,upgrade in [('Uplink',uplink),('Weapons','Upgrade_FSC_'+faction+'Weaponized'+role+'Crawlers')]:
      definition=E.parse(assets/('UpgradeTemplate_'+upgrade+'.xml')).getroot()[0]
      spid='SpecialPower_FR_AIResearch'+faction+role+stage;cmd='Command_FR_AIResearch'+faction+role+stage
      if spid not in research_defined:
       sp=child(out,'SpecialPowerTemplate',id=spid,TargetType='NONE',ReloadTime='30s',Money=str(-int(definition.get('BuildCost'))))
       dep=child(sp,'GameDependency')
       for conflict in ['Upgrade_FR_CampaignAIBlocked',upgrade]:child(dep,'ForbiddenUpgrade').text=conflict
       if stage=='Weapons':child(dep,'NeededUpgrade').text=uplink
       child(child(out,'LogicCommand',id=cmd,Type='SPECIAL_POWER'),'SpecialPower').text=spid
       timer='FR_AIResearchTimer'+faction+role+stage;granter='FR_AIResearchGrant'+faction+role+stage
       start='OCL_FR_AIResearchStart'+faction+role+stage;finish='OCL_FR_AIResearchFinish'+faction+role+stage
       for ident,life,give in [(timer,str(float(definition.get('BuildTime').removesuffix('s'))+1)+'s',False),(granter,'2s',True)]:
        obj=child(out,'GameObject',id=ident,Side=faction,EditorSorting='SYSTEM',KindOf='IMMOBILE UNATTACKABLE NO_COLLIDE NOT_AUTOACQUIRABLE IGNORE_FOR_VICTORY IGNORED_IN_FINDPOSITIONAROUND',CommandPoints='0')
        helper=child(obj,'Behaviors')
        child(helper,'LifetimeUpdate',id='ModuleTag_Lifetime',MinLifetime=life,MaxLifetime=life,DeathType='NONE')
        child(child(helper,'DestroyDie',id='ModuleTag_Cleanup'),'DieMuxData',DeathTypes='ALL')
        if give:child(helper,'GrantUpgradeCreate',id='ModuleTag_Grant',UpgradeToGrant=upgrade,GiveOnBuildComplete='False')
        else:
         delay=str(round(float(definition.get('BuildTime').removesuffix('s'))*1000))
         child(helper,'OCLUpdate',id='ModuleTag_FinishResearch',OCL=finish,MinDelay=delay,MaxDelay=delay,Amount='1')
        child(child(obj,'Body'),'ActiveBody',id='ModuleTag_Body',MaxHealth='1')
       for ident,target in [(start,timer),(finish,granter)]:
        nugget=child(child(out,'ObjectCreationList',id=ident),'CreateObject',Count='1',Disposition='LIKE_EXISTING',Options='IGNORE_COMMANDPOINT_LIMIT')
        child(nugget,'CreateObject').text=target
       research_defined.add(spid)
      prefix='ModuleTag_FR_AIResearch'+stage
      child(bs,'OCLSpecialPower',id=prefix+'Power',SpecialPowerTemplate=spid,OCL='OCL_FR_AIResearchStart'+faction+role+stage,CreateLocation='USE_OWNER_OBJECT',AvailableAtStart='True')
      child(bs,'AISpecialPowerUpdate',id=prefix+'Dispatch',CommandButtonName=cmd,SpecialPowerAIType='SPECIAL_POWER_BUILD_CONYARD',UpdateTime='3s',RandomizeTargetLocation='False')
    save(p,r);changed.append(str(p))
 # Native factory unlock research selection. BuildCost and BuildTime remain unchanged.
 for p in assets.glob('UpgradeTemplate_*.xml'):
  if not any(s in p.stem for s in ['OrbitalCommandUplink_','SubterraneanOperationsUplink_','WeaponizedOffensiveCrawlers','WeaponizedDefensiveCrawlers','WeaponizedSupportCrawlers']):continue
  q,r=editable(p);r[0].set('SkirmishAIHeuristic','IGNORE' if paid_research else ('IMPORTANT' if 'Weaponized' in p.stem else 'FACTORY_UNITUNLOCK'));save(q,r);changed.append(str(q))
 if factory_variants:
  for faction in ['GDI','NOD']:
   for role in ['Offensive','Defensive','Support']:
    suffix='_StructureAircraft' if role=='Support' else '_Deployed'
    p=assets/('GameObject_'+faction+role+'Crawler'+suffix+'.xml')
    if kw:
     rel=p.relative_to(root/'_Build').as_posix();p=root/'_Build'/conversion.get(rel,rel)
    clone=copy.deepcopy(E.parse(p).getroot()[0]);original=clone.get('id');clone.set('id','FR_AI_'+original)
    kinds=[k for k in clone.get('KindOf').split() if k not in ['CONSTRUCTION_YARD','FS_BASE_DEFENSE']]
    if role=='Defensive' and 'FS_BARRACKS' not in kinds:kinds.append('FS_BARRACKS')
    clone.set('KindOf',' '.join(kinds));out.append(clone)
    ocl=next(e for e in out if e.get('id')=='OCL_FR_AI'+faction+role+'Crawler')
    nodes=[n for n in ocl.findall('./{*}CreateObject/{*}CreateObject') if n.text==original]
    assert len(nodes)==1,(faction,role,original)
    nodes[0].text=clone.get('id')
 # This callback runs on providers, but only native AI modules use the hidden
 # powers. No human command gets a random-choice requirement.
 scripts=source/'data/scripts';lp=scripts/'scripts.lua';xp=scripts/'scriptevents.xml'
 for p in [lp,xp]:
  if not (backup/p.name).exists():(backup/p.name).write_bytes(p.read_bytes())
 lua=(backup/lp.name).read_bytes().decode('utf-8-sig')
 lua+='\n-- AI choice uses the synchronized simulation RNG.\nfunction FR_OnChooseCrawler(self)\n local choices = {"Upgrade_FR_AIChoiceOffensive", "Upgrade_FR_AIChoiceDefensive", "Upgrade_FR_AIChoiceSupport"}\n local index = floor(GetRandomNumber() * 3) + 1\n if index > 3 then index = 3 end\n ObjectGrantUpgrade(self, choices[index])\nend\n'
 lp.write_bytes(lua.encode('utf-8'));events=E.fromstring((backup/xp.name).read_bytes());ns=events.tag.split('}')[0]+'}'
 eventlist=E.SubElement(events,ns+'EventList',Name='FR_RandomCrawlerChoice');E.SubElement(eventlist,ns+'EventHandler',EventName='OnCreated',ScriptFunctionName='FR_OnChooseCrawler')
 E.register_namespace('',ns[1:-1]);E.indent(events,space='  ');xp.write_bytes(b'<?xml version="1.0"?>\r\n'+E.tostring(events,encoding='utf-8'))
 E.register_namespace('',N)
 changed.extend([str(lp),str(xp)])
 target=source/('kw-generated/CrawlerAI.xml' if kw else 'CrawlerAI.xml');save(target,out)
 report={'project':str(root),'changed_existing_files':changed,'generated':str(target),'native_ai_modules_added':True,'random_choice_callback_required':'FR_OnChooseCrawler','campaign_blocker_requires_map_insertion':True,'compiled':False,'live_verified':False,'native_upgrade_dispatch':native_dispatch,'diagnostic_unrestricted_seed':'--diagnostic-unrestricted-seed' in sys.argv}
 report.update(ocl_controller_seed='--ocl-controller-seed' in sys.argv,host_ai_powers=host_powers,ai_start_unpack=force_ai_unpack,native_paid_research=paid_research,ai_factory_variants=factory_variants)
 (root/('reports/crawler-ai-authoring.json' if kw else '_AddonBuild/reports/crawler-ai-authoring.json')).write_text(json.dumps(report,indent=2),encoding='utf-8');return report
if __name__=='__main__':
 if '--write' not in sys.argv:raise SystemExit('Pass --write after inspecting generator. Adds source only; does not deploy.')
 if '--rebuild-legacy-stage' not in sys.argv:
  for report in [F/'reports/crawler-ai-authoring.json',P/'Tiberium_Noon_TW/_AddonBuild/reports/crawler-ai-authoring.json']:
   if report.exists() and json.loads(report.read_text()).get('army_scaled_startup_polling_removed'):
    raise SystemExit('Current source includes follow-up 034. This legacy generator alone would restore retired polling. Compile the prepared source, or deliberately pass --rebuild-legacy-stage and replay the documented follow-up transformations.')
 for root,kw in [(F,True),(P/'Tiberium_Noon_TW',False)]:
  report=author(root,kw);print(root.name,len(report['changed_existing_files']),'source definitions authored')
