"""Expose three Firestorm factions while preserving KW mission faction identities."""
from pathlib import Path
import sys,re,json,copy,xml.etree.ElementTree as E
sys.dont_write_bytecode=True;F=Path(__file__).resolve().parents[1];B=F/'_Build';N='uri:ea.com:eala:asset';E.register_namespace('',N)
def decode(p):
 raw=p.read_bytes()
 try:return raw.decode('utf-8-sig')
 except UnicodeDecodeError:return raw.decode('cp1252')
def blocks(text):
 out={}
 for m in re.finditer(r'(?ims)^PlayerTemplate\s+(\w+)\s*\n(.*?)^End\s*$',text):
  fields={}
  for line in m[2].splitlines():
   s=line.split(';',1)[0].strip()
   if '=' in s:
    key,value=s.split('=',1);fields[key.strip().lower()]=(key.strip(),value.strip())
  out[m[1]]={'fields':fields}
 return out
native=blocks(decode(B/'inputs/kw-sidecars/data/ini/playertemplate.ini'));firestorm=blocks(decode(B/'source/data/ini/playertemplate.ini'));assert len(native)>=14 and len(firestorm)>=8
families={'GDI':['GDI','SteelTalons','ZOCOM'],'NOD':['NOD','BlackHand','MarkedOfKane'],'Alien':['Alien','Reaper17','Traveler59']}
gameplay={'side','playableside','startmoney','maxlevelmp','maxlevelsp','startingbuilding','purchasesciencecommandset','purchasesciencecommandsetmp','defaultplayeraitype','initialupgrades','resourcemodifierobjectfilter','resourcemodifiervalues','moneycapsp','moneycapmp','spellbook','spellbookmp','preferredcolor','preferredcampaignradarcolor'}
changes=[];aliasroot=E.Element('{'+N+'}AssetDeclaration');ix=json.loads((B/'inputs/tw-golden-index.json').read_text())
def army(family):
 key='ArmyDefinition:'+family+'Army';p=B/ix[key]['file'] if key in ix else B/'recovered-native/ArmyDefinition'/(family+'Army.xml')
 # ArmyDefinition is KW strategic/AI glue absent from the TW source catalogue.
 # Preserve native main-faction rules when no Firestorm definition exists.
 if not p.exists():p=B/'stock-mode-assets/ArmyDefinition'/(family+'Army.xml')
 return next(e for e in E.parse(p).getroot() if e.get('id')==family+'Army')
for family,members in families.items():
 source=firestorm['Faction'+family]['fields']
 for member in members:
  name='Faction'+member;target=native[name]['fields'];old=copy.deepcopy(target);oldside=target['side'][1]
  for key in list(target):
   if key.startswith('startingunit'):del target[key]
  for key,value in source.items():
   if key in gameplay:target[key]=value
  # Subfactions restored: every faction template is selectable. KW's skirmish/lobby Side list shows one
  # entry per Side (live-proven, C-34), so each subfaction KEEPS its native Side, as stock KW does. It plays
  # its family's gameplay through the template (starting building, spells, AI type, upgrades) and gets its
  # family's skirmish AI from tools/author_subfaction_ai.py (the only side-keyed AI assets).
  target['playableside']=('PlayableSide','Yes')
  if member!=family:
   # The main-family upgrade enables the main family's mechanics; the subfaction upgrade is kept.
   target['side']=('Side',oldside)
   upgrades=list(dict.fromkeys(old.get('initialupgrades',('', ''))[1].split()+source.get('initialupgrades',('', ''))[1].split()))
   target['initialupgrades']=('InitialUpgrades',' '.join(upgrades))
   a=copy.deepcopy(army(family));a.set('id',member+'Army');a.set('Side',oldside);aliasroot.append(a)
  changes.append({'template':name,'family':family,'playable':member==family,'native_side':oldside,'side':target['side'][1],'starting_building':target.get('startingbuilding',('', ''))[1],'initial_upgrades':target['initialupgrades'][1]})
text='; Tiberium Noon: three main factions and six subfactions on their own Side; each subfaction plays its main family.\n\n'
for name,record in native.items():text+='PlayerTemplate '+name+'\n'+''.join('    '+key+' = '+value+'\n' for key,value in record['fields'].values())+'End\n\n'
out=B/'candidate/data/ini/playertemplate.ini';out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(text.encode('cp1252'))
check=blocks(text);playable=[name for name,r in check.items() if r['fields'].get('playableside',('', 'No'))[1].lower()=='yes'];assert set(playable)=={'Faction'+m for ms in families.values() for m in ms},playable
assert set(native)<=set(check),'Dropped a native campaign/system faction'
E.indent(aliasroot,space='  ');ap=B/'source/kw-generated/CampaignArmyAliases.xml';ap.write_bytes(E.tostring(aliasroot,encoding='utf-8',xml_declaration=True));assert len(aliasroot)==6
report={'file':str(out.relative_to(B)),'changes':changes,'playable_factions':playable,'native_faction_templates_preserved':len(check),'hidden_campaign_army_aliases':6,'army_alias_source':str(ap.relative_to(B)),'native_front_end_images_and_music_preserved':True,'army_aliases_compiled':False}
(B/'reports/kw-player-template-authoring.json').write_text(json.dumps(report,indent=2));sides=[check[n]['fields']['side'][1].lower() for n in playable];assert len(set(sides))==len(sides),('KW lists one faction per Side',sides)
print('Authored nine playable factions (six subfactions on their own Side, family gameplay) and six army aliases; system templates',len(check))
