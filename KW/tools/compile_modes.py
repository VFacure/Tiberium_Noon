"""Compile KW-only mode glue separately, reusing the validated full core/media."""
from pathlib import Path
import sys,json,subprocess,os,xml.etree.ElementTree as E,datetime
sys.dont_write_bytecode=True;F=Path(__file__).resolve().parents[1];B=F/'_Build';N='uri:ea.com:eala:asset';E.register_namespace('',N);t=lambda x:'{'+N+'}'+x
name=sys.argv[1] if len(sys.argv)>1 else 'compile-modes-001';out=B/name;out.mkdir(exist_ok=True);assert not (out/'exit-code.json').exists(),'Use a fresh build name'
files=['kw-generated/'+f for f in ['StrategicRecruitment.xml','CampaignArmyAliases.xml','CampaignStructureAliases.xml','ModeBootstrap.xml']];root=E.Element(t('AssetDeclaration'));includes=E.SubElement(root,t('Includes'))
for ref in ['global.xml','static.xml']:E.SubElement(includes,t('Include'),type='reference',source=ref)
for file in files:E.SubElement(includes,t('Include'),type='all',source=file)
entry=B/'source/ModeDefinitions.xml';E.indent(root,space='  ');entry.write_bytes(E.tostring(root,encoding='utf-8',xml_declaration=True));args=[str(B/'tools/runner/KwBuild.exe'),str(entry),str(out),'static_common_2.manifest,'+str(B/'reference/compiler-modes.manifest')]
(out/'arguments.json').write_text(json.dumps(args,indent=2));env=dict(os.environ,TEMP=str(B/'tools/temp'),TMP=str(B/'tools/temp'))
with (out/'build.log').open('w') as log,(out/'errors.log').open('w') as err:r=subprocess.run(args,cwd=B/'tools/runner',env=env,stdout=log,stderr=err)
(out/'exit-code.json').write_text(json.dumps({'exit_code':r.returncode,'files':files,'games_launched':False,'finished_at':datetime.datetime.now().astimezone().isoformat()},indent=2));print('Mode compilation exit',r.returncode);print((out/'errors.log').read_text()[-2000:]);sys.exit(r.returncode)
