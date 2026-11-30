"""Give hidden KW campaign factories the finalized main-family gameplay.

Keep their original object IDs so native story scripts still find them; they play the main family side.
Never replace KW subfaction combat units by their main-family counterparts.
"""
from pathlib import Path
import sys,json,copy,xml.etree.ElementTree as E
sys.dont_write_bytecode=True
F=Path(__file__).resolve().parents[1];B=F/'_Build'
N='uri:ea.com:eala:asset';E.register_namespace('',N);t=lambda x:'{'+N+'}'+x
ix=json.loads((B/'inputs/tw-golden-index.json').read_text())
conv=json.loads((B/'reports/source-conversion-map.json').read_text())
def source(key):
    rel=ix[key]['file'];r=E.parse(B/conv.get(rel,rel)).getroot()
    return copy.deepcopy(next(e for e in r if e.get('id')==key.split(':',1)[1]))
families={'SteelTalons':'GDI','ZOCOM':'GDI','BlackHand':'NOD','MarkedOfKane':'NOD','Reaper17':'Alien','Traveler59':'Alien'}
special={'SteelTalonsTechCenter':'GDIArmory','Reaper17StasisChamber':'AlienStatisChamber','Reaper17GrowthStimulator':'AlienSporePod'}
def proto_side(obj,family):
    side=obj.get('Side') or family
    assert side.lower()==family.lower(),(obj.get('id'),side,family)
    return side
root=E.Element(t('AssetDeclaration'));rows=[];untouched=[]
for p in sorted((B/'kw-subfaction-recovered/GameObject').glob('*.xml')):
    old=E.parse(p).getroot()[0];name=old.get('id')
    faction=next(f for f in families if name.startswith(f));family=families[faction]
    suffix=name[len(faction):];proto=special.get(name,family+suffix);key='GameObject:'+proto
    kinds=old.get('KindOf','').split()
    # Debris, spawned turret components and story-specific units stay native.
    if (('STRUCTURE' not in kinds and suffix!='MCV') or key not in ix
            or old.get('CommandSet')=='EmptyCommandSet'):
        untouched.append(name);continue
    new=source(key)
    if 'STRUCTURE' in kinds and 'STRUCTURE' not in new.get('KindOf','').split():
        raise AssertionError((name,proto,'structure classification mismatch'))
    # Validate the two non-obvious GDI technology identities by their labels.
    if name=='SteelTalonsTechCenter':
        assert old.findtext(t('DisplayName'))==new.findtext(t('DisplayName'))=='Name:GDITechCenter'
    new.set('id',name)
    # Subfactions play their main family's side, so their objects are the main family's objects in every
    # respect but the id (scripts find them by name) and EquivalentTo.
    new.set('Side',proto_side(new,family))
    for e in list(new.findall(t('EquivalentTo'))):new.remove(e)
    E.SubElement(new,t('EquivalentTo')).text=proto
    root.append(new);rows.append({'object':name,'prototype':proto,'side':new.get('Side'),'commandset':new.get('CommandSet'),'mission_identity_preserved':True})
assert len(rows)>50
out=B/'source/kw-generated/CampaignStructureAliases.xml';E.indent(root,space='  ');out.write_bytes(E.tostring(root,encoding='utf-8',xml_declaration=True))
report={'aliases':rows,'untouched_native_objects':untouched,'combat_unit_aliases_created':False,'mission_local_overrides_require_separate_merge':True,'original_tw_files_modified':False}
(B/'reports/campaign-structure-alias-authoring.json').write_text(json.dumps(report,indent=2))
print('Authored',len(rows),'campaign structure/MCV aliases;',len(untouched),'native objects retained')
