"""Export runtime and the complete prepared source/media build inputs."""
from pathlib import Path
import sys,json,zipfile,hashlib,datetime,os,argparse,re
sys.dont_write_bytecode=True
F=Path(__file__).resolve().parents[1];B=F/'_Build'
parser=argparse.ArgumentParser();parser.add_argument('--version',default='1.0.0');parser.add_argument('--candidate',action='store_true');args=parser.parse_args()
version=args.version;assert re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*',version),version
package=json.loads((B/'reports/package-validation.json').read_text())
if package['core_build'].startswith('compile-ai-'):
 assert args.candidate,'AI runtime is not accepted: use an explicit --candidate export'
if args.candidate:assert version!='1.0.0','Preserve the published baseline version'
out=F/'dist'/('candidates/'+version if args.candidate else '');out.mkdir(parents=True,exist_ok=True)
metadata=out if args.candidate else F
archive=(B/'ai-candidates'/package['archive']) if args.candidate else F/package['archive']

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(4*1024*1024),b''):h.update(block)
    return h.hexdigest()
assert sha(archive)==package['sha256']
# The launcher reads the skudef file name as <mod name>_<mod version>, so the name holds no underscore.
sku='Tiberium Noon_'+json.loads((F/'branding.json').read_text(encoding='utf-8'))['version']+'.skudef'
runtime=[archive]+[F/n for n in [sku,'README.md','THIRD_PARTY_ASSETS.md']]
rz=out/f'Tiberium_Noon-{version}.zip'
with zipfile.ZipFile(rz,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=1,allowZip64=True) as z:
    for p in runtime:z.write(p,'Tiberium_Noon.big' if p==archive else p.name)
print('Runtime ZIP',rz.stat().st_size,'bytes',flush=True)
selected=set()
def add_tree(root,predicate=lambda p:True):
    if root.exists():
        selected.update(p for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts and predicate(p))
for folder in ['source','inputs/tw-golden','inputs/kw-stock-commandsets','recovered-native','stock-mode-assets','portable-media','stock-portable','accepted-portable','reference','ai-baseline','followup-034-baseline','followup-035-baseline','followup-036-game-config-before','ui-followup','battle-hud','tools/runner','tools/python_deps']:
    add_tree(B/folder)
add_tree(B/'reports',lambda p:p.suffix in ['.json','.log','.txt','.tsv'])
add_tree(B/'inputs',lambda p:p.suffix in ['.json','.str','.csf','.manifest'] and not any(s in p.parts for s in ['tw-locale','tw-stock-locale']))
campaigns=json.loads((B/'reports/kw-campaign-patch-validation.json').read_text())['maps']
for m in campaigns:add_tree(B/'campaign-evidence/KW'/m['map'].split('/')[-2])
# Preserve the configured non-stream resources and native campaign overlays.
# The shared stream's metadata is also the prepared mode-linking baseline.
add_tree(B/'candidate',lambda p: p.suffix not in ['.cdata'] and (p.suffix not in ['.bin','.imp','.relo'] or '/maps/' in p.as_posix()))
add_tree(F/'tools',lambda p:p.suffix=='.py');add_tree(F/'reports')
selected.update(p for p in F.iterdir() if p.is_file() and p.suffix in ['.md','.json','.ps1','.cmd','.skudef','.cs','.py'])
selected={p for p in selected if p.name not in ['FULL_SOURCE_INDEX.json','RELEASE_MANIFEST.json','current-test-process.json','current-tw-ai-test-process.json'] and not p.name.startswith('runtime-exceptions-')}
assert not any(p.suffix.lower()=='.big' for p in selected),'Original game BIG must not enter source release'
assert not any(p.name.lower() in ['cnc3ep1.dat','cnc3ep1.exe','cnc3game.dat','cnc3.exe'] for p in selected),'Game executable must not enter source release'
rows=[]
for i,p in enumerate(sorted(selected)):
    rows.append({'file':p.relative_to(F).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
    if i and i%5000==0:print('Indexed prepared input files',i,flush=True)
index={'version':version,'files':rows,'file_count':len(rows),'bytes':sum(r['bytes'] for r in rows),'layout':'Extract at repository root; paths recreate the independently prepared _Build project.','no_game_executable_or_original_game_big':True}
(metadata/'FULL_SOURCE_INDEX.json').write_text(json.dumps(index,indent=2))
sz=out/f'Tiberium_Noon-{version}-prepared-source.zip'
with zipfile.ZipFile(sz,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4,allowZip64=True) as z:
    for i,p in enumerate(sorted(selected)):
        z.write(p,p.relative_to(F).as_posix())
        if i and i%5000==0:print('Archived prepared input files',i,flush=True)
    z.write(metadata/'FULL_SOURCE_INDEX.json','FULL_SOURCE_INDEX.json')
assert rz.stat().st_size<2**31 and sz.stat().st_size<2**31,'Split any release asset over GitHub two-GiB limit'
artifacts=[{'file':p.name,'bytes':p.stat().st_size,'sha256':sha(p)} for p in [rz,sz]]
manifest={'version':version,'created_at':datetime.datetime.now().astimezone().isoformat(),'candidate_not_accepted':args.candidate,'runtime':{'big':'Tiberium_Noon.big','source_archive':package['archive'],'bytes':package['bytes'],'sha256':package['sha256'],'single_big':True},'artifacts':artifacts,'prepared_input_files':len(rows),'source_build':package['core_build'],'mode_build':package['mode_build'],'validation':'See reports/live-smoke-validation.json and README for exact live/offline coverage.'}
(metadata/'RELEASE_MANIFEST.json').write_text(json.dumps(manifest,indent=2))
(out/'SHA256SUMS.txt').write_text(''.join(r['sha256']+'  '+r['file']+'\n' for r in artifacts)+package['sha256']+'  Tiberium_Noon.big\n',encoding='ascii')
print('Prepared source ZIP',sz.stat().st_size,'bytes;',len(rows),'inputs',flush=True)
print(json.dumps(artifacts,indent=2))
