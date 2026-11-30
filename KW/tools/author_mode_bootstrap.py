"""Ensure tactical players receive the same one-use free/supply choices without an MCV."""
from pathlib import Path
import sys,json,copy,xml.etree.ElementTree as E
sys.dont_write_bytecode=True;F=Path(__file__).resolve().parents[1];B=F/'_Build';N='uri:ea.com:eala:asset';E.register_namespace('',N);t=lambda x:'{'+N+'}'+x
ix=json.loads((B/'inputs/tw-golden-index.json').read_text());conv=json.loads((B/'reports/source-conversion-map.json').read_text())
def source(key):
 rel=ix[key]['file'];root=E.parse(B/conv.get(rel,rel)).getroot();return copy.deepcopy(next(e for e in root if e.get('id')==key.split(':',1)[1]))
root=E.Element(t('AssetDeclaration'));boot=E.SubElement(root,t('ObjectCreationList'),id='FR_OCL_EnsureTacticalChoices');rows=[]
for family in ['GDI','NOD','Alien']:
 marker='Upgrade_FR_FreeChoiceProviderCreated'+family
 E.SubElement(root,t('UpgradeTemplate'),id=marker,Type='PLAYER',BuildTime='0s',BuildCost='0')
 provider=source('GameObject:FSC_FreeCrawlerProvider'+family);beh=provider.find(t('Behaviors'));assert 'IGNORE_FOR_VICTORY' in provider.get('KindOf','').split()
 E.SubElement(beh,t('GrantUpgradeCreate'),id='ModuleTag_FR_FreeProviderPresent',UpgradeToGrant=marker);root.append(provider)
 free=source('ObjectCreationList:OCL_FSC_CreateFreeProvider'+family)
 for create in free:
  if create.tag!=t('CreateObject'):continue
  E.SubElement(create,t('ForbiddenUpgrade')).text=marker
  entry=copy.deepcopy(create);E.SubElement(entry,t('RequiredUpgrade')).text='Upgrade_'+family+'Faction';boot.append(entry)
 root.append(free)
 supply=source('ObjectCreationList:OCL_FSC_CreateSupplyProvider'+family)
 for create in supply:
  if create.tag!=t('CreateObject'):continue
  entry=copy.deepcopy(create);E.SubElement(entry,t('RequiredUpgrade')).text='Upgrade_'+family+'Faction';boot.append(entry)
 rows.append({'family':family,'required_faction_upgrade':'Upgrade_'+family+'Faction','free_provider':'FSC_FreeCrawlerProvider'+family,'free_deduplication_upgrade':marker,'supply_provider':'FSC_EmergencyRequisitionsProvider'+family})
helper=E.SubElement(root,t('GameObject'),id='FR_TacticalChoiceBootstrap',KindOf='IMMOBILE UNATTACKABLE NO_COLLIDE NOT_AUTOACQUIRABLE IGNORE_FOR_VICTORY',Side='Neutral',EditorSorting='SYSTEM',CommandPoints='0')
hb=E.SubElement(helper,t('Behaviors'));E.SubElement(hb,t('OCLUpdate'),id='ModuleTag_EnsureChoices',OCL='FR_OCL_EnsureTacticalChoices',MinDelay='1',MaxDelay='1',Amount='1');E.SubElement(hb,t('LifetimeUpdate'),id='ModuleTag_Expire',MinLifetime='0.2s',MaxLifetime='0.2s',DeathType='NONE');E.SubElement(E.SubElement(hb,t('DestroyDie'),id='ModuleTag_Destroy'),t('DieMuxData'),DeathTypes='ALL')
E.SubElement(E.SubElement(helper,t('Body')),t('ActiveBody'),id='ModuleTag_Body',MaxHealth='1',InitialHealth='1');E.SubElement(E.SubElement(helper,t('AI')),t('AIUpdate'),id='ModuleTag_AI',AutoAcquireEnemiesWhenIdle='NO');E.SubElement(helper,t('VisionInfo'),VisionRange='0',ShroudClearingRange='0')
spell=source('GameObject:PlayerSpellBook');beh=spell.find(t('Behaviors'));hook=E.SubElement(beh,t('ObjectCreationUpgrade'),id='ModuleTag_FR_TacticalChoices',ThingToSpawn='FR_TacticalChoiceBootstrap');E.SubElement(hook,t('TriggeredBy')).text='Upgrade_AnyFaction';root.append(spell)
E.indent(root,space='  ');out=B/'source/kw-generated/ModeBootstrap.xml';out.write_bytes(E.tostring(root,encoding='utf-8',xml_declaration=True))
report={'file':str(out.relative_to(B)),'families':rows,'bootstrap_host':'PlayerSpellBook','host_hook':'ObjectCreationUpgrade, matching the working KW Resonance multiplayer spellbook mechanism','one_shot_update':True,'temporary_helper_lifetime_seconds':0.2,'existing_mcv_and_campaign_entry_points_retained':True,'free_choice_and_supply_spent_flags_unchanged':True,'provider_victory_flags_preserved':True,'research_or_combat_values_changed':False,'purpose':'Global Conquest battles can start with a strike force and no MCV. Campaign uses explicit map providers as well; the shared markers prevent duplicate free providers.','compiled':False}
(B/'reports/mode-bootstrap-authoring.json').write_text(json.dumps(report,indent=2));print('Authored tactical no-MCV bootstrap:',len(root),'assets, three faction gates and shared one-use/deduplication state')
