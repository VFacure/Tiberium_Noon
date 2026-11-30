"""Shared authoring helpers for the staged progression/Remote Uplink revision."""
from pathlib import Path
import json,copy,xml.etree.ElementTree as E
from extend_host_roster import load_host
B=Path(__file__).resolve().parents[1];NS='uri:ea.com:eala:asset';E.register_namespace('',NS);t=lambda x:'{'+NS+'}'+x
D=load_host();paths={};mod=E.parse(B/'source/mod.xml');inc=mod.find(t('Includes'));changed=set()
for item in inc:
 if item.get('type')!='all':continue
 p=B/'source'/item.get('source')
 if not p.name.startswith(('GameObject_','LogicCommand','UpgradeTemplate_','AttributeModifier_','WeaponTemplate_','ExperienceLevelTemplate_','ObjectCreationList_','SpecialPowerTemplate_','UnitAbilityButtonTemplateStore_','PlayerPowerButtonTemplateStore_')):continue
 for e in E.parse(p).getroot():
  if e.get('id'):key=e.tag.split('}')[-1]+':'+e.get('id');D[key]=e;paths[key]=p
cfg=json.loads((B/'roster.json').read_text())
def mark(e):
 key=e.tag.split('}')[-1]+':'+e.get('id');D[key]=e;changed.add(key);return e
def new(kind,name,**attrs):return mark(E.Element(t(kind),{'id':name,**attrs}))
def child(e,kind,text=None,**attrs):
 c=E.SubElement(e,t(kind),attrs);c.text=text;return c
def upgrade(name,kind='PLAYER',**attrs):return new('UpgradeTemplate',name,Type=kind,BuildCost='0',BuildTime='0s',Options='DO_NOT_TRANSFER',**attrs)
def system(name):
 e=new('GameObject',name,Side='Neutral',EditorSorting='SYSTEM',KindOf='IMMOBILE UNATTACKABLE NO_COLLIDE NOT_AUTOACQUIRABLE IGNORE_FOR_VICTORY',CommandPoints='0')
 child(e,'Behaviors');child(child(e,'Body'),'HighlanderBody',id='ModuleTag_Body',MaxHealth='1');child(child(e,'AI'),'AIUpdate',id='ModuleTag_AI',AutoAcquireEnemiesWhenIdle='NO');child(e,'VisionInfo',VisionRange='0',ShroudClearingRange='0');return e
def save(phase,details):
 for key in sorted(changed):
  e=D[key];p=paths.get(key,B/'source/assets'/(key.replace(':','_')+'.xml'));root=E.Element(t('AssetDeclaration'));root.append(e);E.indent(root,space='  ');E.ElementTree(root).write(p,encoding='utf-8',xml_declaration=True)
  rel=p.relative_to(B/'source').as_posix()
  if not any(x.get('source')==rel for x in inc):child(inc,'Include',type='all',source=rel)
 E.indent(mod,space='  ');mod.write(B/'source/mod.xml',encoding='utf-8',xml_declaration=True)
 (B/'roster.json').write_text(json.dumps(cfg,indent=2),encoding='utf-8')
 ledger=B/'reports/progression-changes-037.json';old=json.loads(ledger.read_text()) if ledger.exists() else {'build':'compile-037','phases':{},'changed_assets':[]}
 old['phases'][phase]=details;old['changed_assets']=sorted(set(old['changed_assets'])|changed);ledger.write_text(json.dumps(old,indent=2),encoding='utf-8')
 print(json.dumps({'phase':phase,'changed_assets':len(changed),**details},indent=2))
