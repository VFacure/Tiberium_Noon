"""Create a link-time identity catalogue; it is never a distributable runtime stream."""
from pathlib import Path
import sys,struct,json,xml.etree.ElementTree as E
sys.dont_write_bytecode=True;F=Path(__file__).resolve().parents[1];B=F/'_Build';sys.path.insert(0,str(F/'tools'));from manifest import read_manifest
assets={};header=None
for p in sorted((B/'reference/KW').glob('*.manifest')):
 h,rows=read_manifest(p)
 if p.name=='1.2_patch2__data_static_common_2.manifest':header=h
 for a in rows:assets[(a['type_id'],a['instance_id'])]=a
kwkeys=set(assets)
for p in [B/'inputs/firestorm-native-data/mod.manifest']:
 for a in read_manifest(p)[1]:assets.setdefault((a['type_id'],a['instance_id']),a)
sys.path.insert(0,str(F.parent/'_shared'));from asset_paths import resonance  # the shared asset library (TIBERIUM_NOON_ASSETS)
tw_refs=sorted(resonance('Unpack/references/TW').glob('*.manifest'));assert tw_refs,'TW reference manifests missing: run _shared/clone_assets.py resonance-unpacked (see BUILDING.md)'
for p in tw_refs:
 for a in read_manifest(p)[1]:assets.setdefault((a['type_id'],a['instance_id']),a)
mode_only='--modes' in sys.argv
if mode_only:
 core_source=B/sys.argv[sys.argv.index('--core')+1]/'Static_mod.manifest' if '--core' in sys.argv else B/'candidate/data/static_mod.manifest'
 for a in read_manifest(core_source)[1]:assets[(a['type_id'],a['instance_id'])]=a
portable=set(json.loads((B/'reports/native-binary-portability-candidates.json').read_text())['assets'])
compiled=set() if mode_only else set(json.loads((B/'inputs/tw-golden-index.json').read_text()))
if not mode_only:compiled.update(p.parent.name+':'+p.stem for p in (B/'recovered-native').rglob('*.xml'))
generated=['StrategicRecruitment.xml','CampaignArmyAliases.xml','CampaignStructureAliases.xml','ModeBootstrap.xml'] if mode_only else ['ButtonTemplates.xml']
for file in generated:compiled.update(e.tag.split('}')[-1]+':'+e.get('id') for e in E.parse(B/'source/kw-generated'/file).getroot() if e.get('id'))
compiled.difference_update({'OnDemandTextureImage:MainMenuLogoKane','OnDemandTextureImage:MainMenuLogo','OnDemandTextureImage:DemoMainMenuCnc3Logo'})
# Every external identity precedes assets being compiled. The compiler cannot
# move an external asset because it has no local payload; stock runtime streams
# load before the mod. This catalogue is NEVER a distributable runtime stream.
rows=[a for a in assets.values() if a['name'] not in compiled]+[a for a in assets.values() if a['name'] in compiled];names=bytearray();sources=bytearray(b'\0');entries=[]
for a in rows:
 off=len(names);names.extend(a['name'].encode()+b'\0');entries.append(struct.pack('<11I',int(a['type_id'],16),int(a['instance_id'],16),int(a['type_hash'],16),int(a['instance_hash'],16),0,0,off,0,0,0,0))
refs=b'\x01static_common_2.manifest\0\x01global_common_2.manifest\0';raw=struct.pack('<BBH11I',0,1,5,header['checksum'],header['types_hash'],len(entries),0,0,0,0,0,len(refs),len(names),len(sources))+b''.join(entries)+refs+names+sources
out=B/('reference/compiler-modes.manifest' if mode_only else 'reference/compiler-union.manifest');out.write_bytes(raw);assert len(read_manifest(out)[1])==len(rows)
(B/('reports/compiler-mode-identity-catalogue.json' if mode_only else 'reports/compiler-identity-catalogue.json')).write_text(json.dumps({'assets':len(rows),'kw_assets':len(kwkeys),'additional_tw_identities':len(rows)-len(kwkeys),'runtime_stream':False,'note':'Only names/types for compile-time linking. Every final runtime reference still requires a real KW-compatible payload or stock runtime asset.'},indent=2));print('Compile identity catalogue',len(rows),'assets')
