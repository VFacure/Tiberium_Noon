"""Verify encoded audio identity and stage only payloads used by the candidate."""
from pathlib import Path
import sys,json,struct,hashlib,shutil,re,xml.etree.ElementTree as E
sys.dont_write_bytecode=True;F=Path(__file__).resolve().parents[1];B=F/'_Build'
from manifest import read_manifest
build=sys.argv[1] if len(sys.argv)>1 else 'compile-full-006'
audit=json.loads((B/'reports/runtime-assembly-audit.json').read_text());assert audit['build']==build and not audit['missing_strong_references'] and not audit['invalid_pointers'] and not audit['cycles']
candidate=B/'candidate/data/static_mod.manifest';header,assets=read_manifest(candidate);byname={a['name']:a for a in assets};audio=[a for a in assets if a['binary_bytes'] and a['name'].startswith('AudioFile:')];ix=json.loads((B/'inputs/tw-golden-index.json').read_text());native={r['asset']:r for r in json.loads((B/'reports/native-audio-inputs.json').read_text())['assets']}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def filename(a):return '.'.join(a[k] for k in ['type_id','type_hash','instance_id','instance_hash'])+'.cdata'
out=B/'candidate/data/static_mod/cdata';out.mkdir(parents=True,exist_ok=True);rows=[]
with candidate.with_suffix('.bin').open('rb') as binary:
 for a in audio:
  name=a['name'];file=filename(a);source=B/build/'Static_mod/cdata'/file;assert source.exists(),name
  actual=sha(source)
  if name in native:expected=native[name]['payload_sha256'];origin='native Firestorm audio'
  else:
   r=ix[name];root=E.parse(B/r['file']).getroot();node=next(e for e in root if e.get('id')==name.split(':',1)[1]);path=node.get('File');assert path.startswith('AUDIO:'),path;encoded=B/'source'/path.removeprefix('AUDIO:');assert encoded.suffix.lower()=='.snr',(name,path)
   raw=encoded.read_bytes();timing=struct.unpack_from('>I',raw,4)[0];payload=encoded.with_suffix('.sns') if timing>>30 else encoded;expected=sha(payload);origin='frozen authored Firestorm encoded audio'
  assert actual==expected,(name,'audio payload changed')
  binary.seek(a['binary_offset']);blob=binary.read(a['binary_bytes']);samples,rate=struct.unpack_from('<2I',blob,12);channels=struct.unpack_from('<I',blob,28)[0]
  if name in native:
   r=native[name];assert (samples,rate,channels)==(r['samples'],r['sample_rate'],r['channels']),(name,'audio metadata changed')
  target=out/file
  if not target.exists() or sha(target)!=actual:shutil.copy2(source,target)
  rows.append({'asset':name,'file':file,'bytes':source.stat().st_size,'sha256':actual,'source':origin,'samples':samples,'sample_rate':rate,'channels':channels})
textures=[]
for a in assets:
 if not a['binary_bytes'] or not a['name'].startswith('OnDemandTexture:'):continue
 file=filename(a);source=B/'portable-media/cdata'/file;assert source.exists(),('Missing external texture',a['name'],file);target=out/file;shutil.copy2(source,target);textures.append({'asset':a['name'],'file':file,'sha256':sha(source),'bytes':source.stat().st_size})
required={r['file'] for r in rows+textures};actual={p.name for p in out.iterdir() if p.is_file()}
assert required<=actual,('Missing staged payloads',sorted(required-actual)[:10])
# Fresh compiler builds assign new instance/cache hashes even when payloads are
# identical. Delete only superseded generated cdata after validating all current
# required files. Never recurse or delete a non-cdata/unexpected path.
stale=sorted(actual-required);safe_root=(B/'candidate/data/static_mod/cdata').resolve()
assert out.resolve()==safe_root and safe_root.is_relative_to(F.resolve())
for name in stale:
 assert re.fullmatch(r'(?:[0-9a-fA-F]{8}\.){3}[0-9a-fA-F]{8}\.cdata',name),name
 p=out/name;assert p.resolve().parent==safe_root;p.unlink()
assert {p.name for p in out.iterdir() if p.is_file()}==required
report={'build':build,'audio_files':len(rows),'audio':rows,'textures':textures,'encoded_audio_payloads_byte_identical':True,'audio_reencoded':False,'all_required_cdata_present':True,'removed_superseded_cache_files':len(stale),'bytes':sum(r['bytes'] for r in rows+textures),'game_modes_complete':False}
(B/'reports/candidate-media-validation.json').write_text(json.dumps(report,indent=2));print('Validated/staged',len(rows),'lossless audio payloads and',len(textures),'textures;',report['bytes'],'bytes')
