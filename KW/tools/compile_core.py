"""Compile the isolated KW gameplay/media source; no packaging of partial candidates."""
from pathlib import Path
import sys,json,subprocess,os,xml.etree.ElementTree as E,datetime
sys.dont_write_bytecode=True;F=Path(__file__).resolve().parents[1];B=F/'_Build';N='uri:ea.com:eala:asset';E.register_namespace('',N);t=lambda s:'{'+N+'}'+s
C37_REMOVED={'UpgradeTemplate:Upgrade_GDIAirSupremacy','LogicCommand:Command_PurchaseUpgradeGDIAirSupremacy'}  # C-37: Air Supremacy removed (docs/TECH_COVERAGE_IMPLEMENTED.md)
C43_REMOVED={'GameObject:NODMantis','LogicCommand:Command_ConstructNODMantis'}|{'ExperienceLevelTemplate:NODMantisExperienceLevel_%d'%i for i in range(1,5)}  # C-43 B: the aerial Mantis (duplicate of the Harpy) is deleted (docs/BALANCE_0.1.10.md)
index=json.loads((B/'inputs/tw-golden-index.json').read_text());files=sorted({row['file'] for k,row in index.items() if not k.startswith(('UnitAbilityButtonTemplateStore:','PlayerPowerButtonTemplateStore:')) and k not in C37_REMOVED and k not in C43_REMOVED})
import re
overlay_path=B/'source/kw-generated/OpeningPlans.xml'  # C-23: AI opening plans (crawler dispatch orders) replace the stock plans of the same id
overlay_plans=set(re.findall(r'<SkirmishOpeningMove id="([^"]+)"',overlay_path.read_text(encoding='utf-8'))) if overlay_path.exists() else set()
shell_exclusions={'OnDemandTextureImage:MainMenuLogoKane','OnDemandTextureImage:MainMenuLogo','OnDemandTextureImage:DemoMainMenuCnc3Logo'}
conversion=json.loads((B/'reports/source-conversion-map.json').read_text()) if (B/'reports/source-conversion-map.json').exists() else {}
root=E.Element(t('AssetDeclaration'));inc=E.SubElement(root,t('Includes'))
for ref in ['global.xml','static.xml']:E.SubElement(inc,t('Include'),type='reference',source=ref)
for rel in files:
 p=B/conversion.get(rel,rel);E.SubElement(inc,t('Include'),type='all',source=os.path.relpath(p,B/'source').replace('\\','/'))
if '--full' in sys.argv:
 native_audio={r['asset']:r['file'] for r in json.loads((B/'reports/native-audio-inputs.json').read_text())['assets']}
 extra=[]
 for p in sorted((B/'recovered-native').rglob('*.xml')):
  kind=p.parent.name;ident=p.stem;key=kind+':'+ident
  if key in index or key in shell_exclusions or (kind=='SkirmishOpeningMove' and ident in overlay_plans):continue
  if kind=='AIPersonalityDefinition' and re.match(r'^(1[0-9]|2[01])(GDI|NOD|Alien|Random)\w*_FS$',ident):continue  # C-39: Firestorm skirmish personalities dropped; the five vanilla ids carry the reworks (kw-generated/SubfactionAI.xml)
  actual=B/native_audio[key] if key in native_audio else B/conversion.get(str(p.relative_to(B)),str(p.relative_to(B)))
  extra.append(actual)
 for p in extra:E.SubElement(inc,t('Include'),type='all',source=os.path.relpath(p,B/'source').replace('\\','/'))
 print('Added',len(extra),'native declarations',flush=True)
for rel in ['assets/ArmorTemplate_GenericWalkerArmor_GDIMastodon.xml']:E.SubElement(inc,t('Include'),type='all',source=rel)  # balance port: new armor absent from the frozen golden index
E.SubElement(inc,t('Include'),type='all',source='kw-generated/ButtonTemplates.xml')
if (B/'source/kw-generated/CrawlerAI.xml').exists():E.SubElement(inc,t('Include'),type='all',source='kw-generated/CrawlerAI.xml')
if overlay_plans:E.SubElement(inc,t('Include'),type='all',source='kw-generated/OpeningPlans.xml')
if (B/'source/kw-generated/TechCoverageC37.xml').exists():E.SubElement(inc,t('Include'),type='all',source='kw-generated/TechCoverageC37.xml')  # C-37: weapon variants, Zone Enforcer command set
if (B/'source/kw-generated/TweaksC43.xml').exists():E.SubElement(inc,t('Include'),type='all',source='kw-generated/TweaksC43.xml')  # C-43: ground Mantis build command, Scrin requisition money
if (B/'source/kw-generated/SubfactionUpgradesC46.xml').exists():E.SubElement(inc,t('Include'),type='all',source='kw-generated/SubfactionUpgradesC46.xml')  # C-46: the nine themed uplinks
if (B/'source/kw-generated/SubfactionAI.xml').exists():E.SubElement(inc,t('Include'),type='all',source='kw-generated/SubfactionAI.xml')  # C-34: family skirmish AI on the subfaction sides
E.indent(root,space='  ');entry=B/'source/Static.xml';entry.write_bytes(E.tostring(root,encoding='utf-8',xml_declaration=True))
name=sys.argv[1] if len(sys.argv)>1 else 'compile-core-001';out=B/name;out.mkdir(exist_ok=True);assert not (out/'exit-code.json').exists(),'Use a fresh build name'
args=[str(B/'tools/runner/KwBuild.exe'),str(entry),str(out),'static_common_2.manifest,'+str(B/'reference/compiler-union.manifest')]
(out/'arguments.json').write_text(json.dumps(args,indent=2));env=dict(os.environ,TEMP=str(B/'tools/temp'),TMP=str(B/'tools/temp'));(B/'tools/temp').mkdir(exist_ok=True)
print('Compiling',len(files),'source files plus converted UI to',name,flush=True)
with (out/'build.log').open('w') as log,(out/'errors.log').open('w') as err:r=subprocess.run(args,cwd=B/'tools/runner',env=env,stdout=log,stderr=err)
(out/'exit-code.json').write_text(json.dumps({'exit_code':r.returncode,'source_files':len(files),'games_launched':False,'partial_candidate_not_release':True,'finished_at':datetime.datetime.now().astimezone().isoformat()},indent=2));print('Compiler exit',r.returncode,flush=True);print((out/'errors.log').read_text()[-5000:],flush=True);sys.exit(r.returncode)
