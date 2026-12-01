"""Create and round-trip verify the independent single-BIG KW candidate."""
from pathlib import Path
import sys,json,struct,hashlib,datetime
sys.dont_write_bytecode=True
F=Path(__file__).resolve().parents[1];B=F/'_Build';root=B/'candidate'
from archive_utils import catalog,sha
checks=['gameplay-source-parity-validation.json','command-queue-parity-validation.json','presentation-validation.json','kw-campaign-differential-validation.json']
for name in checks:assert json.loads((B/'reports'/name).read_text())['passed'],name
assembly=json.loads((B/'reports/runtime-assembly-audit.json').read_text());assert not any(assembly[k] for k in ['missing_strong_references','invalid_pointers','cycles'])
assert assembly['mode_build'] and assembly['accepted_hierarchies_preserved']==111
media=json.loads((B/'reports/candidate-media-validation.json').read_text());assert media['audio_files']==5919 and media['all_required_cdata_present']
assert (root/'data/static.version').read_bytes().strip()==b'_mod'
files=sorted(p for p in root.rglob('*') if p.is_file());names=[p.relative_to(root).as_posix() for p in files]
assert len({n.lower() for n in names})==len(names)
assert sum(n.endswith('.map') for n in names)==14
assert not any(n.endswith(('.log','.json','.py','.pkl','.exe','.dll')) for n in names)
start=16+sum(8+len(n.encode('ascii'))+1 for n in names);size=start+sum(p.stat().st_size for p in files);assert size<2**32
# Every build is written to _Build/ai-candidates/<build>.big; tools/deploy_build.py promotes one to KW/build/.
dest=B/'ai-candidates'/(assembly['build'].removesuffix('-core')+'.big')
dest.parent.mkdir(parents=True,exist_ok=True)
pending=dest.with_suffix('.big.pending');offset=start;hashes={}
with pending.open('wb') as f:
    f.write(b'BIG4'+struct.pack('<I',size)+struct.pack('>II',len(files),start))
    for n,p in zip(names,files):f.write(struct.pack('>II',offset,p.stat().st_size)+n.replace('/','\\').encode('ascii')+b'\0');offset+=p.stat().st_size
    for n,p in zip(names,files):
        h=hashlib.sha256()
        with p.open('rb') as g:
            for block in iter(lambda:g.read(4*1024*1024),b''):f.write(block);h.update(block)
        hashes[n]=h.hexdigest()
assert pending.stat().st_size==size
with pending.open('rb') as f:
    rows=catalog(pending);assert len(rows)==len(files)
    for row in rows:
        f.seek(row['offset']);left=row['size'];h=hashlib.sha256()
        while left:
            block=f.read(min(left,4*1024*1024));assert block;h.update(block);left-=len(block)
        assert h.hexdigest()==hashes[row['name']],row['name']
pending.replace(dest)
# The launcher reads the skudef file name as <mod name>_<mod version>, so the name holds no underscore.
sku='Tiberium Noon_'+json.loads((F/'branding.json').read_text(encoding='utf-8'))['version']+'.skudef'
for old in F.glob('*.skudef'):
    if old.name!=sku:old.unlink()
(F/sku).write_bytes(b'mod-game 1.2\r\nadd-big Tiberium_Noon.big\r\n')
report={'archive':dest.name,'bytes':size,'sha256':sha(dest),'entries':len(files),'entry_sha256':hashes,'campaign_maps':14,'requires_original_resonance_archive':False,'requires_firestorm_base_archive':False,'core_build':assembly['build'],'mode_build':assembly['mode_build'],'games_launched':False,'stage':'offline_verified_candidate','created_at':datetime.datetime.now().astimezone().isoformat()}
(B/'reports/package-validation.json').write_text(json.dumps(report,indent=2));print('Packaged and independently re-read',len(files),'entries;',size,'bytes;',report['sha256'])
